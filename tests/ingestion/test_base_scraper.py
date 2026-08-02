from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.base_scraper import (
    BaseScraper,
    LiveScrapeNotAllowedError,
    LiveScrapeNotConfirmedError,
    RawPage,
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
