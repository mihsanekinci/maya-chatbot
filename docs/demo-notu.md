# Cihangir Bey'e Demo Notu

Bu doküman, chatbot'u Cihangir Bey'e canlı olarak gösterirken izlenecek adımları ve dikkat edilmesi gereken noktaları özetler.

## Demoyu başlatma

1. Terminalde proje köküne gidin.
2. `.env` dosyasında `ANTHROPIC_API_KEY` dolu olmalı (zaten yapılandırıldı).
3. Backend'i başlatın:
   ```
   .venv\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000
   ```
4. `frontend/demo.html`'i tarayıcıda açın (dosyayı doğrudan çift tıklamak yerine, `file://` CORS sorunlarına yol açabileceğinden, basit bir yerel sunucu üzerinden açmak daha güvenli):
   ```
   cd frontend
   python -m http.server 5500
   ```
   sonra tarayıcıda `http://localhost:5500/demo.html` adresine gidin.
5. Sağ alt köşedeki 💬 balonuna tıklayıp soru sormaya başlayın.

## Önerilen örnek sorular

Kaynağa dayalı, doğru cevaplanması beklenenler:
- "mayaICT hangi yıl kuruldu?"
- "mayaICT'nin hizmet alanları neler?"
- "Fortinet ile ilgili ne tür bir iş ortaklığınız var?"
- "Türkiye İş Bankası ile kaç yıldır çalışıyorsunuz?"
- "Şirketin iletişim bilgileri nedir?"

Chatbot'un dürüstçe "bilmiyorum" demesi beklenen (kasıtlı sınır testi):
- "mayaICT'nin gizlilik politikası nedir?" → **bilerek** "bu konuda bilgim yok" der (bkz. Bilinen Sınırlamalar).
- Şirketle alakasız bir soru (örn. "CEO'nun arabası ne?").

## Bilinen sınırlamalar (Cihangir Bey'e önceden söylenmesi faydalı olur)

- **Multi-turn hafıza yok:** Her soru bağımsız değerlendirilir, önceki soru-cevaplar hatırlanmaz (Faz 3'e bırakıldı — maliyet nedeniyle bilinçli bir karar).
- **Gizlilik politikası sayfası veri setinde yok:** Sitedeki gerçek `gizlilik-politikasi-kvkk` sayfası, incelemede WordPress'in hiç düzenlenmemiş varsayılan İngilizce şablonu olduğu tespit edildiği için (bkz. `docs/site-icerik-eksiklikleri.md`) RAG veri setinden çıkarıldı. Bu soruya bot bilerek "bilmiyorum" der — bir hata değil, veri kalitesi kararı.
- **Sitede daha önce bir güvenlik bulgusu tespit edildi** (spam sayfa enjeksiyonu) — chatbot projesinden bağımsız, ayrıca raporlandı (bkz. `docs/guvenlik-bulgusu-2026-08.md`). Demoyla ilgisi yok, ama Cihangir Bey'e ayrıca iletilmesi gerekiyor.
- **Rate limit:** IP başına dakikada 20 istek — normal demo kullanımında sorun çıkarmaz.
- **Liste tipi sayfalarda (Ekibimiz, Müşterilerimiz) tekil isim/kurum sorguları bazen kaçırılabilir** — chunk'ın embedding'i birden fazla kişi/müşteriyi ortalama aldığı için, tek bir ismi yeterince öne çıkaramıyor (dilution problemi). Gerçek çözüm top_k artırmak değil, bu sayfalar için kişi/müşteri bazlı daha küçük chunk'lama stratejisi (Faz 3 kapsamında değerlendirilebilir).

## Sorun giderme

- Widget "Bağlantı kurulamadı" derse: backend'in (`127.0.0.1:8000`) çalıştığından emin olun.
- 502 hatası ("Şu anda cevap üretilemiyor") gelirse: Claude API anahtarı veya bağlantısında sorun olabilir, terminaldeki backend loglarına bakın.
