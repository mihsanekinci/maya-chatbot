"""Temiz metni, retrieval için makul boyutlu parçalara (chunk) böler."""

from __future__ import annotations

DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 150


def chunk_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Metni, ardışık chunk'lar arasında ``overlap`` karakterlik bağlam
    örtüşmesi bırakarak ~chunk_size karakterlik parçalara böler."""
    if overlap >= chunk_size:
        raise ValueError("overlap, chunk_size'dan küçük olmalı")

    text = text.strip()
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + chunk_size, length)
        chunks.append(text[start:end].strip())
        if end == length:
            break
        start = end - overlap

    return chunks
