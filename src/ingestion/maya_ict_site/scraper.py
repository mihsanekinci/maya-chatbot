"""Faz 1 scraper: mayaICT'nin kendi web sitesi.

DURUM: Şirket içi onay alındı (2026-08-03). Bu script
--confirm-live-scrape ile gerçek scraping'i çalıştırır.

NOT: Sayfa listesi, sitemap_index.xml'in TAMAMI yerine BİLEREK yalnızca
page-sitemap.xml'den çıkarılıyor. sitemap_index.xml'in diğer alt
sitemap'i olan post-sitemap.xml, gerçek şirket içeriği değil, tespit
edilen kumar/spam sayfalarını içeriyor (bkz.
docs/guvenlik-bulgusu-2026-08.md) — bu yüzden RAG veri setine hiç
dahil edilmiyor.
"""

from __future__ import annotations

import time
import xml.etree.ElementTree as ET

import requests

from src.ingestion.base_scraper import BaseScraper, RawPage, run_cli

BASE_URL = "https://mayaict.com.tr"
PAGE_SITEMAP_URL = f"{BASE_URL}/page-sitemap.xml"

# Sunucuyu yormamak için istekler arasına bırakılan nazik bekleme (saniye).
REQUEST_DELAY_SECONDS = 1.5

SITEMAP_NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class MayaIctSiteScraper(BaseScraper):
    source_name = "maya-ict-site"
    base_url = BASE_URL

    def _fetch_page_urls(self) -> list[str]:
        response = requests.get(
            PAGE_SITEMAP_URL, headers={"User-Agent": self.user_agent}, timeout=15
        )
        response.raise_for_status()
        root = ET.fromstring(response.content)
        return [
            loc.text
            for loc in root.findall(".//sm:url/sm:loc", SITEMAP_NS)
            if loc.text
        ]

    def _scrape(self) -> list[RawPage]:
        urls = self._fetch_page_urls()
        print(f"[{self.source_name}] page-sitemap.xml'den {len(urls)} sayfa URL'si bulundu.")

        pages: list[RawPage] = []
        for i, url in enumerate(urls):
            if i > 0:
                time.sleep(REQUEST_DELAY_SECONDS)
            try:
                response = requests.get(
                    url, headers={"User-Agent": self.user_agent}, timeout=15
                )
                response.raise_for_status()
            except requests.RequestException as exc:
                print(f"[{self.source_name}] HATA: {url} -> {exc}")
                continue
            pages.append(RawPage(source=self.source_name, url=url, html=response.text))

        return pages


if __name__ == "__main__":
    run_cli(MayaIctSiteScraper())
