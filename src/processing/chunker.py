"""Temiz metni, retrieval için makul boyutlu parçalara (chunk) böler.

Satır sınırında böler (ham karakter index'inde değil) — aksi halde bir
kelime veya musterilerimiz.html'deki "- İsim: N yıl" gibi bir liste
öğesi ortadan kesilebilir. Sayfalar arası hiçbir birleştirme/overlap
yapılmaz; bu fonksiyon her zaman TEK bir sayfanın metni üzerinde çalışır
(bkz. docs/karar-notlari.md — kaynak izlenebilirliği prensibi).
"""

from __future__ import annotations

DEFAULT_CHUNK_SIZE = 1500
DEFAULT_CHUNK_OVERLAP = 150


def chunk_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Metni satır sınırlarını koruyarak ~chunk_size karakterlik parçalara
    böler; ardışık parçalar arasında ~overlap karakterlik, yine satır
    sınırında bir bağlam örtüşmesi bırakır."""
    if overlap >= chunk_size:
        raise ValueError("overlap, chunk_size'dan küçük olmalı")

    text = text.strip()
    if not text:
        return []

    lines = text.split("\n")

    chunks: list[str] = []
    current_lines: list[str] = []
    current_len = 0

    for line in lines:
        line_len = len(line) + 1  # satır birleştirmede eklenecek "\n" dahil

        if current_lines and current_len + line_len > chunk_size:
            chunks.append("\n".join(current_lines))

            # overlap: önceki chunk'ın SONUNDAN, satır sınırında, ~overlap
            # karakter kadar alınır (yeni eklenecek satırdan değil).
            overlap_lines: list[str] = []
            overlap_len = 0
            for prev_line in reversed(current_lines):
                prev_len = len(prev_line) + 1
                if overlap_len + prev_len > overlap:
                    break
                overlap_lines.insert(0, prev_line)
                overlap_len += prev_len

            current_lines = overlap_lines
            current_len = overlap_len

        current_lines.append(line)
        current_len += line_len

    if current_lines:
        chunks.append("\n".join(current_lines))

    return chunks
