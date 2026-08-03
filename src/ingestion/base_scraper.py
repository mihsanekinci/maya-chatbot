"""Kaynak bazlı scraper'lar için ortak taban sınıf.

Faz 2'de yeni bir vendor eklemek için: bu dosyaya dokunmadan,
src/ingestion/<vendor_adi>/ altında BaseScraper'ı miras alan yeni bir
modül oluşturmak yeterlidir.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.robotparser
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_USER_AGENT = "mayaICT-chatbot-research/1.0"


class LiveScrapeNotAllowedError(RuntimeError):
    """robots.txt canlı siteye erişime izin vermiyor."""


class LiveScrapeNotConfirmedError(RuntimeError):
    """robots.txt izin verse bile, şirket içi onay teyidi henüz alınmadı."""


@dataclass
class RobotsCheckResult:
    robots_url: str
    fetched_ok: bool
    allowed: bool


@dataclass
class RawPage:
    """Bir scraper çalıştırıldığında ürettiği ham sayfa kaydı."""

    source: str
    url: str
    html: str
    fetched_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class BaseScraper(ABC):
    """
    Her alt sınıf kendi ``source_name`` ve ``base_url``'ini tanımlar.

    Güvenlik modeli (bkz. docs/karar-notlari.md):
    1. run() her zaman önce robots.txt'i okur ve sonucu raporlar.
    2. robots.txt izin vermiyorsa -> LiveScrapeNotAllowedError, hiçbir istek atılmaz.
    3. robots.txt izin verse BİLE -> confirm_live_scrape=True elle verilmeden
       hiçbir istek atılmaz (şirket içi yazılı onay ayrı bir koşuldur,
       robots.txt sonucuna bağlı değildir).
    """

    source_name: str
    base_url: str

    def __init__(self, user_agent: str = DEFAULT_USER_AGENT):
        self.user_agent = user_agent

    def check_robots(self) -> RobotsCheckResult:
        parsed = urlparse(self.base_url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

        parser = urllib.robotparser.RobotFileParser()
        parser.set_url(robots_url)
        try:
            parser.read()
            fetched_ok = True
        except Exception:
            # robots.txt okunamıyorsa temkinli davran: izin yokmuş gibi kabul et
            fetched_ok = False

        allowed = fetched_ok and parser.can_fetch(self.user_agent, self.base_url)

        result = RobotsCheckResult(
            robots_url=robots_url, fetched_ok=fetched_ok, allowed=bool(allowed)
        )
        self._report_robots_result(result)
        return result

    def _report_robots_result(self, result: RobotsCheckResult) -> None:
        print(f"[{self.source_name}] robots.txt: {result.robots_url}")
        print(f"[{self.source_name}] okunabildi: {result.fetched_ok}")
        print(
            f"[{self.source_name}] '{self.user_agent}' için erişim izni: {result.allowed}"
        )

    def run(self, confirm_live_scrape: bool = False) -> list[RawPage]:
        """Canlı siteye karşı scraping'i başlatır.

        confirm_live_scrape=False (varsayılan) iken hiçbir zaman gerçek bir
        sayfa isteği atılmaz — robots.txt izin verse bile. Bu bayrağı
        yalnızca şirket içinden yazılı onay alındıktan sonra elle True
        yapın.
        """
        robots_result = self.check_robots()

        if not robots_result.allowed:
            raise LiveScrapeNotAllowedError(
                f"robots.txt ({robots_result.robots_url}) '{self.user_agent}' "
                "için erişime izin vermiyor. Scraping başlatılmadı."
            )

        if not confirm_live_scrape:
            raise LiveScrapeNotConfirmedError(
                "robots.txt erişime izin veriyor, ancak canlı siteye karşı "
                "çalıştırmak için şirket içi onay teyidi henüz verilmedi. "
                "Onay alındıktan sonra run(confirm_live_scrape=True) çağırın."
            )

        return self._scrape()

    @abstractmethod
    def _scrape(self) -> list[RawPage]:
        """Alt sınıflar gerçek HTTP isteklerini burada yapar."""
        raise NotImplementedError


def _slugify_path(url: str) -> str:
    path = urlparse(url).path.strip("/")
    if not path:
        return "index"
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", path).strip("-").lower()
    return slug or "index"


def save_raw_pages(pages: list[RawPage], output_dir: Path) -> Path:
    """Her sayfayı ayrı, okunabilir isimli bir .html dosyasına kaydeder ve
    kaynak-etiketli bir ``manifest.json`` üretir (source, url, fetched_at,
    dosya adı). Faz 2'de yeni bir vendor eklenince aynı fonksiyon, o
    vendor'ın kendi ``data/raw/<vendor>/`` klasörü için de kullanılabilir.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    used_filenames: set[str] = set()

    for page in pages:
        slug = _slugify_path(page.url)
        filename = f"{slug}.html"
        suffix = 2
        while filename in used_filenames:
            filename = f"{slug}-{suffix}.html"
            suffix += 1
        used_filenames.add(filename)

        (output_dir / filename).write_text(page.html, encoding="utf-8")
        manifest.append(
            {
                "source": page.source,
                "url": page.url,
                "fetched_at": page.fetched_at,
                "file": filename,
            }
        )

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest_path


def _report_placeholders(source_name: str, pages: list[RawPage]) -> None:
    """Her sayfa için placeholder/dummy içerik taraması yapar ve sonucu basar.

    processing.cleaner burada içe aktarılıyor (ingestion -> processing tek
    yönlü bağımlılık, döngüsel değil) çünkü ham veri kaydedildikten hemen
    sonra, chunker/embedder'a geçmeden önce hızlı bir sağlık kontrolü
    istendi (bkz. docs/karar-notlari.md).
    """
    from src.processing.cleaner import detect_placeholder, html_to_text

    flagged: list[tuple[str, list[str]]] = []
    for page in pages:
        matches = detect_placeholder(html_to_text(page.html))
        if matches:
            flagged.append((page.url, matches))

    print(
        f"[{source_name}] Placeholder taraması: {len(pages)} sayfadan "
        f"{len(flagged)} tanesi işaretlendi."
    )
    for url, matches in flagged:
        print(f"  - {url} -> eşleşen kalıplar: {matches}")


def run_cli(scraper: BaseScraper) -> None:
    """Her scraper'ın ``__main__`` bloğundan çağıracağı ortak giriş noktası.

    confirm_live_scrape hiçbir zaman kaynak kodda sabit True olarak
    yazılmaz — yanlışlıkla commit edilip unutulma riskini taşır. Bunun
    yerine yalnızca ``--confirm-live-scrape`` komut satırı bayrağıyla,
    her çalıştırmada elle verilir. Ortam değişkeni tercih edilmedi çünkü
    (örn. .env içinde) kalıcı olarak "yapışıp" fark edilmeden sonraki
    çalıştırmaları da etkileyebilir; CLI bayrağı yalnızca o tek
    çalıştırma için geçerlidir ve shell geçmişinde denetlenebilir bir iz
    bırakır. Bkz. docs/karar-notlari.md.
    """
    # Windows konsolu varsayılan olarak cp1252 gibi Türkçe karakter
    # içermeyen bir kod sayfası kullanabiliyor; UTF-8'e zorlamazsak
    # aşağıdaki print()'ler "ş/ç/ı" gibi karakterlerde UnicodeEncodeError
    # ile çöker.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=f"{scraper.source_name} scraper")
    parser.add_argument(
        "--confirm-live-scrape",
        action="store_true",
        help=(
            "Şirket içi yazılı onay alındıktan sonra, canlı siteye karşı "
            "gerçek isteği başlatır. Verilmezse yalnızca robots.txt raporu basılır."
        ),
    )
    args = parser.parse_args()

    if not args.confirm_live_scrape:
        scraper.check_robots()
        print(
            f"[{scraper.source_name}] Bilgi amaçlı robots.txt kontrolü yapıldı, "
            "gerçek istek atılmadı. Çalıştırmak için --confirm-live-scrape ekleyin."
        )
        return

    pages = scraper.run(confirm_live_scrape=True)
    print(f"[{scraper.source_name}] {len(pages)} sayfa çekildi.")

    output_dir = Path("data") / "raw" / scraper.source_name
    manifest_path = save_raw_pages(pages, output_dir)
    print(f"[{scraper.source_name}] Kaydedildi: {output_dir} (manifest: {manifest_path})")

    _report_placeholders(scraper.source_name, pages)
