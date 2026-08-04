# Karar Notları

İskelet oluşturulurken alınan kararlar ve gerekçeleri. Kronolojik değil, konu bazlı tutuluyor.

## Teknoloji seçimi

- **Backend: Python + FastAPI.** Scraping ve RAG ekosisteminin Python'da daha olgun olması; FastAPI'nin Pydantic ile şema/validasyonu doğal sunması ve otomatik `/docs` üretmesi.
- **Frontend: framework'süz vanilla JS/CSS widget.** mayaICT'nin mevcut site teknolojisi bilinmiyor; `<script>` etiketiyle her siteye build adımı gerektirmeden gömülebilir olması için.
- **Embedding: yerel açık kaynak model (`intfloat/multilingual-e5-base`, sentence-transformers).** Ücretsiz, API key gerekmez, çok dilli (Türkçe içerik için gerekli). Alternatif olan Voyage AI (hosted) reddedildi — ekstra hesap/maliyet gerektiriyor ve site küçük ölçekli olduğu için gerekli değil.
- **Vector store: numpy tabanlı basit arama (Chroma değil).** Şirket sitesi muhtemelen yüz sayfayı geçmeyecek ölçekte; numpy array + JSON metadata ekstra bağımlılık eklemeden yeterli oluyor. Veri büyürse (Faz 2) Chroma'ya geçiş değerlendirilebilir.

## Veri commit stratejisi

- `data/raw/` ve `data/processed/` **commit edilir** (gitignore'da değil). Gerekçe: reprodüksiyon değil **denetlenebilirlik** önceliği — chatbot'un cevabı sorgulandığında hangi ham/işlenmiş verinin RAG'a beslendiği git geçmişinde sabit olarak görülebilmeli. Canlı siteye tekrar scrape atmak bu garantiyi vermez (site içeriği değişmiş olabilir).
- `data/vector_store/` **gitignore'da**. Gerekçe: bu, `processed` veri + embedding modelinden türeyen deterministik bir build artifact'i; yerel model ile ücretsiz/hızlı yeniden üretilebiliyor, git'e binary blob biriktirmenin faydası yok.

## robots.txt ve canlı siteye erişim (önemli — 2026-08-03)

- Proje başlangıcında "mayaict.com.tr / mayaict.com robots.txt'i otomatik erişimi engelliyor" bilgisiyle yola çıkıldı.
- İskelet oluşturulurken bu iddia hem WebFetch hem ham `curl` ile **iki kez doğrulandı** ve **yanlış çıktı**: `https://mayaict.com.tr/robots.txt` şu an `User-agent: *` / `Disallow:` (boş — kısıtlama yok) döndürüyor; bu, Yoast SEO eklentisinin varsayılan çıktısı. `mayaict.com`, `mayaict.com.tr`'ye 301 yönleniyor, aynı dosya geçerli.
- Bu bulguya rağmen `src/ingestion/base_scraper.py` şu güvenlik modeliyle tasarlandı:
  1. Her scraper, çalışmaya başlamadan önce robots.txt'i **dinamik olarak** okur ve sonucu raporlar (hardcoded değil — robots.txt ileride değişebilir).
  2. robots.txt izin vermiyorsa → `LiveScrapeNotAllowedError`, hiçbir istek atılmaz.
  3. robots.txt izin verse **bile** → ayrı bir `confirm_live_scrape=True` bayrağı elle verilmeden hiçbir istek atılmaz. Bu bayrak, şirket içinden alınacak yazılı onaya bağlı ve robots.txt sonucundan bağımsız — çünkü asıl kısıtlama iş süreciyle ilgili (şirket içi izin), robots.txt tekniği değil.
- `confirm_live_scrape` kaynak kodda **hiçbir yerde sabit `True` olarak yazılmaz** — yanlışlıkla commit edilip unutulma riski taşırdı. Bunun yerine `src/ingestion/base_scraper.py::run_cli()` ortak giriş noktası eklendi: her scraper'ın `__main__` bloğu bunu çağırır, değer yalnızca `--confirm-live-scrape` CLI bayrağından okunur.
  - **CLI flag vs. environment variable:** CLI flag tercih edildi. Env variable (örn. `.env`'e `CONFIRM_LIVE_SCRAPE=true` eklemek) kalıcı olarak "yapışıp" fark edilmeden sonraki çalıştırmaları da etkileyebilir — özellikle bu projede `.env` zaten `pydantic-settings` ile otomatik okunuyor, birinin geliştirme kolaylığı için oraya eklemesi ve unutması riski var. CLI bayrağı ise yalnızca o tek çalıştırma için geçerli, hiçbir dosyada kalıcı olamaz ve shell geçmişinde denetlenebilir bir iz bırakır.
  - Faz 2'de eklenecek her vendor scraper'ı aynı `__main__` deseniyle `run_cli(kendi_scraper_instance)` çağıracak.
- Sonuç: kod ve mimari tamamen hazır; canlı siteye karşı gerçek scraping, şirket içi onay alınıp terminalden elle `--confirm-live-scrape` verilene kadar çalışmayacak.

## Placeholder / dummy içerik tespiti

- Sitede en az bir sayfada (ekip sayfası) gerçek "Lorem ipsum" placeholder metni tespit edildi.
- `src/processing/cleaner.py::detect_placeholder`, yaygın placeholder kalıplarını (lorem ipsum, "içerik yakında", "yapım aşamasında", "coming soon" vb.) tespit eder. RAG'e gerçek olmayan içerik beslenmemesi için, bu fonksiyonun `True` döndürdüğü sayfalar processing adımında işaretlenmeli veya veri setinden çıkarılmalıdır.
- Türkçe büyük harf dönüşümü (İ/I) Python'un varsayılan `str.lower()`'ında hatalı sonuç verdiği için (`"YAKINDA".lower()` → `"yakinda"`, ı yerine i), `cleaner.py` içinde özel bir `_tr_casefold` fonksiyonu kullanılıyor.

## Embedding — E5 asimetrik prefix kuralı (unutulmaması için not)

- `intfloat/multilingual-e5-base` (ve genel olarak E5 ailesi) **asimetrik** bir konvansiyon kullanır: indexlenen içerik (`passage: <metin>`) ile arama sorgusu (`query: <metin>`) **farklı** öneklerle embed edilmelidir. İkisi de aynı önekle (veya öneksiz) embed edilirse retrieval kalitesi ciddi düşer.
- `src/retrieval/embedder.py` bunu zaten doğru uyguluyor: `embed_passages()` → `"passage: "`, `embed_query()` → `"query: "`. **Bu ayrımı bozan hiçbir değişiklik yapılmamalı** — ileride embedder.py'a dokunulursa bu iki metodun farklı önek kullanmaya devam ettiği kontrol edilmeli.
- Vector store'a yazılan chunk'ların embedding'i, `chunk.category + ". " + chunk.text` (kategori öneki ile zenginleştirilmiş) üzerinden hesaplanıyor — ama bu yalnızca embedding GİRDİSİ için; `chunks.json`'daki `text` alanı ham/öneksiz kalıyor, çünkü aynı alan generation aşamasında Claude'a bağlam olarak da gösteriliyor.

## Git iş akışı

- Git komutları (add/commit/push dahil) **yalnızca kullanıcı onayıyla** çalıştırılır. Claude Code hiçbir git komutunu kendiliğinden çalıştırmaz, her seferinde önce sorar.
