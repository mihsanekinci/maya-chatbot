# Doğrulanamayan / Doğrulama Bekleyen Veri

Bu dosya, kaynağı belirsiz veya kullanıcı tarafından henüz doğrulanmamış olduğu için **RAG veri setine dahil edilmeyen** aday verileri kaydeder. "Verified data only" prensibi gereği, buradaki hiçbir isim/veri chatbot'un cevaplarına dayanak olarak kullanılmaz.

## musterilerimiz.html — müşteri logosu aday isimleri

Kaynak: `https://mayaict.com.tr/musterilerimiz/` sayfasındaki müşteri logolarının dosya adlarından çıkarılan aday isimler (56 benzersiz dosya). Kullanıcı bu adayları canlı siteyle gözle karşılaştırarak doğruladı (2026-08-03).

### 1. dworkin-1 — doğrulanamadı

- **Dosya:** `28-dworkin-1-150x150.jpg`
- **Aday isim:** "Dworkin"
- **Durum:** Kullanıcı tarafından canlı sitede kontrol edildi, doğrulanamadı.
- **Aksiyon:** Veri setine hiçbir şekilde (ne tahmini isim ne dosya adıyla) eklenmedi.
- **Öneri:** Gerekirse Cihangir Bey'e sorulabilir.

### 2. dostel — sonradan doğrulandı (artık veri setinde)

- **Dosya:** `27-dostel-150x150.jpg`
- **Aday isim:** "Dostel" (yanlış — bkz. aşağı)
- **Durum:** Bu isim, ilk aday listesi Claude tarafından kullanıcıya sunulurken bir transkripsiyon hatası sonucu **tabloya hiç girmemişti**. Kullanıcı bunu fark etti, dosya adını netleştirdikten sonra canlı sitede kontrol etti.
- **Sonuç:** Gerçek şirket adı **"Dostel Makina"** olarak doğrulandı (2026-08-03). Veri setine eklendi.
- **Not:** Bu, "verified data only" prensibinin kendi sürecimizde de uygulanması gerektiğinin bir örneği olarak kaldı — bir veri, insan tarafından fiilen görülüp onaylanmadıkça "doğrulanmış" sayılmadı, gösterilmeyi ve doğrulanmayı bekledi.

## Özet

56 aday dosyadan: 1 tanesi kullanıcı tarafından reddedildi (dworkin-1), 2 tanesi aynı şirkete (Concentrix) ait fakat farklı ülke/süre kaydına sahip ayrı girişler (bkz. `musterilerimiz_verified_clients.json` notları). Sonuç: **55 benzersiz, doğrulanmış müşteri ismi**, `data/processed/maya-ict-site/musterilerimiz_verified_clients.json` ve `musterilerimiz.json` dosyalarında. Sadece **dworkin-1** hâlâ dışarıda.
