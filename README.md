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

Veri, kaynak bazlı etiketlenir (`source: "maya-ict-site"`), böylece Faz 2'de vendor verisi (Fortinet, Cisco, HPE, Palo Alto Networks) eklenirken mevcut yapı bozulmaz.

## Klasör yapısı

| Klasör | Sorumluluk |
|---|---|
| `src/ingestion/` | Scraping — kaynak bazlı alt klasörler (`maya_ict_site/`, ileride yeni vendor'lar) |
| `src/processing/` | Ham HTML → temiz, kategorize, kaynak-etiketli metin |
| `src/retrieval/` | Embedding + arama |
| `src/generation/` | Claude API entegrasyonu, sistem prompt'u |
| `src/api/` | FastAPI backend |
| `src/config/` | `.env` tabanlı ayarlar |
| `frontend/` | Web sitesine gömülecek sohbet widget'ı |
| `data/raw/`, `data/processed/` | Kaynak bazlı ham/işlenmiş veri (commit edilir — bkz. karar notları) |
| `data/vector_store/` | Embedding index (commit edilmez, yerelde üretilir) |
| `tests/` | Katman bazlı testler |
| `docs/` | Proje talimatı ve karar notları |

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

Widget'ı yerelde test etmek için `frontend/demo.html`'i tarayıcıda açın (backend'in `http://localhost:8000`'de çalışıyor olması gerekir).

## Mevcut durum

- **Faz 1 (devam ediyor):** Sadece mayaICT'nin kendi web sitesi kaynak olarak kullanılıyor.
- Scraper mimarisi (`src/ingestion/base_scraper.py`) hazır, ancak **canlı siteye karşı henüz çalıştırılmadı** — şirket içinden yazılı onay bekleniyor (bkz. [docs/karar-notlari.md](docs/karar-notlari.md), "robots.txt ve canlı siteye erişim" bölümü). Onay alınana kadar `data/raw/` ve `data/vector_store/` boş kalacak.
- **Faz 2 (ileride):** Vendor partner sayfalarından ek veri.
