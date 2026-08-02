from src.processing.cleaner import detect_placeholder, html_to_text


def test_detect_placeholder_lorem_ipsum():
    text = "Ekibimiz hakkında: Lorem ipsum dolor sit amet, consectetur adipiscing elit."
    assert detect_placeholder(text)


def test_detect_placeholder_turkish_uppercase():
    # Türkçe büyük harf İ/I dönüşümü özel ele alınmazsa bu eşleşme kaçırılır
    # (bkz. cleaner.py içindeki _tr_casefold yorumu).
    text = "SAYFA YAPIM AŞAMASINDA, İÇERİK YAKINDA EKLENECEK."
    assert detect_placeholder(text)


def test_detect_placeholder_real_content_not_flagged():
    text = "mayaICT, Fortinet ve Cisco iş ortağı olarak ağ güvenliği çözümleri sunar."
    assert detect_placeholder(text) == []


def test_html_to_text_strips_script_and_style():
    html = """
    <html><body>
      <script>alert('x')</script>
      <style>.a{color:red}</style>
      <h1>Başlık</h1>
      <p>Merhaba dünya</p>
    </body></html>
    """
    text = html_to_text(html)
    assert "alert" not in text
    assert "color:red" not in text
    assert "Başlık" in text
    assert "Merhaba dünya" in text
