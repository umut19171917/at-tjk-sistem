# TJK At Yarışı Tahmin ve Değer Sistemi (v2) — Kalıcı Tasarım Sözleşmesi

> **Tarih:** 16 Aralık 2026  
> **Durum:** Tasarım Onaylandı — Kodlama **Faz 1** Bekliyor  
> **Kapsam Kuralı:** `v2/` tamamen izole kurulacaktır; mevcut v1 dosyalarına (`kod/`, `veri/`, `raporlar/`, kök `.bat`/`.md`, zamanlanmış görevler) Faz 4 görev devrine kadar **dokunulmaz**.

### Sonraki Oturum İçin Başlangıç Komutu
Yeni bir oturumda kaldığımız yerden devam etmek için şunu yazmanız yeterlidir:
> **`v2/V2_TASARIM_SOZLESMESI.md belgesini oku ve v1 dosyalarına dokunmadan Faz 1 kurulumuna başla.`**

---

## 1. v1 Denetiminden Gelen Sabit Bulgular ve 5 Altın Sızıntı Yasağı

### 1.1 TJK Kesinti (Vergi) Duvarı ve 2026 İkramiye Gerçeği
TJK müşterek bahisleri havuz usulü çalışır; oyun başına havuzdan baştan kesilen gerçek paylar (v1'de veriden ölçüldü):

| Bahis Türü | Baştan Kesinti | Kâra Geçmek İçin Gereken Başarı |
|---|---:|---|
| **İkili** | ~%24,5 | Kalabalıktan en az **+%33** daha isabetli/değerli seçim |
| **Çifte** | ~%27,2 | Kalabalıktan en az **+%37** daha iyi seçim |
| **Ganyan (İngiliz / Arap)** | ~%28,3 / ~%30,6 | Kalabalıktan **+%40–44** daha iyi seçim |
| **3'lü / 4'lü / 5'li Ganyan** | ~%45,4 – %46,8 | Kalabalıktan **~1,85 kat** daha iyi seçim |
| **Altılı Ganyan** | ~%48,6 | Kalabalıktan **~2 kat** daha iyi seçim (100 TL → 51,4 TL havuz) |
| **7'li Ganyan** | ~%57,6 | Kalabalıktan **~2,35 kat** daha iyi seçim |

* **2026 Gerçek Altılı İkramiyeleri** (`veri/altili_temettu.csv`, izinli 6 şehirde 306 bülten, birim fiyat `1,25 TL`): `p10 = 2.386 TL` · `p25 = 8.742 TL` · **Medyan = 28.751 TL** · **Ortalama = 229.878 TL** · `p90 = 500.793 TL` · `p95 = 1.073.537 TL`.

### 1.2 v1 Canlı Sicil Özeti (16 Aralık 2026)
* **Canlı Altılı (`altili_kupon.csv`, 304 bülten, 1.965 kupon):** Toplam 63 kez 6/6, 381 kez 5/6; `1.800.808,8 TL` sanal bedel, `407.555,6 TL` ödül, net `−1.393.253,2 TL` (**ROI −%77,4**). `acgozlu900` 13 kez 6/6 tutturmasına rağmen ortalama ikramiyesi ~5.824 TL'de kalmıştır ("ucuz kuyruk" sorunu).
* **Tek Koşu Defteri (`defter.csv`, 1.220 tam çözülmüş koşu):** `Bot2 Top-1` %32,62 isabet (ROI **−%31,20**), `Kamu Top-1` %32,30 (ROI **−%31,44**), `Bot1 Top-1` %27,81 (ROI **−%22,97**).
* **12 Haftalık Paper Test (`paper_kupon.csv`, 2.409 kupon):** `S1` (Bot2 Ganyan) −%25,57 · **`S2` (Bot2 Plase) −%3,17** · `S3` (Favori Ganyan) −%28,15 · **`S4` (Favori Plase) −%5,24** · `S5` (CANLI Ganyan) −%37,62.
* **Canlı Genişlik Taraması (`altili_kupon_ani.csv`, 267 Altılı):** `sabit-3` (~911 TL) −%40..−%46 · `sabit-4` (~5.120 TL) **−%78..−%79 (en kötü bölge)** · `sabit-5` (~19.414 TL) −%64..−%67 · `sabit-6` (~55.213 TL) −%46..−%69 (15 dk +%2,5).

### 1.3 v1'de Tespit Edilen Kör Noktalar ve Teknik Borçlar (v2'de Tamamen Giderilecek)
1. **`K129/K130` AGF Çarpışması:** v1, arşivdeki kapanış oranından öğrendiği %83 piyasa ağırlığını (`γ=0,98`) 6. ayağa 3 saat kala ham ganyan oranına (%60 favorisi değişiyor) veriyordu; 3 saat önceden %99,8 oturmuş **AGF**'yi canlıda kullanmıyordu.
2. **İsabet Yerine Değer (`EV`) Eksikliği:** v1 yalnız 6/6 olasılığını maksimize ettiği için herkesin yazdığı ucuz ikramiyeli kombinasyonları seçiyordu; **temettü tahminli `Olasılık × İkramiye`** ve **sahte favori yıkımı** yoktu.
3. **Sabit Bütçe / Tek Dikdörtgen Kısıtı:** 5 bin TL'lik bültene de 200 bin TL'lik bültene de aynı `900 kombo` tek dikdörtgen kupon kuruluyordu.
4. **Teknik Borçlar:** `veri_commit.py`'de `altili_kupon_ani.csv` unutulmuş + `git push` yok (19 commit geride); `2024/2025` sabit yıl kilidi (`2027` riski); her 15 dk'da 372 bin satırı baştan eğitme; sabah `defter.sonucla()` eksikliği + 11 takılı açık koşu; `#28` defter eküri boşluğu (57 satır / 7 top-1); 118 gün bayat türetilmiş dosyalar ve PDF kütüphanesi yokluğu.

### 1.4 v2 Anayasası — 5 Altın Sızıntı Yasağı
v1'in 6 ayda doğruladığı şu 5 kural v2'nin **değişmez çekirdek yasasıdır**:
1. **Nokta-Anında Kuralı (`shift(1)`):** Her at/jokey/antrenör/kan hattı özelliği yalnızca o koşudan **önceki** verilerden hesaplanır.
2. **Gün Sınırı Koruması (`K36`):** Canlı puanlamada tahmin gününden itibaren olan arşiv satırları düşürülür; posta saati geçmiş koşuya asla tahmin/kupon yazılmaz.
3. **Eğitim Penceresi Sınırı (`K38`):** Pist `par` zamanları ve `kulvar` tabloları yalnızca eğitim penceresinden hesaplanır, test/canlı verisi sızmaz.
4. **Kapanış vs. Muhtemel Ayrımı (`K130/K109`):** Arşivdeki `ganyan_muhtemel == ganyan_kapanis` olduğu bilinir; erken oranla tahsil edilemez sahte ROI hesaplanmaz. Canlı karar testleri `altili_kupon_ani` / `oran_log` gerçek zamanlı oranlarıyla yapılır.
5. **Tam Eküri Kuralı (`K162/#28`):** Eküri tekilleştirme ve eküri sonuç genişletmesi yalnızca Altılı'da değil, `defter` ve tüm tekil koşu oyunlarında (`Ganyan/Plase/İkili/Çifte`) eksiksiz uygulanır.

---

## 2. Onaylanmış 8 Maddelik v2 Tasarım Sözleşmesi

1. **İzole Kurulum & v1 Geçişi:**  
   Yeni sistem `c:\Users\KURTİ\Desktop\projeler\at\v2\` altında sıfırdan kurulur. v1'in `veri/ham/` (1,11 GB) arşivini ve geçmiş CSV'lerini kopyalamadan **salt-okunur** kullanır. v2 doğrulama testlerini geçince v1 eksiksiz GitHub'a yedeklenip (`altili_kupon_ani.csv` dahil) dondurulur ve Windows görevi v2'ye devredilir.
2. **Tam Kapsam + A / B / C Fırsat Derecesi:**  
   İzinli 7 şehirdeki (`ISTANBUL, ANKARA, IZMIR, BURSA, KOCAELI, ANTALYA, ADANA`) tüm **İngiliz + Arap** koşularına ve tüm Altılılara kesintisiz tahmin/kupon üretilir; böylece kesintisiz canlı veri birikmeye devam eder (3 şüpheli pist `ELAZIG, DIYARBAKIR, SANLIURFA` dışarıda kalır; Adana `EGITIM_EXCL` kapsamında eğitim ağırlıklarına dahil edilmez). Her kupona otomatik **Fırsat Derecesi** basılır:
   * **A (Hücum / Yüksek Değer):** Devir olan, sahte favorinin aşırı şiştiği veya modelin halktan keskin ayrıştığı bültenler.
   * **B (Standart Dengeli):** Normal fırsat bültenleri.
   * **C (Gözlem / Kalabalık):** Favorilerin gerçekten sağlam olduğu, düşük ikramiye beklentili bültenler.
3. **Zengin Model, Kalan-Dakika Duyarlı AGF Harmanı & Modüler Saha Kapısı:**  
   * İngiliz ve Arap için iki ayrı zengin model: mevcut 17 temel özellik + `SON800` sprint temposu, `GECCIKIS_BOY` geç çıkış, sınıf düşürme/yükseltme, baba ve kısrak babası (`ANNEBABA`) × zemin uyumu, antrenör son 30 gün sıcak formu, jokey×antrenör 365g uyumu, kilo/apranti/mesafe/handikap değişimleri ve kontrollü doğrusal-olmayan etkileşimler.
   * `K129/K130` çözümü: Yarışa kalan dakikaya (`dk_kala`) duyarlı **`Zengin Model + Düzeltilmiş AGF1/AGF2 + Gün İçi Oran Para Girişi`** harmanı. Uzak ayaklarda ham ganyan oranına %83 teslimiyet kaldırılır.
   * Modüler dış sinyal kapısı: Gece toplanan **Komiser PDF metin okuyucusu (`#33`)** ve **kişisel yarış/galop notu girişi** sisteme tak-çalıştır modül olarak bağlanır.
4. **Değer (`EV`) Motoru & Öngörüye Göre Otomatik Tek / Parçalı Paketleme:**  
   Hedef fonksiyon yalnızca tutturma olasılığı değil, **`EV = Tahmini Olasılık × Tahmini İkramiye`** ve halkın şişirdiği zayıf favoriyi (`AGF >> Model`) yıkmaktır. Kupon adedi önceden zorlanmaz: paketleyici algoritma seçilen değerli kombinasyon kümesine bakar; tek dikdörtgen kalıp israfsız kapsıyorsa **1 tek kupon**, sahte favori yıkımı / sigorta yapısı parçalandığında >%15–20 çöp kombinasyon tasarrufu sağlıyorsa otomatik **2–4 uyumlu alt kupon paketi** üretir.
5. **İki Paralel Dinamik Bütçe Kolu (Sabit 900 Tavanı Yok):**  
   Bütçe; doğal ortak banker sayısına, sahte favori yıkım fırsatına, devir bonusuna, marjinal `EV` eşiğine ve tahmini ikramiyenin ~%3–4'ü (tutarsa ≥25–30 kat ödeyecek oran) kuralına göre kendiliğinden ölçeklenir. Her Altılı'da iki paralel kol birlikte üretilir:
   * **Cüzdan Kolu:** `~150 TL – 1.500 TL` arası dinamik.
   * **Hücum Kolu:** Yüksek fırsat / çoklu yıkım / devir bültenlerinde `3.000 – 5.000 TL`'ye kadar açılabilen dinamik kol.
6. **Tekil Koşu Düşük Vergili 4'lü Oyun Paketi:**  
   Altılı yanında tüm uygun koşularda kesintisi en düşük 4 oyuna (**Ganyan + Plase + İkili + Çifte**) değer (`EV`) bazlı sanal kupon ve sicil üretilir.
7. **Sıfır Teknik Borç & Hızlı Çekirdek:**  
   `2027` uyumlu dinamik kayan eğitim penceresi, **günlük önbellekli model katsayıları** (~1 sn geçiş), sabah + akşam çift yönlü sonuçlandırma, takılı/iptal koşular için otomatik zaman aşımı kilidi, tüm kritik canlı dosyaları kapsayan commit + otomatik `git push` yedeği.
8. **Canlı İşleyiş, Birleşik Ekran & Telegram:**  
   **5–10 dk** hızlı takip döngüsü · Sabah açılış/ön-oran fotoğrafı · Altılı **1. ayağa ~15–20 dk kala**, tekil koşular **~5–8 dk kala** kurulum · Dağınık HTML'ler yerine tek hızlı sekmeli **`v2/raporlar/panel.html`** + **Telegram** bildirimleri.

---

## 3. Hedef `v2/` Klasör ve Modül Mimarisi

```mermaid
flowchart LR
    A["../veri/ham (1.11 GB JSON) + Canli TJK Feed"] --> B["veri_hatti.py"]
    B --> C["ozellik_v2.py (30+ Nokta-Aninda Ozellik)"]
    D["dis_sinyal.py (Komiser PDF + Kisisel Notlar)"] --> C
    C --> E["model_v2.py (Gunluk Onbellek + dk_kala/AGF Harmani)"]
    E --> F["temettu_ve_deger.py (Ikramiye & EV Tahmini)"]
    E --> G["tek_kosu_oyunlar.py (Ganyan/Plase/Ikili/Cifte)"]
    F --> H["kupon_paketleyici.py (Cuzdan & Hucum + Otomatik Tek/Parcali)"]
    H --> I["takip_v2.py (5-10 dk Dongu + Sabah/Aksam Sonucla)"]
    G --> I
    I --> J["panel_v2.py -> v2/raporlar/panel.html + Telegram"]
    I --> K["yedek_v2.py -> Git Commit + Push"]
```

* **`v2/kod/ayarlar.py`:** Şehir kapsamı, birim fiyatlar, A/B/C eşikleri, Cüzdan/Hücum bütçe sınırları ve zamanlama sabitleri.
* **`v2/kod/veri_hatti.py`:** v1 `../veri/ham/` + canlı TJK JSON okuyucu, tip temizliği, `ekuri` grubu çıkarıcı.
* **`v2/kod/ozellik_v2.py`:** 30+ sızıntısız özellik (`shift(1)`) ve yarış-içi z-skor üreticisi.
* **`v2/kod/dis_sinyal.py`:** Tak-çalıştır dış saha kapısı (Faz 2/3 sonrası Komiser PDF okuyucu + `v2/veri/kisisel_notlar.csv`).
* **`v2/kod/model_v2.py`:** İngiliz & Arap dinamik kayan eğitim, günlük model ağırlık önbelleği (`v2/veri/model_onbellek/`), `dk_kala`-duyarlı `Model + AGF + Oran` birleştirici.
* **`v2/kod/temettu_ve_deger.py`:** İkramiye / temettü tahmin modeli, sahte favori alarmı, `A/B/C` fırsat sınıfı ve kombinasyon `EV` puanlayıcı.
* **`v2/kod/kupon_paketleyici.py`:** Dinamik bütçeli `Cüzdan` & `Hücum` dağıtıcısı, `K162` eküri tekilleştirme, öngörüye göre otomatik Tek / 2–4 Parçalı ABC kupon üretici.
* **`v2/kod/tek_kosu_oyunlar.py`:** `Ganyan + Plase + İkili + Çifte` değer seçici ve tam ekürili sonuçlayıcı.
* **`v2/kod/takip_v2.py`:** 5–10 dk hızlı durumsuz takip, sabah+akşam sonuçlandırma, 7 gün takılı koşu zaman aşımı kilidi, Telegram uyarısı.
* **`v2/kod/panel_v2.py`:** Tek sayfalık birleşik `v2/raporlar/panel.html` üreticisi.
* **`v2/kod/yedek_v2.py`:** Tüm kritik v2 canlı CSV/HTML dosyalarını atomik commit + `git push` yapan yedekleyici.

---

## 4. 4 Aşamalı Kurulum ve Doğrulama Yol Haritası

| Aşama | Kapsam | Çıkış / Kabul Kriteri |
|---|---|---|
| **Faz 1** *(Sıradaki)* | `v2/` iskeleti + `veri_hatti.py` + `ozellik_v2.py` + `model_v2.py` + `dis_sinyal.py` arayüzü | Dinamik kayan eğitim (`2027` uyumlu), günlük önbellek (~1 sn canlı puanlama), 0 sızıntı testi ve `AGF + Model + Oran` OOS log-loss doğrulaması |
| **Faz 2** | `temettu_ve_deger.py` + `kupon_paketleyici.py` + `tek_kosu_oyunlar.py` | 5,5 aylık gerçek `altili_kupon_ani.csv` ve 2026 canlı verisi üzerinde v1 (`acgozlu900` / `bot1_900`) ile kafa kafaya geriye dönük doğrulama |
| **Faz 3** | `takip_v2.py` + `panel_v2.py` + Telegram entegrasyonu + `yedek_v2.py` | 5–10 dk kuru-koşum testi, birleşik `panel.html` görsel doğrulaması ve bildirim testi |
| **Faz 4** | v1 tam yedekleme (`altili_kupon_ani.csv` + 19 commit push), v1 dondurma & Windows görevi devri | Kesintisiz v2 canlı akışına geçiş |
