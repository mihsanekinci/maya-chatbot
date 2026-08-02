"""RAG'e beslenen veri için kaynak-etiketli (source-tagged) şema.

Bu şema, retrieval ve generation katmanlarına kadar taşınır: bir cevap
üretildiğinde hangi kaynaktan (source) ve hangi URL'den geldiği her zaman
izlenebilir olur (bkz. docs/01-proje-baslangic-prompt.md — "verified
data only" prensibi).
"""

from __future__ import annotations

from dataclasses import dataclass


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
