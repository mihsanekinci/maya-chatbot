import pytest

from src.processing.chunker import chunk_text


def test_chunk_text_empty_returns_empty_list():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_short_text_single_chunk():
    text = "Başlık\nkısa bir metin\nikinci satır"
    assert chunk_text(text, chunk_size=100, overlap=10) == [text]


def test_chunk_text_never_splits_a_line():
    lines = [f"Satır {i}: " + ("x" * 20) for i in range(30)]
    text = "\n".join(lines)

    chunks = chunk_text(text, chunk_size=200, overlap=40)

    assert len(chunks) > 1
    original_lines = set(lines)
    for chunk in chunks:
        for line in chunk.split("\n"):
            assert line in original_lines, f"Satır bütünlüğü bozuldu: {line!r}"


def test_chunk_text_overlap_repeats_last_line_of_previous_chunk():
    lines = [f"Satır {i}: " + ("x" * 20) for i in range(30)]
    text = "\n".join(lines)

    chunks = chunk_text(text, chunk_size=200, overlap=40)

    first_chunk_lines = chunks[0].split("\n")
    second_chunk_lines = chunks[1].split("\n")
    assert first_chunk_lines[-1] == second_chunk_lines[0]


def test_chunk_text_rejects_overlap_ge_chunk_size():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=100, overlap=100)
