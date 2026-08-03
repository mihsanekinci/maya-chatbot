from src.processing.chunk_pages import chunk_page
from src.processing.schema import SourceTaggedChunk

BASE_KWARGS = dict(
    source="maya-ict-site",
    url="https://mayaict.com.tr/hakkimizda/",
    title="Hakkımızda",
    category="Hakkımızda",
    fetched_at="2026-08-03T14:11:00+00:00",
)


def test_chunk_page_short_text_produces_single_chunk_with_indexed_id():
    page = SourceTaggedChunk(id="maya-ict-site:hakkimizda", text="Kısa bir sayfa.", **BASE_KWARGS)

    chunks = chunk_page(page, chunk_size=100, overlap=10)

    assert len(chunks) == 1
    assert chunks[0].id == "maya-ict-site:hakkimizda:0"
    assert chunks[0].text == "Kısa bir sayfa."
    assert chunks[0].url == page.url
    assert chunks[0].category == page.category


def test_chunk_page_long_text_produces_multiple_chunks_with_sequential_ids():
    lines = [f"Satır {i}: " + ("x" * 20) for i in range(20)]
    page = SourceTaggedChunk(id="maya-ict-site:uzun-sayfa", text="\n".join(lines), **BASE_KWARGS)

    chunks = chunk_page(page, chunk_size=200, overlap=40)

    assert len(chunks) > 1
    assert [c.id for c in chunks] == [f"maya-ict-site:uzun-sayfa:{i}" for i in range(len(chunks))]
    for c in chunks:
        assert c.source == page.source
        assert c.url == page.url


def test_chunk_page_does_not_propagate_extra_data():
    page = SourceTaggedChunk(
        id="maya-ict-site:musterilerimiz",
        text="- Firma A: 5 yıl",
        extra_data={"musteri_yil_eslesmesi": [{"isim": "Firma A", "yil": 5}]},
        **BASE_KWARGS,
    )

    chunks = chunk_page(page, chunk_size=100, overlap=10)

    assert all(c.extra_data is None for c in chunks)


def test_chunk_page_flags_placeholder_per_chunk():
    page = SourceTaggedChunk(id="maya-ict-site:test", text="Lorem ipsum dolor sit amet.", **BASE_KWARGS)

    chunks = chunk_page(page, chunk_size=100, overlap=10)

    assert chunks[0].is_placeholder is True
