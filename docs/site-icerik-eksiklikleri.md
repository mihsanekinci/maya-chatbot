# Site İçerik Eksiklikleri

Bu dosya, mayaICT'nin web sitesinde tespit edilen — chatbot projesinden bağımsız, sitenin kendi içerik eksikliği olan — bulguları kaydeder. `docs/guvenlik-bulgusu-2026-08.md`'ye benzer amaçla: Cihangir Bey'e raporlama için bir kanıt kaydı.

## Gizlilik Politikası (KVKK) sayfası — hiç düzenlenmemiş, WordPress varsayılan şablonu yayında

- **Sayfa:** `https://mayaict.com.tr/gizlilik-politikasi-kvkk/`
- **Tespit tarihi:** 2026-08-03
- **Bulgu:** Sayfanın gerçek içeriği, WordPress'in "Gizlilik Politikası" özelliği etkinleştirildiğinde otomatik oluşturduğu, İngilizce, **"Suggested text:" ile başlayan varsayılan şablon** metni. Örnek (sayfanın gerçek başlangıcı):

  > Who we are
  > Suggested text:
  > Our website address is: https://mayaict.com.tr.
  > Comments
  > Suggested text:
  > When visitors leave comments on the site we collect the data shown in the comments form, and also the visitor's IP address and browser user agent string to help spam detection.

- **Anlamı:** Site sahibi bu şablonu hiç kendi KVKK'ye uygun, Türkçe, mayaICT'ye özgü gizlilik politikası metniyle değiştirmemiş. Sayfa yayında ve herkese açık, ama içeriği şirkete özgü değil, jenerik bir yazılım varsayılanı.
- **Chatbot projesine etkisi:** Bu sayfa `detect_placeholder()` ile placeholder olarak işaretlendi ve RAG veri setinden çıkarıldı — chatbot bu sayfayı gerçek KVKK bilgisi olarak sunmayacak, bunun yerine "bu konuda doğrulanmış bilgim yok" diyecek.
- **Öneri (chatbot kapsamı dışında):** Bu, Türkiye'de KVKK (Kişisel Verilerin Korunması Kanunu) kapsamında yasal bir gereklilik olabilir — sitede gerçek, güncel bir gizlilik politikası metninin yayında olmaması hukuki risk taşıyabilir. Cihangir Bey'e veya siteyi yöneten ekibe iletilmesi önerilir.
