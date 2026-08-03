# Güvenlik Bulgusu — mayaict.com.tr'de Spam İçerik (2026-08-03)

**Durum:** Bu dosya, chatbot RAG pipeline'ının bir parçası değildir. Yalnızca mayaICT'ye (Cihangir Bey'e) raporlama amacıyla tutulan bir kanıt kaydıdır. Buradaki hiçbir URL/içerik chatbot'un veri setine dahil edilmemiştir.

## Özet

Chatbot için sitemap üzerinden gerçek sayfa listesi çıkarılırken, `https://mayaict.com.tr/sitemap_index.xml` içindeki `post-sitemap.xml` alt sitemap'inin **8 URL'sinin tamamının**, şirketle hiçbir ilgisi olmayan, çok dilli kumar/casino "spam" içeriği olduğu tespit edildi. Bu içerik canlı, yayında ve WordPress'in kendi teması tarafından siteye ait (`- mayaICT` başlık soneki ile) sunuluyor. Bu görünüm, tipik bir **WordPress SEO-spam enjeksiyonu / site kompromizasyonu** belirtisidir.

`page-sitemap.xml`'deki 16 URL bu bulgudan etkilenmiyor, hepsi beklenen gerçek şirket sayfaları.

## Tespit edilen URL'ler

Tespit tarihi/saati: 2026-08-03. Tüm istekler `mayaICT-chatbot-research/1.0` User-Agent'ı ile, 1.5 saniye aralıklarla yapıldı.

| # | URL | HTTP Durumu | Sayfa Başlığı | Sitemap `lastmod` |
|---|---|---|---|---|
| 1 | `https://mayaict.com.tr/chicken-road-quick-hit-crash-game-for-rapid-wins/` | 200 | Chicken Road: Quick‑Hit Crash Game for Rapid Wins - mayaICT | 2026-06-05T08:15:37+00:00 |
| 2 | `https://mayaict.com.tr/spinia-casino-online-slots-snelle-track-fun-voor-de-moderne-speler/` | 200 | Spinia Casino Online Slots – Snelle‑Track Fun voor de Moderne Speler - mayaICT | 2026-06-05T10:03:09+00:00 |
| 3 | `https://mayaict.com.tr/lex-casino-az-utolso-uticelod-gyors-jatekhoz/` | 200 | Lex Casino: Az Utolsó Úticélod Gyors Játékhoz - mayaICT | 2026-06-05T11:41:20+00:00 |
| 4 | `https://mayaict.com.tr/nv-casino-experienta-de-spin-rapid-pentru-castiguri-imediate/` | 200 | NV Casino: Experiență de Spin Rapid pentru Câștiguri Imediate - mayaICT | 2026-06-05T13:17:16+00:00 |
| 5 | `https://mayaict.com.tr/55bet-gaming-snabba-vinster-hog-intensiva-sessioner-for-den-moderna-spelaren/` | 200 | 55Bet Gaming: Snabba Vinster & Hög‑Intensiva Sessioner för den Moderna Spelaren - mayaICT | 2026-06-05T14:48:54+00:00 |
| 6 | `https://mayaict.com.tr/mafia-casino-quick-hit-slots-i-rapid-roulette-dla-graczy-o-wysokiej-intensywnosci/` | 200 | Mafia Casino – Quick‑Hit Slots i Rapid Roulette dla Graczy o Wysokiej Intensywności - mayaICT | 2026-06-05T16:18:29+00:00 |
| 7 | `https://mayaict.com.tr/scratchmania-azione-rapida-con-carte-grattevoli-per-giocatori-mobile/` | 200 | ScratchMania: Azione Rapida con Carte Grattevoli per Giocatori Mobile - mayaICT | 2026-06-05T17:49:25+00:00 |
| 8 | `https://mayaict.com.tr/betano-casino-quick-hit-slots-fast-play-action-for-the-modern-gambler/` | 200 | Betano Casino – Quick‑Hit Slots & Fast‑Play Action for the Modern Gambler - mayaICT | 2026-06-05T19:17:35+00:00 |

## Dikkat çeken noktalar

- 8 sayfanın da yayın tarihi **aynı gün** (2026-06-05), birbirini ortalama ~1.5 saat arayla takip ediyor — otomatik/toplu bir enjeksiyonla uyumlu bir zamanlama deseni.
- Başlıklar 7 farklı dilde (İngilizce, Hollandaca, Macarca, Rumence, İsveççe, Lehçe, İtalyanca) — hepsi kumar/casino temalı, SEO amaçlı çoklu dil hedeflemesiyle uyumlu.
- Sayfalar WordPress'in kendi post/sitemap mekanizmasına (Yoast SEO `post-sitemap.xml`) kayıtlı — yani rastgele bir dosya değil, WP içeriği (post) olarak, muhtemelen bir yönetici hesabı veya güvenlik açığı üzerinden yayınlanmış.

## Öneri (chatbot kapsamı dışında)

Bu bulgu, sitenin yönetici paneline/hosting'ine erişimi olan biri tarafından incelenmeli: şüpheli post'ların kaldırılması, WordPress çekirdek/tema/eklenti güncellemeleri ve yönetici şifrelerinin gözden geçirilmesi önerilir.
