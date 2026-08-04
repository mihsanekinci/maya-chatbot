import json

from src.processing.build_processed_page import build_processed_chunk, save_processed_chunk

URL = "https://mayaict.com.tr/musterilerimiz/"
HTML = """
<html><body>
  <header>Site Menu</header>
  <main><h1>Müşterilerimiz</h1><p>2 YIL Türkiye</p></main>
  <footer>Copyright</footer>
</body></html>
"""


def test_build_processed_chunk_assigns_category_and_strips_boilerplate():
    chunk = build_processed_chunk(
        chunk_id="maya-ict-site:musterilerimiz",
        source="maya-ict-site",
        url=URL,
        html=HTML,
        fetched_at="2026-08-03T14:11:59+00:00",
    )
    assert chunk.category == "Müşterilerimiz / Referanslar"
    assert "Site Menu" not in chunk.text
    assert "Copyright" not in chunk.text
    assert "Müşterilerimiz" in chunk.text
    assert chunk.is_placeholder is False


def test_build_processed_chunk_appends_verified_text():
    chunk = build_processed_chunk(
        chunk_id="maya-ict-site:musterilerimiz",
        source="maya-ict-site",
        url=URL,
        html=HTML,
        fetched_at="2026-08-03T14:11:59+00:00",
        extra_verified_text="Doğrulanmış müşteriler: Akcansa, Beymen.",
    )
    assert "Doğrulanmış müşteriler: Akcansa, Beymen." in chunk.text


def test_build_processed_chunk_passes_through_extra_data():
    chunk = build_processed_chunk(
        chunk_id="maya-ict-site:cozum-ortaklarimiz",
        source="maya-ict-site",
        url="https://mayaict.com.tr/cozum-ortaklarimiz/",
        html=HTML,
        fetched_at="2026-08-03T14:11:59+00:00",
        extra_data={"vendor_kategorileri": {"Donanım Grupları": ["Cisco"]}},
    )
    assert chunk.extra_data == {"vendor_kategorileri": {"Donanım Grupları": ["Cisco"]}}


def test_build_processed_chunk_flags_placeholder_content():
    chunk = build_processed_chunk(
        chunk_id="maya-ict-site:test",
        source="maya-ict-site",
        url=f"{URL}test/",
        html="<html><body><p>Lorem ipsum dolor sit amet.</p></body></html>",
        fetched_at="2026-08-03T14:11:59+00:00",
    )
    assert chunk.is_placeholder is True


def test_save_processed_chunk_writes_json(tmp_path):
    chunk = build_processed_chunk(
        chunk_id="maya-ict-site:musterilerimiz",
        source="maya-ict-site",
        url=URL,
        html=HTML,
        fetched_at="2026-08-03T14:11:59+00:00",
    )
    output_path = tmp_path / "musterilerimiz.json"

    save_processed_chunk(chunk, output_path)

    saved = json.loads(output_path.read_text(encoding="utf-8"))
    assert saved["id"] == "maya-ict-site:musterilerimiz"
    assert saved["category"] == "Müşterilerimiz / Referanslar"
