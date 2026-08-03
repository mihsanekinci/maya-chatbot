import json
from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.base_scraper import (
    BaseScraper,
    LiveScrapeNotAllowedError,
    LiveScrapeNotConfirmedError,
    RawPage,
    _slugify_path,
    save_raw_pages,
)


class DummyScraper(BaseScraper):
    source_name = "dummy-source"
    base_url = "https://example.invalid"

    def _scrape(self) -> list[RawPage]:
        return [RawPage(source=self.source_name, url=self.base_url, html="<html></html>")]


def _mock_robot_file_parser(*, allowed: bool, read_raises: bool = False):
    mock_parser = MagicMock()
    if read_raises:
        mock_parser.read.side_effect = Exception("robots.txt okunamadı")
    mock_parser.can_fetch.return_value = allowed
    return mock_parser


def test_run_raises_when_robots_disallows():
    scraper = DummyScraper()
    mock_parser = _mock_robot_file_parser(allowed=False)
    with patch(
        "src.ingestion.base_scraper.urllib.robotparser.RobotFileParser",
        return_value=mock_parser,
    ):
        with pytest.raises(LiveScrapeNotAllowedError):
            scraper.run(confirm_live_scrape=True)


def test_run_raises_when_robots_unreadable():
    scraper = DummyScraper()
    mock_parser = _mock_robot_file_parser(allowed=True, read_raises=True)
    with patch(
        "src.ingestion.base_scraper.urllib.robotparser.RobotFileParser",
        return_value=mock_parser,
    ):
        with pytest.raises(LiveScrapeNotAllowedError):
            scraper.run(confirm_live_scrape=True)


def test_run_raises_when_not_confirmed_even_if_allowed():
    scraper = DummyScraper()
    mock_parser = _mock_robot_file_parser(allowed=True)
    with patch(
        "src.ingestion.base_scraper.urllib.robotparser.RobotFileParser",
        return_value=mock_parser,
    ):
        with pytest.raises(LiveScrapeNotConfirmedError):
            scraper.run(confirm_live_scrape=False)


def test_run_succeeds_when_allowed_and_confirmed():
    scraper = DummyScraper()
    mock_parser = _mock_robot_file_parser(allowed=True)
    with patch(
        "src.ingestion.base_scraper.urllib.robotparser.RobotFileParser",
        return_value=mock_parser,
    ):
        pages = scraper.run(confirm_live_scrape=True)

    assert len(pages) == 1
    assert pages[0].source == "dummy-source"


def test_slugify_path_root():
    assert _slugify_path("https://mayaict.com.tr/") == "index"


def test_slugify_path_nested():
    assert (
        _slugify_path("https://mayaict.com.tr/faaliyet-alanlarimiz/mayacloud/")
        == "faaliyet-alanlarimiz-mayacloud"
    )


def test_save_raw_pages_writes_html_and_manifest(tmp_path):
    pages = [
        RawPage(source="dummy-source", url="https://example.invalid/", html="<html>a</html>"),
        RawPage(
            source="dummy-source",
            url="https://example.invalid/hakkimizda/",
            html="<html>b</html>",
        ),
    ]
    output_dir = tmp_path / "raw"

    manifest_path = save_raw_pages(pages, output_dir)

    assert manifest_path == output_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert len(manifest) == 2
    assert manifest[0]["url"] == "https://example.invalid/"
    assert manifest[0]["file"] == "index.html"
    assert (output_dir / "index.html").read_text(encoding="utf-8") == "<html>a</html>"
    assert (output_dir / "hakkimizda.html").read_text(encoding="utf-8") == "<html>b</html>"


def test_save_raw_pages_disambiguates_colliding_slugs(tmp_path):
    pages = [
        RawPage(source="dummy-source", url="https://example.invalid/a/", html="1"),
        RawPage(source="dummy-source", url="https://example.invalid/a", html="2"),
    ]
    output_dir = tmp_path / "raw"

    manifest_path = save_raw_pages(pages, output_dir)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    filenames = {entry["file"] for entry in manifest}
    assert filenames == {"a.html", "a-2.html"}
