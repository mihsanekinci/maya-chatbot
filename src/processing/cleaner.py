"""Ham HTML'i temiz metne çevirir ve placeholder/dummy içeriği tespit eder.

Placeholder tespiti gerekli çünkü sitede en az bir sayfada (ekip sayfası)
gerçek "Lorem ipsum" metni bulundu — bu tür sayfalar RAG'e gerçek bilgi
gibi beslenmemeli (bkz. docs/karar-notlari.md).
"""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

# Türkçe büyük harf çevrimi için özel eşleme: Python'un yerleşik str.lower()
# İ -> i̇ (i + inceltme işareti, 2 karakter) ve I -> i (ı değil) üretir,
# bu da Türkçe metinde büyük/küçük harf duyarsız eşleşmeyi bozar.
# Örn: "YAKINDA".lower() -> "yakinda" (ı yerine i), pattern "yakında" ile eşleşmez.
_TR_CASEFOLD_MAP = str.maketrans(
    {"İ": "i", "I": "ı", "Ç": "ç", "Ğ": "ğ", "Ö": "ö", "Ş": "ş", "Ü": "ü"}
)


def _tr_casefold(text: str) -> str:
    return text.translate(_TR_CASEFOLD_MAP).lower()


PLACEHOLDER_PATTERNS = [
    re.compile(r"lorem ipsum"),
    re.compile(r"dolor sit amet"),
    re.compile(r"consectetur adipiscing"),
    re.compile(r"içerik yakında"),
    re.compile(r"içerik eklenecek"),
    re.compile(r"sayfa yapım aşamasında"),
    re.compile(r"yapım aşamasında"),
    re.compile(r"coming soon"),
    re.compile(r"under construction"),
    re.compile(r"placeholder text"),
    # WordPress'in gizlilik politikası özelliği etkinleştirildiğinde otomatik
    # ürettiği, İngilizce, hiç düzenlenmemiş varsayılan şablon metni (bkz.
    # docs/site-icerik-eksiklikleri.md — gizlilik-politikasi-kvkk.html'de bulundu).
    re.compile(r"suggested text:"),
]


def detect_placeholder(text: str) -> list[str]:
    """Metinde eşleşen placeholder kalıplarını döndürür (boşsa placeholder değildir)."""
    normalized = _tr_casefold(text)
    return [p.pattern for p in PLACEHOLDER_PATTERNS if p.search(normalized)]


def html_to_text(html: str) -> str:
    """Script/style ve site-geneli header/nav/footer bloklarını atar, kalan
    metni normalize eder.

    header/nav/footer ayıklanıyor çünkü mayaICT sitesindeki her sayfa,
    aynı navigasyon menüsünü ve alt bilgiyi (WordPress/Elementor temasının
    ürettiği site-geneli şablon) birebir taşıyor — bunlar sayfaya özgü
    içerik değil. Ayıklanmazsa, özellikle kısa sayfalarda RAG chunk'ları
    gerçek içerik yerine tekrarlanan menü/altbilgi metniyle dolar (bkz.
    docs/karar-notlari.md).
    """
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "nav", "footer"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    non_empty_lines = [line for line in lines if line]
    return "\n".join(non_empty_lines)
