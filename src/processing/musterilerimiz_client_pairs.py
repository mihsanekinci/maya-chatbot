"""musterilerimiz.html sayfasına özel: müşteri logosu <-> süre/bayrak
rozeti eşleşmesini WordPress galeri DOM yapısından çıkarır.

Bu eşleştirme güvenilir kabul ediliyor çünkü DOM sırasına veya metin
sırasına dayanan bir TAHMİN değil: WordPress'in kendi galeri şablonu her
öğeyi ayrı bir ``<figure class="gallery-item">`` içinde tutuyor ve img ile
figcaption AYNI container'ın doğrudan çocukları. 56/56 öğe bu yapıya
uyduğu ve tek img + tek figcaption içerdiği doğrulandı (2026-08-03) — bu
yüzden extract_client_logo_pairs, yapı beklenenden saparsa (birden fazla
img/figcaption ya da parse edilemeyen bir rozet metni) sessizce tahmin
etmek yerine hata fırlatır.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup

_CAPTION_RE = re.compile(r"(\d+)\s*YIL\s*(\S+)?", re.IGNORECASE)


@dataclass
class ClientLogoPair:
    filename: str
    years: int
    flag: str | None


def extract_client_logo_pairs(html: str) -> list[ClientLogoPair]:
    soup = BeautifulSoup(html, "html.parser")
    items = soup.find_all("figure", class_="gallery-item")

    pairs: list[ClientLogoPair] = []
    for fig in items:
        imgs = fig.find_all("img")
        captions = fig.find_all("figcaption")
        if len(imgs) != 1 or len(captions) != 1:
            raise ValueError(
                "Beklenmeyen galeri öğesi yapısı: "
                f"{len(imgs)} img, {len(captions)} figcaption bulundu."
            )

        src = imgs[0].get("data-src") or imgs[0].get("src") or ""
        filename = src.rsplit("/", 1)[-1]
        caption_text = captions[0].get_text(strip=True)

        match = _CAPTION_RE.search(caption_text)
        if not match:
            raise ValueError(f"Süre rozeti parse edilemedi: {caption_text!r}")

        pairs.append(
            ClientLogoPair(
                filename=filename,
                years=int(match.group(1)),
                flag=match.group(2),
            )
        )

    return pairs
