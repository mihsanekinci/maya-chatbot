# mayaICT Chatbot Projesi – Başlangıç Talimatı

Bu doküman, Claude Code'a projenin ilk tanıtımı olarak verilecektir. Amaç: projeyi tam olarak anlaman ve buna uygun, modüler, genişlemeye açık bir klasör/dosya iskeleti önermen.

---

## 1. Proje Amacı ve Bağlam

### Şirket ve görev
**mayaICT**, ağ/sistem, siber güvenlik, sistem entegrasyonu ve bulut çözümleri sunan bir Türk IT şirketi. Şirket, Cisco business partner'ı ve Fortinet, HPE/Aruba, Palo Alto Networks, Cisco Meraki gibi vendor'lar için reseller/entegratör konumunda (vendor → distribütör → reseller → son müşteri şeklindeki üç katmanlı kanal modelinde reseller katmanında).

Şirketin kurucu ortağı **Cihangir Bey**, staj kapsamında bizden şirketin web sitesi için bir **chatbot** geliştirmemizi istedi. Bu proje bir üniversite stajı görevi olarak yürütülüyor.

### Değerlendirme kriteri
Chatbot tamamlandığında Cihangir Bey'e sunulacak. Cihangir Bey, şirketle ilgili **10 soru** sorarak chatbot'u test edecek ve verdiği cevapların kalitesine göre başarıyı değerlendirecek. Bu, projenin en kritik başarı ölçütü — yani chatbot'un şirket hakkında **doğru, kaynağa dayalı ve güvenilir** cevaplar vermesi, akıcı sohbet etmesinden daha önemli.

### Mimari yaklaşım: RAG (Retrieval-Augmented Generation)
Chatbot, ham bir LLM'in "kafadan" cevap vermesi şeklinde değil, **RAG mimarisi** ile çalışacak:

1. Kullanıcı bir soru sorar
2. Sistem, önceden toplanmış ve işlenmiş şirket verisinden ilgili parçaları bulur (retrieval)
3. Bu parçalar + kullanıcının sorusu, LLM'e (Claude API) gönderilir
4. LLM **sadece verilen bilgiye dayanarak** cevap üretir

Bu yaklaşımın seçilme sebebi: LLM'in şirkete özgü bilgiyi uydurmasını (hallucination) engellemek. Proje boyunca **"verified data only"** prensibi geçerli — chatbot bilmediği bir şeyi uydurmak yerine bilmediğini söylemeli.

### Veri stratejisi (fazlı yaklaşım)
- **Faz 1 (Şimdi):** Sadece mayaICT'nin kendi web sitesinden scrape edilen içerik kullanılacak. Bu, en güvenilir ve kontrol edilebilir kaynak.
- **Faz 2 (ileride):** Vendor'ların (Fortinet, Cisco, HPE, Palo Alto Networks vb.) resmi partner sayfalarından ek veri eklenecek.

Bu iki fazın **birbirini bozmaması** için veri katmanı en baştan modüler ve kaynak-etiketli (source metadata) tasarlanmalı — her veri parçası hangi kaynaktan geldiğini taşımalı (örn. `source: "maya-ict-site"` vs `source: "fortinet-partner-page"`). Böylece ileride bir kaynağı çıkarmak, güncellemek veya yenisini eklemek mevcut veriye dokunmadan yapılabilmeli.

### Öğrenme amacı
Bu proje aynı zamanda bir öğrenme süreci. Scraping işlemi dahil olmak üzere kod tabanının büyük kısmı **birlikte, adım adım anlaşılarak** ilerleyecek — yani hızlıca "her şeyi otomatik yap" değil, kararların gerekçeleriyle açıklanması bekleniyor.

### Ortam bilgisi
- Proje klasörü: `staj-2026/projeler/maya-chatbot`
- GitHub repo'ya bağlı: `https://github.com/mihsanekinci/maya-chatbot.git`
- Geliştirme VS Code + Claude Code üzerinden, Windows ortamında yapılacak

---

## 2. Klasör ve Dosya İskeleti için Kılavuz

Aşağıdaki prensiplere göre bir **iskelet yapısı öner** (henüz dosyaları oluşturma, önce planı gerekçeleriyle sun, onaylanınca oluştur):

### Zorunlu modüler ayrım
Proje şu sorumlulukları **birbirinden bağımsız katmanlar** halinde tutmalı, çünkü her biri farklı zamanda değişecek/genişleyecek:

1. **Veri toplama (scraping/ingestion)** — kaynak bazlı ayrılmış olmalı (örn. site verisi ile ileride eklenecek vendor verisi ayrı alt klasörlerde durmalı)
2. **Veri işleme (processing)** — ham scrape edilen HTML'den temiz, kategorize edilmiş metne dönüştürme adımı
3. **Retrieval / RAG mantığı** — ilgili veri parçasını bulma (embedding kullanılacaksa bu katman büyüyecek)
4. **LLM entegrasyonu (generation)** — Claude API çağrıları, prompt şablonları
5. **Backend/API** — chatbot'un dış dünyaya (web sitesine) açılan servis katmanı
6. **Frontend/widget** — web sitesine gömülecek sohbet arayüzü
7. **Config** — API anahtarları, ayarlar (`.env` ile, **kesinlikle git'e commit edilmemeli**)
8. **Tests**
9. **Docs** — bu doküman dahil proje kararları, ilerleyen notlar

### Diğer gereksinimler
- `.gitignore` en başından doğru kurulmalı: `.env`, API anahtarları, büyük ham veri dosyaları (gerekirse) hariç tutulmalı
- `README.md` projeyi kısaca tanıtmalı
- Bağımlılık yönetimi net olmalı (Python kullanılacaksa `requirements.txt` / sanal ortam; Node kullanılacaksa `package.json`)
- Faz 2'de vendor verisi eklenirken mevcut yapıya **yeni dosyalar eklenerek** genişlemeli, mevcut modüller yeniden yazılmak zorunda kalmamalı

### Teknoloji seçimi
Backend dili/stack konusunda katı bir tercihimiz yok — scraping ve RAG için en uygun olanı öner ve gerekçelendir (örn. Python ekosisteminin bu iş için olgunluğu muhtemelen mantıklı bir seçim olur, ama sen karar ver).

---

## 3. Senden Beklenen İlk Adımlar

1. Bu bağlamı ve mevcut repo durumunu incele
2. Yukarıdaki prensiplere uygun bir klasör/dosya iskeleti **öner** (ağaç yapısı + her klasörün neden orada olduğunun kısa açıklaması)
3. Öneriyi sun, **onay almadan dosya/klasör oluşturma**
4. Onay sonrası iskeleti oluştur, temel `README.md` ve `.gitignore` dosyalarını da ekle
5. Belirsiz veya eksik gördüğün noktalarda tahmin yürütmek yerine soru sor
