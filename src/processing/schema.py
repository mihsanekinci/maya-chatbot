"""RAG'e beslenen veri için kaynak-etiketli (source-tagged) şema.

Bu şema, retrieval ve generation katmanlarına kadar taşınır: bir cevap
üretildiğinde hangi kaynaktan (source) ve hangi URL'den geldiği her zaman
izlenebilir olur (bkz. docs/01-proje-baslangic-prompt.md — "verified
data only" prensibi).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class SourceTaggedChunk:
    id: str
    source: str  # örn. "maya-ict-site", Faz 2'de "fortinet-partner-page" vb.
    url: str
    title: str | None
    category: str | None
    text: str
    fetched_at: str
    is_placeholder: bool = False
    # Sayfaya özgü, düz metne tam oturmayan doğrulanmış yapılandırılmış veri
    # (örn. musterilerimiz.html için isim/yıl eşleşmesi). Genel tutuluyor ki
    # her yeni özel durum için şemaya yeni bir alan eklemek gerekmesin.
    extra_data: dict | None = None


# maya-ict-site için basit, URL yoluna dayalı kategori ataması. Sıradaki
# incelemede elle yapılan atamanın otomatikleştirilmiş hali (bkz.
# docs/karar-notlari.md). Faz 2'de yeni bir vendor eklenince, o kaynak
# için ayrı bir kural listesi/fonksiyonu yazılabilir — burası değişmez.
_MAYA_ICT_CATEGORY_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"^/$"), "Anasayfa"),
    (re.compile(r"^/hakkimizda/?$"), "Hakkımızda"),
    (re.compile(r"^/ekibimiz/?$"), "Ekibimiz / Kadro"),
    (re.compile(r"^/iletisim/?$"), "İletişim"),
    (re.compile(r"^/musterilerimiz/?$"), "Müşterilerimiz / Referanslar"),
    (re.compile(r"^/cozum-ortaklarimiz/?$"), "Çözüm Ortaklarımız (Vendorlar)"),
    (re.compile(r"^/gizlilik-politikasi-kvkk/?$"), "Gizlilik Politikası / KVKK"),
    (re.compile(r"^/politikalarimiz/?$"), "Politikalarımız"),
    (re.compile(r"^/faaliyet-alanlarimiz/?$"), "Faaliyet Alanları (liste sayfası)"),
]

# /faaliyet-alanlarimiz/<slug> altındaki hizmet sayfaları için: URL'ler
# hep küçük harf ("mayasales"), marka adının doğru büyük/küçük harfini
# ("mayaSales") regex'ten çıkaramayız — bu yüzden elle eşleme.
_SERVICE_BRAND_NAMES: dict[str, str] = {
    "mayasales": "mayaSales",
    "mayaaudit": "mayaAudit",
    "mayamanagement": "mayaManagement",
    "mayaproject": "mayaProject",
    "mayacloud": "mayaCloud",
    "mayasupport": "mayaSupport",
    "mayasecurity": "mayaSecurity",
}

_SERVICE_PATH_RE = re.compile(r"^/faaliyet-alanlarimiz/([a-z0-9-]+)/?$")

DEFAULT_CATEGORY = "Diğer / Kategorize Edilmedi"


def assign_category(url: str) -> str:
    """maya-ict-site URL'sinden basit bir kategori adı üretir.

    Eşleşme yoksa DEFAULT_CATEGORY döner — yeni bir sayfa geldiğinde
    sessizce yanlış kategoriye düşmek yerine, kategorize edilmediği açıkça
    görülsün diye.
    """
    path = urlparse(url).path

    service_match = _SERVICE_PATH_RE.match(path)
    if service_match:
        slug = service_match.group(1)
        brand = _SERVICE_BRAND_NAMES.get(slug, slug)
        return f"Hizmetler - {brand}"

    for pattern, category in _MAYA_ICT_CATEGORY_RULES:
        if pattern.match(path):
            return category

    return DEFAULT_CATEGORY
