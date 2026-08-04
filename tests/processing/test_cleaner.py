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


def test_detect_placeholder_wordpress_default_privacy_template():
    # gizlilik-politikasi-kvkk.html'de bulunan, hiç düzenlenmemiş WordPress
    # varsayılan gizlilik politikası şablonu (bkz. docs/site-icerik-eksiklikleri.md)
    text = "Who we are\nSuggested text:\nOur website address is: https://mayaict.com.tr."
    assert detect_placeholder(text)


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


def test_html_to_text_strips_header_nav_footer_boilerplate():
    html = """
    <html><body>
      <header>Site Logo</header>
      <nav><a href="/">Anasayfa</a><a href="/iletisim/">İletişim</a></nav>
      <main><h1>Hakkımızda</h1><p>mayaICT 1998 yılında kurulmuştur.</p></main>
      <footer>Copyright mayaICT 2026</footer>
    </body></html>
    """
    text = html_to_text(html)
    assert "Site Logo" not in text
    assert "Anasayfa" not in text
    assert "Copyright" not in text
    assert "Hakkımızda" in text
    assert "mayaICT 1998 yılında kurulmuştur." in text
