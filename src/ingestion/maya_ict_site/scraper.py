"""Faz 1 scraper: mayaICT'nin kendi web sitesi.

DURUM: Taslak. robots.txt (https://mayaict.com.tr/robots.txt) şu anda
erişime izin veriyor, ancak şirket içinden yazılı onay henüz alınmadı.
Bu yüzden bu script'i doğrudan çalıştırmak (--confirm-live-scrape
verilmedikçe) yalnızca robots.txt raporu basar, hiçbir sayfa çekmez
(bkz. docs/karar-notlari.md).
"""

from __future__ import annotations

import requests

from src.ingestion.base_scraper import BaseScraper, RawPage, run_cli

BASE_URL = "https://mayaict.com.tr"

# TODO(onay sonrası): site haritası netleşince gerçek sayfa listesi
# sitemap_index.xml üzerinden ya da elle çıkarılacak.
SEED_PATHS: list[str] = [
    "/",
]


class MayaIctSiteScraper(BaseScraper):
    source_name = "maya-ict-site"
    base_url = BASE_URL

    def _scrape(self) -> list[RawPage]:
        pages: list[RawPage] = []
        for path in SEED_PATHS:
            url = f"{self.base_url}{path}"
            response = requests.get(url, headers={"User-Agent": self.user_agent}, timeout=15)
            response.raise_for_status()
            pages.append(RawPage(source=self.source_name, url=url, html=response.text))
        return pages


if __name__ == "__main__":
    run_cli(MayaIctSiteScraper())
