# mayaICT Chatbot

mayaICT'nin web sitesine gömülecek, RAG (Retrieval-Augmented Generation) mimarisiyle çalışan bir müşteri destek chatbot'u. Cevaplar yalnızca önceden toplanmış ve doğrulanmış şirket verisine dayanır — LLM'in bilmediği bir şeyi uydurması engellenir.

Proje bağlamı ve kararların gerekçeleri için: [docs/01-proje-baslangic-prompt.md](docs/01-proje-baslangic-prompt.md) ve [docs/karar-notlari.md](docs/karar-notlari.md).

## Mimari

```
Kullanıcı sorusu
      │
      ▼
[retrieval]  ilgili veri parçalarını bulur (embedding + kosinüs benzerliği)
      │
      ▼
[generation] parçalar + soru → Claude API → yalnızca verilen bilgiye dayalı cevap
```

Veri, kaynak bazlı etiketlenir (`source: "maya-ict-site"`), böylece ileride yeni bir kaynak eklenirken mevcut yapı bozulmaz (bkz. [Gelecek genişletmeler](#gelecek-genişletmeler)).

## Klasör yapısı

| Klasör / Dosya | Açıklama |
|---|---|
| `src/ingestion/` | Scraping — kaynak bazlı alt klasörler (`maya_ict_site/`, ileride yeni vendor'lar), `base_scraper.py` (robots.txt kontrolü + CLI onay kilidi) |
| `src/processing/` | Ham HTML → temiz, kategorize, kaynak-etiketli, chunk'lanmış metin: `cleaner.py`, `chunker.py`, `chunk_pages.py`, `build_processed_page.py`, `schema.py`, `musterilerimiz_client_pairs.py` |
| `src/retrieval/` | `embedder.py` (embedding), `retriever.py` (kosinüs benzerliği arama) |
| `src/generation/` | `client.py` (Claude API), `prompts/system_prompt.md` (sistem promptu) |
| `src/api/main.py` | FastAPI giriş noktası, CORS, birleşik hata formatı |
| `src/api/error_middleware.py` | CORS header'ları korunarak çalışan, yakalanmamış hata middleware'i |
| `src/api/rate_limit.py` | Bellek-içi basit rate limiting |
| `src/api/routes/chat.py` | `/chat` endpoint'i (istek/cevap şeması, kaynak listesi) |
| `src/config/` | `.env` tabanlı ayarlar (`settings.py`) |
| `src/cli_test.py` | Tam pipeline'ı (retrieval + generation) terminalde test etme aracı |
| `frontend/widget.js`, `frontend/widget.css` | Gömülebilir sohbet widget'ı — marka renkleri/font, güvenli markdown render (XSS korumalı) |
| `frontend/assets/logo.avif`, `frontend/assets/favicon.avif` | mayaICT marka görselleri |
| `frontend/demo.html` | Widget'ı yerelde test etmek için, gerçek siteden referans alınmış sadeleştirilmiş bir mockup sayfası |
| `data/raw/`, `data/processed/` | Kaynak bazlı ham/işlenmiş veri (commit edilir — bkz. karar notları) |
| `data/vector_store/` | Embedding index (commit edilmez, yerelde üretilir) |
| `tests/ingestion/`, `tests/processing/`, `tests/retrieval/`, `tests/generation/`, `tests/api/` | Katman bazlı testler |
| `docs/01-proje-baslangic-prompt.md` | Proje başlangıç talimatı |
| `docs/karar-notlari.md` | Mimari/teknik kararlar ve gerekçeleri |
| `docs/guvenlik-bulgusu-2026-08.md` | Sitede bulunan spam sayfa enjeksiyonu bulgusu (chatbot kapsamı dışı, Cihangir Bey'e raporlanacak) |
| `docs/site-icerik-eksiklikleri.md` | Gizlilik politikası sayfasının düzenlenmemiş WordPress şablonu olduğu bulgusu |
| `docs/dogrulanamayan-veri.md` | Doğrulanamayan/doğrulama bekleyen aday veri kaydı |
| `docs/demo-notu.md` | Cihangir Bey'e demo talimatları ve bilinen sınırlamalar |

## Kurulum

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows
pip install -r requirements.txt
cp .env.example .env          # ANTHROPIC_API_KEY'i doldurun
```

## Testleri çalıştırma

```bash
python -m pytest
```

## Backend'i çalıştırma

```bash
uvicorn src.api.main:app --reload
```

## Frontend'i çalıştırma

Widget'ı yerelde test etmek için `frontend/demo.html`'i tarayıcıda açın (backend'in `http://localhost:8000`'de çalışıyor olması gerekir) veya 

```bash
python -m http.server 5500 --directory frontend
```

`http://localhost:5500/demo.html`

## CLI ile hızlı test

Widget/API olmadan, doğrudan terminalden tam pipeline'ı (retrieval + generation) test etmek için:

```bash
python -m src.cli_test
```

## Mevcut durum

- **Faz 1 (tamamlandı):** mayaICT'nin kendi web sitesi scrape edildi (16 sayfa), temizlendi ve 38 chunk'a bölündü. Retrieval + generation pipeline çalışıyor; CLI test ile 10/10 soru kaynağa dayalı, uydurmasız şekilde doğrulandı.
- **Faz 2 (tamamlandı):** FastAPI backend (CORS, rate limiting, birleşik hata yönetimi, güvenli markdown render, XSS koruması) ve mayaICT marka kimliğine uygun frontend widget hazır. Demo talimatları ve bilinen sınırlamalar için [docs/demo-notu.md](docs/demo-notu.md)'ye bakınız.
- **Faz 3 (planlanıyor):** Şirket içi onay sonrası gerçek domain'e deploy.

## Gelecek genişletmeler

- **Vendor partner verisi** (Fortinet, Cisco, HPE, Palo Alto Networks vb. resmi partner sayfaları) — source bazlı etiketleme mimarisi sayesinde mevcut yapı bozulmadan eklenebilir.
