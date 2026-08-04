"""Ham bir sayfayı (data/raw'daki manifest kaydı) tek bir SourceTaggedChunk'a
dönüştürür. Bu, sayfa düzeyinde temiz/kategorize/doğrulanmış metni üretir —
chunk'lama (metni bölme) burada YAPILMAZ, o ayrı bir sonraki adım.

extra_verified_text, otomatik çıkarımın yakalayamadığı (ör. resim dosya
adında gizli kalan bilgi) ama insan tarafından doğrulanmış ek metni
sayfanın gövdesine eklemek için var (bkz. docs/dogrulanamayan-veri.md).
"""

from __future__ import annotations

import json
from pathlib import Path

from src.processing.cleaner import detect_placeholder, html_to_text
from src.processing.schema import SourceTaggedChunk, assign_category


def build_processed_chunk(
    *,
    chunk_id: str,
    source: str,
    url: str,
    html: str,
    fetched_at: str,
    title: str | None = None,
    extra_verified_text: str | None = None,
    extra_data: dict | None = None,
) -> SourceTaggedChunk:
    text = html_to_text(html)
    if extra_verified_text:
        text = f"{text}\n\n{extra_verified_text}"

    placeholder_matches = detect_placeholder(text)

    return SourceTaggedChunk(
        id=chunk_id,
        source=source,
        url=url,
        title=title,
        category=assign_category(url),
        text=text,
        fetched_at=fetched_at,
        is_placeholder=bool(placeholder_matches),
        extra_data=extra_data,
    )


def save_processed_chunk(chunk: SourceTaggedChunk, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(chunk.__dict__, ensure_ascii=False, indent=2), encoding="utf-8"
    )
