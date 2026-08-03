"""Sayfa düzeyindeki SourceTaggedChunk kayıtlarını (data/processed/*.json)
chunk düzeyindeki SourceTaggedChunk kayıtlarına böler.

Sayfalar arası hiçbir birleştirme/overlap yapılmaz: her chunk tek bir
sayfaya (source, url, category) bağlı kalır — bkz. docs/karar-notlari.md.
extra_data (varsa) chunk'lara taşınmaz; sayfa düzeyindeki JSON'da audit
amaçlı kalır, çünkü aynı bilgi zaten ``text`` içinde düz metin olarak var.
"""

from __future__ import annotations

from src.processing.chunker import chunk_text
from src.processing.cleaner import detect_placeholder
from src.processing.schema import SourceTaggedChunk


def chunk_page(
    page_chunk: SourceTaggedChunk,
    *,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[SourceTaggedChunk]:
    kwargs = {}
    if chunk_size is not None:
        kwargs["chunk_size"] = chunk_size
    if overlap is not None:
        kwargs["overlap"] = overlap

    pieces = chunk_text(page_chunk.text, **kwargs)

    return [
        SourceTaggedChunk(
            id=f"{page_chunk.id}:{i}",
            source=page_chunk.source,
            url=page_chunk.url,
            title=page_chunk.title,
            category=page_chunk.category,
            text=piece,
            fetched_at=page_chunk.fetched_at,
            is_placeholder=bool(detect_placeholder(piece)),
        )
        for i, piece in enumerate(pieces)
    ]
