import pytest

from src.processing.musterilerimiz_client_pairs import extract_client_logo_pairs

VALID_HTML = """
<html><body>
  <figure class='gallery-item'>
    <div class='gallery-icon'><img src="https://x.test/1-akme-150x150.jpg" /></div>
    <figcaption class='gallery-caption'>6 YIL 🇹🇷</figcaption>
  </figure>
  <figure class='gallery-item'>
    <div class='gallery-icon'><img data-src="https://x.test/2-beta-150x150.jpg" /></div>
    <figcaption class='gallery-caption'>12 YIL 🇺🇸</figcaption>
  </figure>
</body></html>
"""


def test_extract_client_logo_pairs_happy_path():
    pairs = extract_client_logo_pairs(VALID_HTML)
    assert len(pairs) == 2
    assert pairs[0].filename == "1-akme-150x150.jpg"
    assert pairs[0].years == 6
    assert pairs[0].flag == "🇹🇷"
    assert pairs[1].years == 12


def test_extract_client_logo_pairs_prefers_data_src_over_src():
    pairs = extract_client_logo_pairs(VALID_HTML)
    assert pairs[1].filename == "2-beta-150x150.jpg"


def test_extract_client_logo_pairs_raises_on_multiple_images_in_one_item():
    html = """
    <figure class='gallery-item'>
      <img src="https://x.test/a.jpg" /><img src="https://x.test/b.jpg" />
      <figcaption>6 YIL 🇹🇷</figcaption>
    </figure>
    """
    with pytest.raises(ValueError):
        extract_client_logo_pairs(html)


def test_extract_client_logo_pairs_raises_on_unparseable_caption():
    html = """
    <figure class='gallery-item'>
      <img src="https://x.test/a.jpg" />
      <figcaption>Uzun süredir birlikte</figcaption>
    </figure>
    """
    with pytest.raises(ValueError):
        extract_client_logo_pairs(html)
