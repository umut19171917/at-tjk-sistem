# Karar Günlüğü

Her karar: tarih, karar, gerekçe. Değişirse yeni satır eklenir (eski silinmez).

---

## 2026-06-29 — Başlangıç ve veri incelemesi

**K1 — Problem çerçevesi.** Pari-mutuel + kesinti → negatif toplamlı. Hedef: havuz
mispricing'ini bulmak, "kazanan tahmini" değil.
*Gerekçe:* Favori genelde doğru fiyatlanır; sadece kazananı bilmek kesinti kadar kaybettirir.

**K2 — Hedef: sürdürülebilir EV>0**, Benter-ilhamlı (kopya değil), jackpot avı yok.
*Gerekçe:* Kullanıcı açıkça gerçekçi/sürdürülebilir kazanç istedi.

**K3 — Faz 1 kapsamı: TR İngiliz atı düz koşuları, Ganyan + Plase.**
*Gerekçe:* Edge'i en hızlı ölçebileceğimiz, en derin/likit, bizim bahsimizin oranı en az
kaydırdığı havuzlar.

**K4 — 4 pist (Elazığ, Diyarbakır, Urfa/Şanlıurfa, Adana) hariç — hem tahmin hem EĞİTİM.**
*Gerekçe:* Şike söylentileri yaygın (kullanıcı); şikeli sonuç gerçek gücü yansıtmaz → modeli
kirletir. Ayrıca bu pistler ağırlıkla Arap atı, zaten kapsam dışı.

**K5 — Altılı/çok-koşulu + egzotik + yabancı koşular ertelendi.**
*Gerekçe:* Çok-koşulu = devasa varyans/örnek azlığı/vergi eşiği. Egzotik = sığ havuz + price
impact + kombinatorik. Yabancı = seyrek form + küçük havuz. Önce dar kapsamda edge kanıtla.

**K6 — Çalışma alanı `Desktop/projeler/at`; kripto klasörü/hafızası kapsam dışı; bu projede
otomatik hafıza KULLANILMAZ** (kayıt dosya tabanlı).
*Gerekçe:* Kullanıcı net talep etti; otomatik hafıza cwd üzerinden kripto'ya bağlı.

**K7 — Modelleme referansı: Benter çerçevesi** (fundamental conditional-logit + kamuoyu oranını
özellik olarak harman + yalnızca model>piyasa kesintiyi aşınca oyna + kesirli Kelly).
*Durum:* ⚠ Orijinal rapor (W. Benter, 1994) birincil kaynaktan henüz doğrulanmadı.

**K8 — Veri kaynağı: `ebayi.tjk.org` statik JSON.** Üç katman mevcut, arşiv ≥2021.
Detay: `raporlar/faz0-veri-fizibilite.md`.

**K9 — Eldeki veri = SADECE 3 ay (2024-10-04 … 2024-12-31).** Kullanıcıda başka veri yok.
1.602 koşu; izinli pistlerde 1.041 koşu / 9.340 katılım. İngiliz+izinli ≈ ~600-700 koşu.
*Sonuç:* Prototip için yeter, edge kanıtı (Kapı #3) için YETERSİZ → ileride scraper ile
genişletme şart. Detay: `raporlar/kapi2-veri-inceleme.md`.

**K10 — Ganyan havuzu kesintisi ~%25,7** (verideki medyan overround 1,345).
*Gerekçe/anlam:* Benter'in başarılı olduğu Hong Kong'dan (~%17-19) yüksek → eşik sert, edge
marjı dar. İmkânsız değil ama zorlu.

**K11 — İletişim kuralı: Asistan, seçenek sunduğu her iletinin sonunda kendi tavsiyesini
gerekçesiyle verir.** Kullanıcı her seferinde "senin fikrin ne" diye sormak zorunda kalmaz.
*Gerekçe:* Kullanıcı açıkça istedi (2026-06-29).

**K12 — Sıradaki adım: Faz 1a — Veri hazırlama + Piyasa baz çizgisi** (eldeki 3 ay, MODEL YOK).
ONAYLANDI (2026-06-29). İçerik: (1) temizle+join (İngiliz+izinli pist, parse kilo/yaş/start),
(2) ganyan muhtemel mi kapanış mı teyit, (3) piyasa baz çizgisi: favori kazanma oranı,
kalibrasyon eğrisi, favori-uzunşanslı sapması, kesinti dağılımı, (4) git/no-git kararı.
Araç: Python + pandas. Yer: `at/kod/`.
*Gerekçe:* Baz çizgi MARKETİ karakterize eder (~1000 koşu bunu kaldırır; model-fit kaldırmaz),
overfit etmez, scraper'ı de-riske eder, ve erken git/no-git sinyali verir.

**K13 — Baz çizgi sonucu: piyasa VERİMLİ, kesinti ~%25,5.** Favori %34,6 kazanıyor (implied
%34,2 — neredeyse tam kalibre); hiçbir oran bandı pozitif ROI vermiyor (en iyisi −%23, kapanış/
iyimser). Tek desen: uç uzunşanslılar (30+) ağır şişirilmiş.
*Anlam:* Kolay/naif edge YOK. Kâr ancak fundamental modelin kova-içi mispricing bulmasıyla
mümkün — bu da bu veride (form yok) test edilemez. Önsel beklenti karamsar ama "kesin hayır"
için form'lu veri + α testi şart. Detay: `raporlar/faz1a-piyasa-baz-cizgisi.md`.

**K14 — Mimari: iki aşamalı (Benter-uyumlu). ONAYLANDI.**
- Bot 1 (oran KÖR): conditional logit → p_fund. Eğitilmiş şeffaf model, elle-formül DEĞİL.
- Bot 2 (oran AÇIK): p = combine(p_fund, p_piyasa; α,γ) → değer (p×oran−1>marj) → kesirli Kelly.
- **Yerleşik kill-criterion:** Bot 2'nin Bot 1'e verdiği α ağırlığı. α≈0 → dur; α anlamlı → devam.
- Tuzaklar: Bot1→Bot2 cross-fitting (sızıntı), ve form'lu veri zorunluluğu.

**K15 — Özellik kataloğu + şema doğrulaması.** T1: hız figürü+pist varyantı, form/fark, sınıf+HP,
mesafe/zemin uygunluğu, kulvar sapması (pist×mesafe×zemin×saha). T2: rolling jokey/antrenör+kombin,
DSLR/mola, ilk-kez ekipman, soyağacı. Çatı: nokta-anında (look-ahead yok) + saha-göreli + karmaşığı
modelin dışında türet. **Doğrulama (gerçek JSON):** going ✓ VAR (sonuçta CIM/KUM_TR), hava ✓ (HAVA),
ama **yarış-içi pozisyon ✗ YOK → koşu tarzı/tempo BLOKE** (handikabın güçlü silahı, elimizde değil);
at vücut ağırlığı ✗. Detay: `raporlar/faz0-veri-fizibilite.md`.

**K16 — Kazıma kapsamı: 2021-01-01 → bugün, sadece Türkiye pistleri. ONAYLANDI.**
Yerel (token=0): `kod/kazi.py` Windows'ta ham JSON indirir; ben özet okurum. 4 şüpheli pist
İNDİRİLİR (atın form geçmişi onları da içerebilir) ama eğitim/tahminde dışlanır.
Kaynaktan kazıma, eldeki CSV'nin join sorununu (Kapı #2 #4) native çözer + form/AGF/going ekler.

**K17 — Veri hattı kuruldu ve doğrulandı (kısmi veride test).**
- `kod/kazi.py`: yerli pist tespiti **GUN-dolu kuralıyla** (KEY tahmini YOK → DBAKIR vb. kısaltmalar
  otomatik yakalanır). Resumable, throttle'lı, stdlib-only.
- `kod/duzlestir.py`: ham full JSON → `veri/katilim.csv` (her satır = at-koşu). Sonuç tabanlı +
  programdan muhtemel/AGF/handikap merge. **Stabil ID'ler (at/jokey/antrenör KOD) → join sorunu yok.**
  Kapsama (kısmi test): ganyan_kapanış %98, muhtemel %97,5, going %99, handikap %86, irk native.
- **Bulgu:** Diyarbakır'ın KEY'i zamanla değişmiş (DBAKIR↔DIYARBAKIR) → `SEHIR_MAP` ile kanonikleştirildi.
  Full kazıma bitince `kazi_ozet.txt`'deki pist listesinden başka varyant var mı kontrol edilecek.

**K18 — Tam veri hazır (Kapı #2 AŞILDI).** Kazıma 2021-01-01..2026-06-29 tamam (1991 yarış günü,
8187 dosya, 0 hata). `duzlestir.py` → `veri/katilim.csv`: **341.244 at-koşu / 34.857 koşu.**
**Faz 1 kapsamı (İngiliz + izinli pist): 13.597 koşu, 122.018 at-koşu, 10.028 at, 457 jokey,
903 antrenör.** Yıllara dengeli (2021-2026) → walk-forward mümkün. ganyan %97,4 dolu.
Pist varyantı: sadece DBAKIR↔DIYARBAKIR (SEHIR_MAP ile çözüldü), başka yok.

**K19 — KARAR DENEYİ sonucu (Bot1+Bot2, walk-forward, test 2025-26).** `kod/model.py`.
- **α = +0,18** (fundamental ağırlığı; kill-criterion α≈0 TETİKLENMEDİ → fundamental gerçek sinyal ekliyor).
- Test log-loss: piyasa 1,7051 → **harman 1,6969** (harman piyasayı OOS yendi, kıl payı).
- **Değer bahsi (EV>1, kapanış/iyimser): 2 yılda 5 bahis, 0 isabet** → pozitif-EV neredeyse yok.
- **Verdict:** Yöntem geçerli (mimari çalışıyor) AMA edge %25,5 kesintiyi aşmaya yetmiyor (fersah fersah).
  Çekirdek özelliklerle ganyan piyasası dövülemiyor. Engel yapısal (verimli piyasa + yüksek kesinti).
- Açık: küçük edge bir nişte (saha boyu/sınıf/oran aralığı/maiden) yoğunlaşıyor olabilir → segment analizi.

**K20 — Segment analizi: NİŞ YOK. NİHAİ VERDICT: ganyan piyasası dövülemiyor.** `kod/segment.py`.
- EV-desil: en iyi desil −%20, en kötü −%70 (sinyal sıralı/gerçek) ama hiçbir bölge pozitif değil.
- Her segment (saha/sınıf/pist/oran) −%21…−%36. Beatable niş yok.
- Kontrarian (model≠favori): −%35,6 → fundamental fazla bilgi, piyasayı geçen overlay ÜRETMİYOR.
- **KARAR: Kâr amaçlı ganyan tahmini durduruldu.** Engel yapısal (verimli piyasa + ~%25 kesinti),
  yöntem/yürütme değil. Altyapı (5,5 yıl veri, kazi/duzlestir/ozellik/model hattı, leak-denetimli
  conditional-logit) sağlam ve yeniden kullanılabilir; sonuç dürüst bir TRUE NEGATIVE.

**K21 — PIVOT: egzotik (exacta) ilk testi. Yön doğru, kâr değil.** `kod/egzotik_ayikla.py` (temettü
çıkarma: exacta %99,4 dolu) + `kod/egzotik_test.py` (Harville + backtest). Exacta overlay ROI
**−%18,8** (ganyan −%28'den iyi → egzotik daha affedici, tez destekleniyor) ama hâlâ negatif.
Exacta efektif kesinti ~%26. **Kritik sınır:** bu test yalnızca BİZİM olasılık-overlay'imizi ölçer;
kalabalığın Harville'den YAPISAL SAPMASINI (profesyonel edge'in asıl kaynağı) ölçemez — TJK sadece
kazanan temettüyü yayınlıyor (will-pays yok). Sıradaki: kalabalığın kombinasyon-yapısal sapması
(model-free probe).

**K22 — Yapısal sapma probe'u: kalabalık egzotikte de VERİMLİ.** `kod/yapisal.py`. Favori-sıra
ızgarası (1.×2.): tüm hücreler −%18…−%56, hiçbiri +EV değil (ROI>−5% hücre: 0). Kanonik stratejiler
(test 2025-26): favori/saha −%26, saha/favori −%24, top2 box −%23, top3 box −%26, uzunşanslı −%31.
**Sonuç:** Exacta kalabalığı kombinasyonları kötü kurmuyor → sömürülebilir yapısal mispricing YOK.
Üç bağımsız negatif (ganyan/exacta-overlay/exacta-yapısal). **Tek test edilmemiş: Altılı (arkadaşın
asıl oyunu)** — 10^6 kombinasyonla yapısal verimsizliğin saklanabileceği TEK yer, ama doğrulaması
zor (variance/power). Exacta verimliliği Altılı için kötü işaret ama kesin değil.

**K23 — ALTILI testi: top-k spread derin negatif, model katkı YOK.** `kod/egzotik6_ayikla.py`
(4112 olay) + `kod/egzotik6_test.py`. Test 2025-26: en iyi top-k (k=2 piyasa) −%34, gerisi
−%47…−%90; eğitim −%79…−%96. **Model sırası piyasayı yenmiyor (k=2'de daha kötü)** → fundamental
model Altılı'ya da katkısız. Variance devasa (düşük güç) ama merkez açıkça ağır kayıp.
**NİHAİ VERDICT (5 bağımsız test): sistematik model-tabanlı yaklaşım hiçbir TJK havuzunu
dövemiyor.** Model istatistiksel olarak geçerli (α>0) ama hiçbir yerde kâra dönmüyor (verimli
piyasa + ~%25-40 kesinti). Arkadaşın edge'i fundamental-olasılık modeli DEĞİL → muhtemelen
Altılı kupon-kurma zanaati (banker/spread) + tacit/yerel bilgi + disiplin. Bu ayrı, sanat-ağırlıklı,
belirsiz bir proje; kurduğumuz şeyin devamı değil.

**K24 — "Sahte favori" yok AMA chalk-koşu canlı-non-favori sinyali GERÇEK (yön).** `kod/favori_test.py`.
Favoriler implied'ı tutturuyor/aşıyor (sahte-favori mekanizması yok). FAKAT favori çok güçlüyken
(implied %55-70) 2. tercih ROI −%12 (n=168) vs açık koşularda −%25…−%38 → kullanıcının/arkadaşın
"yüksek-AGF'de canlı alternatif" sezgisi veriyle DESTEKLENİYOR (yön doğru), ama hâlâ negatif (ganyan).
Model "2. favoriyi oyna"yı geçemiyor. Açık soru: bu chalk-non-favori sinyali EGZOTİK monetizasyonla
(favori kaybedince büyük temettü) +EV'ye dönüşür mü — hedefli Altılı testi (chalk ayakta non-favori
yay, açık ayakta banker).

**K25 — Chalk + favori-karşıtı egzotik: yine +EV YOK.** `kod/chalk_egzotik.py`. Güçlü-favori (implied
%55+, 662 koşu) koşularda favori-karşıtı exacta yapıları: hepsi negatif (tüm-veri), en iyi "2-3 box"
−%15,9; "favori yenildi" −%48,7 (favori çoğu kez kazandığı için ona karşı oynamak pahalı). Test-sütunu
+%111,9 = 27 koşuluk GÜRÜLTÜ (kullanılmadı). **SONUÇ: arkadaşın yöntemi (chalk + canlı non-favori +
egzotik) precise haliyle test edildi → sistematik/veri-türevli hiçbir versiyonu +EV vermiyor.** Edge,
veride OLMAYAN seçim/yargıda (tacit: hangi non-favori "canlı", durum seçimi). Model "2. favori"yi
geçemiyordu → live-non-favori'yi piyasadan iyi ayırt edemiyoruz. Tek veri-dürüst devam: arkadaşın
fiili karar kurallarını çıkarıp O kuralları test etmek (outcome'dan tersine türetilemez).

**K26 — Günlük araç (`gunluk.py`) inşası — ONAYLANDI.** Amaç: KÂR DEĞİL (6 test +EV yok; biliyoruz).
Amaç = çalışan sistem + öğrenme + firsthand kapanış + kalibre "matematik görüşü"nü analiz aracı olarak
kullanıcı yargısıyla birleştirmek. Tasarım iki kipli:
- `--sabah`: tam kart; her koşu **Bot1%** (oran-kör, kendi AGF'si) + **Bot2%** (harman) + kamu(AGF/oran)
  + **canlı-non-favori işareti** (Bot1% ≫ kamu%). Altılı planı 1. ayaktan ÖNCE bunun üstüne kurulur.
- `--kosu <no>`: o tek koşuyu güncel kadro/jokey/oranla **Bot1→Bot2 YENİDEN** koşar (çıkan at/jokey
  Bot1%'i de değiştirir: saha re-normalize + jokey feature; sadece Bot2 yetmez).
- **Canlı ≠ sızıntı:** tahmin anında gelecek yok; özellikler eğitimle AYNI nokta-anında mantıkla
  (`ozellik.py` fonksiyonları yeniden kullanılır). Canlı aslında daha AZ bilgi (ileri-ayak scratch'leri) →
  backtest'ten kötü olabilir, hile değil.
- İnşada İLK doğrulama: 5dk-kala canlı oran kaynağı (program JSON güncelleniyor mu yoksa
  `vhs.tjk.org/muhtemeller` feed mi) + scratch/jokey program'a yansıyor mu.

## 2026-06-30 — Günlük araç inşası

**K27 — `gunluk.py` KURULDU, canlı veriyle uçtan-uca doğrulandı.** `kod/gunluk.py`.
- **Canlı kaynak (K26 ilk doğrulama → TAMAM):** ayrı feed GEREKMİYOR. Tek endpoint
  `program/{Ymd}/full/{KEY}.json` her şeyi taşıyor: `GANYAN`=canlı muhtemel (koşulmamış koşuda
  bile dolu/güncel), `KOSMAZ`=çıkan at, `JOKEYKODU/ADI`=güncel jokey, `AGF1`+top-level `agf`
  bloğu `AGFMODTIME` ile (canlı). Bugün (2026-06-30) ANKARA'da test: 200, 8 koşu çekildi.
- **Mimari:** bugünün canlı program satırları geçmiş `katilim.csv`'ye eklenir → EĞİTİMLE AYNI
  `ozellik.build_features` (tek kaynak; `ozellik.py` `load_katilim`/`build_features`/`select_scope`
  fonksiyonlarına ayrıldı, çıktı **bit-aynı** = FEAT-md5 `7cddc980…` değişmedi) → Bot1 (oran-kör,
  eğitim ≤2024) + Bot2 (harman, holdout 2025). Bugüne uygulama: α=+0,24 γ=+0,94 (validated
  +0,18'e yakın). Tüm parsing/fit kodu mevcut modüllerden import (ayrışma yok).
- **KRİTİK HATA (bulundu+düzeltildi):** program JSON'da `KOD/JOKEYKODU/ANTRENORKODU` **string**;
  geçmiş int64. Düzeltmeden önce `groupby at_kod/jokey` join'i kırılıyordu → bugünün TÜM atları
  "geçmişsiz" → kariyer/form/hız/jokey özellikleri NÖTR (en güçlü sinyaller, fark +0,3…+0,5,
  ölüydü). `as_int()` ile çözüldü. Etki çarpıcı: STEEL ROCK Bot1 %31→%62, uzun-şanslı %16→%2.
- **SIZINTI/kontaminasyon testi GEÇTİ:** bugün eklenince geçmiş 118.171 satırın FEAT-md5'i
  referansla birebir aynı → bugün geçmişi bozmuyor, bugünün özellikleri yalnızca geçmişten
  (nokta-anında). "Canlı ≠ sızıntı" doğrulandı.
- **KAPSAM:** model yalnızca TR İngiliz; Arap/2yaş-maiden/küçük-saha "model kapsam dışı" (sadece
  kamu). 2yaş/az-geçmiş sahada "DÜŞÜK GÜVEN" satırı (Bot1 zayıf → kamuya yaslan).
- **DÜRÜSTLÜK (talimatname):** `>>CANLI` işareti (Bot1 ≫ kamu win-olasılığı) **bahis sinyali
  DEĞİL** — bunlar K20'de kontrarian= −%35 test edilen ayrışmalar; "kendi yargınla bak" işareti.
  Bot2 ≈ kamu (γ=0,94) → harman piyasayı çok az kaydırıyor (verimli-piyasa bulgusunun aynısı).
  Başlıkta "+EV değil, KÂR garantisi yok" uyarısı sabit.
- **Kullanım:** `python gunluk.py --pist ANKARA` (tam kart), `--kosu N` (tek koşu, güncel
  kadro/oranla yeniden çek), `--tarih YYYY-MM-DD`, argümansız → günün yerli pistleri.
- **Açık (sıradaki muhtemel adımlar):** (1) Arap modeli (Altılı ayaklarının yarısı Arap; şu an
  kapsam dışı) — ayrı eğitim/validasyon gerek; (2) `defter.py` kâğıt-ticaret defteri (tahminleri
  kaydet, ertesi gün sonuçla eşle, hipotetik P&L); (3) hız için param/feature cache (çalışma süresi
  ~15-20sn/koşu).

**K28 — `defter.py` KURULDU, tam döngü gerçek veriyle doğrulandı.** `kod/defter.py`.
- **Karar (kullanıcı "sen karar ver"):** ROI tally'leri **GANYAN** bazlı (model win-olasılığı
  üretir; plase modeli/temettüsü yok → plase-ROI eklemek = yeni model+veri = sistemi bozma riski).
  Plase sezgisi **bedava** karşılandı: varış pozisyonu zaten kayıtlı → özet model top-pick'in
  win/ilk-2/ilk-3 **isabet oranını** gösterir (plase modeli gerekmeden). Plase-ROI = ileride net
  kapsamlı adım (temettü çıkarımı + plase olasılık modeli).
- **Arkadaş-ekseni ÇIKARILDI** (kullanıcı: düzenli veri alamam). Kalan manuel girdi = *opsiyonel
  kendi seçimin* (`--secim`, düzensiz olabilir). Defter aksi halde tam otomatik.
- **Tasarım/komutlar:** `kaydet` (gunluk.hesapla'yı yeniden kullanır = tek kaynak; İngiliz-puanlı
  satırları upsert eder, çözülmüş satırları korur, eski secim'i korur), `sonucla` (sonuçlanmamışları
  `sonuclar/full` feed'inden eşler: varış + kapanış ganyan + kazandı), `ozet` (kalibrasyon + log-loss
  Bot2-vs-kamu + hipotetik ROI: model-top-pick / kamu-favorisi / >>CANLI / senin-seçimlerin +
  top-pick isabet). Defter: `veri/defter.csv`.
- **Gerçek-veri döngü testi (2026-06-30 ANKARA, koşular bitmişti):** kaydet 29 at → sonucla 29 →
  ozet çalıştı. İllüstrasyon (n=4 koşu, GÜRÜLTÜ): >>CANLI ROI −%39 (K20 kontrarian −%35 ile tutarlı),
  top-pick ilk-3 %100, log-loss Bot2 0,87 vs kamu 0,83. **Test defteri silindi (temiz başlangıç);
  gerçek kâğıt-ticaret yarıştan ÖNCE `kaydet` ile başlar.**
- **Hata (düzeltildi):** all-NaN `sonuclandi` sütunu float64 okunuyor → tarih str ataması pandas 3.0'da
  patlıyordu; `astype(object)` ile çözüldü.

**K29 — `takip.py` OTOMATİK TAKIP kuruldu (kullanıcı: "sabah başlat, gün boyu koşsun").** `kod/takip.py`.
- **Otomasyon düzeyi (kullanıcı seçti):** sabah-başlat, gün-boyu-koş (Windows Görev Zamanlayıcı şart
  değil). Sınır: PC yarış saatlerinde açık/uyanık olmalı (yerel script; uyurken tetiklenmez).
- **Kullanıcı gereksinimleri:** sadece İngiliz koşuları (Arap yok → Altılı tahmini yok); her koşuyu
  yarıştan ~5 dk kala CANLI oranla analiz; "kazanır dediği at" değil **tüm atları kendi AGF%'siyle
  sırala**. → `gunluk.kosu_yaz` `kosu_rapor`'a çevrildi (satır listesi döndürür, tek kaynak), sıralama
  **Bot2'ye** (=sistemin kendi AGF'si, "AGF%(sis)" sütunu) göre; tüm atlar + kamu oranı yan yana.
- **Akış:** sabah günün yerli pistleri + (yalnız İngiliz) koşu saatlerini çıkarır → her koşu SAAT−5dk'da
  canlı çekip raporlar (ekran + `raporlar/gunluk/{tarih}_{pist}.txt`) + `defter.yaz_tg(only_kosu=N)` ile
  deftere işler → tüm koşular bitince `defter.sonucla`. `--once` = vakti gelmişleri bir kez işle/çık
  (test + zamanlayıcı paterni). `--pist`/`--dk`/`--bekle` ayarlanır.
- **Doğrulama:** `--once` ANKARA 2026-06-30 → 5 İngiliz koşusu zamanlama planıyla listelendi, hepsi
  raporlandı (AGF%(sis) sıralı, kamu yan yana), deftere işlendi, sonucla çalıştı, rapor dosyası yazıldı.
  Test artıkları (defter.csv + rapor) silindi → temiz başlangıç.
- **Refaktor güvenli:** `kosu_rapor` değişikliği sonrası `gunluk.py` doğrulandı; `defter.kaydet`,
  `yaz_tg`+`kaydet` olarak ayrıldı (takip tek koşu yazabiliyor). Tüm araçlar tek `hesapla` çekirdeğini
  paylaşır (gunluk/defter/takip).
- **Hangi pistler:** `--pist`siz → o günün TÜM izinli yerli pistleri (yalnız İngiliz koşuları; bir
  günde 2-3 pist olabilir, hepsi saatlerine göre sıralı). **K4: 4 şüpheli pist (Elazığ/Diyarbakır/
  Urfa/Adana) takip'te de baştan dışlanır** (sonradan eklendi; önce planlanıp boşuna çekiliyordu).
- **Çalıştırma:** yarış günü sabahı `python kod/takip.py` (veya `--pist X`); terminal açık kalmalı.

**K30 — `defter.py goster` eklendi (kullanıcı: okunur, koşu-bazlı görünüm istedi).** `ozet` toplu-istatistik,
ham CSV 21-sütun → kullanıcı gün/koşu/at bazlı tahmin+sonuç istedi. `goster [--tarih] [--pist]`: her
koşuyu ayrı blok yazar — no, at, Bot1%, AGF%(sis)=Bot2, kamu%, oran, VARIS (gerçek varış), iz
(KAZANDI/F/CANLI) + "kazanan: X (model N., kamu M.)" satırı. Varış'a göre sıralı (kazanan üstte).
Doğrulama (2026-07-01 ISTANBUL, gerçek): 3 koşu okunur biçimde döküldü; canlı illüstrasyon — K2'de
favori (LIVE YOUR FREEDOM oran 1.30, F) 6. oldu, CANLI'lar hep geride, longshot DARK MONEY (15.75)
kazandı → CANLI/favori "bahis sinyali değil" bir kez daha somutlandı (n küçük, gürültü).

**K31 — HTML çıktı + çift-tık başlatıcılar (kullanıcı: PowerShell dışında erişim istedi).** `defter.html_yaz`
→ `raporlar/defter.html`: gün/koşu/at bazlı okunur tablo (kazanan satır yeşil, F/CANLI renkli, tarih
desc/koşu asc). `defter.py html` yazar+tarayıcıda açar; `sonucla` ve `takip` (her koşuda + gün sonu)
otomatik tazeler. İki `.bat` (kök klasörde, çift-tık, PowerShell'siz): **`baslat_takip.bat`** (gün boyu
takip) + **`sonuclari_goster.bat`** (sonucla + HTML aç). Kullanıcı sadece HTML'i çift-tıklar; oran/veri
`.venv` python ile arka planda. Gerçek veriyle üretildi/doğrulandı (2026-07-01 ISTANBUL, 3 koşu).

**K32 — Bot1 özellik genişletme, Batch 1: jokey/teçhizat değişim sinyalleri (kullanıcı: "gerekli
gördüğün her şeyi ekle, sen planla").** Önce veri denetimi (175k İngiliz satırı, 2021-2026):
- **Kritik ders (önce iddia edilen "veri hazır" YANLIŞ çıktı):** `at_eniyi` geçmişte **%0 dolu**
  (`ENIYIDERECE` sonuç JSON'unda yok, sadece programda) → ÖLÜ, kullanılamaz. Veri-denetimi olmadan
  eklenseydi sessizce boş/gürültü özellik olurdu.
- **Tasarım düzeltmesi:** Bot1 koşu-içi z-skor (conditional logit) → **koşu-sabiti alanlar** (going,
  sinif, mesafe, hava) doğrudan giremez (z=0). Ancak **atın kendi geçmişiyle etkileşim** olarak girer.
- **Eklenen (nokta-anında, shift(1), ikili 0/1, z'siz — disi/ilk_kosu deseni):** `jokey_degisim` (jokey
  önceki koşuya göre değişti mi), `taki_ilk` (ilk kez eklenen teçhizat kodu — kod semantiği
  varsayılmadan küme farkı). **`taki_kalkan` test edildi → ATILDI:** koşullu katsayı (+0.030) ham yönüne
  (−3.72pp) ters = bağımsız katkı ~0 (gürültü); 18. özellik Bot1'i +0.00004 kötüleştirdi.
- **Walk-forward holdout (eğit ≤2023, harman 2024, test 2025-26) log-loss:**
  Bot1 1.86119 → **1.85590** (−0.28%); jokey_degisim katsayı **−0.228** (6. en güçlü, jokey değişimi =
  daha az galibiyet; ham: %10.2 vs %13.8), taki_ilk −0.073. ALPHA +0.181 → +0.191.
- **DÜRÜST SONUÇ:** **Bot2 (harman = üretim çıktısı) delta = −0.00002 → SIFIR.** Piyasa bu sinyalleri
  zaten fiyatlıyor; +EV değişmedi (bir kez daha piyasa-verimliliği). Fayda yalnız **Bot1'in bağımsız
  (oran-kör) görüşünü** azıcık keskinleştirmek (→ CANLI karşılaştırması biraz daha anlamlı). Abartı yok.
- **Tek kaynak:** `model.py` kopya FEAT'i kaldırıldı → `from ozellik import FEAT`. Canlı yol
  (`gunluk.py`) yeni özelliklerle doğrulandı (ISTANBUL K6, çökme yok). FEAT 15 → **17**.
- **Sıradaki batch (açık):** Grup A (going/mesafe **uygunluk** = atın kendi geçmişi × koşul), Grup C
  (jokey×antrenör ikili oran). Aynı protokol: geçmezse atılır.

**K33 — Batch 2 (going/mesafe uygunluk) TEST EDİLDİ → EKLENMEDİ; özellik mühendisliği KAPATILDI
(ön-taahhütlü durma kuralı).** Kullanıcıyla anlaşma (K32 sonrası): Batch 2'yi **son** özellik testi
olarak çalıştır; Bot2 kıpırdamazsa (beklenen) yolu kapat, birikim moduna geç.
- **Eklenenler (nokta-anında, `zemin_galip_oran` deseni, z-skorlu):** `going_uygunluk` (atın going
  kovasındaki — going_agirlik 0=normal/>0=yumuşak — önceki galip oranı), `mesafe_uygunluk` (mesafe
  bandındaki önceki galip oranı). Doluluk %87.8 / %76.6.
- **Holdout (17 → 19):** Bot1 1.85590 → 1.85580 (−0.00010, Batch 1'in 50'de biri); **Bot2 1.69691 →
  1.69687 (−0.00004 → SIFIR)**; ALPHA/GAMMA değişmedi.
- **`mesafe_uygunluk_z`: katsayı −0.001 (~0)** — ham sinyal var (+0.196) ama kariyer/form ile
  eşdoğrusal → bağımsız katkı yok (taki_kalkan gibi).
- **`going_uygunluk_z`: kilitli modelde katsayı +0.073** ve **`zemin_galip_oran_z` +0.137 → +0.064'e
  düştü** (0.064+0.073=0.137). Yani going_uygunluk zemin'in ağırlığını böldü = **ayrı sinyal değil,
  aynı koşul-tercihinin daha ince partisyonu (eşdoğrusal).** (İzole 19-özellik testinde geçici +0.380
  görünmüştü — collinear kararsızlık; kilitli değer +0.073.)
- **KARAR:** ikisi de FEAT'e **eklenmedi**, model **17'de** (Batch 1 kilidi) kaldı. `build_features`'ta
  going/mesafe_uygunluk hesabı da kaldırıldı (yalnız `mes_kova` kalır, kulvar_skor için). `ozellikli.csv`
  yeniden üretildi, `model.py` 17-özellik teyit (Bot1 1.8559 / Bot2 1.6969), canlı yol (ISTANBUL K6) aynı.
- **SONUÇ (kapanış):** 6 önceki test + Batch 1 (bariz sinyaller) + Batch 2 (incelikli etkileşimler) —
  **hiçbir kamuya-açık-veri özelliği Bot2'yi (üretim çıktısı) oynatmıyor.** Kenar veri-mühendisliğinde
  değil. **Özellik mühendisliği kapatıldı.** Enerji → asıl darboğaz: **canlı kâğıt-ticaret geçmişi
  biriktirmek** (CANLI/ayrışma işaretlerinin gerçek değeri ancak haftalarca gerçek sonuçla ölçülür).

**K34 — HATA (bulundu+düzeltildi): `takip.py` sabah "izinli takip edilecek koşu yok" diyordu.**
Kullanıcı 2026-07-02 Ankara yarışları varken takip'i çalıştırdı, boş döndü. Kök neden: `yerli_pistler()`
günün pist listesini **sonuçlar** index'inden (`sonuclar/{ymd}/yarislar.json`) çekiyordu — ama o feed'de
yarış GÜNÜ (GUN) **akşam sonuçlar dolunca** yazılıyor; sabah GUN boş → `GUN` filtresi tüm pistleri eledi
→ `[]`. Yani tam "sabah başlat" senaryosunda (aracın asıl kullanımı) bozuktu.
- **Düzeltme:** kaynak **program** index'ine çevrildi (`program/{ymd}/yarislar.json`) — sabah da dolu.
  TR pistlerde `GUN` sayısal (ANKARA=32, KOCAELI=17), yabancı pistlerde (VAAL/LONGCHAMP/KEMPTON…) `GUN`=None
  → mevcut GUN filtresi TR/yabancıyı zaten doğru ayırıyordu; yalnız endpoint yanlıştı. Tek satır + docstring.
- **Doğrulama (salt-okunur, deftere yazmadan):** yerli_pistler → ANKARA + KOCAELI; takip programı **8
  İngiliz koşusu** (ANKARA 1/3/5/8 + KOCAELI 1/2/3/7) saatleriyle listelendi. `gunluk.py` argümansız
  liste de artık sabah çalışır (aynı fonksiyon). Regresyon yok: fonksiyon yalnız "bugünün pistleri"
  keşfinde kullanılıyor; geçmiş sonuçlama `sonuclar/full`'u ayrı kullanır.

## 2026-07-02 (gece) — Dış inceleme + revizyon paketi (gerçek-para bağlamı)

Bağlam: sistemin baştan sona kod incelemesi yapıldı; kullanıcı iki şeyi netledi: (1) defter/takip
hem öğrenme aracı hem **CANLI-işareti ölçüm deneyi**; (2) **gerçek parayla bahis VAR.** Bu ikisi
önceliği belirledi: deney bütünlüğü + gerçek P&L ölçümü. Tüm değişiklikler tek gecede, paket paket
commit'lendi; değişiklik ÖNCESİ hal `BASELINE` commit'inde.

**K35 — Sürüm kontrolü + yedek + bağımlılık pinleme.** `at/` git deposu oldu (önce değildi; tek disk,
tek kopya — KARARLAR.md dahil). `.gitignore`: `.venv`, `veri/ham` (1.1 GB), katilim/ozellikli.csv
(yeniden üretilebilir) dışarıda; kod+raporlar+defter+küçük CSV'ler içeride. `requirements.txt`
(pip freeze; Python 3.14.6, pandas 3.0.4, numpy 2.5.0, scipy 1.18.0).
*AÇIK GÖREV (kullanıcı):* `veri/ham`ın tek seferlik HARİCİ kopyası (USB/bulut) — kazıma tekrarı
~2 saat AMA arşivin açık kalacağının garantisi yok; git bunu KAPSAMIYOR.

**K36 — Deney bütünlüğü paketi.** İnceleme 3 sessiz bozulma yolu buldu; üçü de kapatıldı:
- **Nokta-anında dt-guard (`gunluk.hesapla`):** arşivden, tahmin gününden İTİBAREN tüm satırlar
  düşülür. Tek kural iki sızıntıyı keser: (a) aynı koşu arşivde de varsa (geçmiş `--tarih` /
  gün-içi tazeleme) `shift(1)` mekaniği koşunun SONUCUNU bugünkü özelliklere taşırdı;
  (b) geçmiş-tarihli çalıştırmada o günden sonraki koşular özelliklere girerdi. Normal kullanımda
  (arşiv < bugün) hiçbir satır düşmez → davranış birebir aynı (K27 kontaminasyon özelliği korunur).
- **Bayatlık uyarısı:** `hesapla` arşiv-son-gününü basar; >3 gün eskiyse açık uyarı. (İnceleme anında
  arşiv 2026-06-29'da donmuştu = son 3 günün koşuları form/kariyer özelliklerine girmiyordu, hiçbir
  araç uyarmıyordu.)
- **Veri tazeleme protokolü:** `kazi.py --guncelle` (arşivdeki son günden bugüne; sınır günü yeniden
  indirilir — gün-içi kısmi inmiş olabilir) + `kod/guncelle.py` (kazi + yeni dosya indiyse duzlestir;
  yoksa hızlı geçer). `baslat_takip.bat` artık önce guncelle sonra takip çalıştırır. DİKKAT: guncelle
  takip ÇALIŞIRKEN elle çalıştırılmaz (katilim.csv yazma/okuma çakışması).
- **Defter ileriye-dönüklük koruması (`defter.yaz_tg`):** posta saati geçmiş koşu deftere yazılamaz
  (3 dk tolerans). Önceden takip'i öğlen başlatmak sabahki koşuları yarış-SONRASI oranla "tahmin"
  diye kaydederdi → deney verisi kirlenirdi. `takip.py` de geçmiş koşuyu hiç işlemez.

**K37 — GERÇEK-BAHİS DEFTERİ (fiili kuponlar; kâğıt-defterden AYRI dosya `veri/bahisler.csv`).**
Gerekçe: 6 test "model kesintiyi aşamıyor" dedi; test edilmemiş tek şey KULLANICININ YARGISI.
Gerçek para oynandığına göre ölçülmesi gereken soru: "senin seçimlerin kesintiyi aşıyor mu?"
Hipotetik flat-1-birim tablosu bunu ölçemez (miktar/tür/kupon farkı).
- Komutlar: `defter.py bahis --pist X --kosu N --tur ganyan --secim 3 --miktar 50` (kupon başına bir
  satır; altılı vb. için koşu=ilk ayak, seçim serbest metin) + `bahis-sonuc --id N --getiri X`
  (0=kaybetti). Çift-tık: **`bahis_gir.bat`**.
- Ganyan tek-at kuponları `sonucla`da OTOMATİK sonuçlanır (kazandı → miktar × kapanış-ganyan).
  Diğer türler elle (TJK plase/egzotik temettü çıkarımı ayrı iş; şimdilik kapsam dışı).
- `ozet` + `defter.html`: gerçek P&L bölümü (toplam + tür bazlı ROI; n<30'da "sonuç çıkarma" uyarısı).
- **ÖN-TAAHHÜTLÜ DEĞERLENDİRME KURALI (TASLAK — sayılar kullanıcı onayı bekliyor):**
  (1) Aylık gerçek-bahis bütçe tavanı: ___ TL (kaybı taşınabilir "eğlence bütçesi" olarak kullanıcı
  belirler; sistem tavana uyumu ölçer, karar vermez). (2) Değerlendirme noktası: **n≥100 sonuçlanmış
  kupon VE ≥3 ay** birikince gerçek ROI + güven aralığı hesaplanır; %95 GA üst sınırı < 0 ise
  (kayıp istatistiksel olarak net) gerçek para DURUR, kâğıt devam eder. Kural sonuç biriktikten
  sonra yazılamaz (hindsight); bu yüzden ŞİMDİ, veri birikmeden taahhüt ediliyor.

**K38 — `par` tablosu look-ahead DÜZELTİLDİ + etkisi ölçüldü.** Docstring "par ≤2024 eğitim
yıllarından" diyordu; kod TÜM yıllardan hesaplıyordu → 2025-26 test döneminin galip zamanları par'a,
oradan hız özelliklerine sızıyordu. Ölçüm: 151 ortak hücrede medyan |fark| 0,185 sn, p90 0,81 sn,
%18,5 hücre >0,5 sn. Düzeltme öncesi baseline BİREBİR yeniden üretildi (Bot1 1,8559 / Bot2 1,6969 /
α=+0,191), sonra tek değişiklikle A/B:
- Bot1 1,8559 → **1,8566** (sızıntı Bot1'i hafifçe suni parlatıyormuş — yön beklenen).
- **Bot2 1,6969 → 1,6970 (değişim yok), α +0,191 → +0,190, γ +0,975.**
- **Sonuç: K19-K33 verdiktleri GEÇERLİ** (sızıntı ölçülebilir ama sonuçları değiştirmeyecek
  büyüklükte). Artık kod ile docstring tutarlı; test dönemi temiz. `ozellikli.csv` yeniden üretildi
  (eski FEAT-md5 referansları bilinçli olarak geçersiz). NOT: `kulvar_skor` ≤2024 tablosu 2024
  α-fit'inde hâlâ in-sample (bilinen, küçük, K38'de belgelendi; par ile aynı kurala getirildi).
- **Ölçüm verisi notu:** A/B, tazeleme ÖNCESİ arşivle (2021-01-01..2026-06-29) yapıldı — tek
  değişken par kuralı olsun diye. Aynı gece K36 tazelemesi arşivi 2026-07-02'ye getirdi;
  bundan sonraki `model.py` koşuları bu ÜÇÜNCÜ sebeple de (veri arttı) hafif farklı çıkar.

**K39 — Dayanıklılık (gün-boyu koşan süreç + parse tutarlılığı).**
- `takip.py`: defter yazımı try içinde (defter.csv Excel'de açıkken PermissionError GÜNÜ ÇÖKERTMESİN);
  geçici ağ hatasında koşu posta saatine kadar döngüde yeniden denenir (önceden ilk hata kalıcı
  "atlandi" idi); gün-sonu `sonucla` son post+40 dk'ya ertelendi (önceden son koşudan ~5 dk ÖNCE
  çalışıyordu → hep boş dönüyordu).
- `defter.sonucla` GANYAN parse → `duzlestir.vir_float` (tek kaynak). Feed'in KENDİ İÇİNDE format
  karışık (GANYAN='9,95' virgül, AGF1='9.27' nokta — 2026-06-29 BURSA'dan doğrulandı); eski elle
  parse nokta-ondalık gelirse 3.55→355 yapardı.
- `>>CANLI` bayrağı tek fonksiyona indi (`gunluk.canli_seri`; kosu_rapor + defter.yaz_tg kullanır) —
  önceden iki yerde ayrı kodluydu, eşik değişse sessizce ayrışırlardı.
- Doğrulama: 12 birim-test (scratch defter/bahis dosyalarıyla; gerçek deftere dokunulmadı) — hepsi
  geçti; canli_seri eski mantıkla birebir aynı çıktı verdi.

## 2026-07-03 — K37 kuralı onaylandı

**K40 — K37 ön-taahhütlü değerlendirme kuralı ONAYLANDI (kullanıcı, 2026-07-03) ve KODA BAĞLANDI.**
- Kesinleşen kural: **n≥100 sonuçlanmış kupon VE ≥90 gün** dolunca `defter.py ozet` gerçek-ROI
  %95 güven aralığını hesaplar (bootstrap 10k, kupon bazlı — değişken miktarlara dayanıklı);
  **GA üst sınırı < 0 ise "GERÇEK PARA DUR, kâğıt devam" verdikti basılır.** Eşik dolana kadar
  her özet ilerlemeyi gösterir ("kupon X/100, gün Y/90"). Kural kendini uygular; unutulamaz.
- Doğrulama: sentetik eşik-dolu kayıp profili (n=120, ROI −%32,5) → GA [−%55,0, −%10,0] →
  tetiklendi; küçük n → ilerleme satırı. İkisi de scratch dosyalarla test edildi.
- **AÇIK: aylık bütçe tavanı (TL) hâlâ kullanıcıda** — sayı gelince buraya yazılacak; sistem
  tavana uyumu ölçer, karar vermez (talimatname m.7). *(→ K41'de geldi, kapandı.)*

**K41 — Bütçe tavanı belirlendi (kullanıcı, 2026-07-03) + koda bağlandı; harici yedek alındı.**
- **Kapsam/tavan (kullanıcı):** ilk hedef İngiliz koşularında GANYAN. Tavan: **kupon/koşu başına
  ≤100 TL, gün başına ≤300 TL.** (Aylık tavan yerine kupon+gün tavanı — kullanıcının tercihi.)
- **Koda bağlandı (ölçer, ENGELLEMEZ):** `bahis` komutu kayıt anında üç kontrol yapar (kupon>100 /
  koşu-toplamı>100 / gün-toplamı>300 → UYARI basar); `ozet` kalıcı uyum satırı gösterir
  ("K41 tavan uyumu: kupon>100TL: X | kosu-toplami>100TL: Y | gun>300TL: Z"). K37 ilerleme/GA
  satırı artık sonuçlanmış kupon olmasa da görünür (girinti düzeltmesi).
- Doğrulama: 4 senaryoluk scratch testi — üç uyarı türü + uyum satırı + "kupon 0/100" ilerlemesi.
- **Harici yedek:** tüm proje (ham 1.1 GB + kod + git geçmişi + defter; .venv ve türetilmiş
  katilim/ozellikli.csv hariç) tek dosyaya arşivlendi: `Desktop/at-yedek-YYYY-AA-GG.zip`.
  İlk deneme GNU tar'ın .zip uzantısını sessizce yok sayıp DÜZ TAR üretmesiyle bozuktu (magic-byte
  kontrolüyle yakalandı) → Windows bsdtar ile gerçek zip. *Kullanıcı görevi: bu TEK dosyayı Google
  Drive'a (drive.google.com → sürükle-bırak; hesap: gmail) veya USB'ye kopyala. Öneri: Drive
  (ev dışı kopya > aynı masadaki USB). Tazeleme: büyük kazıma sonrası veya ~ayda bir yenisi.*

**K42 — 12 HAFTALIK ÖN-KAYITLI PAPER TEST (kullanıcı önerdi, tasarım revizyonla ONAYLANDI).**
Kullanıcının önerisi: haftalık 3000 TL kâğıt bütçe, İngiliz ganyan+plase, kayıt alınsın.
İki düzeltmeyle kabul: (1) "asistanın tavsiyesi" diye serbest bir bacak YOK — önerilebilecek her
kural model türevi ve 6 testte negatif; onun yerine stratejiler ÖN-KAYITLA sabitlendi (K33/K37
kültürü). (2) Amaç kâr değil (beklentiler negatif, aşağıda): canlı hattın kalibrasyonunu doğrulamak
+ PLASE'nin ilk ölçümü + kullanıcının gerçek kuponlarına (K37) mekanik benchmark.
- **Ön-analiz (`kod/plase_test.py`, `kod/temettu.py`):** PLASE temettüsü feed'de VAR
  (`BAHISLER_TR`), 5,5 yılda %57,5 koşuda havuz mevcut ve **yalnız 7+ atlı sahalarda**. İlk plase
  backtest'i (test 2025-26, model.py ile aynı walk-forward): **top-pick plase −%12,5, favori plase
  −%14,0** (isabet ~%53) — negatif ama ganyan'ın (−%28) yarısı; sürpriz yok, +EV yok.
- **ÖN-KAYIT (2026-07-04 → 2026-09-25, 12 hafta; kurallar test boyunca DEĞİŞMEZ):**
  kupon **15 TL** flat (25 değil: CANLI koşuların ~%80'inde var → 25 TL'de hafta ~4.400 TL olur,
  3000 bütçe kuralı hafta sonlarını sistematik keserdi = örneklem yanlılığı; 15 TL → ~2.600 TL/hafta).
  Hafta (ISO) bütçesi 3000 TL; dolarsa yeni kupon açılmaz (öncelik S1→S5). Koşu başına en fazla
  1'er kupon: **S1** top-pick ganyan / **S2** top-pick plase (yalnız saha≥7) / **S3** favori ganyan /
  **S4** favori plase (saha≥7) / **S5** CANLI ganyan (canli_seri; birden çoksa Bot1 max).
  Kayıt anı = takip tetiği (~5 dk kala, ileriye-dönük). Ödeme: ganyan=kapanış; plase=temettü;
  at koşmadı / havuz yok → İPTAL (iade). **Beklentiler (geçmiş-veri):** S1 −%28,0 / S3 −%28,7 /
  S5 −%33,6 / S2 −%12,5 / S4 −%14,0.
- **Ayrı arayüz (kullanıcı şartı):** `veri/paper_kupon.csv` + `raporlar/paper.html` +
  `paper_goster.bat` — defter.csv/bahisler.csv/defter.html'e DOKUNMAZ. takip/sonucla entegrasyonu
  try-korumalı (paper hatası canlı takibi asla bozamaz). 19 birim-test geçti (üretim/dedup/bütçe/
  saha<7/kazandı-plase-iptal sonuçlama/HTML).
- **12. hafta sonunda:** strateji bazlı ROI + GA raporu; canlı-vs-backtest kalibrasyon
  karşılaştırması; sonuç ne olursa olsun kural ortasında değişmez.

## 2026-07-05 — Otomatik başlatma (K29 revizyonu)

**K43 — Takip artık Görev Zamanlayıcı ile OTOMATİK başlar (günlük 10:30).** Vaka: 5 Temmuz'da
PC açık olmasına rağmen takip 18:38'e kadar başlatılmadı → günün İngiliz koşuları izlenmedi,
paper test o günü boş geçti (3-4 Temmuz normal çalışmıştı; sistem arızası değil, K29'un
"sabah elle çift-tık" tasarımı insan hafızasına dayanıyordu ve bir unutma tam gün kaybettirdi).
- **Çözüm:** Windows Görev Zamanlayıcı görevi **"TJK Takip"** — her gün 10:30'da
  `baslat_takip.bat` (StartWhenAvailable: saat kaçırıldıysa fırsat bulunca; WakeToRun: PC
  uykudaysa uyandır; 15 saat süre sınırı; oturum açıkken görünür pencere). Koşu olmayan gün
  "izinli pist yok" yazıp kapanır — pencere günün durumunu gösterir.
- **Tek-instans kilidi (`takip.tek_instans`, msvcrt):** zamanlanmış görev + elle başlatma
  çakışırsa ikinci kopya "zaten çalışıyor" deyip çıkar (iki kopya aynı CSV'lere yazamaz).
  Kilit dosyası süreç ölünce OS tarafından bırakılır — bayat kilit olmaz. `veri/takip.kilit`
  git dışı.
- Elle başlatma hâlâ mümkün (erken başlamak istersen çift-tık; kilit korur). Görevi kaldırmak:
  PowerShell `Unregister-ScheduledTask -TaskName 'TJK Takip'`; saatini değiştirmek: Görev
  Zamanlayıcı arayüzü veya bana söyle.
- **5 Temmuz bilançosu:** sabah/öğlen koşuları geri getirilemez (geçmiş-koşu koruması doğru
  şekilde reddeder — tasarım gereği); kullanıcının 18:38'de başlattığı kopya akşam İZMİR 7
  (21:00) ve İZMİR 8'i (21:30) normal izler. Paper testte 5 Temmuz eksik gün olarak kalır
  (veri kirliliği değil, eksik örneklem).

**K44 — BENTER SON DOSYA: sıra-bilgili model (Plackett-Luce) → plase overlay testi = NEGATİF;
Benter'den alınacak şey kalmadı.** `kod/plase_model.py` (offline; canlı sisteme dokunmadı).
Soru: 6 negatif testin kapsamadığı tek cep — "plase-olasılık modeli plase havuzunda (en az kötü
havuz, −%12,5 baz) overlay bulur mu?" Ön-taahhütlü kill-first tasarım: önce model-kalitesi,
geçerse ekonomi.
- **Benter'in tekniği kendi başına ÇALIŞIYOR:** sıra-patlatma (k=1→3, eğit ≤2023) 2024 holdout
  plase log-loss'unu düzenli iyileştirdi (0,55462 → 0,55019; k=3 seçildi). Yani "ilk sıraları da
  kullan" fikri modeli gerçekten keskinleştiriyor — yöntem doğrulandı.
- **AMA KILL TESTİ (test 2025-26, 2.898 koşu, saha≥7): harman plase'de piyasayı GEÇMİYOR.**
  Plase-top3 log-loss: piyasa(devig ganyan→Harville) 0,50647; oran-kör model 0,53321;
  harman 0,50765 (piyasadan +0,00118 KÖTÜ). Kalabalığın ganyan oranları, plase sıralamasını
  bizim sıra-bilgili modelimizin katabileceğinden daha iyi fiyatlıyor. Ön-taahhüt gereği
  ekonomi hesabına hiç girilmedi.
- **VERDICT: Benter dosyası veriyle KAPANDI.** Çekirdek (Bot1+Bot2) zaten Benter'dendi;
  egzotik çarpanı K21-K23'te, plase cebi K44'te negatif; yarış-içi veri TJK'da yok (K15/K44
  yeniden doğrulandı). Kalan tek şey birikimdi ve o zaten işliyor (K37 gerçek-bahis, K42 paper).
  7. bağımsız negatif — engel yöntem değil, yapı (verimli piyasa + ~%25 kesinti).

## 2026-07-06 — K43 hiç çalışmamış: pil kısıtı

**K45 — HATA (bulundu+düzeltildi): "TJK Takip" görevi kurulduğundan beri HİÇ çalışmamış;
6 Temmuz tamamen kayıp (kurtarılamaz — Bursa'nın tek İngiliz kartı 17:00'de bitti, kontrol
18:36'da yapıldı).** Kök neden: makine laptop; Windows zamanlanmış görevleri varsayılan olarak
**`DisallowStartIfOnBatteries=True`** ile oluşturulur. K43 kurulurken bu ayar fark edilmedi.
Makine şarjda değilken (dün ve bugün — `Win32_Battery` ile doğrulandı, BatteryStatus=discharging)
10:30 tetiği sessizce atlandı: `StartWhenAvailable`/`WakeToRun` yalnız "saat kaçtı" durumunu
kurtarır, "güç kaynağı uygun değil" koşulunu görmezden gelmez. `Get-ScheduledTaskInfo` bunu
`LastRunTime: 30.11.1999` (= hiç çalışmadı) ile açıkça gösteriyordu — K43'te bu doğrulanmamıştı.
- **Düzeltme:** `DisallowStartIfOnBatteries=False`, `StopIfGoingOnBatteries=False` (PowerShell
  `Set-ScheduledTask`). Artık pilde de şarjda da 10:30'da çalışır.
- **Ders (K43'e ek doğrulama eksikliği):** görev kurulduktan sonra ertesi gün fiilen çalıştığı
  TEYİT EDİLMEMİŞTİ — sadece `Register-ScheduledTask` başarılı döndü diye "kuruldu" varsayıldı.
  Bundan sonra otomasyon kurulumlarında ilk gerçek tetikten sonra `LastRunTime`/`LastTaskResult`
  kontrolü zorunlu adım.
- **Kayıp:** 6 Temmuz — kâğıt defter, paper test, gerçek-bahis (varsa) o gün için boş. Veri
  kirliliği değil, eksik örneklem (K36/K42 ile aynı sınıf). 7 Temmuz'dan itibaren beklenmeli.

**K46 — ARAP GENİŞLETMESİ: karar-deneyi + canlı entegrasyon (kullanıcı onayladı; "tüm bahis
türleri" önerisi REDDEDİLDİ).** Kullanıcı iki genişletme önerdi: (1) Arap atları, (2) TJK'nın
tüm bahis türleri. (2) veriye dayalı reddedildi: türlerin tümü ya doğrudan test edildi (ganyan/
plase/exacta/Altılı/chalk — 8 negatif) ya da aynı win-olasılıklarının kombinatorik türevi; havuzlar
daha sığ, kesintiler daha yüksek → "genişletme" değil, negatif sonucun 10 tür × makine maliyetiyle
çoğaltılması olur. İstisna (koşullu, açık): Arap modeli kalibre çıkarsa Altılı ayak-bazlı
olasılık GÖRÜNTÜLEMESİ (bahis önerisi değil) ileride düşünülebilir.
- **Karar-deneyi (`kod/arap_test.py`, K19 protokolünün aynısı; kapsam Arap + izinli pist):**
  11.073 koşu / 110.903 at-koşu (yıllara dengeli, ganyan %97,9). Kulvar tablosu Arap'a özgü kuruldu.
  Sonuç: **α = +0,217** (kill TETİKLENMEDİ; İngiliz +0,19'a paralel), test log-loss piyasa 1,8565 →
  harman **1,8504** (OOS geçiyor). İlk-koşu payı %6,0. Katsayı yapısı İngiliz'e benzer
  (ilk_kosu −0,98, handikap +0,45, disi −0,44 — disi Arap'ta 2× güçlü).
- **AMA ekonomi daha sert:** Arap ganyan overround medyan **1,441 → ~%30,6 kesinti** (İngiliz
  ~%25,5); favori-oyna −%29,8. EV>1,00 taramasındaki "+%100 ROI" **14 bahislik GÜRÜLTÜ** (K25'teki
  +%111,9 gibi — kullanılmaz). **Arap modeli ANALİZ katmanıdır; +EV iddiası yok (9. veri noktası:
  Arap havuzu da verimli + daha yüksek kesinti).**
- **Canlı entegrasyon (İngiliz yolu BİT-AYNI korunarak):**
  - `ozellik.py`: kulvar tablosu ırk-farkındalıklı (her ırk kendi eğitim koşularından; merge
    anahtarına irk eklendi). REGRESYON KANITI: eski kod + yeni kod ile üretilen `ozellikli.csv`
    **md5 birebir aynı** (02e144f3…). `select_scope(d, irk=...)` parametreli (varsayılan İngiliz).
  - `gunluk.hesapla`: iki ayrı model (İngiliz + Arap; ayrı Bot1/Bot2 eğitimi) — kartta o ırktan
    koşu yoksa fit atlanır. Başlık span iki modelin α/γ'sını gösterir. Çalışma süresi karma
    kartlarda ~2× (kabul edildi).
  - `takip.py`: program filtresi İngiliz+Arap; `defter.py`: her iki ırkı kaydeder, özette ırk
    kırılımı satırı.
  - **K42 ÖN-KAYIT KORUMASI:** `paper.kupon_uret` Arap koşusunu KOD SEVİYESİNDE reddeder
    (test edildi: Arap → 0 kupon, İngiliz → normal) — 12 haftalık test İngiliz-kilitli, kural
    ortası kapsam değişikliği imkânsız.

## 2026-07-18 — Durumsuz takip (K49)

**K49 — TAKİP DURUMSUZ GEÇİŞ MODELİNE GEÇTİ (kullanıcı onayladı).** Kök sorun: "bütün gün
yaşamak zorunda olan tek süreç" laptop ortamında yapısal kırılgandı — 13 günde 4 olay
(5-6 Tem pil, 16 Tem gündüz ölümü: 9 koşu, 17 Tem kısa ölüm). Bekçi "başladı mı"yı görüyordu,
"yaşıyor mu"yu göremiyordu.
- **Yeni model:** "TJK Takip" görevi **her 15 dk'da bir** (10:30 + 12 saat, pythonw, 30 dk
  limit) `takip.py`'yi çalıştırır; her çağrı DURUMSUZ tek geçiş: vadesi gelen koşuları işler,
  durumu **`veri/takip_gecis.txt`** marker dosyasına yazar (bitti/gecmis/atlandi/YOK/
  GUNCELLE/SONUCLA), çıkar. Süreç ölümü kavramı kalktı: geçiş çökse/uyku girse sonraki geçiş
  kaldığı yerden sürer. Günün ilk geçişi arşivi günceller (3 başarısız denemede vazgeç → gün
  bayat arşivle sürer, hesapla uyarır). Gün sonu sonucla: tüm koşular mühürlü + son post+40dk.
  K36/K39/K42 korumaları aynen (isle_kosu değişmedi). Log: `veri/takip_log.txt` (pythonw sessiz).
- **Bekçi yeniden tanımlandı:** kalp atışı HER geçişte tazelenir; bekçi (10:40'tan itibaren
  2 saatte bir) "son 45 dk nabız var mı" bakar — 16-Tem-tipi gündüz ölümü artık en geç 2 saatte
  görünür uyarıya döner. Pencere dışında (22:30-10:40) sessiz.
- **`baslat_takip.bat` = elle tek geçiş** (kurtarma aracı); rutinde gerek yok. Sistem artık
  K48'in gerektirdiği gibi sıfır-insan-müdahale ile 25 Eylül'e kadar birikebilir.
- **Doğrulama:** 10 marker-akış birim-testi (YOK kararlılığı, mühür/tekrar-işlememe, retry
  hakkı, atlandi, SONUCLA-bir-kez) — tümü geçti; görev tetikleri PT15M/PT12H doğrulandı;
  bekçi ok-yolu smoke. İlk gerçek gün (19 Tem) ayrıca kontrol edilecek (K45 dersi).
- Eski sürekli-döngü kodu kaldırıldı (`--once/--bekle` uyumluluk no-op'u kaldı). 18 Tem akşamı
  eski-stil süreç günü bitirdi; yeni model 19 Tem 10:30'da devraldı.

**K50 — Deney verisinin haftalık otomatik commit'i (kullanıcı onayladı).** defter.csv +
paper_kupon.csv (+ günlük raporlar/HTML'ler; bahisler.csv oluşursa o da) tek kopya diskteydi
(zip yedek manuel/seyrek). `kod/veri_commit.py` + **"TJK Veri Commit"** görevi (pazartesi 22:45):
değişiklik varsa "veri: deney kaydı <tarih> (otomatik, K50)" commit'i; yoksa sessiz (idempotent —
test edildi). İlk yetişme commit'i 18 Tem: 13 dosya, 2 haftalık birikim (02fcc8e). Bozulma artık
en fazla 1 haftalık veriyi riske atar.

## 2026-07-19 — Carryover (devir) kazıyıcısı — araştırma, sisteme bağlantısız

**K51 — `kod/devir_ayikla.py`: TJK'nın tüm çok-ayaklı havuzlarında carryover (devir) olaylarını
ham veriden çıkaran YEREL script (token=0; ham JSON zaten inik, ağ/LLM çağrısı yok).** Bağlam:
Altılı kupon teorisi tartışılırken (sistemden bağımsız soru) carryover'ın beceriden bağımsız
en güçlü +EV kaldıracı olduğu ortaya çıktı (Benter 2006) — TR'de ne sıklıkla oluştuğu hiç
ölçülmemişti. Kaynak metin kalıbı: `"<TÜR>(<kombo>): Bilen çıkmamıştır, <TUTAR> TL devretmiştir."`
- **Bulunan+düzeltilen hata:** ilk regex, bahis-türü adını rakam+harf+boşluk olarak gevşek
  yakalıyordu; bir önceki tutarın virgül-sonrası kuyruğu ("60TL","90TL"...) sonraki adın başına
  sızıyordu (virgül yasak olduğundan en erken eşleşme tam sızıntı noktasında başlıyordu).
  Sonuç: 33 "Altılı" olayının **9'u aslında 7'Lİ GANYAN** idi (gevşek "6 içeriyor mu" filtresi
  yakalamıştı). Düzeltme: sızıntı `^\d+TL\s*` kalıbıyla temizlendi + Altılı filtresi TAM
  önek eşleşmesine (`6'LI GANYAN` ile başlamalı) sıkılaştırıldı. Doğru sayı: **24 Altılı devir
  olayı** (2021-2026), kombo alanları elle doğrulandı (6 at, temiz).
- **Sonuç (izinli-pist kapsamı, projenin asıl ilgi alanı):** 4.136 toplam Altılı çekilişinde
  (4.112 kazanan çıktı + 24 devretti) devir sıklığı **%0,6** — nadir ama büyüklüğü çarpıcı
  (medyan 6,16M TL, en büyüğü 24,86M TL — 01/11/2025 ANKARA). **7 olay izinli (proje-kapsamı)
  pistte:** BURSA×4, İSTANBUL×1, İZMİR×1, ANKARA×1 (2021-2026). Geri kalan 17/24 (%71)
  **K4'ün 4 şüpheli pistinde** (SANLIURFA×8, DIYARBAKIR×5+1, ELAZIG×2) — ⚠ HİPOTEZ (nedensellik
  kurulmadı, pist-bazlı devir ORANI için payda/toplam-çekiliş-sayısı hesaplanmadı; sadece HAM
  SAYI çarpıcı bir korelasyon, K4'ün şike-şüphesi gerekçesiyle örtüşüyor ama kanıt değil).
- **Sisteme bağlantı YOK:** takip/gunluk/paper/defter hiçbiri bu script'i çağırmıyor, hiçbir
  canlı davranışı etkilemiyor. Saf araştırma çıktısı: `veri/devir.csv`.
- **Açık (yapılmadı, istenirse):** carryover gününün ERTESİ (havuzun çözüldüğü) çekilişle
  eşleştirip "büyümüş havuzda gerçek ROI ne olurdu" hesabı — mevcut script sadece devir
  olaylarının kendisini sayıyor, sonraki resolve'a bağlamıyor.

## 2026-07-24 — Raporlarda tam şeffaflık: seçim + sıra + kazanan + bedel/ödül + toplam

**K55 — `kod/rapor_ortak.py` + Altılı/paper sayfaları zengin formata geçirildi (kullanıcı isteği).**
İstek: "kupona yazdığımız atların sistem tahmin sırası, kazanan atlar, kazananın kamu sırası ve
ganyan oranı, kupon bedeli ve ödülü, şehir/tarih — düzgün ve anlaşılır; altta toplam bedel ve
kazanç. Aynı düzen tüm analizlerde." Kullanıcı kararları: **3 ayrı sayfa aynı formatta** +
**geçmişin tamamı listelensin** + **sistemin mevcut hali hiç bozulmasın**.
- **Tasarım (bozmama kısıtına uygun):** `altili_kupon.csv`, `paper_kupon.csv`, `defter.csv` ve
  veri toplama akışı DEĞİŞMEDİ. Zenginleştirme HTML üretim anında `defter.csv`'den JOIN ile
  yapılıyor (defter zaten her koşunun TÜM atlarını bot1/bot2/kamu/oran/`model_rank` ile tutuyor).
  Tek yeni dosya: `veri/altili_temettu.csv` (ödül cache'i; feed'den çekilip saklanır).
- **Yeni sütunlar:** bizim seçimlerimiz + her birinin **sistem sırası**; **kazanan at** (ad+no);
  kazananın **sistem sırası**; kazananın **kamu sırası**; **ganyan oranı**; kupon bedeli; ödül; net.
  Üstte ve altta **TOPLAM blokları** (dar/orta veya strateji bazında + genel toplam).
- **Kupon bedeli gerçek tarifeyle:** 2026 birim fiyatı — İst/Ank/İzm/Ada/Bur/Koc/Ant **1,25 TL**,
  Elazığ/Urfa/Diyarbakır 1,00 TL (kaynak: TJK/Yarış Dergisi). Dar kupon 16 kombo × 1,25 = 20 TL
  (TJK asgari kupon sınırı). Önceki "72 TL" hesabı 1 TL varsayımıydı, düzeltildi.
- **Ödül dürüstlüğü korundu:** yalnız 6/6 ödeme yazılır; 5/4/3 ayak rozeti "(bilgi)" etiketiyle
  gösterilir (K52: ayrı bahis, teselli değil).
- **Eksik veri uydurulmuyor:** 21 Tem kaybı (K54 öncesi) + 20 Tem elle kurulan kuponlar defter'de
  yok → o ayaklarda sistem sırası "-" görünür (7/61 ayak).
- **İlk çıktılar:** Altılı — 13 pencere × 2 config; genel toplam bedel 1.200 TL, ödül 17.934,50 TL,
  **net +16.734,50 TL** (tek 6/6 isabetten; ⚠ varyans, K52 backtest −%32). Paper — 454 sonuçlanan
  kupon, bedel 6.810 TL, ödül 4.988,25 TL, **net −1.821,75 TL (ROI −%26,8)**.
- **Teşhis gücü kanıtlandı:** 23 Tem 6/6 kuponunda kazananların sistem sıraları 4./1./5./3./1./8. —
  orta kupon 6. ayakta **8. sıradaki** atı (oran 11,70) kapsadığı için tuttu, dar kupon kaçırdı.
- **Doğrulama:** her iki sayfa üretildi; `sonucla_paper`/`sonucla_altili` akışı çalıştı (47 + 44
  kayıt); **gerçek takip geçişi koşuldu, regresyon yok.** K50 yedeğine temettü cache'i eklendi.

## 2026-07-22 — HATA: geçici feed hatası günü kalıcı mühürlüyordu (15 koşu kayıp)

**K54 — `takip.gecis()` "YOK" mührü koşullandırıldı.** Vaka (21 Tem): 14:30 geçişi "bekleyen 15"
derken 14:45 geçişi `"izinli Ingiliz/Arap kosusu yok -> gun kapandi"` yazıp günü kalıcı mühürledi;
kalan 15 koşu (ANKARA 3-9 + KOCAELI 1-8) hiç işlenmedi, sonraki geçişler mührü görüp sessizce çıktı.
- **Kök neden:** `yerli_pistler()` ve `program_kosulari()` ağ/HTTP hatasında BOŞ LİSTE dönüyordu;
  kod bunu "bugün yarış yok" sanıp `YOK` marker'ı yazıyordu. Yani **geçici hata → kalıcı gün kaybı.**
  (PC kapalı değildi — geçişler 14:45'e kadar düzenli akıyor; tasarım kusuru.)
- **Düzeltme (iki katmanlı):** (a) her iki fonksiyon artık hata bildiriyor
  (`yerli_pistler(ymd, hata_bildir=True) -> (liste, hata)`, `program_kosulari -> (liste, hata)`);
  feed hatası varsa mühür YAZILMAZ, sonraki geçiş yeniden dener. (b) Gün içinde daha önce herhangi
  bir marker varsa (koşu görülmüş/işlenmiş) boş liste gelse bile ASLA mühürlenmez.
- **Doğrulama:** 3 senaryo testi (scratch dosyalarla) — feed hatası→mühür yok; gerçek boş gün+feed
  OK→mühür var (optimizasyon korundu); **21 Tem'in tam senaryosu (marker var + boş liste)→mühür yok.**
  Ardından gerçek geçiş koşuldu, regresyon yok. `yerli_pistler` geriye uyumlu (gunluk.py:300 etkilenmedi).
- **Kayıp telafi edilemez** (21 Tem koşuları geçti); düzeltme ileriye dönük.

## 2026-07-20 — Altılı CANLI kupon takibi (izleme/öğrenme; gerçek bahis değil)

**K53 — `kod/altili_canli.py`: canlı Altılı kupon üretimi + ayak-ayak sonuç + isabet takibi.**
Kullanıcı: "Altılı'yı gerçek bahis için KULLANMAYACAĞIM, o yüzden mutlaka denemek istiyorum —
ilk koşulardan makul süre önce kupon hazırlansın/listelensin, sonra her koşu + nihai Altılı sonucu
eklensin, başarı oranını en açık dille/görselle görelim." K48 ile tam uyumlu (para yok); K52 ile
dürüst (backtest OOS −%32, +EV yok — sayfada sabit uyarı).
- **Kullanıcı kararları:** (1) kupon genişliği: DAR (≤24 kombo) VE ORTA (≤96 kombo) İKİSİ de,
  ayrı takip. (2) Kapsam: önce sadece Altılı; 4/5/7'li sonra (aynı altyapı, program zaten
  "N'Lİ GANYAN bu koşudan başlar" ile hepsini işaretliyor → eklemek kolay).
- **Pencere tespiti (kesin, tahmin yok):** program BAHISLER_TR'de "N. 6'LI GANYAN bu koşudan
  başlar" → o koşudan 6 ardışık koşu. Günde 1-2 örtüşen Altılı (K46 keşfi) doğru yakalanıyor
  (İstanbul 19 Tem: koşu 1-6 ve 5-10).
- **Fizibilite doğrulandı:** muhtemel oran ilk koşudan saatler önce dolu → kupon baştan kurulabilir.
- **Kupon mantığı:** K52 backtest'iyle AYNI çekirdek (`altili_backtest.kupon_kur`) — banker
  (Bot2≥0,70→tek at) + spread (kümülatif 0,75) + bütçe tavanı (kombo>max→en belirsiz ayaktan buda).
  Ayaklar hem İngiliz hem Arap (K46 sayesinde puanlanıyor); bir ayak kapsam dışıysa o pencere atlanır.
- **Ödeme dürüstlüğü (K52):** 5/4/3'lü AYRI bahisler (teselli değil) → yalnız 6/6 "tam isabet"
  kazanç; 5/4/3 sondan-ayak isabeti sadece BİLGİ olarak gösterilir (öğrenme, para değeri yok).
- **Otomasyon:** `takip.py`'ye iki try-korumalı hook (paper pattern'i — Altılı hatası takibi ASLA
  bozmaz): her geçişte `kupon_zamani_kur` (her Altılı ilk koşusuna ≤30dk kala, bir kez kurar) +
  gün sonu `sonucla_altili`. **Ayrı arayüz:** `veri/altili_kupon.csv` + `raporlar/altili.html`
  + çift-tık `altili_goster.bat`. defter/paper/K42'ye DOKUNMAZ.
- **Görsel (kullanıcı "en açık/net"):** üstte DAR/ORTA ayrı ÖZET (tamamlanan Altılı, tam-isabet %,
  sondan-ayak isabet dağılımı çubuğu); altında her Altılı kartı (6 ayak, seçilen atlar banker-vurgulu,
  koşu bitince yeşil TUTTU / kırmızı kaçtı / gri bekliyor, isabet rozeti).
- **Doğrulama:** çekirdek scratch'te uçtan uca test (kupon kur→sonucla→HTML, 24 ayak); hook güvenlik
  testi (geçmiş Altılı'ya kupon KURMAZ, 0 döner); takip regresyonsuz; K50 veri_commit Altılı'yı da
  yedekliyor. İlk gerçek kayıt 20 Tem BURSA (2 Altılı × 2 config; ikisi de isabetsiz — K52 beklentisi).

## 2026-07-19 — Altılı kupon backtest'i (kullanıcı isteği) — NEGATİF, teselli-tuzağı atlatıldı

**K52 — ALTILI "en efektif kupon" backtest'i: banker/spread + sondan-ağırlık + bütçe-optimize
ile bile +EV YOK. Kritik: pozitif GÖRÜNEN sonuç YANLIŞ ödeme varsayımından geliyordu, doğrulanıp
elendi.** Kullanıcı "her gün Altılı da test edelim, en efektifi kursun, geniş/pahalı yapmasın"
dedi. K23'ten farkı (yeni test, tekrar değil): (a) K46 Arap modeli → ayakların %46'sı artık
puanlanıyor (K23'te dışlanıyordu), (b) banker/spread + kademeli ödeme + günde-2-pencere (K23 sadece
top-k spread + tam-isabet). Backtest zinciri (hepsi offline, canlıya/paper'a/K42'ye DOKUNMAZ):
- `kod/altili_tam.py`: 4 ödeme kademesini (6/5/4/3, normal+devir) çıkarır. Pencere↔kademe eşlemesi
  metin önekine değil KOMBO ALT-KÜME eşleşmesine dayanır (önek tutarsız). Günde 2 örtüşen pencere
  (1-6 ve 4-9. koşu) doğrulandı. 6.747 olay.
- `kod/altili_olasilik.py`: TÜM ayakların (İngiliz+Arap) walk-forward Bot2'si (α İng +0,191 /
  Arap +0,217 — üretimle birebir). 24.822 koşu puanlandı; ayak kapsamı %54 İng + %46 Arap + %0 dışı.
- `kod/altili_backtest.py`: banker (güven≥eşik→tek at) + spread (kümülatif kapsam) + bütçe tavanı
  (kombo>max→en belirsiz ayaktan buda) + kademeli ödeme + bütçe/eşik taraması.
- **PARSER GÜVENLİĞİ:** ilk `devir_ayikla` (K51) regex'i tutar-kuyruğu sızıntısıyla 33 Altılı'nın
  9'unu 7'Lİ sanmıştı → yakalandı/düzeltildi (24 doğru). Pencere-dedup: aynı 6 koşu bazen 2 kombo
  metniyle → race_kod bazlı dedup.
- **TESELLİ TUZAĞI (talimatname m.2/m.4 — olağanüstü iddiaya olağanüstü kanıt):** ilk tablo OOS
  (2025-26) +%21…+%68 (hepsi pozitif!) verdi — 9 negatif testlik sistemde ALARM. İki senaryo A/B:
  - A (kademeli AÇIK = 6 tutmazsa 5/4/3 teselli sayılır): OOS +%45,4, bootstrap %95 GA
    [+21,7%, +72,1%] POZİTİF.
  - B (kademeli KAPALI = sadece 6 öder): OOS −%31,7, GA [−51,7%, −8,3%] NEGATİF.
  - **Tüm sonuç "TJK Altılı'da teselli var mı"ya bağlıydı.** Ham veriden KESİN çözüldü: 2.497
    vakanın 27'sinde 5'li kombosu 6'lının son-5'inden BAĞIMSIZ (farklı at/pencere) — teselli olsa
    5'li HER ZAMAN 6'lının son-5'i olurdu. + web: "5'li ganyan AYRI kupon". **SONUÇ: 5'li/4'lü/3'lü
    BAĞIMSIZ bahisler, 6'lının kademeli tesellisi DEĞİL → doğru senaryo B → NEGATİF.**
- **"6'sız ROI" tanığı:** her konfigürasyonda 6-tutturma jackpotları çıkarılınca ROI negatif
  (A'da bile −%7…−%37) → teselli/küçük ekonomisi sürekli kayıp; A'nın pozitifliği tümüyle
  yanlış-sayılan teselliden.
- **NİHAİ VERDICT: Altılı da dövülemiyor (10. bağımsız negatif).** Doğru ödeme yapısıyla OOS −%32,
  tüm dönem −%60…−%76. Banker/spread/bütçe-optimizasyonu kaybı yavaşlatır ama +EV üretmez. K23
  doğrulandı ve GÜÇLENDİRİLDİ (Arap kapsamı + doğru ödeme + kupon-kurma zanaatıyla). Engel yine
  yapısal: verimli piyasa + yüksek kesinti. Canlıya hiçbir şey bağlanmadı.
- **⚠ AÇIK TEYİT (kullanıcıdan):** teselli-yok sonucu ham-veri kanıtına dayanıyor (27/2497 bağımsız
  pencere) ama TJK kuralı birincil kaynaktan (site erişilemedi) teyit edilmedi. Kullanıcı TJK'yı
  biliyor → teselli GERÇEKTEN yoksa verdict kesin; VARSA senaryo A yeniden açılır (o zaman jackpot-
  varyansı + price-impact ayrıca test edilmeli). **Karar bu teyide kadar: Altılı +EV değil.**

## 2026-07-17 — Gerçek bahis yok: K37/K41 askıda, amaç daraltıldı

**K48 — Kullanıcı beyanı (2026-07-17): GERÇEK BAHİS OYNAMIYOR.** 14 günde 0 kayıtlı kupon
(`bahisler.csv` hiç oluşmadı) sorgulandı; cevap net: oynamıyor.
- **Değerlendirme (dürüst):** Bu, projenin ölçülebilir en iyi finansal çıktısı. Sistem oyunun
  beklenen maliyetini 9 testte kesinleştirdi (−%25,5 İng / −%30,6 Arap kesinti); oynamamak =
  o maliyeti realize etmemek. "Kazandırdı" değil, "bilerek kaybettirmedi".
- **K37/K41 ASKIDA (kaldırılmadı):** bahis/bahis-sonuc komutları, tavan uyarıları, ön-taahhütlü
  değerlendirme kuralı ve `bahis_gir.bat` yerinde duruyor. İlk gerçek kupon kaydıyla çerçeve
  kendiliğinden yeniden aktifleşir (n≥100/90-gün sayacı o günden başlar). Yeniden başlama
  koşulu hakkında dürüst not: 9 test "+EV yok" diyor — veri değişmeden gerçek paraya dönüş
  için sistemden gerekçe ÇIKMAYACAK.
- **Sistemin resmi amacı daraltıldı:** (1) K42 paper testini 25 Eylül'e kadar tamamlamak
  (kalibrasyon + plase + CANLI verdiktleri), (2) öğrenme/izleme — kullanıcının kişisel takibi.
  +EV arayışı kapalı.
- **KARAR NOKTASI TAKVİME BAĞLANDI: 25 Eylül 2026 (W12 sonu).** Paper final raporuyla birlikte
  "sistem hangi modda devam etsin" kararı: (a) günlük izleme sürsün / (b) istek-üzerine analiz
  moduna insin (günlük takip kapalı, araçlar duruyor) / (c) arşivlensin. Ön-taahhüt kültürü:
  karar tarihi şimdi sabitlendi, tartışma veri geldiğinde.

## 2026-07-09 — Otomasyon doğrulaması + bekçi

**K47 — K43/K45 düzeltmesi DOĞRULANDI + kendi kendini denetleyen bekçi kuruldu.**
- **Doğrulama (kullanıcı istedi):** "TJK Takip" görevi pil düzeltmesinden beri 3 gün üst üste
  tam 10:30'da çalıştı (LastRunTime 09.07 10:30:01; 7/8/9 Tem rapor dosyaları + paper kuponları:
  37/19/31). 6 Tem tek kayıp gün olarak kaldı.
- **Bekçi:** insan-fark-etmesine dayanan son halka da kaldırıldı — `kod/bekci.py` + "TJK Bekci"
  görevi (13:30, pil-kısıtsız): takip o gün başlamadıysa (kalp atışı `veri/takip_son.txt`,
  takip.main yazar) EKRANDA uyarı penceresi açar. Yarış olmayan gün sessiz (takip yine açılıp
  kalp atışı yazar). Kurulum-sonrası-doğrulama dersi (K45) gereği: bekçinin İLK gerçek tetiği
  (10 Tem 13:30) ayrıca kontrol edilecek.
- **Not:** 9 Tem koşuları tek-model (İngiliz) kodla izlendi — K46 aynı akşam 20:38'de
  commit'lendi; ilk çift-modelli gün 10 Tem.

## 2026-07-24 — K56: Bekleyen işler defteri + v2 Altılı kararı

**K56 — Ertelenen işler için ayrı sayfa (`BEKLEYENLER.md`) + v2 Altılı budaması BACKTEST'e ertelendi.**
- **Sayfa:** "sonra yapalım/deneyelim" denen işler KARARLAR'ın tarihli satırlarına dağılıp
  unutuluyordu → `BEKLEYENLER.md` tek bakış noktası (kural: iş ertelenince yazılır,
  yapılınca/düşünce damgalanır, silinmez). K6 gereği proje kaydı dosya tabanlı; bu da öyle.
- **v2 Altılı budama kararı:** Mevcut budama bütçe aşımında EN SIKIŞIK ayaktan atıyor; doğrusu
  tersi (sıkışık ayağı koru, baskın ayaktan buda). Somut: 23.07 Ankara 1. Altılı'da YURİBOYKA
  budandı → 5/6, ~19.167 TL kaçtı. **Karar: canlı paralel v2 sistemi KURULMAYACAK** —
  Altılı 6/6 varyansı canlı kıyası ölçülemez kılıyor. Kanıt: 13 olayda (24 sonuçlanan kupon)
  net +16.344 TL / +%1028 ROI **ama tamamı tek 6/6'dan** (23.07 Ankara 2.); o hit olmasa
  −1.590 TL / −%100 → n=1, istatistiksel güç yok. **Doğru sınama = K52-tarzı eşleşmeli
  backtest** (arşiv), robust üstünlük çıkarsa konuşulur. BEKLEYENLER.md #1'e kaydedildi.

## 2026-07-24 — K57: Orta genisletilmedi (backtest) + genis gozlem akisi eklendi

**K57 — "orta'yi genisletmeli miyiz?" backtest'le olculdu; orta AYNEN kaldi, v2 budama REDDEDILDI,
kullanici istegiyle AYRI 'genis' (288) gozlem akisi eklendi.**
- **Arac:** `kod/altili_kap_test.py` (yeni, OFFLINE/salt-okunur; canliya/takip/paper/K52'ye dokunmaz).
  1455 OOS Altili olayinda (2025-26) kap boyutu (96/144/192/240/288/384) + budama (v1/v2) taramasi,
  olay-bazli bootstrap %95 GA ile.
- **Bulgu 1 — genisletme kazanc VERMIYOR:** durust zeminde (sadece 6/6 oder) ROI orta(96) -%19,4;
  288 -%31,7; 384 -%44,0 -> kap buyudukce zarar buyuyor. Iyimser zeminde (teselli ACIK, DOGRULANMAMIS
  varsayim) 144 daha yuksek puan verir ama genis(384) eksi orta(96) fark GA'si [-49,7 , +11,0] =
  SIFIRI ICERIR -> istatistiksel fark yok. **Karar: orta 96 AYNEN kalir.**
- **Bulgu 2 — K56 v2 budama (sikisik ayagi koru) DAHA KOTU:** orta'da ROI +%44,7 -> +%10,9'a duser,
  6/6 sayisi 66 -> 47. YURIBOYKA vakasina bakip degistirmemek dogruymus (hindsight tuzagi). **v2 REDDEDILDI.**
  -> K56'daki acik "v2 budama backtest'e ertelendi" maddesi KAPANDI (negatif).
- **Kullanici karari:** genisletme kar getirmese de AYRI 'genis' kupon gozlem akisi istendi (sistem
  bahis degil, deney — mesru). `altili_canli.KONFIG` -> {dar:24, orta:96, genis:288}. Makine konfig-
  bagimsiz oldugu icin tek satir + iki metin degisti; **dar/orta bit-bit ayni, mevcut deney bozulmadi.**
  genis kendi config satirlarini yazar, HTML'de ucuncu blok. **Ileri-yonlu:** genis, bir sonraki
  kupon-penceresinden itibaren birikir (bugun kurulmus dar/orta kuponlarina geriye donuk eklenmez).
- **Etiket dururken:** genis bir IYILESTIRME DEGIL; -EV oldugu backtest'te olculu. Kod/HTML metinleri
  bunu acikca yaziyor ki ileride "genis kar ediyor" yanilgisina dusulmesin (bkz. +%1028 ROI tuzagi, K56).
- **Dogrulama:** KONFIG=3 config; html_yaz bos genis blogunu cokmeden basti (60727 char).

## 2026-07-24 — K58: Altili sayfasi gorunum zenginlestirmesi

**K58 — altili.html'e (a) secimde KAMU sirasi, (b) her ayagin altinda koşunun TUM sistem
siralamasi eklendi. Salt gorunum; veri akisina/altili_kupon.csv'ye DOKUNMAZ.**
- **(a) Secim hucresi:** "at no (sistem sirasi)" -> "at no (sistem sirasi / kamu sirasi)".
  Ornek: 1 (2. / 3.) = sistem 2., kamu 3. at_bilgi zaten kamu_sira donuyordu; tek satir.
- **(b) Tum siralama satiri:** her ayagin ana satirinin ALTINDA ayri satir; o kosudaki BUTUN
  atlar sistem sirasina gore. Bizim sectigimiz KALIN, kazanan YESIL kutu + tik. `_tum_siralama_html`
  defter.csv'den (kosu_atlari) uretir; defter kaydi yoksa (21 Tem kayip / 20 Tem elle) acikca soyler.
- **Kullanici gerekcesi:** "en kolay anlayabilecegim, yormayacak sekilde" -> iki gorsel ipucu ile
  sinirli (kalin + yesil), lejant satir icinde; ekstra sutun yerine alt-satir (genis sahada okunakli).
- **Genis (K57):** ayni sayfada otomatik ucuncu blok; ileri-yonlu (gecmise backfill YOK, hindsight).
- **Dogrulama:** html_yaz cokmeden uretti (124268 char); 278 secim hucresi sistem/kamu formatinda,
  146 ayakta tum-siralama satiri, kazanan yesil kutulari basildi.

## 2026-07-24 — K59: Oran gecmisi kaydi (ileri-yonlu; kayma olcumu icin)

**K59 — `kod/oran_log.py` (yeni): gun-ici canli oran gecmisini biriktirir. SISTEME DOKUNMAZ —
kupon kurmaz, model calistirmaz, mevcut hicbir dosyayi degistirmez; kupon zamanlamasi 30 dk AYNI.**
- **Neden:** Asil kuponlar 30 dk kala kuruluyor (degismedi). Oranlar posta anina kadar kayiyor
  (23.07 Ankara-2: 6 kazanandan 3'u kaymis, ama kayma o vakada LEHIMIZE calisti). "30 yerine
  15/5 dk kala kursaydik degisir miydi" backtest'le OLCULEMEZ (arsivde gun-ici oran serisi yok).
  Bu modul o seriyi ILERIYE donuk biriktirir -> karar birkac ay sonra GERCEK veriyle verilir.
- **Ne yapar:** takip her geciste (try-korumali) cagirir; postaya <=45 dk kalan + baslamamis her
  Altili ayagi icin her atin canli GANYAN + AGF1'ini zaman damgasi + dk_kala ile
  `veri/altili_oran_log.csv`'ye EKLER. (race_kod,no,kayit_ts) tekrari silinir.
  **Ayni-gun duzeltme (a):** cikan (KOSMAZ) atlar ATILMAZ -> `kosmaz` bayragiyla loglanir; cikma da
  bir piyasa olayi (havuz dagilir, oranlar ziplar) -> kayma calismasi icin yakalanmasi gerek. Bu
  ileri-yonlu veride "sonra geri alinamaz" oldugu icin simdi eklendi.
- **Neden guvenli:** yeni modul + kendi log dosyasi + takip'e try-korumali TEK cagri. Hata firlatmaz;
  altili/paper hook'lariyla ayni izolasyon. Mevcut kupon/model/defter akisi bit-bit ayni.
- **Dogrulama:** sentetik program testi (sahte getjson, scratch log) -> 45dk penceresi dogru
  (ayak1@20dk,ayak2@40dk loglandi; ayak3@70dk haric), KOSMAZ atlandi, GANYAN/AGF1 dogru parse.
  py_compile + ast.parse takip.py/oran_log.py OK. veri_commit.py'ye log eklendi (K50 yedegi).
- **ACIK IS (BEKLEYENLER):** birkac ay veri birikince offline "kupon zamani" analizi — 30 vs 15/5 dk
  secim/isabet farki. TETIK: yeterli oran_log verisi (>= birkac hafta Altili gunu).

## 2026-07-25 — K60: Altili kupon Telegram bildirimi (AT'ye ozel bot)

**K60 — Altili kuponu kurulunca (30 dk kala) Telegram'dan NUMARA + ISIMLE bildirim. AT'ye OZEL bot
(kripto'dan AYRI, kullanici istegi).**
- **Yeni:** `kod/telegram_at.py` — urllib ile sendMessage (yeni bagimlilik yok). Token+chat_id
  `kod/telegram_config.json`'da (GIT DISI; .gitignore). Config yoksa gonder() SESSIZCE no-op ->
  bot kurulmadan da kod guvenli, hicbir sey bozulmaz.
- **altili_canli:** `bildir_kupon(pist,tarih,seq,o)` uc config'i (dar/orta/genis) numara+isimle,
  ayak-ayak, banker isaretli, bedelle mesajlar; `kupon_zamani_kur` yeni kupon kurunca TRY-KORUMALI
  cagirir (bildirim hatasi kupon kurmayi/takibi ASLA bozmaz). Isimler program JSON'dan (atlar/AD).
- **Dogrulama:** gercek kupon (23.07 ANKARA 2.) ile mesaj kuru uretildi (gondermeden) -> dar+orta
  ayak-ayak numara+isim dogru, banker isaretli. py_compile OK. Token gelince --kur ile chat_id
  bulunup config yazilacak + test mesaji.
- **Kurulum (kullanici):** @BotFather -> /newbot -> token; bota mesaj yaz; `telegram_at.py --kur <token>`
  chat_id'yi bulur, config yazar, test atar.

## 2026-07-25 — K61: Altili SONUC Telegram bildirimi

**K61 — Bir Altili'nin 6 ayagi da tamamlaninca Telegram'dan SONUC bildirimi (bir kez).**
- **altili_canli.bildir_sonuc(tarih,pist,seq):** kazananlar (numara+isim) + her config'in isabeti
  (6/6 / son-N / tutmadi) + bedel/odul/net + RESMI temettu (veya devir). `telegram_at` config yoksa
  sessizce gecer.
- **Tetik:** `sonucla_altili` bir geciste acik ayagi olan gruplari (aday_gruplar) not eder; gecis
  sonunda 6 ayagi da tamamlanan gruplar icin bir kez `bildir_sonuc` cagirir. IDEMPOTENT (sonraki
  geciste o grubun acik ayagi yok -> tekrar bildirmez). TRY-KORUMALI -> bildirim hatasi sonuclama/
  takibi ASLA bozmaz.
- **Zarar yok:** kupon-kurulum bildirimiyle (K60) ayni izole desen; sonuclama/defter/temettu akisi
  bit-bit ayni. Config yoksa hicbir mesaj gitmez.
- **Dogrulama:** gercek veri (23.07 ANKARA 2., orta 6/6) ile mesaj kuru uretildi (gondermeden) ->
  kazananlar+isim, DAR "son 5 ayak", ORTA "6/6 TUTTU" net +17.844,50, resmi temettu 17.934,50 dogru.
  py_compile OK.

## 2026-07-25 — K62: 'genis900' config (kullanici istegi, gozlem akisi)

**K62 — Dorduncu Altili config 'genis900' (kapsam 0.95, <=900 kombo ~ 900-1125 TL). Kullanici
karari: -EV oldugunu bilerek, "aklimiza geleni test edelim, paper zarari yok" ilkesiyle.**
- **Onaylanmadan once OLCULDU (backtest):** 1455 OOS'ta 900-kombo dürüst zemin (sadece 6/6) ROI
  **-%41..-%44**, bootstrap GA [-57,-24] -> sifiri NET disliyor, kesin zarar. Iyimser (teselli)
  ölcüde bile genis kötü (288'de +%45 -> 900'de +%8). Test edilen EN KOTU olcek. Kullaniciya
  sunuldu; kullanici yine de gozlem akisi olarak istedi -> eklendi (talimatname: tekrar onaylandi).
- **Tasarim:** KONFIG artik config -> (kapsam_esik, max_kombo). genis900 YUKSEK kapsam (0.95) ki
  derin (5./6. sira) kazananlara ulasabilsin (0.75 onlara varmadan doluyor). dar/orta/genis 0.75'te
  BIT-BIT AYNI kaldi. Telegram (K60/K61) + sonuc listesi + HTML KONFIG'i gezdigi icin genis900'u
  OTOMATIK alir (ek kod yok).
- **ONEMLI BULGU:** genis900 BILE Bursa 24.07/2. Altili'yi (6/1/5/3/3/8, ~57k) tutturmuyor -> 729
  kombo/911 TL, 3/6. Cunku 0.95 kapsam her ayakta 5-7 at ister, carpim 900'u asar, butce budamasi
  onu 900'e kiskarken TAM DA derin kazananlari atar. "900 kombo yeterdi" rakami ayaklari kazananin
  yerine gore dagitan HINDSIGHT-optimal kupondu; kural-tabanli hicbir kupon 900 tavanda 6 derin
  kazanani ayni anda kapsayamaz (1x6x5x2x5x3=900 zaten tam sinir). "Daha cok kombo cozmez" tekrar dogrulandi.
- **Dogrulama:** KONFIG 4 config; kupon_kur genis900 ->729 kombo; HTML 4 config cokmeden basti
  (124767 char); bildir_kupon/bildir_sonuc KONFIG geziyor (genis900 otomatik). Ileri-yonlu.

## 2026-07-25 — K63: Altili pencere tespiti — tek-Altili formati (sessiz kayip fix)

**K63 — altili_pencereleri iki BAHISLER formatini da taniyor. ONCEDEN tek-Altili gunlerinde HIC
kupon kurulmuyordu (sessiz kayip).**
- **Kok neden:** tespit yalniz "N. 6'LI GANYAN bu kosudan baslar" desenini ariyordu (cok-Altili gunu).
  Tek-Altili gunlerinde TJK "6'LI GANYAN, 2. CIFTE bu kosudan baslar" yaziyor -> "baslar" CIFTE'ye bagli,
  Altili'ya degil -> desen eslesmiyor -> o gun dar/orta/genis/genis900 HICBIRI kurulmuyor. 25 Tem'de
  ANKARA(15:00) ve IZMIR(18:00) Altililari boyle kaciriliyordu.
- **Fix:** Altili baslangici = BAHISLER'de "6'LI GANYAN" GECEN kosu (bu ifade yalniz baslangic kosusunda
  gecer; 24 Tem cok + 25 Tem tek gunlerinde dogrulandi). seq: acik "N." varsa o, yoksa sirayla.
- **Regresyon KANITI:** 6 gecmis gun (20-24 Tem, kupon kurulmustu) eski==yeni BIREBIR ayni pencereler;
  25 Tem eski=[] iken yeni ANKARA(1,15:00)+IZMIR(1,18:00) yakaliyor. py_compile OK.
- **Etki:** ileri-yonlu. Bu duzeltme olmasa genis900 (ve tum config) bugun de kurulamazdi -> soru
  "900 bugun calisir mi" bu fix'e bagliydi.

## 2026-07-25 — K64: Basabas (dead heat) sonuclama fix

**K64 — sonucla_altili basabasi (ayni kosuda >1 at SONUC=1) DOGRU isliyor. Onceden tek kazanan
tutuyordu -> basabas ayaklar yanlis "kacti" sayiliyordu.**
- **Kok neden:** `kaz[rk] = NO` her SONUC=1 atinda ustune yaziyor -> yalniz SONUNCU kazanan kaliyordu;
  tuttu = (o tek at secimde mi). Basabasta (25 Tem IZMIR ayak5: #1 & #4 birlikte 1.) bizim tuttugumuz
  #1 saklanmadi, #4 saklandi, tuttu=0 yazildi -> IZMIR 5/6 iken 4/6 gorundu (Telegram/sayfa yanlis).
- **Fix:** `kazananlar_kumesi(o)` race_kod -> {kazanan NO'lari}; tuttu = (secim ∩ kazananlar bos degil)
  -> HERHANGI bir basabas kazanani yeter. kazanan sutunu tek int kalir (uyum): tuttuysak tuttugumuz,
  yoksa ilk kazanan. `yeniden_sonucla()` (+ CLI --duzelt): tum sonuclanmis ayaklari feed'den yeniden
  hesaplar (geriye duzeltme).
- **Etki:** --duzelt -> SADECE 4 satir degisti (25 Tem IZMIR ayak5, dort boy; tuttu 0->1). Gecmiste
  baska basabas yok (23.07 Ankara 6/6 dahil eski kayitlar ETKILENMEDI). IZMIR artik dogru: 5/6, kademe 5.
- **Dogrulama:** py_compile OK; duzeltme ciktisi 4 satir; Ankara 2/6 degismedi, IZMIR 5/6'ya duzeldi.
- **NOT:** IZMIR sonuc Telegram'i (K61) settle aninda YANLIS 4/6 gonderdi (kayit duzeldi ama o mesaj gecti).

## 2026-07-26 — K65: Butce DAGITIMI backtesti — "her ayakta esit at" gozlemi dogru, ama duzeltmek PAHALI

**K65 — Acgozlu (isabet-maksimize) dagitici kuponun SEKLINI istenen hale getiriyor ama PARAYI
kotulestiriyor. Canli dagitim (v1) AYNEN KALDI. `kod/altili_dagitim_test.py` (OFFLINE, salt-okunur).**
- **Kullanici gozlemi (dogrulandi):** "Altili normalde en guvendigin ayakta TEK at, guvenmedigin
  ayakta GENIS kurulur; bizde her ayakta ayni sayida at var." Canli olcum: `orta`da 108 ayagin 80'i
  tam 2 at (%74); `genis900`de HIC 2 atli ayak yok (20x3, 8x4). Tek-atli ayagi olan kupon: %5,9.
- **Koslar tekduze DEGIL, duzlestirmeyi BIZ yapiyoruz:** 78 gercek ayakta %75 kapsam talebi 1-9 at
  arasi (ort 4,21), bot2 favori gucu 0,156-0,768. Bu [1..9] talep kuponda [1,75..2,54]'e cokuyor.
  **Uc sebep:** (1) banker esigi 0.70 pratikte ulasilamaz (78 ayagin 3'u gecti), (2) kapsam esigi her
  ayakta AYNI -> esit kapsam esitleyicidir, (3) **budayici hep en kalabalik ayaktan keser = aktif
  duzlestirici (asil suclu).**
- **Test edilen (yeni):** `acgozlu` dagitici — kapsam esigi YOK, budama YOK; her ayakta 1 atla basla,
  butce dolana dek en iyi kazanc/bedel oranli ati ekle (max PI(P_i) s.t. PI(n_i)<=C; loglarda acgozlu
  sirt cantasi: kazanc=log(1+p/P_i), bedel=log((k+1)/k)). Kural yazmadan kaos ayagina cok, net ayaga
  tek at koyar. 1455 OOS olay (2025-26), butceler 24/96/288/900, bootstrap %95 GA, esli fark.
- **SEKIL: tam istenen hale geldi.** orta'da yayilim (en genis-en dar ayak) 1,06 -> 4,10; tek-atli
  ayagi olan kupon %5,9 -> %98,7. 288'de %91,2; 900'de %74,0. Yani mekanik CALISIYOR.
- **ISABET de arti:** 6/6 sayisi 24'te 19->34, 288'de 100->118, 900'de 185->225 (%+22). Acgozlu
  gercekten isabet olasiligini maksimize ediyor — matematik dogru calisiyor.
- **AMA PARA EKSI (asil bulgu):** ROI(6) (durust zemin) HER butcede kotulesti — 24: -24,4->-46,7;
  **96: -19,4->-60,4**; 288: -31,7->-54,9; 900: -41,2->-55,0. Esli fark GA'si 96 ve 288'de **sifir
  DISINDA** (gercek fark, sans degil).
- **KOK NEDEN — isabet ve kazanc TERS ceker (pari-mutuel):** acgozlu guvendigi ayaga tek at koyar =
  genelde KAMU FAVORISI = en kalabalik havuz. Tutturdugunda temettu kucuk. Ort. 6/6 temettusu 96
  butcesinde v1=1.656 TL vs acgozlu=798 TL (**yarisi**, ayni sayida isabetle: 66 vs 67). En buyuk
  yakalanan: v1=15.056 vs acgozlu=4.515; 900'de v1=47.383 vs acgozlu=22.374. **Acgozlu buyuk odemeleri
  sistematik olarak KACIRIYOR** cunku odeyen kombinasyonlar tam da onun "verimsiz" diye attigi surpriz
  atlari icerir.
- **KARAR:** canli dagitim (v1) DEGISMEDI. Kullanicinin teshisi DOGRUYDU (sekil gercekten tekduze,
  sebebi de bulundu), ama onerilen yon parayi kotulestiriyor. **v1'in "duzlugu" kazara koruyucu:**
  tek at atmayi reddederek her ayakta surpriz kapsamasini koruyor. (Kazara — tasarim degil; not.)
- **NOT (acik kapi):** Bu test isabet-maksimizasyonunu curuttu, "duz en iyisidir"i KANITLAMADI. Test
  EDILMEYEN aile: **EV-maksimize** dagitim (bizim bot2 ile kamu AGF'sinin AYRISTIGI ayaga genislik ver
  — kenar kalabalikla anlasmaktan degil ayrilmaktan gelir). K1 (etkin pazar) + 9 basarisiz kenar testi
  yuzunden beklenti DUSUK; BEKLEYENLER #7'ye yazildi.
- **Dogrulama:** py_compile OK; canli hicbir dosya degismedi (yalniz yeni test dosyasi + belge).

## 2026-07-26 — K66: acgozlu900 canliya GOZLEM akisi olarak eklendi (5. config)

**K66 — K65'te reddedilen acgozlu dagitici, kullanici karariyla 900 butcesinde CANLI gozlem akisi
olarak eklendi. Mevcut dort config AYNEN duruyor; hicbirinin mantigi degismedi.**
- **Kullanici gerekcesi (2026-07-26):** "benim icin en onemlisi en genis kupon; mevcut en genis de
  dursun, bunu da adinda belirterek kur." Bilinen -EV; K62'deki (genis900) ayni cerceve: iyilestirme
  degil, GOZLEM. Kagit sistemi, gercek para yok.
- **Neden 96 degil 900 (ilk oneri 96'ydi, kullanici 900 dedi — ve hakli):** K65 backtest'inde iki
  dagitim EN AZ 900'de ayristi. Durust zemin farki -13,4 puan ama %95 GA **[-32,2, +2,4] SIFIRI
  ICERIYOR** = 900'de soru istatistiksel olarak KAPANMADI (96'da [-76,8,-9,9] ile kapanmisti).
  Isabet farki da orada en buyuk (185 -> 225). Yani canli gozlemin bilgi degeri en yuksek oldugu
  butce 900. Ayrica genis900 ile AYNI butce -> kontrollu A/B (ayni gun/kosu/para, tek fark dagitim).
- **Yapilan (uc dosya):**
  1. `altili_backtest.py`: `kupon_kur_acgozlu(ayak_atlari, max_kombo)` eklendi (SALT EKLEME; mevcut
     `kupon_kur` ve K52 davranisi degismedi). Dagiticinin TEK KAYNAGI burasi.
  2. `altili_canli.py`: KONFIG degeri 2'li -> **3'lu** ((kapsam, max_kombo, **dagitim**)); yeni
     `"acgozlu900": (0.95, 900, "acgozlu")` (kapsam alani acgozlu'de KULLANILMAZ). `kupon_hazirla`
     dagitim'a gore secim yapiyor. **Diger tum tuketiciler (HTML toplam_blok, bildir_kupon,
     bildir_sonuc, sonucla_altili) yalnizca KONFIG ANAHTARLARINI geziyor -> hicbiri degismedi.**
  3. `altili_dagitim_test.py`: yerel kopya SILINDI, altili_backtest'ten import ediyor (test ile canli
     birbirinden KAYMASIN).
- **Dogrulama:** py_compile 3 dosya OK. Gercek arsiv verisiyle 900 butcesinde yan yana:
  genis900 = **[3,3,3,3,3,3] her seferinde** (kullanicinin sikayet ettigi tekduzelik birebir);
  acgozlu900 = [7,3,5,1,1,8] / [7,1,3,2,4,5] / [10,8,3,3,1,1] (banker + genis kaos ayagi).
  `--html` yeniden uretildi: 217.977 char, ACGOZLU900 blogu sayfada goruluyor (henuz 0 kupon).
- **ILERI-YONLU:** bugunku (26 Tem) kuponlar YENIDEN KURULMADI (kosular kostu -> hindsight olurdu).
  Ilk acgozlu900 kuponu bir sonraki kurulumda cikacak. Gecmis kayitlar ETKILENMEDI.
- **Beklenti (dururst kayit):** backtest'e gore bu akis genis900'den DAHA COK 6/6 tutturacak ama
  DAHA AZ para kazandiracak (ort. temettu 3.489 -> 2.469 TL; en buyuk yakalanan 47.383 -> 22.374).
  Canli n cok kucuk (~yilda 100 olay) -> canli akis backtest'i CURUTEMEZ, sadece gorunur kilar.
- **Yan etki:** kagit gideri Altili basina +1.125 TL/gun; altili.html GENEL TOPLAM eksisi hizlanir.

## 2026-07-30 — K67: "Kamu botu hic olmasaydi?" — Bot1-tek Altili backtesti

**K67 — Bot1 (oran-kor) tek basina Bot2'yi GECMIYOR; ama "kalabaliktan ayrilmak buyuk odemeleri
aciyor" tezi YAPISAL olarak DOGRULANDI. Canliya hicbir sey eklenmedi. `kod/altili_bot1_test.py`
(OFFLINE; yeni dosya veri/altili_olasilik_bot1.csv, mevcut altili_olasilik.csv AYNEN kaldi).**
- **Soruyu doguran olcum:** Bot2 pratikte KAMUNUN KENDISI — 24.822 kosuda Bot2 favorisi = kamu
  favorisi %89,9; sira korelasyonu 0,977; favori kazanma orani kamu %35,5 vs Bot2 %35,7 (fark
  ~0,2 puan). Yani bugune kadarki HER kupon ozunde kalabaligin kuponu.
- **Bot1 gercekten ayri:** Bot1 favorisi = kamu favorisi yalnizca %47,3. Bedeli var: Bot1 favorisi
  kazanma orani %29,1 (Bot2 %35,7) -> kamuyu atmak isabetten OLUYOR.
- **Onceden yazilan beklenti AYNEN cikti:** Bot1 daha AZ tutturur, daha COK oder. 900 butce/acgozlu:
  isabet 225 -> 123 (yariya), ort. temettu 2.469 -> 10.248 TL (4 kat).
- **8 hucre tarandi** (2 dagitim x 4 butce). Yedisi negatif. TEK pozitif: bot1+acgozlu+900 =
  **ROI +%2,1** — ama %95 GA **[-64,5, +105,8]**, esli fark GA'si **[-8,7, +167,8] SIFIRI ICERIYOR**.
  8 hucrede 1 pozitif = gurultuden beklenecek sayi (coklu kiyas uyarisi).
- **YOGUNLASMA TESTI (kritik):** o +%2,1'in kaynagi TEK isabet — 539.029 TL. Cikarinca **-%41,6**.
  Toplam getirinin %43'u tek isabetten, %63'u en buyuk uc isabetten. Medyan temettu ise sadece
  2.056 TL. Yani siradan isabetler masrafi KARSILAMIYOR; her sey kuyruga bagli.
- **AMA YAPISAL BULGU (sans degil):** 900/acgozlu'de **Bot2'nin 225 isabetinde en buyuk odeme
  22.374 TL; 50 binin ustu SIFIR.** Bot1 ise 123 isabette 100 binin ustune **UC KEZ** cikti
  (en buyuk 539.029). Bot2 buyuk temettu bolgesine hic girmiyor — cunku temettu tam da kalabalik
  YANILDIGINDA buyur ve Bot2 kalabaligin ta kendisi. **Kullanicinin "ayri dusmek oduyor" sezgisi
  mekanizma olarak DOGRU.**
- **KARAR:** canliya Bot1 akisi EKLENMEDI, hicbir config degismedi. Gerekce: tez kuyruk olaylarina
  dayaniyor (1455 olayda 3 adet 100bin+ = ~%0,2). Canlida ~gunde 2 Altili ile bir jackpot beklemek
  ~250 gun demek; canli gozlem bu soruyu OMURDE cozemez. Karlilik bu veriyle ne dogrulanabilir
  ne curutulebilir.
- **Dogrulama:** yeniden uretilen bot2, mevcut altili_olasilik.csv ile birebir ayni (max fark
  ~1e-16) -> walk-forward kurulumu dogru kopyalandi. py_compile OK.
- **Not:** Bu, K19-K33/K44/K46/K52/K57/K65 dizisindeki 10. kenar testi. Digerlerinden farki:
  ilk kez bir mekanizma DOGRULANDI (kuyruk erisimi), ama karliliga cevirilemedi.

## 2026-07-31 — K68: Ayrisma dagitici testi (BEKLEYENLER #7) — BULGU YOK

**K68 — "Genisligi bot1 ile kamunun ayristigi ayaga ver" fikri OLCULDU, ONCEDEN YAZILAN uc
olcutun UCU de dustu. `ayrisma900` canliya EKLENMEDI. `kod/altili_ayrisma_test.py` (OFFLINE).**
- **Fikir (K65+K67 sentezi):** bot2 ile SEC (isabeti koru), ama genisligi ayrisan ayaga ver ->
  kalabaliktan ayriligi en ucuz oldugu yerden satin al. Dagitici = acgozlu'nun agirlikli hali:
  kazanc = log(1+p/P_i) * (1 + w*D_i);  D_i = 0.5*sum|bot1_p - kamu_p| (toplam degisim uzakligi).
  w taramasi: 0 / 0.5 / 1 / 2 / 4 (w=0 = saf acgozlu = kiyas tabani). Butce 96 / 288 / 900.
  D dagilimi: ort 0,42 civari -- ayrisma gercekten var, olcu anlamli.
- **ONCEDEN yazilan karar olcutleri ve sonuclari:**
  (a) *w buyudukce ROI monoton iyilesmeli* -> 96 ve 288'de EVET (-60,4->-48,2 ve -54,9->-40,2),
      ama **900'de DUZ** (-55,0 / -57,7 / -54,9 / -56,1 / -55,9 -- egilim YOK). **DUSTU.**
  (b) *esli fark GA'si sifiri dislamali* -> **12 kiyasin 12'sinde de GA sifiri ICERIYOR.**
      En iyisi w=4@288: +13,7 puan ama GA [-4,7, +36,7]. **DUSTU.**
  (c) *ayni w farkli butcelerde de en iyi olmali* -> 96'da w=4, 288'de w=4, **900'de w=1
      (ve etki ~sifir)**. **DUSTU.**
- **DAHA ONEMLISI — mevcut canli mantik HEPSINI YENIYOR:** kapsam(v1) ROI(6): 96'da -%19,4,
  288'de -%31,7, 900'de -%41,2. En iyi ayrisma sirasiyla -%48,2 / -%40,2 / -%54,9. Yani
  ayrisma sadece "acgozlu'dan iyi degil" degil, tum acgozlu ailesi mevcut kapsam mantigindan
  KOTU (K65 bulgusuyla tutarli).
- **TEK OLUMLU IZ (mekanizma gorunuyor ama yetmiyor):** w buyudukce ort. temettu artiyor --
  96'da 798->1.078, 288'de 1.547->2.088 (isabet ~sabit kalarak). Yani ayrisma agirligi
  GERCEKTEN daha buyuk odemeli kombinasyonlara itiyor (K67'nin mekanizmasi burada da gorunur).
  Ama 900'de bu da kayboluyor: temettu 2.469->2.711 artarken isabet 225->201 dusup netlesiyor.
- **KARAR:** `ayrisma900` canliya alinmadi. Gerekce: kendi onceden yazdigimiz uc olcut de
  dustu; w taramasi coklu kiyas oldugu icin "en iyi w"yi secmek overfit olurdu (K33/K52 yasagi).
- **BEKLEYENLER #7 -> KAPANDI** (olculdu, negatif).
- **Dogrulama:** py_compile OK; canliya/veriye dokunulmadi (yalniz yeni test dosyasi + belge).

## 2026-07-31 — K69: bot1_900 + ayrisma900 canliya; sayfa yan-yana matrise, kumulatif eklendi

**K69 — Iki yeni GOZLEM akisi (7 config), Altili sayfasi kupon-turleri-yan-yana matrise cevrildi,
gun-gun ISLEYEN BAKIYE ve "Altili + ganyan birlesik" sicili eklendi. Mevcut bes config'in
mantigi BIT-BIT AYNI kaldi.**
- **Yeni config'ler (kullanici karari 2026-07-31, "aklimizda soru kalmasin"):**
  - `bot1_900` = Bot1 (oran-kor) + acgozlu + 900. K67'de 8 hucreden TEK sinyal veren ve
    izlenebilir siklikta tutan hucre (isabet %8,58; kapsam ailesi %0,42-%5,93 ile ekranda
    aylarca bos kalirdi). Kullanici "bot1 sadece acgozlude mi" diye sordu -> EVET, gerekcesi bu.
  - `ayrisma900` = Bot2 secer + genislik ayrisan ayaga (K68). **Backtest'te bulgu YOK** (uc olcut
    de dustu); kullanici bilerek gozlem olarak istedi. **w=1.0 SABIT/TARANMADI** -- en iyi puanlayan
    w'yi secmek overfit olurdu (K33/K52). Olcum: w=1'de kuponlarin **%45,4'u** acgozlu'den farkli
    cikiyor (ayaklarin %20'si) -> kopya degil, ama %55 ayni cikacak (30 Tem ANKARA'da oyle oldu).
- **KONFIG yapisi degisti:** tuple -> dict (`kapsam/kombo/dagitim/puan/aile`). `puan` alani YENI:
  secim Bot2 yerine Bot1 ile yapilabiliyor. `dagitim` artik uc degerli (kapsam/acgozlu/ayrisma).
  Diger tum tuketiciler KONFIG ANAHTARLARINI geziyordu -> dokunulmadi.
- **Dayaniklilik:** bir config'in puani eksikse (or. bot1 yok) SADECE O CONFIG atlanir, digerleri
  kurulur; dagitici bos secim dondururse satir YAZILMAZ (bozuk kayit olusmaz).
- **Telegram:** aile basliklariyla gruplandi (KAMU BOTU / TEMEL BOT / AYRISMA), toplam kagit bedel
  satiri eklendi, sonuc bildirimine "bu Altili toplami" eklendi. `_telegram_bol()`: 3900 karakteri
  asarsa SATIR sinirindan bolup parca parca gonderir (7 config'te olcum: 2.104 karakter, tek parca).
- **altili.html (kullanici tasarimi onayladi):** her Altili artik TEK tablo, kupon turleri YAN YANA
  sutun. Eski karttaki her bilgi korundu: secilen atin sistem/kamu sirasi, kazananin sistem/kamu
  sirasi + ganyan orani, banker etiketi, durum rozeti, resmi temettu satiri, ve o kosunun TAM sistem
  siralamasi (artik TUM turler icin ortak tek satir). Kazanan hucre yesil zemin, kazanan at yesil kalin.
- **KUMULATIF (kullanici: "tum kar zarar tablosunu gormem onemli"):** iki yeni blok --
  (1) `_kumulatif_blok`: gun gun bedel/odul/net + **ISLEYEN BAKIYE** (yalniz sonuclanmis kuponlar),
  (2) `_birlesik_blok`: **ALTILI + GANYAN tek tabloda** + GENEL TOPLAM. Bugun: Altili 106 kupon
  +7.008,04 TL (%+18,8), ganyan 655 kupon -2.839,50 TL (%-28,9), **birlesik +4.168,54 TL (%+8,8)**.
  NOT: Altili artisi hala tek 6/6'lara dayaniyor (23 Tem +17.934, 29 Tem +12.983, 30 Tem +6.721).
  *Duzeltme: ganyan sayfasinda kumulatif zaten VARDI (haftalik); eksik olan Altili sayfasindaydi.*
- **Dogrulama:** py_compile OK. KURU CALISMA (`_yaz` devre disi) bugunku ANKARA+KOCAELI kartinda
  2 Altili x 7 config = 14 kupon kurdu, hepsi butce icinde (16/24, 96/96, 216/288, 729/900,
  864/900, 900/900, 864/900). `veri/altili_kupon.csv` bayt-bayt DEGISMEDI (yedekle karsilastirildi).
  Telegram kuru gonderim: 1 parca, 2.104 karakter, aile basliklari dogru. HTML 235.151 karakter.
- **ILERI-YONLU:** gecmis kuponlar yeniden kurulmadi; iki yeni akis bir sonraki kurulumda baslar.

## 2026-07-31 — K70: Altili ayaklari BAGIMSIZ — "alternatif/kosullu kupon" ek bilgi tasimiyor

**K70 — Ayni Altilinin 6 ayagi arasinda surpriz KUMELENMESI YOK. Carpim (bagimsizlik) varsayimimiz
DOGRU. Kosullu kupon yapisi ek BILGI tasimaz; yalnizca oynaklik duzenler. Hicbir sey degistirilmedi.
`kod/altili_ayak_korelasyon_test.py` (OFFLINE, salt-okunur).**
- **Soruyu doguran fikir (kullanici):** "Iyi Altili oyunculari birbirine ALTERNATIF kuponlar yapar."
- **Once mevcut durumu olctuk:** kuponlarimiz alternatif DEGIL, TAM IC ICE -- dar ⊂ orta ⊂ genis
  ⊂ genis900 **12/12 Altilida (%100)**. Satin alinan 23.084 kombinasyonun %24,7'si TEKRAR.
  **AMA bu israf DEGIL:** pari-mutuel'de ayni kazanan kombinasyonu iki kuponda tutmak IKI KEZ oder
  (30 Tem ANKARA: genis900 ve acgozlu900 ayri ayri 6.721 TL aldi). Yani ic icelik fiilen KADEMELI
  BAHIS: dar'daki kombinasyon 4 birim, genis900'un kiyisindaki 1 birim. Kazara kurulmus ama tutarli.
- **Asil mesele:** tek kupon matematiksel olarak bir CARPIM'dir; carpimla YAZILAMAYAN sey KOSULLU
  yapidir ("1. ayagi favori alirsa 3. ayakta dar, surpriz alirsa genis"). Bu ancak AYAKLAR
  ILISKILIYSE bilgi tasir. Model su an ayaklari bagimsiz variyor -> varsayimi SINADIK.
- **Test:** iki surpriz tanimi -- (a) ikili: kazanan kamu favorisi degil, (b) surekli: -ln(kazananin
  kamu olasiligi). Null = ayaklari Altililar arasinda rastgele yeniden dagitma (marjinaller korunur,
  yalnizca "ayni Altiliya ait olma" bagi kirilir), 20.000 permutasyon.
- **SONUC — her iki veri kumesinde de kumelenme YOK:**
  | olcu | gozlenen | bagimsizlik null | p |
  |---|---|---|---|
  | surpriz sayisi varyansi (tum arsiv) | 1,3621 | 1,3597 [1,3104-1,4101] | 0,46 |
  | ayak ici ort. korelasyon (tum arsiv) | +0,0004 | -0,0000 [-0,0073,+0,0073] | 0,45 |
  | surpriz sayisi varyansi (OOS 1433) | 1,3551 | 1,3659 [1,2770-1,4570] | 0,59 |
  | ayak ici ort. korelasyon (OOS) | +0,0006 | -0,0001 [-0,0135,+0,0136] | 0,46 |
  Kosullu kontrol: 1. ayakta surpriz varsa sonraki 5 ayagin surpriz orani %65,0; yoksa %63,9
  -> fark **+1,2 puan** (gurultu). Yan bulgu: ayak basina surpriz orani **%64,9** (kamu favorisi
  yalnizca ~%35 kazaniyor -- K67'deki %35,5 ile tutarli, capraz dogrulama).
- **ANLAMI:** "Pist bozuldu, o gun surprizler kumelenir" sezgisi TJK verisinde YOK. Dolayisiyla
  alternatif/kosullu kupon **EV degistirmez**; sadece ayni -EV'yi farkli oynaklikla dagitir.
  Ic ice yapimiz bir HATA degil, bir tercih: az sayida kombinasyona agir yatirim (tuttugunda cok
  oder) yerine cok sayida kombinasyona hafif yatirim (daha sik tutar, az oder) secilebilirdi --
  sifir kenar oldugu icin BEKLENEN GETIRI IKISINDE DE AYNI.
- **KARAR:** hicbir degisiklik yapilmadi. Kullanici dusuk-oynaklik profili isterse "ic-ice-olmayan"
  kupon seti kurulabilir; ama bu bir kazanc degil risk tercihidir -- oyle sunulmali.
- **Not:** Bu, K19-K33/K44/K46/K52/K57/K65/K67/K68 dizisindeki 11. kenar testi. Digerlerinden farki:
  bu sefer MODELIN BIR VARSAYIMI sinandi ve varsayim DOGRULANDI (nadir bir olumlu sonuc).

## 2026-07-31 — K71: Kupon KATMANLARININ ayri ayri getirisi — "hangisini oynamazdin?"

**K71 — Ic icelik (K70) sayesinde her kupon "bir oncekinin uzerine eklenen KABUK" olarak
cozumlendi. Sonuc: 96 kombodan SONRAKI her katman ISTATISTIKSEL OLARAK KANITLI ZARARLI.
Canliya dokunulmadi (kagit deneyi aynen suruyor); bu bir TAVSIYE kaydidir.**
- **Yontem:** 1433 OOS olayda dar(24) ⊂ orta(96) ⊂ genis(288) ⊂ genis900(900) — **%99,8'inde
  ic ice dogrulandi**. Her katmanin KENDI maliyeti ve KENDI getirisi (ust eksi alt) hesaplandi,
  olay-bazli bootstrap %95 GA (4000 tur). Durust zemin: yalnizca 6/6 oder.
- **KATMAN GETIRILERI:**
  | katman | kombo/olay | ROI | %95 GA | hukum |
  |---|---|---|---|---|
  | cekirdek (dar 24) | 16 | −%24,4 | [−68,1, +33,1] | sifiri iceriyor |
  | dar → orta | 79 | **−%18,3** | [−51,1, +23,0] | sifiri iceriyor |
  | orta → genis | 124 | −%41,2 | [−67,1, **−6,3**] | **sifir DISINDA = kanitli zararli** |
  | genis → genis900 | 513 | **−%49,2** | [−66,7, **−29,9**] | **sifir DISINDA = kanitli zararli** |
- **OKUMA:** Marjinal kombinasyonlar ilerledikce KOTULESIYOR. Ilk 96 kombo icin "zarar ettigi
  ISPATLANAMIYOR" (GA sifiri iceriyor); 96'dan sonraki her sey icin **ispatlaniyor**. Ozellikle
  genis→genis900 kabugu tek basina olay basina 513 kombo (genis900 harcamasinin ~%70'i) ve
  −%49,2 -> yatirilan her 1.000 TL'den ~508 TL geri geliyor.
- **TAVSIYE (kullanici "canlida oynasaydim hangilerini yatirma derdin" diye sordu):**
  1. **Hicbiri** — hepsi negatif; kesinti %25-31 ve 11 kenar testi negatif. Dogru cevap bu.
  2. Zorunlu secim olsa: **yalnizca orta (96)**. Iki ic katmani da GA'si sifiri iceren tek katmanlar.
  3. **Kesinlikle yatirma:** genis, genis900, acgozlu900, bot1_900, ayrisma900. 900 ailesi
     backtest'te −%41…−%55 ve harcamanin ezici cogunlugu.
  4. **dar'i AYRI oynama:** orta zaten iceriyor; ayri oynamak cekirdegi CIFT paylandirir ve cekirdek
     (−%24,4) orta-kabugundan (−%18,3) daha kotu.
  5. Mevcut kagit gideri ~4.500 TL/Altili; bunun yalnizca 120 TL'si (orta) elemeyi geciyor -> **%97'si
     kanitli zararli katmanlara gidiyor.** (Kagit oldugu icin sorun degil; gercek para olsa olurdu.)
- **UYARI:** "zarar ettigi ispatlanamiyor" ≠ "karli". orta'nin GA'si genis; taban oran (kesinti +
  onceki 11 test) orta'nin da negatif oldugunu soyluyor, sadece n=1433 bunu ispata yetmiyor.
- **Canli sistemde DEGISIKLIK YOK:** 7 config gozlem amaciyla kosmaya devam ediyor (K62/K65/K67/K68);
  bu kayit "gercek para olsaydi" sorusunun cevabidir.

## 2026-07-31 — K72: Taban cizgisi — model SANSI yeniyor, KALABALIGI yenmiyor

**K72 — orta'nin -%19,4'u modelin marifeti DEGIL; "favorileri oyna" tabanının kendisi.
Model rastgeleyi ezici farkla yeniyor ama kamu favorilerini YENEMIYOR. Canliya dokunulmadi.
`kod/altili_taban_test.py` (OFFLINE, salt-okunur).**
- **Soru (kullanici):** "-%19,4 kesintiden iyi gorunuyor — bu modelin marifeti mi, yoksa
  favorilere yaslanan her kupon boyle mi cikar?"
- **Adil kiyas:** her olayda GERCEK orta kuponunun AYAK GENISLIKLERI alinir (or. [2,2,2,2,2,3]),
  ayni genislikle alternatif seciciler kurulur -> **maliyet birebir ayni** (135.561 kombo, dordu de).
  1433 OOS olay, esli bootstrap 4000.
- **SONUC:**
  | secici | 6/6 | isabet% | ROI(6) | ort.temettu | bot2 ile AYNI kupon |
  |---|---|---|---|---|---|
  | **bot2 (biz)** | 66 | %4,61 | **−%19,4** | 1.656 | — |
  | kamu (sadece favoriler) | 65 | %4,54 | **−%17,4** | 1.722 | **%41,4** |
  | bot1 (oran-kor) | 28 | %1,95 | −%22,2 | 3.769 | %0,2 |
  | rastgele (25 tekrar) | 0-2 | %0,03 | −%59,6 | — | %0,0 |
- **ESLI FARKLAR (bot2 eksi digeri):**
  - vs **rastgele**: **+79,3 puan**, GA [+51,7, +114,3] -> **sifir DISINDA = gercek fark.**
    Model sansi EZICI farkla yeniyor; siralama gercek bilgi tasiyor, gurultu degil.
  - vs **kamu**: **−1,2 puan**, GA [−29,9, +21,4] -> **fark YOK** (ve isaret bizim aleyhimize).
  - vs **bot1**: +5,4 puan, GA [−77,7, +64,1] -> fark yok.
- **ANLAMI (net):** Kuponumuz fiilen KALABALIGIN kuponu. Secimimiz %41,4 oranında saf-favori
  secimiyle **birebir ayni**; kalanlarda da olculebilir ustunluk uretmiyor. −%19,4 bizim
  basarimiz degil, "Altilida favori oynamanin" getirisi (saf favori −%17,4, yani bizden bir tik
  daha iyi). **K1 (etkin pazar) tezinin en temiz kaniti** — bilgi zaten fiyatta.
- **Ama kucumsenmemeli:** model rastgeleye gore +79 puan uretiyor. Yani ozellikler/model
  CALISIYOR; sadece piyasanin ZATEN bildigi seyi ogreniyor. "Bot2 = kamu" (K67: favori
  ortakligi %89,9) bulgusunun sonuc-tarafindaki karsiligi budur.
- **Yan bulgu:** bot1 yarisi kadar tutturup (28 vs 66) iki kattan fazla oduyor (3.769 vs 1.656)
  ve ROI farki istatistiksel DEGIL -> K67 ile tutarli: kalabaliktan ayrilmak isabeti dusurup
  odemeyi buyutuyor, toplamda basa bas.
- **TAVSIYEYE ETKISI (K71):** "gercek para olsa yalniz orta" tavsiyesi zayifladi — orta oynamak
  fiilen "favori oyna" demek ve o da negatif. Dogru cevap yine: **oynama.**
- **ACIK SORU:** Altili havuzunun gercek kesinti orani nedir? Saf favori −%17,4 getiriyorsa
  kesinti ~%17-20 civarindaysa favoriler ortalamayi yeniyor demektir; daha yuksekse daha da cok.
  TJK Altili kesintisi kaynaklanmadi -> BEKLEYENLER'e.

## 2026-07-31 — K73: Altili kesintisi AGF'den tahmin edildi (~%45-50) — favori oynamak havuzu YENIYOR

**K73 — Altili kesinti orani ~%48,6 (tahmin). Bu, K72'yi yeniden yorumluyor: saf favori oynamanin
−%17,4'u, havuz ortalamasindan (~−%49) yaklasik **30 PUAN IYI**. Yani secim gercekten deger
cikariyor; kesinti onu yutuyor. Canliya dokunulmadi.**
- **Basarisiz ilk deneme (kayit icin):** "tum kombinasyonlari oynasak ne donerdi" yontemi
  DENENDI ve GECERSIZ cikti. Medyan kombinasyon 582.120 -> tam kapsama maliyeti havuzdan buyuk;
  olculen sey kesinti degil "havuz/kapsama-maliyeti orani" oldu. Yillara gore %1,3 -> %27,5
  tirmanmasi da enflasyon (temettu nominal TL, kombo sayisi degil). **Yontem terk edildi.**
- **Calisan yontem — AGF:** ham sonuc feed'inde `agf` blogu her Altili ayaginda her ata havuzun
  YUZDE KACININ geldigini veriyor (AGFORAN). Pari-mutuel kimligi:
  `temettu = birim x (1 - kesinti) / q`  ->  `1 - kesinti = temettu x q / birim`
  q = kazanan kombinasyona gelen pay = 6 ayagin AGF paylarinin CARPIMI (bagimsizlik varsayimi).
- **SONUC (1283 olay, 2026):** ima edilen geri donus **medyan %51,4** (ceyrekler %26,4 / %51,4 /
  %73,5) -> **ima edilen kesinti medyan %48,6**. Kazanan kombinasyona gelen pay medyan %0,0027.
- **VARSAYIM UYARISI:** oyuncular ayaklari BAGIMSIZ oynamaz (herkes ayni favoriyi banker yapar),
  gercek q populer kombinasyonlarda carpimdan BUYUK. Bu yuzden tahmin gurultulu (ceyrek araligi
  genis) ve nokta degeri +/- birkac puan oynayabilir. Buyukluk mertebesi (~%45-50) saglam;
  kesin deger icin TJK'nin resmi orani kaynaklanmali -> BEKLEYENLER #8.
- **ASIL ONEMLI SONUC — K72 yeniden yorumlaniyor:** ayni zeminde uc getiri:
  | strateji | geri donus |
  |---|---|
  | havuz ortalamasi (= 1-kesinti) | ~%51 |
  | rastgele kombinasyon (K72) | %40,4 |
  | **bizim orta / saf favori (K72)** | **%80,6 / %82,6** |
  Yani favori-agirlikli oynamak havuz ortalamasini **~30 puan**, rastgeleyi **~42 puan** yeniyor.
  **Favori-longshot yanliligi Altili havuzunda COK guclu:** kalabalik surprizlere fazla, favorilere
  az para yatiriyor. Model/secim GERCEKTEN deger cikariyor — ama %49'luk kesinti onu yutuyor.
- **CERCEVE DEGISIMI:** "sistem ise yaramiyor" degil; **"sistem havuzu yeniyor ama vergiyi
  yenemiyor."** K1 (etkin pazar) tezi nuanslanmali: pazar ETKIN DEGIL (favori yanliligi var),
  ama kesinti o verimsizligi somurmeye yetmeyecek kadar buyuk. Bu, 11 negatif kenar testinin
  neden hepsinde "yaklastik ama yetmedi" cikti sorusunun cevabi olabilir.
- **PRATIK SONUC DEGISMEDI:** oynanacak bir sey yok; −%17 ile −%19 arasi kayip hala kayip.

## 2026-07-31 — K74: Altili havuzu YANLILIK HARITASI — yanlilik gercek, yeri de belli

**K74 — Altili havuzu ganyan havuzundan DAHA KOTU kalibre. En buyuk sapma: (a) AGF payi <%2 olan
atlar, (b) ganyanin AGF'den COK daha sansli gordugu atlar. Ikisi de kesinti sonrasi POZITIF
gorunuyor. Henuz kupon stratejisine cevrilmedi. `kod/altili_agf_yanlilik.py` (OFFLINE).**
- **Veri:** ham feed'in `agf` blogu = her Altili ayaginda her ata ALTILI HAVUZUNUN yuzde kaci
  geldigi. 448.897 at-satiri / 40.707 ayak. Yaninda gercek kazanan -> DOGRUDAN kalibrasyon.
  Karsilastirma: ayni atlarin ganyan (de-vig) olasiligi. Esik: K73'e gore geri donus %51,4 ->
  bir kovanin karli olmasi icin oran (gercek/AGF) > **1,95**.
- **(1) AGF kalibrasyonu — asil sapma en DIPTE:**
  | AGF payi | at | AGF | GERCEK | oran | net |
  |---|---|---|---|---|---|
  | **≤ %2** | 86.013 | %1,07 | **%2,93** | **2,73** | **1,41x KARLI** |
  | %2-5 | 87.786 | %3,36 | %4,10 | 1,22 | 0,63x |
  | %5-15 | 145.431 | ~%10 | ~%9,5 | ~0,96 | ~0,50x |
  | %15-30 | 67.520 | ~%20 | ~%21 | ~1,06 | ~0,55x |
  | > %45 | 7.162 | %55,9 | %52,1 | 0,93 | 0,48x |
  **Klasik favori-longshot yanliliginin TERSI:** Altili havuzunda kalabalik dip atlari
  neredeyse 3 KAT az fiyatliyor. Sebebi yapisal: kupon kuran oyuncu ayak basina 2-3 at
  yazabildigi icin sahanin altini TAMAMEN gormezden geliyor.
- **(2) Ganyan havuzu ayni atlarda cok daha duzgun:** dip kovada oran 0,72 (Altili 2,73),
  ust kovalarda 1,00-1,04. Yani ganyan pazari etkin, Altili pazari DEGIL.
- **(3) Kalibrasyon skorlari (dusuk=iyi):** Altili(AGF) Brier 0,08824 / log-kayip 0,31042;
  Ganyan(kamu) 0,08706 / 0,29657; **Bot2 0,08684 / 0,29570 (EN IYI)**. Bot2'nin ganyani da
  hafif gecmesi ilk kez olculdu.
- **(4) EN GUCLU SINYAL — iki havuzun AYRISMASI:** ganyan bir ati AGF'den ne kadar cok
  sansli goruyorsa, gercek kazanma o kadar yuksek:
  | kamu − AGF | at | AGF | kamu | GERCEK | AGF orani | net |
  |---|---|---|---|---|---|---|
  | > +0,10 | 11.414 | %5,96 | %24,45 | **%20,26** | **3,40** | **1,75x** |
  | +0,05..0,10 | 15.594 | %12,67 | %19,69 | %18,14 | 1,43 | 0,74x |
  | ~0 | 168.735 | %7,36 | %7,42 | %7,36 | 1,00 | 0,51x |
  | < −0,10 | 3.392 | %49,45 | %34,33 | %44,49 | 0,90 | 0,46x |
  Gercek oran ganyana degil ARAYA dusuyor -> her iki havuz da bilgi tasiyor ama Altili havuzu
  daha cok yaniliyor. **K72/K73 bulmacasinin cozumu bu:** bot2 (≈ganyan) ile oynamak Altili
  havuzunu 30 puan yeniyor cunku ganyan daha iyi kalibre.
- **KRITIK UYARI — bu henuz kar DEGIL:** yukaridaki oranlar TEK AYAK ifadeleridir. Altili 6
  ayagin CARPIMIDIR ve (a) 6 ayagi birden bu kovalardan secmek isabeti yerin dibine indirir,
  (b) temettu HAVUZLA SINIRLIDIR -- kimsenin yazmadigi kombinasyon teorik formulun dedigi kadar
  odeyemez, (c) q'yu ayak paylarinin carpimi saymak populer olmayan kombinasyonlarda en cok
  yanildigimiz yer. Yani "oran 2,73" gercek ama dogrudan kupona cevrilemez.
- **SIRADAKI SOMUT ADIM (henuz yapilmadi):** AGF canlida ZATEN VAR (defter.agf1, oran_log.agf1).
  Test edilecek strateji: kupon secimini bot2 yerine **(kamu − AGF) ayrismasi** ile agirliklandir
  -> gercek temettulerle 1455 OOS olayda backtest. Bu, K68'deki (bot1−kamu) ayrismasindan FARKLI
  ve daha guclu bir sinyal: orada carpan +%45 kupon degistiriyordu ama bulgu yoktu; burada
  olculen sapma 3,40 kat.

## 2026-07-31 — K75: Deger secimi (bot2/AGF^λ) — kenar GERCEK ama Altili'da HASAT EDILEMIYOR

**K75 — K74'un bulduğu yanlilik kupona cevrilemedi. λ arttikca ort. temettu YUKSELIYOR (mekanizma
calisiyor) ama isabet CÖKÜYOR; λ=1'de kupon 1318 olayda SIFIR kez tuttu. Canliya hicbir sey
eklenmedi. `kod/altili_deger_test.py` (OFFLINE).**
- **Mantik:** pari-mutuel'de EV ∝ Π(bot2_i / agf_i). Yani her ayakta "deger orani" en yuksek
  atlari almak EV'yi maksimize etmeli. Tek parametreli aile tarandi: **skor = bot2 / AGF^λ**
  (λ=0 mevcut sistem, λ=1 saf deger). Maliyet her λ'da BIREBIR AYNI (ayni ayak genislikleri),
  getiri GERCEK t6 temettusu, 1318 OOS olay (AGF'si tam olanlar).
- **SONUC (butce 96 / kapsam sekli):**
  | λ | 6/6 | isabet% | ROI(6) | ort.temettu |
  |---|---|---|---|---|
  | **0,00 (mevcut)** | **64** | %4,86 | **−%14,1** | 1.674 |
  | 0,25 | 48 | %3,64 | −%33,9 | 1.718 |
  | 0,50 | 40 | %3,03 | −%26,1 | 2.305 |
  | 0,75 | 15 | %1,14 | −%49,1 | **4.236** |
  | 1,00 | **0** | %0,00 | **−%100** | — |
  Butce 900'de ayni sekil: λ=0 → 215 isabet/−%53,3; λ=0,75 → 60 isabet/−%83,6; λ=1 → 3 isabet.
  Esli fark: λ≥0,75'te GA **sifir DISINDA ve NEGATIF** (kesin kotu); λ≤0,5'te sifiri iceriyor
  (fark yok). **Hicbir λ'da iyilesme YOK.**
- **MEKANIZMA DOGRU CALISIYOR AMA:** ort. temettu λ ile duzenli yukseliyor (1.674 → 4.236),
  yani secim gercekten "havuzun ucuz biraktigi" atlara kayiyor — K74 dogru. Ama isabet
  bundan daha hizli cokuyor.
- **KOK NEDEN — kenar neden hasat edilemiyor:** K74'teki 2,73 kat TEK AYAK ifadesidir. Altili
  ALTI ayagin CARPIMIDIR:
  (a) 6 ayagi birden ucuz atlardan secmek isabeti 0'a indirir (λ=1'de birebir bu oldu),
  (b) **temettu HAVUZLA SINIRLIDIR** — teorik EV 2,73^6 = 419 kat der, ama kimsenin yazmadigi
      kombinasyon havuzdan fazlasini odeyemez,
  (c) q'yu ayak paylarinin carpimi saymak tam da bu uc kombinasyonlarda kirilir.
  **Yani yanlilik GERCEK ama 6-ayakli carpim bahsinde yapisal olarak hasat edilemez.**
- **KAPANIS:** Bu, K74'un acik biraktigi tek kapiydi ve kapandi. Altili tarafinda denenmedik
  yontem kalmadi: kap boyutu (K57), budama (K57), dagitim (K65), bot1 (K67), bot1-kamu ayrismasi
  (K68), ayak korelasyonu (K70), katman getirisi (K71), taban cizgisi (K72), kesinti (K73),
  havuz yanliligi (K74), deger secimi (K75). **12 test, hepsi negatif.**
- **MANTIKLI SONRAKI HALKA (yapilmadi, veri gerekir):** yanlilik ayak basina gercek oldugu icin
  DAHA AZ AYAKLI bahislerde daha az yikici birlesir (4'lu = 4 carpim, 6'li = 6). BEKLEYENLER #2
  (4'lu/5'li kupon turleri) bu yuzden artik SOMUT bir gerekce kazandi. Onkosul: 4'lu/5'li
  temettu verisi arsivde YOK -> once veri toplanmali.

## 2026-07-31 — K76: Kupon zamani testi (BEKLEYENLER #4) kosuldu — ARAC EKSIGI BULUNDU ve duzeltildi

**K76 — 30-vs-15 dk testi kuruldu ve kosuldu; ama oran_log'un YAPISAL bir eksigi ortaya cikti:
kupon kurulma aninda 2-6. ayaklar hic kaydedilmiyordu. `oran_log.py` duzeltildi (ileri-yonlu).
Canli zamanlama 30 dk KALDI. `kod/altili_zaman_test.py` (OFFLINE) kalici arac olarak duruyor.**
- **Once bir dogrulama:** harman katsayilari defter.csv'den GERI CIKARILDI — ayni kosuda log-oran
  regresyonu: `ln(bot2_i/bot2_j) = α·ln(bot1_i/bot1_j) + γ·ln(kamu_i/kamu_j)`.
  **α=0,2095  γ=0,9495  R²=0,999606** (325 kosu, 2.775 gozlem). Model formu birebir dogrulandi.
  **Yan bulgu:** γ/α ≈ 4,5 -> Bot2 ezici agirlikla piyasayi takip ediyor. Bu, K67'deki
  "Bot2 favorisi = kamu favorisi %89,9" bulgusunun BAGIMSIZ dogrulamasi (ayri yontem, ayni sonuc).
- **ARAC EKSIGI (asil bulgu):** `oran_log` (K59) her ayagi KENDI postasina 45 dk kala logluyordu.
  Ama kupon TEK ANDA, 1. ayaga 30 dk kala kuruluyor — o anda 2-6. ayaklar kendi postalarina
  1-3 SAAT uzak, yani **hic kayda girmiyorlardi**. Kanit (29.07 ISTANBUL 1. Altili):
  `14:00 -> yalniz ayak1 (44,9 dk)`, `14:15 -> ayak1 (14,9) + ayak2 (44,9)`. Yani "kuponu 15 dk
  kala kursak ne olurdu" sorusu bu veriyle **CEVAPLANAMAZ** — 17 Altilidan yalnizca 3'u
  iki zaman diliminde de tam cikti.
- **DUZELTME (ileri-yonlu, K76):** yeni kural — pencerenin HERHANGI bir ayagi 45 dk icindeyse,
  o an henuz BASLAMAMIS TUM ayaklar loglanir. Dogrulama (kuru): 29.07 ISTANBUL'da 1. ayaga
  30 dk kala artik `ayaklar=[1..6], dk_kala=[30,60,90,120,150,180]`; 15 dk kala `[15,45,...,165]`.
  Yani kupon-kurma aninin TAM fotografi cikiyor. Gecmis veri degismez; birikim ileriye donuk.
  Yan etki: log hacmi ~3-4 kat artar (kabul edilebilir; haftalik commit'te zaten tasiniyor).
- **MEVCUT VERININ SOYLEDIGI (sinirli, karar DEGIL):** elde 3 tam Altili / 18 ayak. Eslesmis ayak
  kiyasi (orta config): ikisi de tuttu 9, **yalniz 30 dk 2**, **yalniz 15 dk 4**, ikisi de kacirdi 3.
  Net **+2 ayak**, isaret testi **p=0,688** -> istatistiksel olarak ANLAMSIZ. Yon hafifce "gec kur"
  lehine; bu, etkin-pazar beklentisiyle (son oran daha isabetli) ve K74 ile (ganyan iyi kalibre)
  tutarli — ama K70'te de gorduğumuz gibi ayak kazanmak kupon kazanmak demek degil.
- **KARAR:** canli zamanlama **30 dk KALIYOR**. Yeterli veri (hedef: ~40-50 tam Altili, ~2-3 ay)
  birikince `altili_zaman_test.py` tekrar kosulacak. BEKLEYENLER #4 acik kaliyor, tetigi degisti.

## 2026-07-31 — K77: Sayfadaki sıralama NE ZAMAN alınıyor (tekrar eden soruya kalıcı cevap)

**K77 — `altili.html`'deki "sistem sırası", kuponun kurulduğu andaki sıralama DEĞİLDİR.
Ölçüldü ve kayda geçti; kullanıcı bunu iki kez sordu, üçüncüde yeniden hesaplanmasın.**
- **Defter ne zaman yazılıyor:** 324 koşuda ölçüm — defter kaydı, o koşuya **medyan 4 dk kala**
  yazılıyor (çeyrekler 0 / 4 / 5 dk; **hepsi 0-5 dk aralığında**). Yani sayfadaki sıralama
  pratikte "posta anı" fotoğrafıdır.
- **Kupon ne zaman kuruluyor:** TEK ANDA, yalnızca **1. ayağa 30 dk kala** (`kupon_zamani_kur`,
  `dk_kala=30`). Altı ayağın seçimi de o tek anın oranlarıyla yapılır.
- **ARADAKİ FARK (ölçüldü, ayak bazında):**
  | ayak | kupon → sayfa farkı | sayfada "boşluklu" görünme oranı |
  |---|---|---|
  | 1 | 30 dk | %42,9 |
  | 2 | 60 dk | %53,9 |
  | 3 | 90 dk | %62,1 |
  | 4 | 120 dk | %41,5 |
  | 5 | 150 dk | %75,3 |
  | 6 | **180 dk** | **%82,4** |
  **Genel medyan fark: 90 dk.** İki sütun neredeyse birebir aynı yönde artıyor (4. ayak sapması
  açıklanamadı, muhtemelen gürültü) → "boşluk" olgusunun sebebi KESİN olarak zaman farkıdır.
- **SONUÇ:** Sistem sıralamada ASLA atlama yapmaz — beş dağıtıcının beşi de listeyi tepeden
  KESİNTİSİZ okur (`_sec_baz` kümülatif ekler, budayıcı en alttakini atar, `kupon_kur_acgozlu`
  ve `kupon_kur_ayrisma` `sr[j][:k]` alır). Kullanıcının gördüğü "1.-2. yazmış 3.'yü atlamış"
  görüntüsü, aldığımız atların SONRADAN sıra kaybetmesidir.
- **İstenirse çözüm (yapılmadı):** kupon kurulurken her atın o anki sırası `altili_kupon.csv`'ye
  yazılabilir (yeni sütun) → sayfa "kupon anındaki sıra / posta anındaki sıra" ikisini birden
  gösterir. İleri-yönlü, mevcut veriyi bozmaz. Kullanıcı "gerek yok" demişti (2026-07-25).

**K78 — Sayfa "biz tutturamadık" diyordu ama tutturmuştuk (HATA DÜZELTMESİ).**
Kullanıcı 29.07 İSTANBUL 1. Altılı kartında çelişki gördü: başlık `net +10.536,93 TL` yazarken
hemen altında *"bu Altılı'yı bilenlerin aldığı; biz tutturamadık"* diyordu. ACGOZLU900 6/6
tutturmuştu.
- **Sebep:** `_resmi_satir(k)` TEK kupon alıyordu ve çağrısı `_resmi_satir(kk[cfgler[0]])` idi →
  her zaman `KONFIG`'in ilk elemanı, yani **DAR**. Oysa o satır kartın başlığında, yani
  Altılı'nın TAMAMINI özetleyen yerde duruyor. DAR tutmayınca "tutturamadık" yazıyordu.
  K69'da kart başına tek tablo + yan yana sütun düzenine geçilirken bu satır tek-kupon
  varsayımıyla kalmış; kapsam değişti, satır değişmedi.
- **Düzeltme:** `_resmi_satir(kupolar)` artık o Altılı'nın TÜM türlerini alır, `kademe == 6`
  olanları toplar ve adıyla yazar: *"tutturan kuponumuz: ACGOZLU900 (1/5 tür)"*. Hiçbiri
  tutmadıysa kaç türün tutmadığını sayıyla söyler. `bitti` kontrolü de `all(...)` oldu.
- **Doğrulama:** sayfa yeniden üretildi, 30 kartın 3'ünde isabet görünüyor —
  30.07 ANKARA-1 `GENIS900, ACGOZLU900 (2/5)`, 29.07 İSTANBUL-1 `ACGOZLU900 (1/5)`,
  23.07 ANKARA-2 `ORTA (1/2)`. Ödül toplamı 13.442,86 + 12.983,18 + 17.934,50 =
  **44.360,54 TL** = kümülatif tablodaki Altılı ödülü (birebir tutuyor).
- **Yalnızca gösterim hatasıydı:** `_kupon_ozet` ödülü zaten config bazında doğru hesaplıyordu;
  ROI, kümülatif tablo, Telegram ve `altili_kupon.csv` etkilenmedi. Telegram mesajı zaten her
  türü ayrı satırda ✅/tutmadı diye yazıyor, orada yanlış iddia yoktu.
- **Aynı sayfada ikinci bayatlık:** giriş metni elle yazılmış *"Kupon dört boyda kurulur"* deyip
  4 tür sayıyordu; 7 tür var. Metin artık `_tur_ozeti()` ile **KONFIG'den üretiliyor**
  (aile başlıkları + kombo + dağıtıcı) → aynı şekilde bir daha bayatlayamaz.
- **Ders (tekrar eden kalıp):** K69'da olduğu gibi bir bileşenin kapsamı genişleyince (tek kupon
  → kupon ailesi), o kapsamı özetleyen metinler ayrıca gözden geçirilmeli. Elle yazılmış
  özet metin = bayatlamaya açık; üretilebiliyorsa üretilmeli.

**K79 — Açgözlü bankeri YANLIŞ ayağa koyuyor (ölçüm; kod değişmedi).**
Kullanıcı 28.07 KOCAELİ 2. Altılı'da fark etti: ACGOZLU900 son ayakta sistemin (yarış anı)
**8. sıradaki** atını TEK yazmış, 5/6'da kalmış. Kupon şekli `2×9×2×5×5×1 = 900`.
- **O vakada ne oldu:** kupon anındaki sıra diğer kuponlardan geri çıkarılabiliyor
  (dar=ilk2={7,9}, orta=ilk3={4,7,9}) → kupon anında sıra **9 > 7 > 4** idi. Oran seyri
  (`altili_oran_log.csv`, race_kod 226449): #9 → 4,35 (44 dk) → 8,05 (15 dk) → **13,65** (posta);
  #7 → 8,25 → 4,75 → **3,40**. Yani #9 kupon anında favoriydi, posta anında 8. sıraya düştü.
- **Sistematik mi? (n=27 Altılı, 12'sinde açgözlü var):**
  | ölçüm | 1. ayak | 6. ayak | p |
  |---|---|---|---|
  | seçimimiz = yarış-anı ilk-k (SONUÇTAN BAĞIMSIZ) | 15/27 | **4/27** | **0,0038** |
  | ACGOZLU isabet (6. ayak vs 1-5) | 45/60 | **4/12** | **0,0138** |
  | ACGOZLU isabet (tek-at ayak vs çok-at) | 44/60 | **5/12** | 0,0443 |
  | **ORTA** isabet (6. ayak vs 1-5) — KONTROL | 78/150 | **15/30** | **0,8446** |
- **Kontrol belirleyici:** 6. ayak zor DEĞİL — kapsam kuponu orada hiç kaybetmiyor (p=0,84).
  Sorun ayağın kendisi değil, açgözlünün o ayaktaki **genişlik kararı**.
- **Mekanizma:** kapsam dağıtıcısı sahanın kapsanmasına göre ölçer; 6. ayak en kalabalık saha
  (ort. 12,8 at vs 8-10) olduğu için oraya *daha çok* at verir (orta 2,8) ve korunur.
  Açgözlü ise olasılık vektörünün **sivriliğine** göre ölçer. 6. ayağın kupon anındaki oranları
  ~3 saat uzaktaki ince/durgun havuzdan gelir → sahte bir favori üretir → açgözlü "burada
  eminim" deyip *en az* at verir (2,2, tüm ayakların en azı). 12 bankerinin **6'sı** 6. ayakta.
- **İroni:** kullanıcının 25 Tem'de istediği "bir ayakta banker, gerisi geniş" şeklini üreten tek
  dağıtıcı açgözlü — ama bankeri en az bildiği ayağa koyuyor.
- **Karar: ŞİMDİLİK KOD DEĞİŞMİYOR.** Açgözlü n=12 Altılı; p=0,014 ipucu, kanıt değil.
  Ayrıca düzeltme için gereken "geç ayak ne kadar güvenilmez" katsayısı şu an **tahmin** olurdu.
  K76 düzeltmesinden sonra `oran_log` artık kupon anında TÜM ayakları kaydediyor → birkaç hafta
  içinde bu katsayı ölçülerek çıkarılabilir. O zamana kadar gözlem.
- **Uygulanabilir seçenekler (yapılmadı, konuşulacak):** (a) açgözlüye "ayak başına en az 2 at"
  kuralı; (b) geç ayaklarda olasılığı düzgüne doğru büzen güvenilirlik katsayısı; (c) ikisi de
  mevcut akışı bozmadan YENİ config olarak eklenir (K69 kalıbı) — çalışan ölçüm akışı
  ortasında değiştirilmez.

**K80 — NUMARA KULLANILMADI (boşluk, 2 Eyl 2026'da tespit edildi).** K76/K80/K92 ve
K79/K80 diye üç yerde atıf var ama K80 hiç yazılmamış; numara atlanmış. Atıflar bağlamdan
K79 (açgözlü uzak-ayak banker sorusu) ve K92'yi (uzak-ayak λ) kastediyor. Kayıt bütünlüğü
için not düşüldü; geriye dönük karar uydurulmadı.

**K81 — İlk uzak-ayak ölçümü: K76 doğrulandı, bot1 kontrolü beni yanlış sonuçtan kurtardı.**

**(a) Sayfadaki "defter kaydı yok" uyarısı.** Kullanıcı 31 Tem 21:55'te üretilen `altili.html`'de
bugünün 24 ayağının HEPSİNDE bu uyarıyı gördü. İnceleme: bugünün verisi **eksiksiz** (24/24 ayak,
`model_rank` dolu). Sayfa 22:19'da yeniden üretilince uyarı **sıfıra düştü** (toplam 62 → 38).
Kalan 38 uyarı gerçek ve tarihsel: 20-30 Tem'de 15 koşunun defter kaydı hiç oluşmamış (PC o
anlarda kapalı) — kalıcı boşluk, düzeltilemez.
**21:55'teki üretimin neden başarısız olduğu BELİRLENEMEDİ.** defter.csv'nin bugünkü satırları
13:30–21:30 damgalı, yani o an dosyadaydılar; `defter.sonucla()` satır eklemez (yalnız sonuç
alanlarını doldurur). Uydurma sebep yazılmadı.
**Yapılan:** `_tum_siralama_html`'in iki dalı aynı cümleyi basıyordu → artık hangi dalın yandığı
ve hangi `race_kod` olduğu yazılıyor ("race_kod'u yok" / "defter'de 226499 kaydı bulunamadı").
Tekrarlarsa teşhis anlık olacak. **Pratik kural:** sayfayı takip'in gün-sonu geçişinden
(≈22:30) sonra tazele.

**(b) K76 DOĞRULANDI.** `oran_log`'da 31 Tem: **1144 uzak-ayak satırı, 16 koşu, en uzak 210 dk**.
Dün sıfırdı. BEKLEYENLER #9'un beklediği veri akıyor.

**(c) İlk λ ölçümü ve KRİTİK KONTROL.** Kovalara göre bot2 λ'sı çöküyor gibi göründü
(0,854 → 0,482 → 0,400 → 0,328 → 0,338). Hikâye doğrulanmış gibiydi. **Ama bot1 λ'sı da aynı
şekilde çöktü** (0,936 → 0,514 → 0,442 → 0,460 → 0,428). bot1 orana bakmaz, gün içinde
değişmez → eskime doğru olsaydı bot1 SABİT kalmalıydı.
**Sonuç:** düşüş eskimeden değil, **kova seçiminden** geliyor. Uzak ayaklar günün geç koşuları;
sahaları kalabalık (6. ayak ort. 12,8 at vs 8-10) → intrinsik olarak zor → iki model de orada
fazla iddialı görünüyor. A/B tabloları FARKLI koşuları kıyaslıyor = kusurlu tasarım.
Kontrolü araca baştan koymuş olmam bu yanlış sonucu engelledi.

**(d) Araç düzeltildi — C bölümü (eşleşmiş kıyas) eklendi.** Artık AYNI koşunun uzak (>60 dk)
ve yakın (≤45 dk) fotoğrafı kıyaslanıyor. bot1 vektörü iki anda da aynı olduğundan fark
tamamen piyasa bileşeninden gelir. İlk sonuç (16 koşu, tek gün):
| | λ | %90 GA |
|---|---|---|
| UZAKTAN | 0,454 | [0,07 – 0,95] |
| YAKINDAN | 0,638 | [0,27 – 1,00] |
| **FARK (uzak−yakın)** | **−0,184** | **[−0,57 – +0,20]** |
Aynı koşularda bot1 λ = 0,514 (zorluk taban çizgisi).
**Yön beklenen tarafta ama GA sıfırı içeriyor → SONUÇSUZ.** n=16 ve hepsi tek günden (aynı
pistler, aynı koşullar → gerçek belirsizlik GA'nın gösterdiğinden büyük).

**KARAR: açgözlü ELLENMEZ, veri birikmeye devam.** BEKLEYENLER #9'un tetiği artık C bölümüdür:
FARK'ın %90 GA'sı sıfırdan ayrılana kadar hiçbir şey değişmez. Bugünkü tablo bir ipucu değil,
sadece aracın çalıştığının kanıtıdır.

**K82 — Günlük hasar raporu: kesintinin sessiz maliyetini görünür kıldı.**
Kullanıcı bazı günler **~15:00-16:00 arası yarım saat** PC'yi kapatmak zorunda. Takip 15 dk'da
bir geçtiği için kesinti üç ayrı hasar yapabiliyor ve **üçü de sessizdi**.
- **Ölçüm — kupon kurma anları (12 gün, 34 Altılı):** 12:30(1) 13:00(3) 13:30(2) 14:00(4)
  14:45(1) **15:00(9)** 16:15(2) 16:45(1) 17:15(2) 17:30(1) 18:30(2) 18:31(4).
  **15:00 günün en yoğun anı — 12 günün 9'unda.** 15:30 ve 15:45'te bugüne kadar
  **hiç kupon kurulmamış.**
- **Üç hasar türü, artan maliyetle:**
  1. `DEFTER KAYDI YOK` (ucuz) — koşu deftere ancak takip [posta−5, posta+3] aralığında
     geçerse yazılır; kaçarsa "geçmiş" mühürlenir, **bir daha denenmez**. Kupon/isabet/
     kâr-zarar bozulmaz (sonuçlandırma sonuç feed'inden), ama sıralama görünmez ve o koşu
     **λ ölçümünden düşer** (altili_suruklenme bot1'i ve posta oranını defter'den alır).
  2. `GEC KURULDU` (sinsi) — kesinti pencereye kısmen denk gelirse kupon kaybolmaz, geç
     kurulur (30 dk yerine 5 dk kala). Kupon var görünür ama **farklı bir deneydir**;
     BEKLEYENLER #4 tam olarak bu soruyu ölçüyor → kirlenmiş zamanlama onu bozar.
  3. `KURULMAYAN ALTILI` (pahalı) — 30 dk'lık pencereye iki geçiş düşer; ikisi de kaçarsa
     o Altılı **hiç kurulmaz**: 7 kupon + o Altılı deneyden düşer.
- **Mevcut hasar (12 gün):** 6 gün temiz. 1 kurulmayan Altılı (21 Tem ANKARA-2),
  0 geç kurulan, 15 düşen defter kaydı. Ayrıca 2 "yarış sonrası kayıt" (20 Tem elle
  girilen kuponlar) — bu kesinti hasarı DEĞİL, ayrı sayılıyor ki istatistiği kirletmesin.
- **KULLANICIYA VERİLEN KURAL:** zorunlu kesinti **15:30'da başlasın, 15:00'te değil.**
  15:00'te kesmek günlerin çoğunda bütün bir Altılı'yı öldürür; 15:30'da kesmek 1-2 koşunun
  defter kaydına mal olur. 10:30 öncesi / 22:30 sonrası ise maliyet **sıfır**.
- **Araç:** `kod/kayip_raporu.py` + `kayip_bak.bat` (offline, salt-okunur, çift-tık).
  `altili_temettu.csv`'yi "hangi Altılı gerçekten koştu" kaynağı olarak kullanır →
  kurulmayan Altılı sayısı bir **alt sınırdır** (o dosyada eksik olan burada da görünmez).
- Not: `TJK Takip` görevinde `StartWhenAvailable=True` — PC dönünce kaçan geçişi telafi
  etmeye çalışır, yani 15:30 kesintisinde kayıp 2 koşu yerine 1 olabilir. `WakeToRun`
  kullanıcı isteğiyle kapalı (PC çantada), dokunulmadı.

**K83 — "Bugünkü Bursa'yı tutturmak için nasıl kupon gerekirdi?" (gerçek temettülerle ölçüm).**
31 Tem BURSA: 1. Altılı **244.060 TL**, 2. Altılı **1.302.968 TL** ödedi. Bizim en iyimiz 3/6 ve 2/6.
- **Kazananların bizim sıralamamızdaki yeri (KUPON ANINDA — bugün uzak-ayak verisi olduğu için
  ilk kez hesaplanabildi):** BURSA-1 → 3,1,6,4,3,8 | BURSA-2 → **7,8,4,4,3,8**.
  BURSA-2'de altı ayağın hiçbirinde kazanan ilk 3'te değil; 1,3 milyonun sebebi bu.
- **En küçük "ilk-N" kuponu:** BURSA-1 1.728 kombo (2.160 TL), BURSA-2 21.504 kombo (26.880 TL)
  — ama bu, hangi ayakta kaç at gerektiğini ÖNCEDEN bilmeyi varsayar. Gerçekçi tekdüze kupon
  (her ayakta ilk 7) her iki Altılı'yı da tutardı: **126.052 TL/Altılı**. Tek başına ikisi de kârlı.
- **AMA aynı genişliği her gün oynasak (22 Altılı, RESMİ temettülerle):**
  | ilk N | tutan | ort.kombo | bedel | ödül | ROI |
  |---|---|---|---|---|---|
  | 4 | 5/22 | 4.096 | 112.640 | 135.463 | +%20,3 |
  | 5 | 12/22 | 15.341 | 421.875 | 223.856 | −%46,9 |
  | 7 | 20/22 | 96.804 | 2.662.109 | 2.077.842 | −%21,9 |
  | 9 | **22/22** | 305.477 | 8.400.611 | 2.171.089 | **−%74,2** |
  | 12 | 22/22 | 767.443 | 21.104.670 | 2.171.089 | −%89,7 |
- **Ana bulgu: TUTTURMAK ZOR DEĞİL, BEDELİNİ ÇIKARMAK ZOR.** N=9'da 22 Altılı'nın 22'sini birden
  tutturuyorsun ve %74 kaybediyorsun. Genişlik 6. kuvvetle büyür, ödül büyümez — hatta küçülür,
  çünkü aynı kombinasyonu başkaları da bulur ve havuz bölünür.
- **N=4'ün +%20,3'ü TUZAK:** 135.463 TL ödülün 102.131'i (%75) TEK bir Altılı'dan (30 Tem KOC-1).
  O olay çıkarılınca ROI **−%70,4**. Temettü dağılımı zaten bunu söylüyor: medyan 17.262 TL,
  **en büyük 3 Altılı toplam ödülün %77'si**.
- **Tablo İYİMSER (dürüstlük notu):** yarış-anı sıralaması kullanıldı; kupon 30 dk önce kuruluyor.
  BURSA-2 kupon anında 21.504, yarış anında 6.720 kombo gerektiriyordu → gerçekte **3,2 kat**
  pahalı. Ayrıca n=22. Arşiv backtesti (K52, 1455 olay) da aynı yönde: −%32.

**K84 — Devir (kimse bilemedi) parası nereye gidiyor? Beklediğimiz yere DEĞİL.**
Kullanıcı sordu: "Bursa'yı bilen çıkmamışsa sonraki Altılı bizim için avantajlı olmaz mı?"
**Olgu düzeltmesi:** Bursa'da bilen ÇIKTI (temettü ödendi, devir yok). Ama fikir doğru olduğu
için arşiv tarandı — devir, Altılı'daki tek yapısal avantaj durumudur (devreden para kesintisini
zaten ödemiştir).
- **Devir NADİR:** 6.747 Altılı'da **24 devir = %0,36 → 281 Altılı'da bir.** Son yıllarda
  hızlanmış (2025: 7, 2026: şimdiden 4). Tutar büyük: medyan 6,16 M TL, en büyük 24,86 M
  (01/11/2025 ANKARA).
- **"Sonraki Altılı avantajlı" DOĞRULANMADI.** Aynı pistteki bir sonraki Altılı medyanda
  78.839 TL ödemiş (normal medyan 5.589 → 14,1 kat) — ilk bakışta doğrular gibi. Ama devrin
  görünen geri dönüşü **0,017×**: devreden 6 milyonun sonraki Altılı'da karşılığı ~%2.
  Para oraya gitmiyor; 14 kat büyük ihtimalle pist/zorluk etkisi.
- **Para AYNI GÜN, AZ-AYAK bahislerinde:**
  | | devir günü medyan | normal gün medyan | oran |
  |---|---|---|---|
  | t5 (5 ayak) | **198.489 TL** | 988 TL | **201 kat** |
  | t4 | 18.768 TL | 270 TL | 70 kat |
  | t3 | 3.840 TL | 76 TL | 51 kat |
  *Mekanizma kural kitabından doğrulanmadı; ölçülen şey güçlü bir birliktelik. Ama yön açık:
  6/6 sahipsiz kalınca değer az-ayak bahislerinde toplanıyor.*
- **Devirlerin %71'i bizim OYNAMADIĞIMIZ pistlerde:** ŞANLIURFA(8), DİYARBAKIR(5), ELAZIĞ(2),
  ADANA(1), DBAKIR(1) = 17/24 — hepsi `EXCL` listesinde. Kalan 7: BURSA(4), İSTANBUL, İZMİR, ANKARA.
- **SONUÇ:** devir sonrasını beklemek işe yaramaz. Asıl bulgu BEKLEYENLER #2'yi (4'lü/5'li)
  güçlendiriyor: Altılı'nın kayıp kuyruğu 5-ayak bahsinde toplanıyor.

**K85 — K84'ÜN MEKANİZMASI YANLIŞTI (düzeltme) + TJK bahis ürünlerinin haritası.**
K84'te "6/6 sahipsiz kalınca değer az-ayak bahislerine akıyor" yazmıştım ve mekanizmanın
doğrulanmadığını not düşmüştüm. Doğrulandı: **yanlıştı.**
- **Kanıt 1 (ham metin, 15/07/2026 ELAZIG):** Altılı devir kombinasyonu `12/8,10/8/6/4/12`;
  aynı kartta `SIRALI 5 Lİ BAHİS(6/13/1/2/11): 1.587.498,75TL`, `4'LÜ GANYAN(8/6/4/12):
  75.602,45TL`, `3'LÜ GANYAN(6/4/12): 7.105,90TL` — **bambaşka koşular/kombinasyonlar.**
- **Kanıt 2 (kesin):** SIRALI 5 Lİ'nin **kendi 1201 devri** var. Altılı'nın teselli katmanı
  olsaydı kendi başına devredemezdi. → `altili_tam.csv`'deki `t5_div/t4_div/t3_div` sütunları
  Altılı katmanı DEĞİL, **aynı kartta koşan ayrı ürünlerin** ödemeleridir.
- **DOĞRU AÇIKLAMA:** devir günlerindeki 201 kat, para akışı değil **ortak sürpriz**.
  Altılı'yı kimsenin bilemediği gün, aynı kartın koşuları sürpriz üretmiştir; o koşuları
  paylaşan diğer çok-ayaklı bahisler de büyük öder. Korelasyon var, nedensellik yok.
- **K84'ün geçerli kalan kısmı:** devir sayıları, sıklıklar, "sonraki Altılı avantajlı
  DEĞİL" bulgusu (0,017× geri dönüş) ve devirlerin %71'inin EXCL pistlerinde olması.

**ÜRÜN HARİTASI (arşiv taraması, 4.219 kart / 2021-2026):**
| ürün | devir | kart başına | medyan devir | hangi yıllarda var |
|---|---|---|---|---|
| SIRALI 5 Lİ BAHİS | 1201 | **%28,5** | 32.291 TL | 2021-2026 (kartların ~%80'i) |
| **7'Lİ GANYAN** | **91** | %2,2 | **508.874 TL** | **YALNIZ 2026** (kartların %75'i) |
| 6'LI GANYAN (Altılı) | 24 | %0,6 | 6.160.747 TL | 2021-2026 (%100) |
| 7'Lİ PLASE | 14 | %0,3 | 631.682 TL | 2021-2026 |
| 5'Lİ GANYAN | 3 | %0,1 | 6.086.044 TL | 2021-2026 (%100) |
- **EN ÖNEMLİ BULGU: 7'Lİ GANYAN 2026'da çıkmış YENİ bir üründür.** 2021-2025 kartlarının
  **%0'ında**, 2026 kartlarının **%75'inde** görünüyor (yılda 40 kart örneklemesi). 91 devrinin
  tamamı 2026'da. Yeni ürün = kalabalık henüz kalibre olmamış + devir sık.
  Bu, projede bugüne kadar bulunan **tek yapısal açıklık adayıdır.**
- **3'lü/4'lü/5'li/6'lı GANYAN** = ardışık N koşunun kazananları. **SIRALI 5 Lİ BAHİS** ise
  TEK koşuda ilk 5'i sırasıyla bilmek — o yüzden %28,5 devrediyor (zorluğu farklı sınıftan).
- **KOD/VERİ DURUMU:** bu ürünlerin olay tabloları YOK (`altili_tam.csv` sadece Altılı için).
  Backtest öncesi arşivden olay tablosu üretmek gerekir — ham veri mevcut, iş yapılabilir.

**K86 — Ürün bazında kesinti oranı ARANDI: TJK yayımlamıyor (BEKLEYENLER #8 kapanmadı).**
K85'te 7'li ganyanın yeni ürün olduğu bulununca "hangi ürünün kesintisi düşük" sorusu kritik
hale geldi. Kullanıcı aratma dedi; arandı.
- **Yönetmelik** (At Yarışları Müşterek Bahisler Yönetmeliği) oran vermiyor → 5602 sayılı Kanun'a
  atıf yapıyor. **5602 sayılı Kanun** ürün bazında oran koymuyor: yıllık ikramiye toplamı
  hasılatın **%40-93** aralığında olmak zorunda (md. 4/2), ürün bazındaki oranı **TJK belirliyor
  ve yayımlamıyor**. At yarışlarında şans oyunları vergisi **%7** (md. 6/4).
- **Elde edilen resmî veriler:** birim fiyatlar — 3'lü 2,00 · 4'lü 1,75 · 5'li 1,50 · 6'lı 1,25 ·
  **7'li 2,00** · Sıralı 5'li 1,25 TL. Asgari iştirak 20 TL, azami 12.000 TL.
  → **7'li, Altılı'nın 1,6 KATI birim maliyetli**; genişlik 7. kuvvetle büyürken bu da biniyor.
- **Devir kuralı resmen doğrulandı:** devreden tutar aynı oyunun **bir sonraki yerli yarış
  gününe** aktarılır. K84/K85'teki devir okuması geçerli.
- **SONUÇ: BEKLEYENLER #8 web aramasıyla kapanmaz.** Yöntem önerisi (ganyan-türevli P + Altılı
  üzerinden kalibre edilmiş düzeltme katsayısı) BEKLEYENLER #8'e yazıldı; **fizibilite denemesi
  yapılmadı, onay bekliyor.**

**K87 — Kupon türlerinin ayak-ayak kıyası: beceri sıralaması genişliğin TERSİ; 900'lü üçlü
ise henüz AYIRT EDİLEMİYOR.** (Ara okuma — karar değil, taban çizgisi.)
- **Yöntem notu:** config'lerin kupon sayıları ve genişlikleri farklı → ham isabet kıyası geniş
  kuponu haksız kazandırır. İki düzeltme: (1) **eşleşmiş küme** — yedi config'in de bulunduğu
  11 Altılı / 66 ayak; (2) **KAZANÇ = isabet / rastgele**, burada rastgele = ort(seçilen at /
  saha). Aynı genişlikte rastgele seçseydik ne olurdu; 1,00 = beceri yok, sadece genişlik.
- **Eşleşmiş 66 ayak:**
  | config | isabet | rastgele | KAZANÇ | ort.at |
  |---|---|---|---|---|
  | **dar** | %30,3 | %17,4 | **1,74** | 1,7 |
  | orta | %36,4 | %22,3 | 1,63 | 2,2 |
  | genis | %42,4 | %26,2 | 1,62 | 2,5 |
  | genis900 | %51,5 | %31,8 | 1,62 | 3,1 |
  | ayrisma900 | %59,1 | %39,9 | 1,48 | 3,9 |
  | bot1_900 | %53,0 | %36,2 | 1,47 | 3,6 |
  | acgozlu900 | %56,1 | %40,8 | 1,37 | 4,0 |
- **BULGU 1:** ham isabet sıralaması = genişlik sıralaması (beceri ölçmez). KAZANÇ'a göre
  sıralama **tersine döner**: modelin kenarı TEPEDE yoğun, genişledikçe seyreliyor.
  Tüm geçmişte fark daha keskin: dar 2,21 → ayrisma900 1,48.
- **BULGU 2 (BEKLEYENLER #9 için önemli):** 900 bütçeli üçlü eşleşmiş McNemar ile
  **AYIRT EDİLEMİYOR** — acgozlu 37 vs ayrisma 39 (p=0,500), acgozlu 37 vs bot1 35 (p=0,851),
  ayrisma 39 vs bot1 35 (p=0,572). n=66 ayak. **Nominal sıralamayı sonuç sanma.**
  - İzlenecek iki nominal işaret (İDDİA DEĞİL): (a) ayrışma, açgözlünün tuttuğu hiçbir ayağı
    kaçırmamış (yalnız-açgözlü 0, yalnız-ayrışma 2) ve biraz daha az atla; (b) **bot1_900
    piyasaya HİÇ bakmadan başa baş gidiyor** (3,6 atla 35 vs 4,0 atla 37) — bot2'nin
    ağırlığının %82'si piyasadanken dikkat çekici. bot1_900 zaten bunu ölçmek için kuruldu.
- **BULGU 3:** kapsam merdiveninde tek anlamlı adım genis→genis900 (p=0,031, +6 isabet).
  Eklenen her at ~0,12-0,17 ayak isabet satın alıyor, merdiven boyunca sabit.
- **PARA:** eşleşmiş 11 Altılı'da hiçbiri 6/6 yapmadı → yedisi de −%100. Tüm geçmişte yalnız
  orta (1 isabet) ve acgozlu900 (2 isabet) gelir üretti; 1-2 olaydan hüküm çıkmaz.
- **ÖZET GERİLİM:** dar en iyi seçiyor ama 41 kuponda bir kez bile 6/6 yapamadı (sıfır gelir);
  geniş olanlar ara sıra tamamlıyor ama bedelini çıkaramıyor. **İyi seçmek ile kazanmak farklı
  şeyler ve biz birincisinde iyiyiz.** K52/K72'nin bulgusuyla tutarlı.

**K88 — Kupon genişliği modelin güveninden DEĞİL, bütçenin 6. kökünden geliyor. Saha
büyüklüğü hiç fiyatlanmıyor.** (Kullanıcı sordu: "sistem ayaklardaki at sayısını dikkate
alıyor mu?")
- **Kodda hiçbir dağıtıcı saha büyüklüğünü AÇIKÇA kullanmıyor.** `kupon_kur` kümülatif kapsama
  bakar, açgözlü/ayrışma olasılık şekline; saha yalnızca üst sınır olarak geçer
  (`k[j] >= len(sr[j])`).
- **Kapsam ailesi saha büyüklüğünü fiiliyatta da GÖRMEZDEN geliyor.** Saha 4-7'den 12+'ya
  (üç kat) çıkarken seçilen at sayısı sabit:
  | config | saha 4-7 | 8-9 | 10-11 | 12+ | korelasyon |
  |---|---|---|---|---|---|
  | dar | 1,8 | 1,6 | 1,6 | 1,7 | −0,04 |
  | orta | 2,2 | 2,1 | 2,1 | 2,3 | +0,17 |
  | genis | 2,4 | 2,5 | 2,6 | 2,5 | +0,02 |
  | genis900 | 3,1 | 3,0 | 3,1 | 3,0 | −0,15 |
- **SEBEP (asıl bulgu): genişlik = bütçenin 6. dereceden kökü.**
  `24^(1/6)=1,70` · `96^(1/6)=2,15` · `288^(1/6)=2,58` · `900^(1/6)=3,11` — gözlenen
  ortalamalarla birebir. Yani **kapsam eşiği (0,75) ve banker eşiği (0,70) pratikte neredeyse
  hiç bağlayıcı olmuyor**; her seferinde kombinasyon tavanı bağlıyor ve kuponu altı ayağa
  eşit bölüyor.
  → **Kullanıcının 25 Tem'deki "her ayakta aşağı yukarı aynı sayıda at var" gözleminin
  gerçek sebebi budur** (K65'te budayıcıya bağlanmıştı; kök neden bütçe aritmetiğidir,
  model kararsızlığı değil).
- **Açgözlü/ayrışma tepki VERİYOR:** küçük sahada 2,5 at, büyük sahalarda ~4,0-4,4
  (korelasyon +0,13). Kalabalık sahada olasılık yayvanlaşır → eklenen at daha çok olasılık
  satın alır → açgözlü kendiliğinden oraya kayar. Saha büyüklüğünü dolaylı fiyatlıyor.
- **SAHA ÖNEMLİ Mİ? EVET (orta ile ölçüldü):**
  | saha | ort.at | isabet | rastgele | kazanç |
  |---|---|---|---|---|
  | 4-7 | 2,2 | **%65,4** | %35,1 | 1,86 |
  | 8-9 | 2,1 | %51,9 | %24,0 | 2,16 |
  | 10-11 | 2,1 | %43,9 | %20,5 | 2,14 |
  | 12+ | 2,3 | **%36,4** | %16,5 | 2,21 |
  İsabet %65→%36 düşerken at sayısı sabit. **Kazanç sütunu DÜŞMÜYOR** (hatta hafif artıyor)
  → model kalabalık sahada kötüleşmiyor; 14 attan 2 seçmek 6 attan 2 seçmekten doğası gereği zor.
- **SONUÇ:** Altılı altı ayağı birden ister → zincirin en zayıf halkası belirler. 5 atlık ayakta
  zaten %65'teyiz, 14 atlık ayakta %36'dayız; ikisine eşit at yazmak israf. **Kullanılmayan
  bir kaldıraç var: genişliği küçük sahalardan büyük sahalara kaydırmak.** Kod DEĞİŞMEDİ;
  BEKLEYENLER #9'a dördüncü aday olarak yazıldı.

**K89 — Dört 900'lük config'in eşleşmiş karşılaştırması (13 Altılı / 78 ayak, çift doğrulama).**
Tüm sayılar iki bağımsız yolla doğrulandı: canlı sonuçlar defter'den satır satır yeniden
hesaplandı (312 satır, 0 uyumsuzluk); bot1'in 6/6'sı resmî kombo ile ayrıca teyit edildi.
- **bot1_900 6/6 yaptı (03.08 BURSA-1, 19.283,18 TL)** → eşleşmiş kümede tek para kazanan
  (ROI +%39,3 — TEK olaydan, K83 tuzağı hatırda). Kritik an 2. ayak: kazanan #4 (6,90) —
  bot1 yazdı, ÜÇ kamu config'i birden kaçırdı. Kupon dağılımı: bot1 1×6/6 + 4×5/6 (13'te 5
  tepe); diğer üçünün toplamı 2×5/6.
- **Karakterler:** bot1 = sürpriz avcısı (13 benzersiz ayak; kazanan 15+ oranlıysa %42 vs
  diğerleri %25; ama favoriyi kaçırıyor — 5/6'larının 2'sinde yatan ayakta piyasa favorisi
  vardı, biri 1,50'lik). acgozlu900 = **0 benzersiz ayak**, KAZANÇ en düşük (1,31), hiç 5/6'sı
  yok, orta banda sıkışık. ayrisma900 ≈ açgözlünün üstkümesi (%71 birebir aynı kupon, Jaccard
  0,89; farklılaştığında 3-0 ayrışma lehine — K87'deki 2-0 büyüdü, yön dönmedi, p=0,25).
  genis900 = 8-15 oran bandında 0/7 (eşit bölme aritmetiği orta-pahalı sürprizi hiç almıyor).
- McNemar'da hiçbir çift anlamlı değil (en düşük p=0,25) — nominal sıralama hüküm değil.
- K79 notu: açgözlünün 6. ayak zaafı bu kümede görünmüyor (%62) — erken dönem verisiydi;
  λ ölçümü yine de sürüyor (BEKLEYENLER #9).

**K90 — Birleşim kuponu backtest edildi: KRİTER GEÇİLEMEDİ, canlıya ALINMADI.
Açgözlü iptal EDİLMEDİ (kontrol grubu); emeklilik kriteri önceden bağlandı.**
Kullanıcı önerdi (3 Ağu): bot1 kalsın, açgözlü iptal, K89 sentezinden yeni kupon (bütçe 2x'e
kadar). Konuşuldu; şu plan onaylandı:
- **Açgözlü iptal edilmedi.** İki gerekçe: (a) n=13 kuponla kazanan seçmek K87'nin kendi
  uyarısını çiğner; (b) acgozlu900, ayrisma900'ün **kontrol grubu** — silinirse "ayrışma
  ağırlığı işe yarıyor mu" sorusu (şu an 3-0, p=0,25) sonsuza dek ölçülemez kalır.
  **EMEKLİLİK KRİTERİ (önceden bağlandı):** 40 eşleşmiş kupon dolduğunda açgözlünün benzersiz
  ayak katkısı hâlâ 0 ise VE yalnız-X skoru hâlâ tek yönlüyse açgözlü kapatılır. BEKLEYENLER #9'da.
- **Birleşim tasarımı ÖNCEDEN sabitlendi:** her ayakta skor = max(bot1_norm, bot2_norm),
  normalize → aynı açgözlü dağıtım (`kupon_kur_birlesim`, altili_backtest.py — tek kaynak).
  Bütçe 1800. Başka varyant taranmadı (tek değişken ilkesi). **Karar kriteri sonuç görülmeden
  koda yazıldı:** birlesim1800, 1800'lük iki tek-bot kontrolünün İKİSİNDEN de hem ayak
  isabetinde hem 6/6'da düşük olmamalı.
- **Backtest (1433 OOS olay, sadece 6/6 öder, birim 1,25):**
  | config | ayak isabet | 6/6 | 5/6 | ROI | ort.temettü |
  |---|---|---|---|---|---|
  | acgozlu1800_bot2 | **%77,9** | **300** | 575 | −61,1 | 4.027 |
  | birlesim1800 | %76,7 | 259 | 590 | −60,1 | 4.778 |
  | acgozlu1800_bot1 | %72,1 | 188 | 474 | −29,2 [GA −61..+17] | 11.694 |
  - vs bot2-kontrol: ayak KALDI, 6/6 KALDI; eşli fark **anlamlı** (yalnız-birleşim 319,
    yalnız-kontrol 420, p=0,0002). vs bot1-kontrol: geçti — ama kriter İKİSİNİ de istiyordu.
  - **SONUÇ: RED — birlesim1800 canlıya alınmadı.** Aynı sonuç 900 bütçede de (189 vs 225,
    p=0,0001) → mekanizma sorunu, bütçe sorunu değil.
- **Başarısızlığın mekanizması (ÖLÇÜLDÜ, K85 dersi):** birleşimin kaybettiği 420 ayakta kazanan
  medyan **bot2-sırası 4** (dağılım 2-5'te yoğun); kazandığı 319 ayakta medyan **bot1-sırası 3**.
  Yani max-birleşim, bot2'nin orta sıralarını (piyasa bilgisi taşıyan bant) feda edip bot1'in
  tepesini alıyor; takas net −101 ayak. **K89'daki tamamlayıcılık gerçek ama max-birleşim onu
  kupona çevirmenin doğru yolu değil** — bot1'in benzersiz yakalayışları, bot2'nin orta
  bandından daha seyrek.
- ROI tarafında birleşim ile bot2-kontrol başa baş (−60 vs −61; birleşimin temettüsü daha
  yüksek) — ama karar İSABET kriteriyle bağlıydı ve sonuca bakıp kriter değiştirilmez.
- **NET DURUM: canlı sistem DEĞİŞMEDİ.** 7 config aynen; bot1 olduğu gibi; açgözlü emeklilik
  kriteriyle izlemede. `kupon_kur_birlesim` kodda duruyor (ileride farklı birleştirme
  denenirse zemin hazır), canlıda KULLANILMIYOR.

**K91 — "Bütçeyi 1800 yapsak 5/6'lar 6/6 olur muydu?" — ÖLÇÜLDÜ: %15-16 dönüşüyor,
YÜKSEK ÖDÜLLÜLER DÖNÜŞMÜYOR (77'de 3).** Kullanıcı sordu (3 Ağu); 1433 OOS olayda dört
config'in arşiv karşılığı 900 ve 1800 bütçeyle koşuldu, geçişler sayıldı.
| config | P(6/6) 900→1800 | 5/6@900 | dönüşen | marjinal ROI (ikinci 900) |
|---|---|---|---|---|
| genis | %12,1→%17,2 | 404 | 65 (%16) | −%59,8 |
| acgozlu | %15,7→%20,9 | 527 | 80 (%15) | −%58,2 |
| **bot1** | %8,6→%13,1 | 405 | 63 (%16) | **−%40,0** |
| ayrisma | %15,0→%21,1 | 533 | 87 (%16) | −%56,7 |
- **P(6/6) her config'de ~+5 puan artıyor AMA ikinci 900'ün marjinal ROI'si ilkiyle aynı
  sızıntıda** (~−%57-60; bot1 −%40). Kesinti duvarı artan her liraya aynı oranda uygulanır;
  bütçe büyütmek sızıntı ORANINI değiştirmez.
- **ASIL BULGU:** 100bin+ ödeyen 77 büyük-ödüllü 5/6'dan 1800 ile yalnız **3'ü** dönüştü.
  Anatomi: dönüşen 5/6'larda kaçan kazanan kendi sıralamada medyan **4.** (ucuz — medyan
  temettü 3-4bin); büyük ödüllülerde medyan **9.** Matematik: 2x bütçe = ayak başına 2^(1/6)
  ≈ **1,12x** genişlik (2-3 ayağa birer at) → 4.'yü yakalar, 9.'yu yakalamaz. 9.'ya inmek
  ~5-10x ister, o noktada bedel ödülü aşar (K83).
- **YORUM (kullanıcının sürdürülebilirlik çerçevesi):** "5'te kaldım, az kaldı" hissi bu
  ölçümle çürüdü — **5/6 bir yaklaşma sinyali DEĞİL.** Yüksek ödüllü 5/6'da kaçan at 9.
  sıradaysa "az kalmadı, beş ayak şans güldü" doğru okumadır. 1800'ün satın aldığı 6/6'lar
  tam da ucuz olanlar (kaçan yakınsa herkes yakındır → temettü düşük). Sürdürülebilir yol
  bütçe kolundan geçmiyor; aday adresler: yeni ürün (7'li, K85) ve devir anları (K84/K85).
- Canlı sistem DEĞİŞMEDİ; bütçeler 900 kaldı.

**K92 — BEKLEYENLER #9 TETİĞİ ATEŞLENDİ: uzak ayak gerçekten bozuyor. `acgozlu_v2` canlıya
alındı (8. config).** 31 Tem'de kuralı sonuç görmeden bağlamıştık: *"FARK'ın %90 GA'sı sıfırdan
ayrılana kadar hiçbir şey değişmez."* 7 Ağu'da ayrıldı.
- **Eşleşmiş ölçüm (aynı koşunun uzak ve yakın fotoğrafı), n=87 koşu:**
  | | λ | %90 GA |
  |---|---|---|
  | UZAK (>75 dk, ayak 3-6) | **0,650** | [0,465 .. 0,875] → **1'i İÇERMİYOR** |
  | YAKIN (≤75 dk, ayak 1-2) | 0,980 | [0,765 .. 1,220] → 1'i içeriyor |
  | **FARK** | **−0,330** | **[−0,545 .. −0,135] ANLAMLI** |
  60 dk eşiğiyle de aynı (n=97, fark −0,320 [−0,505..−0,135]). 31 Tem'de n=16 ve GA sıfırı
  içeriyordu; veri 5 katına çıkınca ayrıldı.
- **TAM λ(T) EĞRİSİ KURULAMADI — ve kurulmadı.** 7 mesafenin hepsinde fotoğrafı olan koşu
  yalnız 24; ölçülen eğri monoton bile değil (30dk 0,820 · 120dk 0,690 · **150dk 0,865** ·
  180dk 0,750) ve mesafe farklarının **hiçbiri** anlamlı değil. Bu bir eğri değil gürültü;
  6 parametreli λ tablosu kurmak doğrudan overfit olurdu (K33/K52 yasağı) → **REDDEDİLDİ.**
  Yerine iki seviyeli tasarım: tek ölçülmüş parametre λ_uzak = 0,65.
- **λ_yakın = 1,0 seçildi** (ölçülen 0,98, GA null'u içeriyor). Gerekçe: (a) GA 1'i içeriyor,
  (b) böylece acgozlu_v2 ile acgozlu900 arasındaki **her fark yalnızca uzak-ayak
  düzeltmesine** atfedilebilir — temiz atıf.
- **BACKTEST EDİLEMEZ** (K90'dan farkı bu): arşivde gün-içi oran serisi yok, `oran_log` zaten
  bu yüzden var. Yapılabilen tek kontrol geriye dönük **iç-örneklem** sağlamasıydı.
- **Geriye dönük kontrol (17 Altılı, 31 Tem'den beri, kupon-anı fotoğraflarıyla):**
  ayak isabeti v1 63/102 (%61,8) → v2 65/102 (%63,7); eşleşmiş yalnız-v1 3 / yalnız-v2 5,
  **p=0,727 (anlamlı DEĞİL)**. 5/6: 3→4. Ort. kombo 869→860 (bütçe korunuyor).
  **Tasarım niyeti DOĞRULANDI:** yakın ayak 4,41→2,97 at (daraldı), uzak ayak 4,00→**4,74** at
  (genişledi). Sentetik testte de altı ayak birebir aynı girdiyken 3-3-3-3-3-3 → 3-1-4-4-4-4.
  *Bu iç-örneklem sağlamasıdır, doğrulama değil — λ aynı dönemden ölçüldü. Amacı "tasarlandığı
  işi yapıyor mu + bariz zarar var mı" idi; ikisi de cevaplandı.*
- **CANLIYA ALINDI:** `acgozlu_v2` (kombo 900, dağıtım "kalibre", puan bot2, aile "kalibre").
  Mevcut 7 config'e DOKUNULMADI. Ölçüm ileri-yönlü: acgozlu900 ile ayak-ayak kıyaslanacak
  (tek fark uzak-ayak düzeltmesi).
- **BEKLENTİ (önceden yazıldı):** ROI'yi kurtarmayacak (K93). Değeri para değil cevap:
  "eskimeyi düzeltmek ayak isabetini artırıyor mu?" v3 (banker hak edilsin) ve v4 (saha
  genişliği) BEKLETİLDİ — tek seferde tek değişken.

**K93 — Kâğıt ROI backtest'e yakınsadı: +%18,8 → −%33,3. Ölçüm aygıtı çalışıyor.**
31 Tem'de kullanıcı "+%18,8, kardayız" demişti; o gün 106 kuponun 4'ünün gelirin %100'ünü
ürettiğini, P(≥+%18,8)=%9,2 olduğunu ve gerçekte −%19,4 olan bir stratejinin bile 5 ay sonra
%25,7 ihtimalle pozitif görüneceğini hesaplamıştık. **Bir hafta içinde gerçekleşti.**
| tarih | kümülatif Altılı ROI |
|---|---|
| 23 Tem | +%1394 (ilk 6/6) |
| 30 Tem | **+%18,8** |
| 2 Ağu | −%49,4 |
| 6 Ağu | **−%33,3** |
- **Yakınsama iki üründe birden:** Altılı −%33,3 vs backtest −%32 (K52). Ganyan (955 kâğıt
  kupon) **−%25,4** vs ganyan kesintisi %25,5 (K46). İki bağımsız üründe teori ne diyorsa o.
- **YORUM (kullanıcının sürdürülebilirlik çerçevesi):** bu başarısızlık değil, **ölçüm aygıtının
  doğrulanması**. Sistem kenarı olmayan bir oyunda tam kesinti kadar kaybediyor. "Kupon şeklini
  iyileştirerek kâra geçme" yolu bu tabloyla kapandı — K83'te de ölçülmüştü (hiçbir genişlik
  kârlı değil, N=9'da 22/22 tutturup −%74).
- **Yön:** kalan iki açık adres ürün tarafında — **7'li ganyan** (2026'da çıkmış YENİ ürün,
  kalabalık kalibre olmamış, 91 devir; K85) ve **4'lü ganyan** (kısa zincir; BEKLEYENLER #2).
  İkisi de arşivden çıkarılabilir → **backtest EDİLEBİLİR**, acgozlu_v2'nin aksine.

**K94 — Ürün bazında kesinti ÖLÇÜLDÜ: 4'lü/5'li Altılı'dan sadece 2-3 puan iyi, 7'li EN KÖTÜ
(%57,6). "Yeni ürün fırsatı" hipotezi ÇÜRÜDÜ.** K86'da TJK'nın oranı yayımlamadığını bulmuştuk;
ölçümle çıkarıldı.
- **VERİ ALTYAPISI KURULDU:** `veri/nli_ganyan.csv` — ham arşivin 4.232 kartından çıkarılan
  **27.442 olay** (3/4/5/6/7'li ganyan; tarih, pist, ayak race_kod'ları, kazanan kombo, temettü,
  devir). Yapı çözüldü: **temettü bahsin BİTTİĞİ koşuya ilişir, ayaklar o koşuda biten N ardışık
  koşudur.** Fizibilite: çıkarılan olayların **%99,1-100'ünde** ayaklar gerçek kazananlarla
  doğrulandı. Mevcut hiçbir dosya değiştirilmedi.
- **DEVİR ORANLARI (asıl sürpriz):**
  | ürün | ödendi | devir | devir oranı |
  |---|---|---|---|
  | 3'lü | 8.060 | 0 | %0 |
  | 4'lü | 5.691 | 0 | %0 |
  | 5'li | 6.516 | 3 | %0,05 |
  | 6'lı | 6.789 | 24 | %0,35 |
  | **7'li** | 255 | **104** | **%29,0** |
- **İKİ ARTIFAKT YAKALANDI VE DÜZELTİLDİ (ilk tablo yanıltıcıydı):**
  1. **Enflasyon:** tarihsel temettüleri bugünün birim fiyatıyla bölmek kesintiyi 2021'de %57,
     2026'da %15 gösteriyordu. Kesinti böyle davranmaz — birim fiyatlar da o yıllarda düşüktü.
     K73'te aynı tuzağa düşülmüştü. **Çözüm: yalnız 2026.** (7'li zaten sadece 2026'da var →
     adil kıyas ancak böyle olur; ham tablo 7'li'yi *en ucuz* gösteriyordu, tam ters.)
  2. **Kalibrasyon üstel olmalı:** ganyan-türevli P'nin ayak başına yanlılığı k ise N ayaklı
     üründe k^N birikir → sabit fark düzeltmesi YANLIŞ. `log(1−kesinti_est) =
     log(1−kesinti_true) + N·log k`; k, 6'lı üzerinden çözüldü (**k=0,978**, ayak başına
     P'yi %2,2 şişiriyor).
- **SONUÇ (2026, standart tarifeli pistler, 2.526 olay):**
  | ürün | n | KALİBRE KESİNTİ | %90 GA |
  |---|---|---|---|
  | 3'lü | 712 | %45,4 | [43,1 .. 46,8] |
  | 4'lü | 402 | %45,6 | [41,0 .. 47,8] |
  | 5'li | 518 | %46,8 | [43,8 .. 49,0] |
  | 6'lı | 662 | %48,6 | *(kalibrasyon çapası — doğrulama değil)* |
  | **7'li** | 232 | **%57,6** | **[51,8 .. 62,7]** |
- **KARARLAR:**
  - **7'li REDDEDİLDİ.** "Yeni ürün, kalabalık kalibre olmamış" hipotezi (K85) çürüdü:
    kesintisi en yüksek (%57,6, GA 6'lı'nın üstünde), birim fiyatı en pahalı (2,00 TL =
    Altılı'nın 1,6 katı) ve genişlik 7. kuvvetle büyüyor. %29 devir oranı ürünün *zorluğunun*
    göstergesi, fırsatın değil — devreden para yeni çekilişte yine %57,6 kesintiyle karşılaşıyor.
  - **4'lü/5'li: heyecan yok.** Altılı'dan 2-3 puan iyi, güven aralıkları örtüşüyor. Bizim
    ölçülmüş kenarımız SIFIR (K52/K93) → 45 ile 49 arasındaki fark −%45 ile −%49 kayıp demek.
    Kupon sistemi kurmaya değmez.
  - **Ürün kolu KAPANDI.** Kesinti duvarı 3'lüden 7'liye kadar %45-58 bandında; hiçbir ürün
    "sürdürülebilir kazanç" için yapısal açıklık sunmuyor.
- **DÜRÜSTLÜK NOTU:** 6'lı satırı tanım gereği %48,6 çıkar (çapa). Diğerlerinin değeri
  "ayak başına yanlılık ürünler arası aynı" varsayımına dayanır. Ama SIRALAMA bu varsayımdan
  görece bağımsız ve 7'li'nin kötülüğü çok belirgin (ham iade 0,363 vs 6'lı 0,449).

**K95 — Ayrışma mekanizması kuponu ancak %24 kıpırdatıyor: ayrisma900 bir BULGU değil,
GÜÇSÜZ BİR TEST.** Kullanıcı fark etti (7 Ağu): "açgözlü ve ayrışma neredeyse tıpatıp kupon
yapıyor". Ölçüldü, doğru — ve sebebi bulundu.
- **Örtüşme (156 ortak ayak / 26 Altılı, w=1,0):** birebir aynı ayak **118/156 = %75,6**
  (K89'da %71'di, veri büyüdükçe arttı) · ortalama Jaccard **0,916** · ayak genişliği farkı
  ortalama −0,08 at · **Altılıların %50'sinde altı ayağın altısı da birebir aynı.**
- **SEBEP (mekanizma teşhisi):** ağırlık çarpanı `1 + w·D`. Ölçüm: D ortalaması 0,239,
  **bir Altılı içindeki ayaklar arası std yalnız 0,070**; Altılı-içi en yüksek/en düşük çarpan
  oranı medyan **1,166**. Yani altı ayağın ağırlıkları birbirinden ancak %17 farklı.
  Açgözlünün kazanç/bedel oranları arasındaki farklar çoğu zaman bundan büyük → sıralama
  değişmiyor. **w=1,0 mekanizmayı fiilen etkisiz bırakıyor.**
- **Sonuç okuması:** ayrıştığı 38 ayakta skor yalnız-açgözlü 2 / yalnız-ayrışma 4 (p=0,688).
  Yön K87'den beri hep ayrışma lehine (0-2 → 0-3 → 2-4) ama hiç anlamlı olmadı — çünkü test
  edilen ayak sayısı 38. **Bu bir tasarım kusuru, bulgu değil.** 500 ayakta bile ~120 ayrışma
  olur; bu dozla soru muhtemelen KALICI OLARAK cevapsız kalır.
- **w=1,0 K68'de BİLEREK sabitlenmişti** (en iyi w'yi seçmek overfit olurdu). Şimdi w'yi
  yükseltmek meşru olabilir AMA yalnızca **sonuçtan bağımsız** bir ölçütle (ör. "ayakların
  ~yarısı farklılaşsın"), isabete bakarak DEĞİL. Karar kullanıcıya bırakıldı; **kod
  DEĞİŞMEDİ.**

**K96 — Harman ağırlıkları (α/γ) DEĞİŞMEMELİ: yürüyen-ileri testle doğrulandı. bot1'in katkısı
gerçek ama çok küçük.** Kullanıcı sordu: "kupon bazında verilere bakınca bu oranlarda değişiklik
gerekli mi?"
- **YÖNTEM NOTU:** kupon bazında cevaplanamaz — bot1_900'ün +%105 ROI'si 2 olaydan geliyor
  (K93 dersi). Doğru alet **ayak seviyesi**: 2026'da 2.513 koşu. Dürüst kurulum: mevcut
  ağırlıklar 2024'te fit edilmişti → **2025'te yeniden fit edildi, ikisi de 2026'da test edildi.**
- **Ağırlıklar yıllar arası KARARLI:**
  | | α | γ | bot1 payı |
  |---|---|---|---|
  | mevcut (2024 fit, canlıda) | 0,208 | 0,950 | %18 |
  | 2025'te yeniden fit (havuz) | 0,200 | 0,960 | %17 |
  | İngiliz ayrı | 0,240 | 0,940 | %20 |
  | Arap ayrı | 0,180 | 0,960 | %16 |
- **2026 TESTİ (koşu başına ort. log-olabilirlik):** yeniden-fit ağırlıklar mevcut olanlardan
  **hiç iyi değil** — fark +0,00014 (havuz), −0,00037 (İngiliz), −0,00051 (Arap);
  **%95 GA'ların hepsi sıfırı içeriyor.** → **DEĞİŞİKLİK GEREKSİZ.**
- **ASIL BULGU — bot1'in katkısının büyüklüğü:**
  | | log-olabilirlik / koşu |
  |---|---|
  | harman (0,21/0,95) | **−1,7674** |
  | yalnız kamu | −1,7749 (harman +0,0075 iyi) |
  | yalnız bot1 | −1,9300 (harman +0,163 iyi) |
  bot1, kamuya göre kazanan atın tahmin olasılığını ortalama **%0,75** artırıyor. Gerçek ama
  minik. bot1 tek başına belirgin KÖTÜ.
- **bot1_900 HAKKINDAKİ YANILGI DÜZELTİLDİ:** 25 benzersiz ayak "bot1 daha iyi" demek değil,
  **"bot1 FARKLI"** demek. Farklı ≠ iyi. Tahmin gücü zayıf; ama kalabalıktan koptuğu için
  tuttuğunda az kişiyle bölüşüyor (iki 6/6'sının temettüleri bunu gösteriyor) — K67'nin öngörüsü.
- **bot1 ağırlığını artırmanın mantığı isabet değil FİYAT olurdu** (bilerek isabetten feragat
  edip ayrışma satın almak). O kol K75'te test edildi: `skor = bot2/AGF^λ`, λ=1'de 1318 olayda
  **sıfır** isabet. **Kapalı.**
- **BEKLEYENLER #6 (25 Eyl'de ağırlıkları yeniden fit et) için erken cevap:** yeniden fit
  gereksiz görünüyor. Madde kapatılMADI (tetiği tarih bazlı) ama bu ölçüm oraya not düşüldü.

**K97 — Sayfadaki "sistem sırası" YARIŞ ANININ sırasıydı; KARAR ANININ sırası artık ayrı
gösteriliyor.** Kullanıcı 9 Ağu'da sordu: "bu liste kupon kurma anındaki sıralama mı, yoksa
koşudan hemen önceki münferit sıralama mı?" Cevap: **koşu anınınki** — ve bu, tek tek vaka
yorumlarını sistematik olarak yanıltıyordu.
- **MEKANİZMA:** `_tum_siralama_html` sıralamayı defter.csv'deki `model_rank`'ten alıyordu;
  defter satırı **postaya 5 dk kala** yazılır (takip.py, `--dk 5`). Kupon ise Altılı'nın **ilk**
  ayağından ~30 dk önce, **tek seferde** kurulur → 6. ayağın kararı **2-3 saat** önceden verilir.
  Hücrelerdeki `sis/kamu` notasyonu da (`ro.at_bilgi`) aynı kaynaktan geliyordu.
- **KANIT (09.08 İstanbul 2. Altılı, kupon 15:14):** kupon anı ile posta anı arasında piyasa
  sırası değişimi ayak ayak — 15 dk kala 6/11 · 45 dk 9/10 · 75 dk 7/9 · 105 dk 5/7 ·
  135 dk 0/5 · **165 dk 13/13**.
- **YORUMU TERSİNE ÇEVİREN İKİ VAKA (aynı günden):**
  | koşu | kazanan | sayfada (yarış anı) | kupon anında |
  |---|---|---|---|
  | 6 | #1 JAZZ RUNNER | sistem **2.** | 7 atın **6.**'sı (oran 10,80 → 2,85) |
  | 8 | #5 ARNAVUT KIZ | sistem **10.**/13 | **2.** (oran 4,45 → 16,20) |
  Yani "kendi 2. atını yazmamış" görüntüsü yanlıştı (karar anında sondan ikinciydi), "10. atı
  yazmış" görüntüsü de yanlıştı (karar anında 2. sıradaydı). **Kararı yargılarken doğru cetvel
  kupon anıdır; sonucu okurken doğru cetvel yarış anıdır.**
- **YAPILAN:**
  1. `veri/altili_kupon_ani.csv` — kupon kurulurken kullanılan vektör (bot1/bot2/kamu/oran +
     dk_kala) **aynen** kaydedilir (`kaynak='canli'`). Geri kurulmuyor, varsayım girmiyor.
  2. `kod/kupon_ani_geri_kur.py` — geçmiş için: oran_log'un kupon anına en yakın anlık
     görüntüsü + defter'deki bot1 (zamandan bağımsız) + o günün **rapor başlığındaki** α/γ ile
     `bot2 = softmax(α·ln bot1 + γ·ln p_kamu)`. Yeniden fit YOK. 64 Altılının **51'i** geri
     kuruldu; 20-24 Tem'in 13'ünde oran günlüğü olmadığı için **geri kurulMADI — uydurulmadı**,
     sayfada açıkça öyle yazıyor. Geri kurulanlar `[geri kurulan]` etiketiyle gösterilir.
  3. Sayfada her ayak için **İKİ ayrı sıralama satırı**, ikisi de **koşu numarasıyla** başlar.
  4. Hücrelerde `K<sıra> Y<sıra>`; ikisi 3+ sıra ayrılırsa **turuncu** (piyasa kupondan sonra
     ciddi kaymış demektir — K76/K80/K92 sürükleme).
- **YAN DÜZELTME:** ayak satırındaki "(defter kaydı yok)" metni **yanlıştı** — kayıt vardı,
  yalnız `defter.sonucla()` gün sonunda (son posta +40 dk, takip.py) bir kez çalıştığı için
  henüz sonuçlanmamıştı. "(sistem sırası gün sonu işlenecek)" oldu. Ayrıca kazanan ✓ işareti
  artık Altılı tarafındaki `kazanan`'dan da çizilebiliyor → gün içinde de görünüyor.
- **BU HATANIN GEÇMİŞE ETKİSİ (dürüstlük notu):** sayfaya bakarak yapılan ayak-ayak yorumlar
  bu yanlılığı taşır — **K79'un "son ayakta sistemin 8. atını tek yazmış"** tespiti dahil.
  K92'nin λ ölçümü oran_log'dan eşleşmiş yapıldığı için **o bulgu ayakta**; etkilenen, tek tek
  vaka anlatılarıdır. Bundan sonra vaka incelemesi K sütunundan okunacak.
- **KAPSAM ve İKİ CETVELİN AYRIŞMASI (ölçüldü, 2026-08-09):** 384 ayağın **258'inde** kupon
  anı kaydı var (126'sında yok: 78'i 20-24 Tem'de oran günlüğü henüz yokken, 48'i günün ilk
  Altılısının uzak ayakları — oran günlüğü o ayakları kupon anında henüz loglamamıştı; bunlar
  ileriye dönük canlı kayıtla kapanır). Eşleşen 2.508 at kaydında **K ile Y sırası yalnız
  %30 aynı**, %48'i 1-2 sıra oynamış, **%22'si 3+ sıra** (turuncu eşiği). Postaya kalan süreye
  göre 3+ kayma oranı: <30 dk **%15** · 30-60 %18 · 60-90 %21 · 90-120 %19 · **120+ dk %32**
  (ortalama mutlak kayma 1,17 → 2,00 sıra). Yani iki cetvelin ayrışması **mesafeyle büyüyor** —
  K76/K80/K92 sürükleme bulgusunun bağımsız bir teyidi.
- **BEKLEYENLER #9 (acgozlu_v2 ileri ölçümü) bu sütun olmadan doğru okunamazdı** — v2'nin tek
  farkı zaten uzak ayak düzeltmesi; kıyas cetveli yarış anı olursa düzeltmenin etkisi görünmez.

**K98 — CANLIYA CIKIS ANALIZI: "bot1 + bir alternatif" plani ÖLÇÜMLE DÜŞTÜ; kalan tek
savunulabilir canlı kupon `orta` (96 kombinasyon).** Kullanıcı 9 Ağu'da sordu: "canlı oynamak
için bot1 ve ona alternatif bir kupon gerekiyor, mevcut kupon sayımız canlıya çıkamayacak kadar
çok ve maliyetli — bot1 dışında 900'lüklerden hangisi? Seçmeyeceksek nasıl birleştiririz?"
Beş turluk backtest (OOS 2025-26, 1.433 olay, yalnız 6/6 öder, birim 1,25 TL).

**(a) DÖRT ADAY, TEK BAŞINA @900**
| kupon | ort.kombo | ayak | KAZANÇ | 6/6 | ROI | ort.temettü |
|---|---|---|---|---|---|---|
| genis900 | 732 | %70,0 | **2,04** | 173 | −55,2% | 3.393 |
| acgozlu900 | 862 | %74,3 | 1,89 | 225 | −64,0% | 2.469 |
| ayrisma900 | 862 | %74,3 | 1,88 | 215 | −64,0% | 2.589 |
| acgozlu_v2 | 862 | %74,6 | 1,86 | **234** | **−47,2%** | **3.483** |
| bot1_900 | 862 | %68,0 | 1,70 | 123 | −18,3% | 10.248 |
- **ayrisma900 elendi:** açgözlü ile eşleşmiş McNemar yalnız-ayrışma 119 / yalnız-açgözlü 124,
  **p=0,80** (8.598 ayak). K95'in canlı bulgusu backtest'te de doğrulandı: ayrı kupon değil, kopya.
- **acgozlu900 elendi:** v2 onu her para ölçüsünde geçiyor.

**(b) v2'nin SÜRPRİZİ ve KONTROLÜ — asıl mekanizma teşhis edildi.** v2'nin arşivde iyi çıkması
BEKLENMİYORDU: arşiv olasılıkları kapanış oranlarından gelir, düzeltilecek sürüklenme yoktur.
İki hipotez ayırt edildi (λ=0,65 @900):
| λ nereye | ROI | temettü |
|---|---|---|
| yok (açgözlü) | −64,0% | 2.469 |
| **geç ayaklara (3-6)** | **−47,2%** | **3.483** |
| tüm ayaklara | −65,2% | 2.452 |
| erken ayaklara (1-2) | −64,5% | 2.460 |
**Tekdüze düzleştirme hiçbir şey yapmıyor.** Etki tamamen *geç ayaklara genişlik vermekten*
geliyor → açgözlünün gerçek kusuru "sivri vektöre kanmak" değil, **son ayaklara sistematik
olarak az at yazmak**; bu kusur sürüklenmeden bağımsız olarak arşivde de var. λ=0,65 canlı
sürüklenme verisinden ölçülmüştü ([[K92]]), backtest'ten seçilmedi → bağımsız teyit.
**λ DEĞİŞTİRİLMEDİ:** tarama 0,50'yi daha iyi gösteriyor (−26,6%) ama backtest'e bakıp λ seçmek
K33/K52'nin yasakladığı overfit'tir. Tarama buraya teşhis için kondu, parametre seçmek için değil.

**(c) v2'nin ÜSTÜNLÜĞÜ BÜTÇEYE ÖZGÜ — küçükte tersine dönüyor.** (Bu ölçüm ilk cevabı düzeltti.)
| bütçe | genis (kapsam) | acgozlu_v2 |
|---|---|---|
| @96 | **−37,1%** | −64,4% |
| @288 | **−46,4%** | −65,0% |
| @900 | −55,2% | **−47,2%** |
v2 "daha iyi mekanizma" değil, **900'e özgü bir düzeltme**.

**(d) PORTFÖY (bot1_900 + X, iki kupon ayrı oynanır)**
| portföy | Altılı başına | en az bir 6/6 | ROI | ROI (en büyük 1 çıkınca) |
|---|---|---|---|---|
| + genis900 | 1.991 TL | 248 (%17,3) | −35,3% | −54,1% |
| + acgozlu900 | 2.154 TL | 277 (%19,3) | −41,2% | −58,6% |
| **+ acgozlu_v2** | 2.154 TL | **293 (%20,4)** | **−32,8%** | −50,2% |
| *kontrol: bot1_1800 tek* | 2.168 TL | 188 (%13,1) | −29,2% | −46,6% |
Önceden bağlanan iki ölçütü de v2 kazandı → **planın literal cevabı bot1_900 + acgozlu_v2.**

**(e) AMA bot1'in SAYISI YANILTICI — bu bugünün en önemli bulgusu.** En büyük kuponlar teker
teker çıkarılıp ROI yeniden hesaplandı:
| kupon | ROI | −en büyük 1 | −en büyük 3 | −en büyük 5 |
|---|---|---|---|---|
| **bot1_900** | −18,3% | **−53,2%** | −70,1% | −72,9% |
| bot1_1800 | −29,2% | −46,6% | −57,3% | −64,4% |
| v2_900 | −47,2% | −50,3% | −54,1% | −56,9% |
| genis900 | −55,2% | −57,5% | −61,4% | −64,8% |
bot1_900'ün 1.433 Altılıdaki **tüm getirisinin %43'ü TEK bir kupondan** (539.029 TL'lik temettü),
%63'ü ilk üçten. Medyan temettüsü 2.056 TL, Altılı başına bedeli 1.078 TL. Karşılaştır: genis900'de
en büyük kuponun payı %5, v2'de %3. **bot1 bir kenar değil, piyango biçimidir.** K67'nin "tuttuğunda
az kişiyle bölüşür" öngörüsü doğru ama bedeli getirinin tek olaya bağlanması. Canlı oyuncu birkaç
yüz Altılı oynar; o tek olayı görme olasılığı düşüktür → **bot1 canlı portföye KONMAMALI.**

**(f) BİRLEŞTİRME İŞE YARAMIYOR.** Üç bot2 kuponunu tek kupona indirmenin üç yolu (@900):
birleşim+buda 173 / −55,2% · çoğunluk(≥2/3) 214 / −62,8% · ortalama vektör 202 / −64,1% ·
en iyi tek (genis900) 173 / −55,2%. **"Birleşim+buda" genis900 ile 1.433 olayın 1.432'sinde
KELİMESİ KELİMESİNE aynı kupon (%99,9)** — birleşimi bütçeye budarken en düşük olasılıklı atları
atmak, tam olarak kapsam kuralının yaptığı şey. Diğer ikisi en iyi teklinden kötü.
K90'ın (bot1+bot2 birleşimi) reddiyle aynı yöne bakıyor.

**(g) ÇOĞALTMA DA İŞE YARAMIYOR — ve NEDENİ yapısal.** ("orta'yı birbirine alternatif çoğaltmak
mantıklı mı?")
| | kombo | bedel | 6/6 | ROI | ROI(−1) |
|---|---|---|---|---|---|
| **1 × orta@96** | 95 | 118 TL | 66 (%4,6) | **−35,5%** | **−44,4%** |
| 2 × orta@96 | 189 | 236 TL | 96 (%6,7) | −51,6% | −56,0% |
| 3 × orta@96 | 284 | 355 TL | 121 (%8,4) | −58,3% | −61,3% |
| 4 × orta@96 | 378 | 473 TL | 138 (%9,6) | −59,8% | −62,0% |
Aynı parayı tek kupona genişleterek vermek her seviyede daha iyi (@192: 90 isabet, −34,0%, 181 TL).
- **Bölme kuralı kontrolü:** üç kural denendi. "A ilk atlar / B sonraki atlar" ile "A tek sıralı /
  B çift sıralı" **birebir aynı sonucu verdi** (96 isabet, −51,6%) — çünkü diğer beş ayak ortakken
  iki kuponun BİRLEŞİMİ aynı kombinasyon kümesidir. **Tek ayakta bölmek = o ayağı genişletmek.**
  Aynı zamanda kodun doğruluk kontrolü.
- **Banker rotasyonu** (kullanıcının tarif ettiği şey; A: 1-3 dar/4-6 geniş, B: tersi):
  temettüyü **İKİYE KATLIYOR** (1.656 → 3.222, de-chalking gerçekten çalışıyor) ama isabet
  66 → 52 düşüyor. Net −41,5%, şans arındırılınca −59,7%. Fikir doğru yöne bakıyor, bedeli büyük.

**(h) TAVAN — sistemin neden kenar bulamadığının en temiz açıklaması.** Kupon zorunlu olarak bir
DİKDÖRTGENDİR (seçim kümelerinin kartezyen çarpımı). Kısıt olmadan "en olası N kombinasyon"
seçilebilseydi ne olurdu (heap ile k-en-iyi kombinasyon):
| | 6/6 | sıklık | ROI | ort.temettü |
|---|---|---|---|---|
| orta@96 (dikdörtgen) | 66 | %4,6 | **−35,5%** | **1.656** |
| tavan, 96 kombinasyon | **87** | **%6,1** | −56,3% | 864 |
| tavan, 192 kombinasyon | 133 | %9,3 | −54,5% | 1.178 |
| tavan, 288 kombinasyon | 164 | %11,4 | −57,6% | 1.335 |
Tavan %32-64 daha fazla tutturuyor ama **temettüsü yarısı** ve ROI'si ~21 puan kötü.
**En olası kombinasyonlar, herkesin oynadığı kombinasyonlardır; kapsamı büyütmek kalabalığa
katılmaktır.** Bunun tersi de doğru: **kuponun dikdörtgen olma zorunluluğu bir handikap değil,
kazara işleyen bir kalabalıktan-kaçınma mekanizmasıdır** — ikinci tercihlerin çapraz çarpımlarını
almaya zorlar, ödeyen kombinasyonlar da onlardır.
Bu, K65'i yeni bir açıdan açıklar: açgözlü isabeti maksimize ederek TAVANA doğru yürür, bu yüzden
daha çok tutturur ve daha az kazanır (185→225 isabet, ROI −41→−55) — ölçülen tam olarak budur.
**Kapsam ile fiyat bu havuzda BİRBİRİNE TERS çalışır ve hiçbir noktada sıfırın üstüne çıkmaz.**

**(i) KARAR / TAVSİYE**
- **Canlıya çıkılacaksa: tek kupon, `orta` (kapsam 0,75 / 96 kombinasyon), Altılı başına 118 TL.**
  Şansa en az bağımlı olan o (ROI(−1) −44,4% ile birinci; getirisinin yalnız %5'i en büyük
  kupondan). KAZANÇ'ı en yüksek olanlardan (2,42). 22 Altılıda bir 6/6, tutunca bedelin ~14 katı.
  Ortalama 42 TL/Altılı kaybettirir.
- **bot1 canlı portföye konmaz** (e maddesi). **Çoğaltma yapılmaz** (g). **Birleştirme yapılmaz** (f).
- Kapsam eşiği kontrolü: 0,75 ile 0,95 arasında fark yok (bütçe zaten bağlıyor) → öneri
  **canlıda hâlihazırda var olan `orta` config'idir**, yeni config gerekmez.
- **DÜRÜSTLÜK NOTU:** tabloda @192'nin @96'dan iyi görünmesi (−34,0 vs −35,5) BULGU DEĞİLDİR —
  dört değerlik taramanın en iyisi ve GA'lar iç içe ([−53,2,−12,9] vs [−58,1,−7,6]). λ için
  söylenenin aynısı: taramadan bütçe seçmek overfit. Doğru okuma: **96-192 bandı aynı, 288'den
  itibaren bozuluyor.**
- **HİÇBİR KOD/CONFIG DEĞİŞMEDİ.** Bu karar bir ölçüm kaydıdır; canlıya çıkma kararı 25 Eyl'e
  bağlı ([[K42]]/[[K48]]).

**(j) YENİDEN ÜRETİLEBİLİRLİK:** yukarıdaki dokuz tablonun tamamını `kod/altili_canli_secim_test.py`
üretir (offline, salt-okunur; `--bolum N` ile tek bölüm). Sayı denetlenemiyorsa karar da
denetlenemez — bu yüzden geçici betikler değil kalıcı araç yazıldı.
**Araçta yakalanan tuzak (not düşülüyor, tekrar etmesin):** `ayrisma_skoru` bot1 ile kamu'yu
**eleman eleman** kıyaslar; p1/p2 olasılığa göre SIRALI tutulduğu için onlardan hesaplanamaz —
hiza kayar ve skor bozulur (ilk yazımda bozulmuştu: p=0,50 çıktı, doğrusu p=0,80). Skor artık
veri yüklenirken, DataFrame satırları hizalıyken bir kez hesaplanıyor.

**(k) YAN İŞ — K97'nin kayıt yolu korumalı hale getirildi.** `kupon_hazirla` içindeki kupon-anı
anlık görüntüsü **yardımcı** kayıttır; hatası kupon kurmayı ASLA engellememeli. İki yer de
try/except'e alındı ve uyarı basıyor. Gerekçe: kupon kurulmazsa o Altılı deneyden düşer —
`kayip_raporu.py`'nin "KURULMAYAN ALTILI" kalemi, ölçtüğümüz en pahalı hasar. Yeni bir dosyaya
yazmak için o riski almayız; boşluğu zaten `kupon_ani_geri_kur.py` doldurur.

**K99 — RAPOR HATASI: bot1 sütunu YANLIŞ CETVELLE etiketleniyordu; `B` sırası eklendi.**
Kullanıcı 9 Ağu İZMİR 1. Altılı'ya bakarken sordu: *"5. ayakta ROSİLDA kupon anında 5. sırada
ama bot1 kuponunda 5 atın arasında yok"* ve netleştirdi: *"bot1 o ayakta 5 at yazmış ama kupon
anında 5. olan atı değil 8. atı yazmış."* **Öncül doğruydu ve şikâyet haklıydı — ama sebep
bot1'in seçimi değil, RAPORUN ETİKETİYDİ.**

**(a) TEŞHİS.** `bot1_900` config'i `"puan": "bot1"` ile çalışır (K67) — seçimini **bot1'in
kendi cetveliyle** yapar, harmanla değil. Ama HTML rapor hücrelerinde her config için AYNI
etiket basılıyordu: `K` = harman kupon-anı sırası, `Y` = harman yarış-anı sırası. Sonuç: bot1
sütununda `K1. K2. K3. K4. K8.` görünüyor ve **5, 6, 7 atlanmış gibi** duruyor. Oysa bot1
kendi cetvelinde ilk 5'ini KESİNTİSİZ almıştı. O "K8" bot1'in **3. atıydı**.

**(b) VAKANIN GERÇEĞİ (İZMİR, seq 1, 5. ayak, kupon anı 17:30 / 149 dk kala).**
| bot1 sırası | at | bot1 p | harman sırası | oran |
|---|---|---|---|---|
| 1 | #3 DREAM FOR VICTORY | 0,1833 | 3. | 6,35 |
| 2 | #8 SONANDA | 0,1665 | 2. | 4,90 |
| 3 | **#4 MAMMA LUNA** | 0,1641 | **8.** | **24,65** |
| 4 | #2 STORM BELLE | 0,1580 | 1. | 3,15 |
| 5 | #6 FREYDIS | 0,0872 | 4. | 7,25 |
| **6** | **#1 ROSİLDA (KAZANAN)** | **0,0704** | **5.** | 8,65 |

bot1 kazananı **kesimin bir sıra altında** bıraktı. Harmanın 8. sıradaki atını (oran 24,65 —
piyasaya göre uzak ihtimal) kendi 3. sırası olduğu için aldı. **Bu hata değil, ayrışmanın
tanımı** — bot1 orana hiç bakmaz.

**(c) DÜZELTME (`kod/altili_canli.py`).** (1) `puan == "bot1"` olan config'lerin hücrelerinde
`B<sıra>` ÖNCE yazılır: `4 B3. K8. Y5.` → "bot1'in 3. atı, harman 8. sayıyordu, yarış anında
5. oldu". (2) Ayak altına **BOT1 CETVELİ** satırı eklendi (KUPON ANI / YARIŞ ANI satırlarının
yanına) — bot1'in tam sıralaması, seçilenler kalın, kazanan yeşil tik. (3) Tablo üstüne lejant.
Doğrulama: rapor yeniden üretildi, 1.086 B-etiketi ve 263 BOT1 CETVELİ satırı basıldı; söz
konusu hücre artık `2 B4. · 3 B1. · 4 B3. · 6 B5. · 8 B2.` = kesintisiz 1-5, cetvel satırı
`1.#3 2.#8 3.#4 4.#2 5.#6 6.#1✓` ile kazananın neden dışarıda kaldığı tek bakışta görünüyor.

**(d) NEDEN ÖNEMLİ.** K97'nin tekrarı: **yanlış cetvelle bakınca vaka yorumu yanılır.** K97'de
kupon anı / yarış anı ayrımı yoktu ve tek tek vakalar yanlış okunuyordu; burada da bot1'in
kararı harmanın cetveliyle yargılanıyordu. Kullanıcının "bu bir hata mı?" diye takılması
raporun kusuru, botun değil. **Ölçüme etkisi YOK** (yalnız görselleştirme; seçim/backtest
kodu değişmedi), ama vaka incelemesinin güvenilirliğine etkisi büyük.

**(e) SINIR.** Tek vakadan "bot1 kötü sıralıyor" çıkarılmaz (hindsight yasağı). Toplu ölçüm
zaten kayıtlı: bot1 isabeti %29,1 vs harman %35,7 (K67), ve K98-e uyarınca **bot1 canlı
portföye konmaz** (getirisinin %43'ü tek kupondan). Bu karar o hükümleri DEĞİŞTİRMEZ.

**K100 — KALABALIK BUDANDI: dört config EMEKLİ, `bot1_1800` eklendi. Config silinmez,
EMEKLİ edilir.** Kullanıcı 10 Ağu'da istedi: "canlı oynamıyorum, para kaybetmiyorum, aklıma
gelen her şeyi deneyimlemek istiyorum — iptal edilecekleri iptal et, bot1_1800'ü kur, sisteme
hiçbir zarar gelmesin." Önce önerinin her maddesi ölçüldü, sonra uygulandı.

**(a) KULLANICININ VERDİĞİ SAYILAR DOĞRULANDI** (canlı sicil, sonuçlanmış kuponlar):
| config | kupon | 6/6 | ayak isabeti | net | Altılı başına |
|---|---|---|---|---|---|
| dar | 66 | 0 | %39,4 | −1.320 | 20 TL |
| orta | 66 | 1 | %45,7 | **+10.314** | 115 TL |
| geniş | 53 | 0 | %48,4 | −14.602 | 276 TL |
| geniş900 | 53 | 1 | %56,0 | −41.916 | 918 TL |
| açgözlü900 | 48 | 2 | %60,8 | −32.274 | 1.083 TL |
| bot1_900 | 36 | 2 | **%63,4** | **+11.957** | 1.075 TL |
| ayrışma900 | 36 | 0 | %59,3 | −39.189 | 1.089 TL |
| açgözlü_v2 | 10 | 0 | %60,0 | −10.735 | 1.074 TL |
**UYARI — net TL karar dayanağı DEĞİL:** açgözlünün −32.274'ü 2 isabete, geniş900'ün −41.916'sı
1 isabete dayanıyor; artıdaki ikisi de tek/çift isabetin eseri. 36-66 kuponluk sicilde net TL
tek olayın gürültüsüdür ([[K98]]-e'nin aynı dersi). Karar iki sütuna dayandırıldı:
**benzersiz katkı** ve **açık bir soruya cevap veriyor mu**.

**(b) BENZERSİZ KATKI** (216 sonuçlanmış ayak; o ayağı SADECE o config tutturdu):
dar **0** · orta **0** · geniş **0** · geniş900 2 · açgözlü900 1 · ayrışma900 2 · **bot1_900 32**.
bot1 dışındaki hiçbir config portföye ayak kazandırmıyor — K98'in backtest bulgusunun
(194 ayakta bot1 30, diğerleri 0-2) canlı karşılığı.

**(c) EMEKLİ EDİLENLER ve gerekçeleri**
- **ayrışma900** — açgözlü900'ün ikizi: canlıda ayakların **%78'inde birebir aynı kupon**,
  Jaccard %92; backtest McNemar p=0,80 (8.598 ayak). [[K95]]'in açık bıraktığı "w kararı"
  böylece (c) şıkkıyla kapandı.
- **dar** — 0 benzersiz katkı. "Bu bedelle tutturmak imkânsız" iddiası neredeyse doğru:
  backtest'te 1.433 Altılıda 19 isabet (%1,3), ~75 Altılıda bir. 66 kuponda 0 isabet
  beklenenin içinde, bulgu değil.
- **geniş** — 0 benzersiz katkı, komşularıyla %88/%83 örtüşme. Merdiven sorusu backtest'te
  1.433 olayla kapandı ([[K88]]/[[K98]]).
- **geniş900** — tek işi K65'in kontrolüydü (aynı bütçe, tek fark dağıtım); o kol
  [[K83]]/[[K93]]/[[K98]]'de kapandı. Kapsam ailesi `orta` ile temsil ediliyor.
**açgözlü900 KALDI** — ikizinden hangisinin kalacağı sicile göre değil ROLE göre seçildi:
açgözlü900, `acgozlu_v2`'nin kontrol grubudur (BEKLEYENLER #9). Kaldırılsaydı tek açık
deneyimiz dayanaksız kalırdı.

**(d) `bot1_1800` EKLENDİ — ama kullanıcının gerekçesiyle DEĞİL.** İddia: "bot1 özellikle
yüksek ödüllü yarışlarda 5'te kalıyor; kaçırdığı ayakta 1 at daha yazsa tutturacak."
İki parçası da ayrı sınandı:
- **"1 at daha yazsa" HINDSIGHT.** 5/6 kalınan olaylarda kazananın, config'in KENDİ cetvelinde
  kesimin kaç sıra altında olduğu: bot1@900 **%31**, açgözlü@900 **%31**, geniş900 **%29**,
  orta@96 **%33** (medyan derinlik hepsinde 2). Dördü aynı → bu bot1'e özgü bir yakınlık değil;
  açgözlü dağıtıcı tanımı gereği kesim çizgisinde durur, kıl payı kaçırma her kuponda böyle
  görünür. Hangi ayağı kaçıracağın önceden bilinmiyor.
- **"Yüksek ödüllüleri yakalarız" YANLIŞ — tersi ölçüldü.** bot1@900 → bot1@1800: 405 near-miss'in
  63'ü (%15,6) 6/6'ya dönüyor. **Yüksek ödüllülerin dönüşümü %10, düşük ödüllülerin %17.**
  Dönenlerin medyan temettüsü 2.966 TL, dönmeyenlerin 6.276 TL; dönmeyenlerin en büyüğü
  2.347.571 TL. Büyük ödül = sürpriz at = cetvelin DERİNİ, kesimin bir altı değil.
  [[K91]]'in bot2 için bulduğunun bot1'deki karşılığı.
- **GERÇEK gerekçe (farklı):** bot1@900'ün getirisi tek olaya asılı (ROI −18,3% ama en büyük
  kupon çıkınca **−53,2%**). Bütçe merdiveni: 900 → 1350 → 1800 → 2700 → 3600 için görünen ROI
  −18,3/−22,3/−29,2/−39,5/−42,5, **şanstan arındırılmış ROI −53,2/−45,7/−46,6/−51,2/−51,2**.
  Yani 900 belirgin şekilde kötü, 1350-1800 bandı iyi. (Banttan tek değer SEÇİLMEDİ; beş
  değerlik taramanın en iyisini almak λ ve @192'de reddedilen overfit'in aynısı olurdu —
  1800 kullanıcının istediği değer olduğu için alındı, taramanın kazananı olduğu için değil.)
- **ÖLÇÜM DEĞERİ ~SIFIR, açıkça söylendi:** 25 Eyl'e kadar ~35 kupon birikir; [[K87]]/[[K89]]'da
  bu örneklemde hiçbir şeyin ayırt edilemediği görüldü. Bütçe sorusu backtest'te 1.433 olayla
  zaten cevaplandı. Kullanıcı bunu bilerek istedi ("deneyimlemek istiyorum") → [[K68]] gibi
  **GÖZLEM AKIŞI** olarak eklendi, bulgu iddiası yok.

**(e) NASIL UYGULANDI — "sisteme zarar gelmesin" şartının karşılığı.**
**Config SİLİNMEDİ, `aktif: False` bayrağı eklendi.** Silinseydi sessiz bozulma olurdu:
`toplam_blok` KONFIG'i gezer, `_kumulatif_blok` kuponları CSV'den okur → silinen config
CSV'de kalır ama toplamdan düşer, **işleyen bakiye ile TOPLAM DURUM birbirinden ayrışırdı.**
Ayrıca o config'in sütunu geçmiş Altılı kartlarından da kaybolurdu. Emeklilik = bayrak.
Uygulama sırasında bulunan ve kapatılan **üç ayrı kırılma noktası**:
1. `_telegram_sonuc` referans satırı `next(iter(KONFIG))` = **"dar"** idi. Dar emekli olunca
   yeni Altılılarda o satır boş dönüp **"Kazananlar" satırı sessizce kaybolacaktı**.
   Artık o Altılı'da gerçekten kupon kurulmuş ilk config'ten okunuyor.
2. `kayip_raporu.py` üç yerde **"7 kupon"** yazıyordu (elle). Artık `aktif_konfig()`'ten
   üretiliyor — K78'in dersi: elle yazılan sayı bayatlar.
3. Modül docstring'i hâlâ "DÖRT config: dar/orta/geniş/geniş900" diyordu. Sayı verme alışkanlığı
   kaldırıldı; tek kaynak KONFIG.
`_tur_ozeti` emeklileri ayrı satırda açıkça yazıyor; TOPLAM DURUM'da ve tablo başlıklarında
**[EMEKLİ]** etiketi var — sicil görünür kalıyor, "kupon nerede?" diye aranmıyor.

**(f) DOĞRULAMA (uygulama sonrası, üç bağımsız kontrol)**
1. **Geçmiş sicil bozulmadı:** CSV'den KONFIG'e hiç bakmadan hesaplanan toplam bedel
   **212.791,25 TL**; sayfanın GENEL TOPLAM'ı **212.791,25 TL**. Birebir. Emekli dört config
   her iki TOPLAM DURUM bloğunda da duruyor.
2. **Kuru çalışma (canlıya dokunmadan):** 10.08 BURSA'nın GERÇEK kupon-anı vektörleriyle
   config döngüsü çalıştırıldı. 5 aktif config geçerli kupon kurdu (boş ayak yok, bütçe aşımı
   yok), 4 emekli atlandı. bot1_1800: 1.680 ve 1.764 kombo (tavan 1800) = 2.100 / 2.205 TL.
3. **BEKLENMEDİK BULGU:** `bot1_1800`, `bot1_900`'ün üst kümesi DEĞİL. 1. Altılı'da 900'ün
   22 atının 21'i 1800'de var — açgözlü dağıtıcı bütçe artınca genişliği YENİDEN dağıtıyor
   (1. ayak 6→5 atarken 2. ayak 3→7 çıkıyor). Yani ikisi "dar/geniş aynı kupon" değil,
   **farklı kuponlar**. İleride kıyaslanırken bu akılda tutulmalı.

**(g) SONUÇ.** Aktif: `orta` (115 TL) · `acgozlu900` (1.083) · `bot1_900` (1.075) ·
`bot1_1800` (~2.150) · `acgozlu_v2` (1.074). Emekli: `dar`, `genis`, `genis900`, `ayrisma900`.
Altılı başına kâğıt bedel ~5.649 → ~5.497 TL (bedel amaç değildi; amaç kalabalığın azalmasıydı:
8 config → 5, ve kalan beşin her biri açık bir soruya bağlı).
Ölçüm koduna, dağıtıcılara, backtest'e, `orta`nın ayarlarına DOKUNULMADI.

**K101 — "ALTERNATİF KUPON" (banker takası) ÖLÇÜLDÜ → REDDEDİLDİ. Teşhis doğruydu, çare işe
yaramıyor.** Kullanıcının tarifi (10 Ağu): *"alternatif altılı kuponları, oyuncunun güvenip tek
attığı ayağın yıkılması olasılığı üzerine kurulur; ikinci kuponda ilk kuponun banker ayağı daha
çok atla yazılır, varsa diğer favori ayak tek atılır."*

**(a) BANKER TANIMI — kullanıcının düzeltmesi ve benim yanılgım.** Ben `BANKER_ESIK=0,70`'i arayıp
"bizim kuponlarımızda banker yok" demiştim (ölçüm: bot1_900'ün 33 tek-at ayağının **sıfırı** eşiği
geçiyor, tepe atın ort. olasılığı 0,40; acgozlu900'de 64'ün 5'i; yalnız `orta`da 10/10 geçiyor).
Kullanıcı düzeltti: **banker kesinlik değil görece güvendir** — "bu ayakta bu ata güveniyorum,
diğerlerini güçlü tutayım". Bu tanımla banker her Altılıda tanımlıdır (tepe olasılığı en yüksek
ayak) ve benim "bizde banker yok" itirazım geçersizdir. Fikri gömen bir engel yokmuş.

**(b) KURAL (serbest parametre YOK).** Güven sıralaması: i = 1., j = 2. ayak.
`A: i=1 at, j>=2 at` · `B: j=1 at, i>=2 at` · kalan dört ayak açgözlüden; bütçe aşılırsa i/j
DIŞINDAKİ en geniş ayaktan kısılır. A∪B, (i,j) düzleminde **artı** şeklidir — hiçbir tek kupon bu
şekli kuramaz (kupon zorunlu olarak dikdörtgen, K98-h). **K98-g'deki "rotasyon" testi bunu
KARŞILAMIYORDU**: o ayak sırasına göreydi (1-3 dar / 4-6 geniş), modelin güveniyle ilgisizdi ve
kupon başına üç banker koyuyordu.

**(c) UYGULAMA DERSİ — ilk tur mekanizmayı hiç çalıştırmamış.** B'de banker ayağını yalnızca
*serbest bıraktım*; açgözlü en güvenilen ayağa zaten az at verdiği için o ayak olayların
**%45-59'unda yine tek atta kaldı** → B, A ile aynı → sigorta hiç oluşmadı. Yani fikir olayların
yarısında test EDİLMEMİŞTİ. Zorlanmış sürümde (i>=2) sigorta %100 oluştu. **Ölçüt değiştirilmedi**
— düzeltilen şey ölçüt değil mekanizmanın uygulanışıydı.

**(d) SONUÇ (OOS 2025-26, 1.433 olay, yalnız 6/6 öder, birim 1,25 TL).** Ölçüt önceden bağlanmıştı:
*çift, aynı toplam paradaki tek dikdörtgeni hem ROI(−1)'de hem ort. temettüde geçmeli.*
| | 6/6 | ROI | ROI(−1) | ort. temettü |
|---|---|---|---|---|
| çift bot2 2×450 | 197 | −68,3% | −69,5% | 2.387 |
| **tek bot2 @900** | **225** | −64,0% | **−65,5%** | **2.469** |
| çift bot2 2×900 | 295 | −65,5% | −66,5% | 3.581 |
| **tek bot2 @1800** | **300** | −61,1% | **−64,1%** | **4.027** |
| çift bot1 2×450 | 106 | −33,2% | **−42,9%** | 9.401 |
| **tek bot1 @900** | **123** | −18,3% | −53,2% | **10.248** |
| çift bot1 2×900 | 159 | −49,0% | −53,7% | 9.840 |
| **tek bot1 @1800** | **188** | −29,2% | **−46,6%** | **11.694** |
**Dört hücrenin dördünde de RED.** (bot1 2×450 ROI(−1)'de geçti ama temettüde kaldı → ölçüt
gereği red; tek kriterle kurtarmak hindsight olurdu.)

**(e) TAHMİNİMİN İKİ KANADI DA YANLIŞ ÇIKTI.** "Daha çok tutturur, daha ucuz temettü verir" VEYA
"daha az tutturur, daha pahalı temettü verir" diye iki zıt kuvvet öngörmüştüm ve yönünü
bilmediğimi yazmıştım. Ölçüm **ikisini de** yalanladı: çift hem daha az tutturdu **hem** daha ucuz
temettü verdi. Öngörülmeyen sonuç.

**(f) NEDENİ — asıl bulgu.** Kullanıcının teşhisi DOĞRU: A, banker ayağını olayların
**%50 (bot2) / %61 (bot1)**'inde kaçırıyor; kuponun tek kırılma noktası gerçekten orası. Ama B o
ölümlerin ancak **%2-4'ünü** kurtarabiliyor. Üç sebep:
1. B'nin kurtarabilmesi için A'nın **diğer beş ayağı** tutturmuş olması gerekir — zaten düşük olasılık.
2. B, 2. ayağı tek ata indirdiği için **yeni bir kırılma noktası** yaratır (sigorta bir delik
   kapatıp başka delik açıyor).
3. İki kuponun **ortak dört ayağı iki kez satın alınıyor**; aynı para tek kupona verilse altı ayağa
   birden genişlik olurdu.

**(g) BAĞLAM.** Bu, kupon ŞEKLİNİ akıllandırma kolundaki **beşinci** ret: K68 ayrışma · K90 birleşim ·
K98-f birleştirme · K98-g çoğaltma · K101 banker takası. Hepsi K98-h'nin "tavan" bulgusuyla aynı
yere çıkıyor: bu havuzda kupon şekliyle kenar üretilemiyor, dikdörtgen kısıtı zaten kazara işe
yarıyor. **Kupon şekli kolu kapanmıştır**; yeniden açmak için yeni bir MEKANİZMA gerekir, yeni bir
şekil varyantı değil.

**(h) ARAÇ:** `kod/altili_banker_takasi_test.py` (offline, salt-okunur; `--gevsek` ile kusurlu ilk
tur da üretilir). **HİÇBİR KOD/CONFIG DEĞİŞMEDİ** — canlı 5 config K100'deki gibi.

**K102 — ATA ÖZEL KULVAR TERCİHİ test edildi → EKLENMEDİ. Eşdoğrusal DEĞİLmiş (tahminim yanlıştı)
ama yardımı da yok.** Kullanıcı 10 Ağu'da sordu: *"sistem analizinde jokey, atın kulvarı, hava ve
pist durumu, atın son antrenmanları değerlendiriliyor mu?"*

**(a) MEVCUT DURUMUN ENVANTERİ** (soruya cevap): **VAR** → jokey (365 gün isabet oranı + jokey
değişimi ikili sinyali), antrenör (aynı desen), kulvar **ama pist seviyesinde**
(`kulvar_skor` = şehir × mesafe kovası × start kovası tarihsel galip oranı, ≤2024'ten, ırk ayrı),
zemin (atın kum/çim galip oranı), pist hızı (hız figüründeki `gun_ofset`), takı değişimi,
dinlenme süresi, kilo, handikap, yaş, cins, kariyer, form. **YOK** → hava/sıcaklık/nem/gece
(veri %99,9 toplanıyor, özellik değil), going (K33'te test edilip ELENDİ), **antrenman/idman
verisi feed'de hiç yok**. Denenmemiş tek şey: **ata özel kulvar tercihi**.

**(b) TEST.** `kulvar_uygunluk` = atın BU start kovasındaki (1-3/4-6/7-9/10-12/13+) önceki galip
oranı — `zemin_galip_oran` deseniyle birebir aynı, nokta-anında, yarış-içi z-skorlu. Doluluk %76,9.
Walk-forward K38 ile aynı: eğit ≤2023 (7.259 koşu), harman 2024 (2.592), TEST 2025-26 (4.044).
Ölçüt sonuç görülmeden bağlandı: **(a)** Bot2 test log-loss iyileşmesi ≥ 0,0010 (K33'te ölçülen
"sıfır"ın 25 katı, Batch 1'in iki katı) **VE (b)** yeni katsayı, eşdoğrusal adaylardaki katsayı
düşüşünün toplamından büyük olmalı.

**(c) SONUÇ.**
| | Bot1 | Bot2 (üretim) | α | γ |
|---|---|---|---|---|
| 17 özellik | 1,85969 | **1,69945** | +0,190 | +0,975 |
| 18 özellik | 1,86002 | 1,69949 | +0,192 | +0,974 |
İyileşme: Bot1 **−0,00033**, Bot2 **−0,00004** — ikisi de **kötüleşti**. Ölçüt (a) KALDI → EKLENMEZ.

**(d) TAHMİNİM YANLIŞ ÇIKTI — kayda geçsin.** "going_uygunluk nasıl zemin ile eşdoğrusal çıktıysa,
ata-özel kulvarın da kariyer_galip_oran ile aynı kaderi paylaşması muhtemel" demiştim. **Öyle
olmadı:** ölçüt (b) **GEÇTİ** — eşdoğrusal adayların katsayıları neredeyse hiç kıpırdamadı
(kulvar_skor_z +0,0827→+0,0832; zemin_galip_oran_z +0,1369→+0,1377; kariyer_galip_oran_z
−0,0409→−0,0339, toplam düşüş 0,0070) ve yeni özellik kendi başına −0,0181 katsayı aldı. Yani
**bağımsız bilgi taşıyor, ama işe yaramayan bir bilgi.** K33'ün "eşdoğrusallık" hikâyesi burada
geçerli değil; bu sefer sebep başka: sinyal var ama gürültüden ibaret.
Katsayının **negatif** olması da dikkat çekici — atın bir kulvar kovasındaki yüksek geçmiş galip
oranı, her şey sabitken kazanmayla ters ilişkili. Muhtemel sebep: yüksek oran çoğunlukla küçük
paydadan geliyor (o kovada az koşmuş at) → gürültü; gerçek sinyali `kariyer_galip_oran` zaten almış.

**(e) K33'ÜN KAPANIŞI YERİNDE KALIR.** Bu, K19-K33 dizisinden sonraki ilk özellik testiydi ve
sonuç değişmedi: **hiçbir kamuya açık veri özelliği Bot2'yi oynatmıyor.** Sebep K96'da ölçülü —
Bot2'nin ağırlığının %82'si piyasadan geliyor; piyasa jokeyi, kulvarı, havayı zaten fiyatlamış.
Kenar veri mühendisliğinde değil.

**(f) ARAÇ:** `kod/kulvar_tercih_test.py` (offline, salt-okunur; `ozellikli.csv`'yi EZMEZ).
Canlı model 17 özellikle çalışmaya devam ediyor, hiçbir kod/config değişmedi.

**K103 — KAMU SIRASI GERİ GELDİ. K97'de sessizce düşmüştü: sütun EKLENECEKKEN DEĞİŞTİRİLMİŞ.**
Kullanıcı 11 Ağu'da sordu: *"altılı takipte atların kamu sıralaması da görülmüyor muydu daha
önce?"* — doğruydu, ben düşürmüşüm.

**(a) NE OLDU.** K97 öncesi hücre `no sis./kamu.` basıyordu (sistem sırası + kamu sırası), başlık
da "kazananın sistem / kamu" idi. K97'de "kupon anı (K) / yarış anı (Y)" ayrımını eklerken kamu
sütununu **eklemek yerine DEĞİŞTİRDİM**: hücre `K1. Y1.` oldu, kamu kayboldu. Kimse fark etmedi;
kullanıcı iki hafta sonra hatırladı.

**(b) NEDEN ÖNEMLİ.** Kaybedilen şey bu projenin merkezindeki karşılaştırma: **sistem kalabalıkla
aynı mı, ayrı mı düştü.** bot1'in tüm gerekçesi (K67: "Bot2 pratikte kamunun kendisi, favori
ortaklığı %89,9"), ayrışma dağıtıcısı (K68), tavan bulgusu (K98-h: kapsamı büyütmek kalabalığa
katılmaktır) — hepsi kamu sırasıyla kıyasa dayanır. O sütun olmadan sayfada "biz kalabalıktan
ayrıldık mı" sorusu **cevaplanamıyordu**.

**(c) DÜZELTME.** Hücreler dört etiket taşıyor: **K** kupon anı harman sırası · **Y** yarış anı
harman sırası · **B** bot1'in kendi sırası (yalnız bot1 config'lerinde, K99) · **P** kamu sırası.
Örnek: `3 K2. Y3. P2.` ve bot1 sütununda `9 B1. K1. Y1. P1.`
İki renk uyarısı: **turuncu** = K ile Y 3+ sıra kaymış (sürüklenme, K97) · **mor** = sistem kamudan
3+ sıra ayrı (ayrışma). Üretilen sayfada 5.776 P etiketi, 218 mor işaret, 299 kazanan satırı.
Kazanan sütunu: `7. → 8. / kamu 7.`
**Kamu sırası KUPON ANINDAN alınır**, yarış anından değil — K ile aynı ana denk gelsin ki
"karar verirken kalabalık ne diyordu" sorusu doğru cevaplansın. Veri zaten
`veri/altili_kupon_ani.csv`'de duruyordu (K97'de toplanmaya başlamıştı), yeni veri gerekmedi.

**(d) DERS — kayda geçsin.** *Bir sütun eklerken mevcut sütunu değiştirme.* K97'de yer darlığı
yüzünden kamu'yu K ile "takas ettim" ve bunu ne karar notuna yazdım ne de kullanıcıya söyledim.
Sayfa üretim kodunda bir alan silmek, o alanı besleyen ölçümü de görünmez kılıyor. Bundan sonra
rapor alanı çıkarılacaksa **açıkça karara yazılır**; sığmıyorsa satır/renk ile çözülür, silinerek
değil. (K78'in "elle yazılan liste bayatlar" dersinin kardeşi.)

**(e) KAPSAM.** Yalnız görselleştirme; seçim, dağıtıcı, config, backtest **değişmedi**.
Canlı 5 config K100'deki gibi.

**K104 — ALTILI DIŞI KOL İLK KEZ ÖLÇÜLDÜ: gerçek ganyan kesintisi %28,3 (varsaydığımız %25,5
değil), PLASE kesintisi %10-14 ile ölçtüğümüz EN UCUZ ürün. Seçim zararı YOK.** Kullanıcı 15
Ağu'da sordu: *"altılı dışındaki bahislerde ne durumdayız?"* — K93'ten beri bu kola hiç
bakılmamıştı.

**(a) NE OYNUYORUZ.** Tek kol: K42 kâğıt testi, 4 Tem – 25 Eyl, **yalnız İngiliz** koşularında
(K46 ile canlıya Arap eklendi ama deney ortasında kapsam değiştirilemez; veriyle doğrulandı:
1.042 kuponun 1.042'si İngiliz). Kupon 15 TL sabit, hafta bütçesi 3.000 TL.
S1 model top-pick ganyan · S2 aynı atın plasesi · S3 kamu favorisi ganyan · S4 aynı atın plasesi ·
S5 CANLI (bot1'in kamudan çok yüksek gördüğü non-favori) ganyan. Plase yalnız saha≥7'de.
**PLASE'nin ne ödediği kendi verimizden türetildi:** kazanan plase kuponlarında at ya 1. (88) ya
2. (42); 3. ve sonrası 85 kuponun tamamı kayıp → **ilk 2'ye ödüyor**, saha büyüklüğünden bağımsız.

**(b) YÖNTEM — ROI'yi ikiye ayır.** Mükemmel kalibre bir havuzda hangi atı oynarsan oyna beklenen
ROI = −kesinti (kanıt: p_devig·O = 1/Σ(1/O) = 1−t, her at için aynı). Demek ki −t'den sapma
YALNIZCA seçimin piyasadan kötü olmasından gelir. İki parça ayrı ölçüldü: (A) gerçek kesinti
her koşuda kapanış oranlarından, (B) kalibrasyon = gerçek galibiyet / piyasanın dediği.

**(c) GANYAN — seçim zararı YOK, sorun kesintinin kendisi.**
| | kupon | galip | piyasanın dediği | kalibrasyon | %95 GA |
|---|---|---|---|---|---|
| tüm ganyan | 802 | 227 | 232,4 | **0,977** | [0,88 – 1,08] |
| S1 (model) | 285 | 101 | 102,8 | 0,983 | [0,84 – 1,13] |
| S3 (favori) | 285 | 100 | 102,8 | 0,972 | [0,83 – 1,11] |
| S5 (canlı) | 232 | 26 | 26,7 | 0,972 | [0,64 – 1,32] |
Kalibrasyon 1,00'i rahatça içeriyor → seçtiğimiz atlar piyasanın öngördüğü kadar kazanıyor.
**Açık kesintiden geliyor:** İngiliz koşularında kapanıştan ölçülen gerçek kesinti **ortalama
%28,3** (medyan %25,6 — teorik %25,5 ile birebir — ama %10-%90 aralığı **%25,3 – %37,0**, kuyruk
ağır). Kalibrasyon 0,977 ve t=%28,2 ile hesaplanan ROI −%29,8; gerçekleşen −%34,2 [−43,1, −24,5].
Model tahmini aralığın içinde → **açıklanamayan artık yok.**
**K93 DÜZELTMESİ:** "ganyan −%25,4, kesinti %25,5, birebir tuttu" demiştim; o eşleşme kısmen
tesadüfmüş. Doğru referans %25,5 değil, oynadığımız koşuların gerçek ortalaması **%28,3**.

**(d) PLASE — kesinti %10-14, ölçtüğümüz en ucuz ürün.** İlk-2 olasılığı Harville ile.
Kalibrasyon 0,960 [0,85–1,06] → burada da seçim zararı yok. Kesinti kestirimi: kalibrasyon 1,00
kabul edilirse **%14,0**; ölçülen kalibrasyonla **%10,4**. Harville favorinin plase olasılığını
şişirdiği için ikinci sayı kesintiyi olduğundan büyük gösterir → **gerçek değer %10-14 arası.**
Ürün sıralaması (K94 + bu ölçüm): **plase %10-14** · ganyan %28,3 · 3'lü %45,4 · 4'lü %45,6 ·
5'li %46,8 · 6'lı %48,6 · 7'li %57,6. **Plase açık ara en ucuz ürün.**
Yine de −%14 negatif ve GA [−26,7, −1,5] sıfırı içermiyor: ucuz ≠ kârlı.

**(e) BAĞIMSIZ DOĞRULAMA — 14 Ağu İstanbul 2. Altılı (2.780.891 TL).** Altılı temettüsü / aynı
altı atı üst üste ganyan oynamanın getirisi = **3,74**. Teorik beklenti (Altılı kesintiyi BİR kez,
altı ganyan ALTI kez alır): (1−0,486)/(1−0,283)⁶ = **3,78**. Tek olaydan, hiçbir model varsayımı
olmadan, iki kesinti ölçümümüz (ganyan %28,3 · Altılı %48,6) aynı anda doğrulandı.

**(f) YAYVANLIK KOLU AÇILDI ve KAPANDI — "ne zaman oynamalı" ilk kez soruldu.** 14 Ağu'da
İstanbul yüksek ödedi ama kazananların kupon anı sıraları 2,8,2,1,3,2 idi — **sürpriz değil**.
Yüksek ödül ayakların YAYVAN olmasından geldi (ayak başına ort. favori olasılığı %29; Bursa'da
%32-34, temettü 9-11 bin). Yayvanlık kupon kurulmadan ÖNCE bilinir → kullanılabilir mi?
**Çerçeve:** havuz etkinse bu boyut ROI'yi DEĞİŞTİREMEZ. Fark çıkarsa gözlemlenebilir etkinsizlik.
Ölçüt önceden bağlandı: medyandan bölme (eşik taraması YASAK), fark GA'sı sıfırı içermeyecek ve
üç config'in en az ikisinde aynı yönde olacak.
**SONUÇ: BULGU YOK.** orta@96 +9,9 [−36,8,+64,5] · acgozlu@900 −7,7 [−21,4,+6,9] ·
bot1@900 −43,0 [−208,6,+67,2] — üçünde de GA sıfırı içeriyor, **yönler bile tutarsız**.
**Mekanizma doğrulandı ama net etkisi sıfır:** yayvanlık temettüyü öngörüyor (225 isabette
log(temettü) ile korelasyon **−0,316**; yayvan yarıda temettü 2.832 vs sivri 1.108, 2,6 katı) ama
isabeti aynı oranda düşürüyor (21 vs 45 tutturma). İkisi birbirini götürüyor.
Kuintil tablosunda 4. kova parlıyor (bot1'de +%113,8) ama monoton değil ve tek dev temettüden —
oradan eşik seçmek K33/K52 overfit'i olurdu, ölçüt tam bunun için önceden bağlanmıştı.
**Zamanlama kolunun ilk ölçümü negatif.**

**(g) ARAÇLAR:** ölçümler scratchpad'de yapıldı; kalıcı araç YAZILMADI (tek seferlik teşhis).
Tekrar gerekirse yöntem bu maddede tam olarak tarif edilidir. Hiçbir kod/config değişmedi.


**K105 — ZAMANLAMA KOLU CANLIYA: `orta_15` eklendi; kupon artık İKİ ayrı anda kurulabiliyor.**
Kullanıcı 15 Ağu'da sordu: *"neden 15 hatta 10 dk kala aynı kuponların versiyonlarını şimdi
kurmuyoruz, Ekim'i neden bekliyoruz?"* — itiraz haklıydı.

**(a) EKİM TETİĞİ BAYATTI.** BEKLEYENLER #4'ün "Ekim" tahmini 31 Tem'de, `oran_log` kupon anının
tam fotoğrafını çekmezken kondu (17 Altılıdan yalnız 3'ü iki zaman diliminde tamdı). K76 bunu
düzeltti ve 15 gündür doğru veri birikiyor; ben tetikteki **sayıyı** kontrol etmek yerine
takvimdeki "Ekim" notunu tekrarladım. Araç bugün koşturuldu: **18 tam Altılı** (3'ten yükselmiş).

**(b) SİMÜLASYON GÜNCEL SONUCU (18 Altılı, 108 ayak, `orta`):** ikisi de tuttu 41 · yalnız 30 dk
10 · yalnız 15 dk 15 · ikisi de kaçırdı 42 → **net +5 ayak, p=0,424** (anlamsız). Yön "geç kur"
lehine ama kanıt yok. Config bazında ayak farkı: orta +5 · ayrışma +5 · genis900 +4 · v2 +4 ·
genis +3 · açgözlü +3 · **bot1_900 +0 · bot1_1800 +0 · dar +0**.
**bot1'in tam SIFIR çıkması iç kontroldür:** bot1 orana bakmaz, zamanla değişmez → teorinin
öngördüğü tam olarak budur. Simülasyonun kendisi doğrulanmış oldu.

**(c) CANLI KOL AÇILDI: `orta_15`.** `orta` ile TEK farkı kurulma anı (30 → 15 dk). Gerekçe:
simülasyonun kendi varsayımları var (oran_log anlık görüntüsü, bot2'nin geri hesaplanması,
±8 dk tolerans); gerçek kupon bunları ortadan kaldırır. **bot1 config'lerine 15 dk ikizi
AÇILMADI** — bot1 orana bakmaz, simülasyonda farkı tam +0 çıktı; ikiz açmak boş harcama olurdu.
Yalnız `orta` ikizlendi: canlıya çıkılacaksa aday o (K98-i) ve en güçlü işaret onda.
Maliyet: ~96 kombo ≈ 120 TL/Altılı.

**(d) ALTYAPI — KONFIG'e `dk` alanı, kupon artık grup grup kurulur.** İki tehlike vardı ve ikisi
de kapatıldı:
1. `kupon_zamani_kur`'un "kurulmuş mu" kontrolü **(tarih,pist,seq)** düzeyindeydi → 30 dk geçişi
   kupon kurunca pencere "bitti" sayılıyordu; 15 dk grubu **hiç kurulmazdı**. Artık kontrol
   **config** düzeyinde ve `kupon_hazirla`'ya `sadece_cfg` geçiliyor → gruplar birbirinin
   satırına DOKUNMUYOR.
2. `altili_kupon_ani.csv` upsert'i **(tarih,pist,seq)** anahtarlıydı → 15 dk geçişi 30 dk'nın
   fotoğrafını **ezerdi** ve K97'nin tüm "karar anındaki vektör" kaydı bozulurdu. Anahtara
   **`dk_grup`** eklendi; sıralamalar da grup İÇİNDE hesaplanıyor. Eski satırlar (sütunsuz) 30
   sayılır — geriye uyumlu. Raporda her config KENDİ anının fotoğrafıyla etiketleniyor.
Telegram bildirimi de gruba özel (30 dk mesajı 15 dk kuponunu içermez).

**(e) GÜVENLİK TESTİ — canlı dosyalara DOKUNMADAN.** Geçici dizinde dört sınama: (1) 15 dk yazınca
30 dk fotoğrafı duruyor mu → EVET (18+18 satır); (2) aynı grup tekrar yazılınca çoğaltıyor mu →
HAYIR; (3) iki grubun sıralamaları birbirini bozuyor mu → HAYIR, her grup kendi içinde 1-2-3;
(4) `dk_grup` sütunu olmayan eski dosya → 30 sayılıyor. **Hepsi geçti.**
Rapor yeniden üretildi, GENEL TOPLAM bağımsız CSV hesabıyla birebir (289.463,75 TL) → geçmiş
sicil bozulmadı.

**(f) 10 DK NEDEN YOK.** Takip görevi 15 dakikada bir çalışıyor; 10 dk penceresine sistematik
olarak geçiş düşmüyor → bazı günler kupon kurulamaz, örneklem yanlı kesilir. Çözümü var (görev
sıklığını artırmak) ama sistemin çalışma düzenine dokunur; **yapılmadı**, ayrı karar konusu.

**(g-EK, aynı gün) — `acgozlu900_15` de eklendi.** İlk kurulumda yalnız `orta` ikizlenmişti;
kullanıcı "sadece orta için mi?" diye sorunca gerekçe yeniden tartıldı ve **zayıf bulundu**.
Sebep: **zamanlamanın etkisi kupon GENİŞLİĞİNE göre değişebilir.** `orta` 96 kombo (dar) — bir
sıra kayması seçimi hemen bozar; `acgozlu900` 900 kombo (geniş) — çok daha toleranslı. Simülasyon
işareti de düz değil: dar +0 · orta +5 · geniş +3 · genis900 +4 · açgözlü +3. Tek config ile
"geç kurmak iyi mi" sorusu yalnızca DAR kupon için cevaplanmış olurdu.
**`acgozlu_v2`'ye ikiz AÇILMADI:** v2 zaten en yeni deney (24 kupon); üzerine ikinci bir değişken
bindirmek TEK DEĞİŞKEN ilkesini bozar. v2'nin kontrolü 30 dk'lık `acgozlu900` olarak KALIR →
BEKLEYENLER #9 bozulmadı.
Eşleşmiş çiftler doğrulandı: `orta`↔`orta_15` ve `acgozlu900`↔`acgozlu900_15` — kapsam, kombo,
dağıtım ve puan alanları birebir aynı, **tek fark `dk`**. 15 dk grubunun tavanı ~1.245 TL/Altılı.

**(g) BEKLENTİ.** 25 Eyl'e ~40 gün, günde ~2 Altılı → `orta_15` için ~80 kupon birikir. Eşleşmiş
ayak kıyası (aynı Altılı, iki zaman) yapılacak; simülasyondaki +5/p=0,42 ile kıyaslanacak.
Canlı zamanlama kararı 25 Eyl'e kadar **30 dk KALIR** — `orta_15` gözlem akışıdır, değişiklik değil.

**K106 — DIŞ ANALİZ CEVABI: K104'te YÖN HATASI bulundu, `orta`'nın siciline tek-bilet uyarısı
kondu, config kapsama alarmı eklendi, ÖLÇÜM A0 kuruldu ve **hiçbir config kalabalığı
yenemiyor**.** 17 Ağu 2026'da kullanıcı, `SISTEM.md`'yi dışarıdan analiz eden bir belge getirdi
(veriye/koda/KARARLAR'a erişimi yok, yalnız SISTEM.md metni). Belgenin doğrulanabilir her iddiası
veriyle sınandı.

**(a) BENİM HATAM — K104'ün plase pasajı iki yönden yanlış.**
1. **Yön hatası.** K104'te *"Harville favorinin plase olasılığını şişirdiği için ikinci sayı
   kesintiyi olduğundan büyük gösterir"* yazmışım. **Ters.** `t = 1 − (1+ROI)/kalibrasyon`;
   ROI=−0,140 iken kal=0,96 → t=%10,4 · kal=1,00 → t=%14,0 · kal=1,05 → t=%18,1.
   Kalibrasyon **yükseldikçe** kesinti tahmini **yükselir**. Harville favorinin ilk-2
   olasılığını şişirir → beklenen isabet fazla → ölçülen kalibrasyon **olduğundan DÜŞÜK** →
   gerçek kesinti %10,4'ten **YÜKSEK**. Doğrusu: **%10,4 bir TABANDIR**, tavan değil.
2. **Bağımsız ölçüm değil.** %14,0 doğrudan −ROI; %10,4 ise ROI'nin kalibrasyonla düzeltilmiş
   hâli. **İkisi de kâğıt sonucundan türetilmiş.** Dolayısıyla *"plase kaybının tamamı
   kesintiden geliyor"* cümlesi **döngüseldir** — kaybı kaybın kendisiyle açıklıyor.
   Dış analiz bunu 4.9'da yakaladı ve haklı.
**DÜZELTİLMİŞ İFADE:** plase kesintisi **bağımsız olarak ÖLÇÜLMEDİ**; mevcut veriyle
ölçülemez (plase havuzunun para dağılımı gerekir). Elde olan: kesinti **en az %14**, muhtemelen
daha yüksek. Ganyanın %28,3'ünden ve Altılı'nın %48,6'sından hâlâ ucuz görünüyor ama
"%10-14 bandı" ifadesi **geçersizdir**. Kalibrasyon bulgusu (0,960 → seçim zararı yok)
bundan ETKİLENMEZ; o bağımsız ölçümdür.

**(b) ÖLÇÜM A0 KURULDU — `kod/ayak_kalibrasyon.py`.** Sorun doğru teşhis edilmişti: canlı sicilde
6 adet 6/6 var, kupon düzeyinde hiçbir config ayırt edilemez ve 25 Eyl'de de edilemeyecek. Ama
**ayak düzeyinde ~2.850 gözlem** duruyordu ve kullanılmıyordu.
**Sorulan:** *"Bizim cetvelimiz, AYNI PARAYLA, kalabalığın cetvelinden daha iyi mi seçiyor?"*
Her ayakta config k at yazıyor; aynı ayakta, aynı k ile KAMU cetvelinin ilk k'si alınıp
eşleşmiş (McNemar) kıyas yapılıyor.

**TASARIM DEĞİŞİKLİĞİ — dış analizin önerisinden saptım, gerekçesiyle.** Onlar birincil ölçüt
olarak kalibrasyon oranını (R_sistem/R_kamu) önerdi ve ham R'nin **gürültü-seçim yanlılığı**
taşıdığını sentetik testle gösterdi (kasten en kötü atı seçen kol R=1,30 ile "en umut verici"
görünüyordu — kazananın laneti). Tespit **doğru**. Ama çözümleri yanlılığı azaltır, gidermez
(iki cetvelin gürültü yapısı aynı değil) ve bot2 ile kamu **%89,9 örtüştüğü** için gücü düşüktür.
**Eşleşmiş isabet bu sorunun tamamından bağışıktır:** olasılık değeri hiç kullanılmaz, yalnızca
"kazanan seçimin içinde miydi" sorulur. Kalibrasyon oranı **betimleyici** olarak basılıyor,
karara girmiyor.
Metodoloji: olasılıklar `altili_kupon_ani.csv`'den (KUPON ANI, K97 — yarış anı verisiyle
yargılamak K97'de düzeltilen sızıntının aynısı olurdu); her config **kendi dk grubunun**
fotoğrafını kullanıyor (K105); bootstrap birimi **ayak değil ALTILI olayı** (aynı Altılı'nın
altı ayağı bağımsız değil).

**(c) SONUÇ — HİÇBİR CONFIG KALABALIĞI YENMİYOR.**
| config | ayak | kapsam | yalnız-sistem | yalnız-kamu | McNemar p | karar |
|---|---|---|---|---|---|---|
| acgozlu900 | 391 | %92 | 8 | 3 | 0,227 | kenar kanıtı yok |
| bot1_900 | 342 | %97 | 55 | 49 | 0,624 | kenar kanıtı yok |
| acgozlu_v2 | 195 | %98 | 4 | 0 | 0,125 | kenar kanıtı yok |
| ayrisma900 | 204 | %94 | 3 | 1 | 0,625 | kenar kanıtı yok |
| bot1_1800 | 138 | %100 | 18 | 21 | 0,749 | kenar kanıtı yok |
| orta_15 | 42 | %100 | 3 | 1 | 0,625 | kenar kanıtı yok |
| acgozlu900_15 | 36 | %100 | 0 | 0 | 1,000 | kenar kanıtı yok |
| *dar/orta/genis/genis900* | | %69-86 | | | | **GEÇERSİZ (kapsam<%90)** |
**Hiçbirinde p<0,05.** ~2.850 ayakta, aynı parayla, bizim cetvelimiz kalabalığın cetvelinden
**ölçülebilir biçimde farklı değil.** Bu, projenin bugüne kadar ürettiği **en temiz "kenar yok"
ifadesidir** — çünkü ilk kez kupon şekli, bütçe ve kesinti değişkenlerinden arınmış olarak
yalnızca SEÇİM KATMANI test edildi.
`acgozlu_v2`'nin olay-bootstrap aralığı sıfırı içermiyor (+2,1 puan [+0,5, +4,1]) ama bu
**yalnız 4 uyumsuz ayaktan** geliyor; McNemar p=0,125. Bu sayıda uyumsuzlukta bootstrap
anti-muhafazakârdır → **aşırı okunmamalı**, ölçüt McNemar'dır.
**KAPSAM SORUNU (yeni iş):** `orta` %77 kapsamla GEÇERSİZ çıktı — `altili_kupon_ani.csv`
20-24 Tem'i hiç, 26-30 Tem'i kısmen kapsıyor (K97 geri kurma sınırı). En çok ilgilendiğimiz
config için ölçüm henüz yapılamıyor. Kapsam arttıkça tekrar koşulmalı.

**(d) `orta`'nın siciline TEK-BİLET uyarısı kondu.** Dış analiz 4.1a: `bot1_900` için
"getirinin %43'ü tek kupondan" uyarısı vardı ama `orta` için yoktu. Ölçtüm: **`orta`'nın
17.934 TL ödülünün %100'ü TEK biletten** (23.07 Ankara 2.). +8.424'lük net **bir olaydır**;
o olay çıkarsa ROI −%100. Artık raporda 1-2 isabetli her config'in yanında ödülün en büyük
bilete düşen payı yazıyor. (Aynı uyarı `acgozlu900_15` %100 ve `genis900` %100 için de çıkıyor.)
Ayrıca **GENEL TOPLAM'a kapsam notu** eklendi: o sayı bir portföy tavsiyesi değil, paralel
yürüyen deneylerin ortak faturasıdır (harcamanın çoğu 900-1800'lük gözlem akışlarından gelir;
K98-i'nin tavsiyesi yalnız `orta`).

**(e) CONFIG KAPSAMA ALARMI — `bekci.py` genişletildi.** Disiplin kuralı 8 "kupon kurulmazsa
o Altılı deneyden düşer, ölçülen en pahalı hasar budur" diyordu ama buna karşı **hiçbir alarm
yoktu**; bekçi yalnız takip nabzına bakıyordu. Nabız atmaya devam ederken bir config sessizce
kupon kurmayı bırakabilir — ve K103'ün dersi (kamu sırası K97'de sessizce düştü, **iki hafta**
fark edilmedi) bunun tekrar edeceğini söylüyor.
Yeni kural: bugün kupon kurulmuş her Altılı'da, o pencerenin dk grubuna ait TÜM aktif
config'ler bulunmalı; eksikse ekranda uyarı. Yanlış alarm koruması: config'in sicildeki ilk
gününden önceki Altılılar sayılmaz, ve yalnız **ilk koşusu başlamış** Altılılar denetlenir
(15 dk grubu henüz kurulmamışken eksik görünmesin). Salt-okunur; kupon kurmaz.
İlk çalıştırma: *"bekci: nabiz var (9 dk once), sorun yok. bekci: config kapsamasi tam."*

**(f) DIŞ ANALİZİN VERİYLE ÇÜRÜYEN İDDİALARI — üç tane.**
1. **"AGF aktif hatta hiç yok" (5.2) — YANLIŞ.** `agf1` beş yıldır toplanıyor:
   `defter.csv` (**%66 dolu**, 5.481 satır), `altili_oran_log.csv`, `katilim.csv`
   (+`agfsira1`). Doğru olan: AGF bir **özellik/rekabet ölçüsü olarak kullanılmıyor**.
   "kazi.py'ye alan eklensin" (D2) önerisi gereksiz.
2. **Devir "en güçlü aday" (5.1) — aritmetiği doğru, fırsatı yok denecek kadar seyrek.**
   Başabaş eşiği D=0,486·Y hesabı doğru. Ama (i) **payda elimizde yok** — hiçbir dosyada
   hasılat/havuz toplamı (Y) yok; (ii) daha önemlisi **Altılı'da devir neredeyse hiç olmuyor**:
   `altili_tam.csv` 6.747 olayın **24'ünde** t6_devir dolu (%0,36), `devir.csv`'de de 24
   "6'LI GANYAN" kaydı var (1.201'i SIRALI 5'Lİ — ayrı ürün, K85). İki bağımsız dosya aynı
   sayıyı veriyor. Altılı'nın %99,6'sında kazanan çıkıyor.
3. **"Kesinti dağılımı saha büyüklüğünden" (5.4) — ÖLÇTÜM, DÜŞTÜ.** 566 koşu:
   saha 4-6 %28,7 · 7-8 %26,8 · 9-10 %28,7 · 11-12 %28,2 · 13+ %29,7.
   **Saha ile kesinti korelasyonu +0,075** (sıfır), monoton değil. Irk de açıklamıyor
   (Arap %28,5 · İngiliz %28,2). Medyan her bantta %25,5-25,8 → **tarife sabit**, ortalamayı
   şişiren kuyruğun kaynağı saha değil. "Düşük kesintili koşuları seç" önerisinin dayanağı yok.

**(g) DIŞ ANALİZİN DOĞRU ÇIKAN DİĞER TESPİTLERİ.** 4.1b (TOPLAM tavsiyeyi temsil etmiyor) →
düzeltildi. 4.2 (25 Eyl / #4 çelişkisi) → doğru, bkz. (h). 4.4 (belirsizlik aralıkları
SISTEM.md'de yok) → doğru; ama endişelerinin cevabı KARARLAR'da: **λ_uzak=0,650 GA
[0,465–0,875], 1'i İÇERMİYOR** → `acgozlu_v2` gürültüye ayarlı değil. 4.6 (feed tavanı
projenin birincil kısıtıdır) → doğru ve SISTEM.md'de öne çıkarıldı. 4.7 (kapsama alarmı) →
(e)'de yapıldı; `acgozlu900_15=0` vakası masumdu (15 Ağu'da pencere kapandıktan sonra eklendi).

**(h) 25 EYLÜL ÇELİŞKİSİ ÇÖZÜLDÜ.** BEKLEYENLER #4'ün tetiği ~60 kupon; elde 7 (`orta_15`) ve
6 (`acgozlu900_15`) var, 25 Eyl'e ~40 yarış günü kaldı → tetik o tarihte **dolmayacak**.
Kural 6 ("tetik tarih değil sayıysa sayıya bakılır") gereği: **25 Eylül kararı zamanlama
kolunu KAPSAMAZ.** O tarihte verilecek karar sistem modu kararıdır (K42/K48); zamanlama kolu
kendi sayısal tetiğiyle, muhtemelen Kasım'da değerlendirilir. İki tarih birbirine bağlanmaz.

**(i) KATILMADIĞIM ÖNERİ.** Dış analiz 15 dk ikizlerinin (C2) **yapısal gerekçeyle**
kapatılmasını önerdi: 30→15 geçişinde en çok bilgi kazanan ayak, sürüklenmesi en az olan
1. ayaktır. Argüman kısmen doğru ama kol **iki gün önce açıldı**, Altılı başına 120 TL ve
elde simülasyondan +5 ayaklık bir işaret var. Veri toplamaya başlamış bir kolu iki gün sonra
teoriyle kapatmak, projenin "ölçmeden konuşma" ilkesine ters. **Kol açık kalır.**
`bot1_1800` için önerileri (C1) yerinde — 900→1800 ayak genişliğini yalnız %12 artırıyor
(3,107→3,487) ve K98-e bot1'i zaten portföyden dışlamıştı — ama config kullanıcının açık
isteğiyle eklendi; **karar kullanıcınındır**, tek taraflı emekli edilmedi.

**(j) ARAÇ:** `kod/ayak_kalibrasyon.py` (offline, salt-okunur). Ölçütler dosya başında,
sonuç görülmeden bağlandı. `bekci.py` genişletildi (nabız + kapsama, ikisi de salt-okunur).
Canlı seçim/dağıtım/config koduna **dokunulmadı**.

---

**K107 — SESSİZ BİR GÜN KAYBI BULUNDU (16 Ağu: defter+paper SIFIR), A0'ın GÜCÜ ölçüldü ve
ifadesi düzeltildi, ikinci dış denetim raporu değerlendirildi.** 18 Ağu 2026.

## (a) 16 AĞUSTOS 2026 — TAKİP DÖNDÜ, DEFTER YAZILMADI. Sicildeki TEK böyle gün.

Hasar taraması sırasında `defter.csv`'de 16 Ağu'nun **tamamen boş** olduğu görüldü. Kontrol
edildi, tesadüf değil — o gün sistemin diğer her parçası çalışmıştı:

| kayıt | 15 Ağu | **16 Ağu** | 17 Ağu |
|---|---|---|---|
| `takip_gecis.txt` "bitti" mührü | 16 koşu | **17 koşu** | 10 koşu |
| `altili_oran_log.csv` | 1.349 | **1.430** | 847 |
| `altili_kupon.csv` | 96 | **168** (7 config × 4 Altılı) | 84 |
| `altili_kupon_ani.csv` | 225 | **442** (sicildeki en yüksek) | 252 |
| **`defter.csv`** | 148 | **0** | 102 |
| **`paper_kupon.csv`** | 18 | **0** | 14 |

Yani: takip her 15 dk'da geçiş yaptı, 17 koşuyu işleyip "bitti" mührünü bastı, oran kaydetti,
dört Altılı'ya yedi config kupon kurdu — **ama kâğıt defterine ve paper testine tek satır
girmedi.** 32 yarış gününün taraması yapıldı: **bu tek gün.** Diğer 31 günün hepsinde
"bitti" mührü sayısı ile deftere yazılan koşu sayısı **birebir eşit**.

**KAYIP:** o günün kalibrasyon kaydı, ganyan ROI'si, top-pick isabeti ve paper kuponları.
Geri kurulamaz — `defter.py kaydet` yarış-öncesi anlık kayıttır; şimdi geriye dönük yazmak
K36'nın açıkça yasakladığı şeydir (kapanış oranıyla sahte "tahmin" üretmek). **Kayıp kalıcıdır
ve öyle kalacaktır.**

**KÖK NEDEN BULUNAMADI — ve bu, bulgunun kendisidir.** Elenenler: `hesapla()` bugün 16 Ağu
verisiyle yeniden çağrıldı, ISTANBUL 93 / IZMIR 67 puanlı satır döndürdü → **model çalışıyordu**;
zaten `altili_canli.py` de aynı `hesapla`'yı kullanır ve o gün kupon kurdu. Yazma izni de
sorunsuzdu (aynı klasöre `oran_log` ve `altili_kupon` yazıldı). Geriye iki aday kalıyor —
`defter.yaz_tg`'nin istisna fırlatması (K39'un adını koyduğu "dosya Excel'de açık" durumu) ya da
n=0 dalına düşmesi. **Hangisi olduğu bilinemiyor**, çünkü:

> `isle_kosu` içindeki üç tanı mesajı da (`DEFTER YAZILAMADI`, `deftere yazılmadı: kapsam dışı`,
> `paper kupon üretilemedi`) `print`'e gidiyordu. Görev **pythonw** ile sessiz koştuğu için
> stdout hiçbir yere düşmüyor. `_log`'a bağlı olan tek şey geçiş özetiydi ve o özet o gün
> **"işlenen 1, bekleyen 16"** diye tıkır tıkır yazmaya devam etti.

Bu, K103'ün (kamu sırası iki hafta sessizce düştü) aynısıdır: **sistem çalışıyor gibi
görünürken bir kolu ölmüştü.** Fark şu ki K103 iki haftada, bu iki günde yakalandı — çünkü
K106'da hasar taraması alışkanlık hâline gelmişti.

**İKİ DÜZELTME YAPILDI:**

1. **`takip.py` — sessizlik kapatıldı.** Üç mesaj da artık `_log`'a düşüyor
   (`veri/takip_log.txt`). Yeni `_gorunur_log()` sarmalayıcısı tam korumalı: `_log`'un kendisi
   patlarsa `isle_kosu` **çökmemeli** (çökerse koşu "bitti" mührünü alamaz ve sonraki geçiş
   aynı koşuyu yeniden dener). Davranış değişikliği yok — yalnızca kayıt eklendi.
2. **`bekci.py` — üçüncü denetim: DEFTER KAPSAMA.** Kural: bugün "bitti" mührü almış koşu
   sayısı ile `defter.csv`'de bugüne yazılmış ayrı koşu sayısı karşılaştırılır. Defter yazımı
   mühürden **önce** olduğu için gecikme yanılması yok. Eşik: **≥3 koşu işlenmişken ≥2 koşu
   eksikse** uyarır (tek koşunun tg'den düşmesi normaldir).
   **GERİYE DÖNÜK SINANDI: 32 gün, 1 alarm, o da 16 Ağu (17 işlendi / 0 yazıldı). Sıfır yanlış
   alarm.** Salt-okunur.

**DERS (disiplin kuralı 8'e ek):** *bir kolun sessizce ölmesi, o kolun hata vermesinden daha
pahalıdır.* Hata veren kol fark edilir; sessiz kol veri kaybettirmeye devam eder. Bundan sonra
`except` bloğuna düşen her mesaj **log'a da** yazılacak; `print` tek başına kayıt sayılmaz.

## (b) ÖLÇÜM A0'IN GÜCÜ — K106'daki İFADEM FAZLA GÜÇLÜYDÜ, DÜZELTİLDİ

K106'da *"hiçbir config kalabalığı yenmiyor"* yazdım. Dört config için bu **söylenemezdi**.
Tam binom testinde iki yönlü α=0,05'e ulaşmak için **en az 6 uyumsuz çift** gerekir:

| uyumsuz çift n | hepsi tek yanlı olsa p |
|---|---|
| 3 | 0,250 |
| 4 | 0,125 |
| 5 | 0,0625 |
| **6** | **0,031** ← ilk yeterli |

Yani n=4 olan bir config'te sonuç **4-0** çıksa bile p=0,125'tir; test **hiçbir sonuçla**
anlamlılık üretemezdi. Böyle bir config için "kenar kanıtı yok" demek, ölçüm yapılmadığı hâlde
ölçüm yapılmış gibi konuşmaktır. `kod/ayak_kalibrasyon.py`'ye `ASGARI_UYUMSUZ = 6` eşiği ve
**BAKILAMAZ** hükmü eklendi; karar akışı artık: kapsam → **güç** → p.

**DÜZELTİLMİŞ A0 TABLOSU (18 Ağu):**

| config | ayak | kapsam | yalnız-sis | yalnız-kamu | p | karar |
|---|---|---|---|---|---|---|
| `acgozlu900` | 402 | %92 | 9 | 3 | 0,146 | **kenar kanıtı yok** |
| `bot1_900` | 353 | %97 | 57 | 49 | 0,497 | **kenar kanıtı yok** |
| `bot1_1800` | 149 | %100 | 20 | 21 | 1,000 | **kenar kanıtı yok** |
| `acgozlu_v2` | 206 | %99 | 4 | 0 | 0,125 | BAKILAMAZ (4<6) |
| `ayrisma900` | 204 | %94 | 3 | 1 | 0,625 | BAKILAMAZ (4<6) |
| `orta_15` | 53 | %100 | 3 | 1 | 0,625 | BAKILAMAZ (4<6) |
| `acgozlu900_15` | 47 | %100 | 0 | 0 | 1,000 | BAKILAMAZ (0<6) |
| `dar` `orta` `genis` `genis900` | 275-424 | %69-86 | — | — | — | GEÇERSİZ (kapsam<%90) |

**GEÇERLİ HÜKÜM:** `acgozlu900`, `bot1_900` ve `bot1_1800` için — ~900 ayakta, aynı parayla —
bizim cetvelimiz kalabalığınkinden **ölçülebilir biçimde farklı değil.** Diğerleri için
**henüz veri yok**; hüküm yok.

**ÇOKLU TEST NOTU (dış raporun haklı olduğu nokta).** A0'da 11 config × 2 test (McNemar +
olay-bootstrap) bakılıyor. Olay-bootstrap'te `acgozlu_v2` (+1,9 puan [+0,5, +3,9]) ve
`acgozlu900` (+1,5 [+0,0, +3,0]) güven aralıkları sıfırı dışlıyor — **ama bu bir kenar bulgusu
değildir.** Üç sebep: (1) `acgozlu_v2`'de McNemar aynı veride BAKILAMAZ diyor, yani sonucu 4
uyumsuz çift taşıyor; (2) 11 config'te %95 GA'lardan birinin şansa sıfırı dışlaması ~0,55 kez
beklenir; (3) yüzdelik bootstrap, bu kadar seyrek ayrık veride anti-muhafazakârdır.
**Ön-kayıtlı birincil ölçüt McNemar'dır** (K106'da sonuç görülmeden bağlandı); bootstrap
betimleyicidir. Kayda geçiyor ki ileride biri bu sayıyı bulup "kenar vardı" demesin.
Bugüne kadar hiçbir düzeltme sonuç değiştirmedi çünkü **sicilimiz baştan sona boş** — FDR
düzeltmesinin pratikte düzeltecek bir pozitifi yok.

## (c) İKİNCİ DIŞ DENETİM RAPORU — 2 iddia çürüdü, 3 sayı/okuma hatası, 1 gerçek katkı

Kullanıcı `at_dis_denetim_raporu.md` başlıklı ikinci bir dış analiz getirdi (yine yalnız
`SISTEM.md` metnine bakıyor; veri/kod/KARARLAR erişimi yok).

**ÇÜRÜYENLER:**
- **"ACİL: `plase_test.py` sonucu hiçbir yere girmemiş"** — YANLIŞ ve iddianın en yüksek
  önceliklisiydi. Araç kesinti değil **ROI** ölçer; sonucu (−%12,5 / −%14,0) **K42'de zaten
  kayıtlı.** KARARLAR.md'de tek arama yapılsaydı çürürdü; rapor "K1–K106 okundu" diyor.
- **"`bot1_900` aktif ama K98-e portföye konmamalı diyor → tutarsızlık"** — YANLIŞ. K98-e
  *"canlı portföye"* der; `bot1_900` **kâğıt akışıdır**, canlı portföy değildir. Çelişki yok.

**SAYI/OKUMA HATALARI:**
- **"`orta` sicilinde 552 kupon"** — hayır, **93 kupon**. 552 `altili_kupon.csv`'deki *satır*
  sayısına yakın (kupon = 6 ayak = 6 satır). **6 kat şişirilmiş** bir taban.
- R² etiketi zaten K106'da düzeltilmişti (katsayı geri-kazanımı, öngörü gücü değil); rapor
  düzeltilmemiş gibi yazıyor.
- `defter.csv` sayıları dolu-satır ayrımı yapılmadan alınmış.

**GERÇEK KATKI (tek):** post-hoc güç analizi istemesi. (b) maddesi bunun ürünüdür ve **benim
hatamı düzeltti.** Bir dış gözün en çok işe yaradığı yer, veriye erişmeden de sorulabilen
metodoloji sorusu oldu — sayı iddialarında ise erişimsizlik onu sürekli yanılttı.

**İLKE (K106'daki gözlemin pekişmesi):** dış analiz, *yöntem* sorularında değerli; *sayı*
iddialarında ise SISTEM.md'den okuduğunu veriyle karıştırıyor. Bundan sonraki dış raporlarda
sıra: önce yöntem eleştirisi sınanır, sayı iddiaları doğrudan veriye vurulur.

## (d) BEKLEYENLER #2'NİN ÖN KOŞULU MEĞER KARŞILANMIŞ — 4'lü/5'li kolu AÇILABİLİR

BEKLEYENLER #2 *"ÖN KOŞUL — veri yok: 4'lü ve 5'li bahislerin kendi temettü serileri arşivde
YOK"* diyordu ve yapılacaklar listesinin 1. maddesi "ham feed'de var mı, tara" idi. **Tarandı:
veri K94'ten beri elimizde.** `veri/nli_ganyan.csv` (K94'ün yan ürünü, kimse fark etmemiş):

| ürün | olay | temettü dolu | ayak kodları dolu | medyan temettü |
|---|---|---|---|---|
| 3'lü | 8.060 | ✅ | ✅ | 73 TL |
| **4'lü** | **5.691** | ✅ | ✅ | **249 TL** |
| **5'li** | **6.519** | ✅ | ✅ | **1.006 TL** |
| 6'lı | 6.813 | ✅ | ✅ | 5.774 TL |
| 7'li | 359 | ✅ | ✅ | 170.016 TL |

Temettü **ve** ayak race_kod'ları birlikte duruyor → backtest kurulabilir. BEKLEYENLER #2'nin
1-3. maddeleri **düşer**, doğrudan 4. maddeden (backtest) başlanır.
**Önceki beklenti değişmiyor, düşük:** K75 aynı mekanizmayı 6 ayakta ölçtü ve λ=0,25'ten
itibaren ROI kötüleşti. Yeni olan tek şey, hipotezin **daha kısa çarpımda** hiç sınanmamış
olması. Ölçüt yine sonuç görülmeden bağlanacak.

## (e) HASAR ORANI ÖLÇÜLDÜ (son 14 gün)

`kod/kayip_raporu.py`: **14 günün 4'ü tamamen temiz.** 2 kurulmayan Altılı (7 kupon/Altılı →
14 kupon deneyden düştü) · **0 geç kurulan kupon** (en sinsi tür hiç görülmedi) · 0 yarış
sonrası kayıt · 35 düşen defter koşusu — buna 16 Ağu'nun 17 koşusu dâhil, yani **düşen defter
kayıtlarının yarısı tek bir günden.** Araç kendi sayısının **alt sınır** olduğunu söylüyor
(`altili_temettu.csv`'de eksik olan Altılı burada da görünmez).

## (f) `prep()` DAĞILIM KAYMASI — backtest sayıları canlıya DOĞRUDAN taşınmaz

`altili_backtest.py`'nin `prep()`'i yalnızca **muhtemel + kapanış oranı olan ve tek kazananı
bulunan** koşuları alır. Canlı taraf ise kartta ne varsa puanlar. Bu, backtest evrenini canlı
evrenden **sistematik olarak** ayırır (eksik oranlı/çoklu kazananlı koşular temizlenmiş bir
örneklem). K96 ve benzeri backtest sayıları bu yüzden canlı beklentiye **birebir çevrilemez**;
yön göstergesidir, seviye göstergesi değil. SISTEM.md'ye not düşüldü.

**Dokunulan dosyalar:** `kod/bekci.py` (üçüncü denetim), `kod/takip.py` (yalnız log ekleme,
davranış değişikliği yok), `kod/ayak_kalibrasyon.py` (güç eşiği), `SISTEM.md`, `BEKLEYENLER.md`.
**Canlı seçim/dağıtım/config koduna DOKUNULMADI.**

---

**K108 — 4'LÜ / 5'Lİ KOLU ÖLÇÜLDÜ → REDDEDİLDİ. BEKLEYENLER #2 KAPANDI. "Daha kısa çarpım
kenarı korur" hipotezi çürüdü; K98-h tavanı kısa üründe de birebir geçerli.** 18 Ağu 2026.
Araç: `kod/nli_backtest.py` (salt offline, hiçbir dosyaya yazmaz).

## (a) TASARIM — eşleşmiş üçlü, kolun asıl kazanımı

TJK'da 4'lü/5'li/6'lı **aynı koşuda biter ve ayakları iç içedir**: 6'lının son 5 ayağı = 5'li,
son 4 ayağı = 4'lü. Arşivdeki **4.931 üçlünün %100'ünde** doğrulandı. Bu, hipotezi izole eden
bir tasarım verdi: aynı gün, aynı pist, aynı saha, aynı son koşu, aynı para — **tek değişken
kaç ayak tutturman gerektiği.** Gün/pist/zorluk etkisi tamamen elenir.

**AYNI PARA, AYNI KOMBO DEĞİL.** Resmî 2026 birim fiyatları eşit değil (K86): 4'lü 1,75 ·
5'li 1,50 · 6'lı 1,25 TL. Kombo eşitlemek 4'lüye %40 fazla para harcatırdı. Bütçe **TL
cinsinden** eşitlendi: Altılı 900 kombo × 1,25 = **1.125 TL** → 4'lü 642 · 5'li 750 kombo.
İkinci bütçe 120 TL. Ödeme yalnız tam isabet (4/4, 5/5, 6/6); Altılı tarafı da `kademeli=False`
alındı ki üç ürün aynı kuralla yarışsın.

**Örneklem:** OOS 2025-26 **990** eşleşmiş üçlü (birincil) · 2026 **330** (fiyat-güvenli
alt küme). Puanlar `altili_olasilik_bot1.csv` (walk-forward, eğit ≤2023 · harman 2024).

## (b) İKİ DOĞRULAMA — ölçütle birlikte, sonuç görülmeden bağlanmıştı

**(a) Dağıtıcı eşdeğerliği: GEÇTİ.** N-ayak dağıtıcıları `altili_backtest.py`'nin 6-ayak
mantığının genellemesidir; mantık sessizce değişmesin diye 4.000 rastgele kart × 12 ayarda
orijinalle karşılaştırıldı: **fark 0.** N=6'da birebir aynı kuponu üretiyorlar.

**(b) Boru hattı kontrolü: GEÇTİ ama K94'ten sapıyor.** İma edilen iade
= medyan[(temettü/birim) × P_kamu(kazanan kombo)]:

| ürün | 2026 ima edilen kesinti | K94 (kalibre) | OOS 2025-26 |
|---|---|---|---|
| 3'lü | %51,9 | %45,4 | %52,9 |
| 4'lü | %54,0 | %45,6 | %59,9 |
| 5'li | %57,1 | %46,8 | %65,6 |
| 6'lı | %60,8 | %48,6 | %66,8 |

**Sıralama aynı** (ayak arttıkça kesinti artıyor) ama benim sayılarım 6-12 puan yüksek.
Sebep bilinen: K94 ayak başına yanlılığı `k=0,978` çözerek üstel düzeltme uyguladı ve 6'lıyı
**%48,6'ya çapaladı**; benimki **ham/kalibresiz**, yani üst tahmindir. Karar için önemli olan
sıralamadır ve o birebir tutuyor.
**Asıl doğrulama başka yerden geldi:** ölçülen kupon ROI'leri, bağımsız hesaplanan kesintinin
tam üstüne oturdu — 6'lı ROI −%63,4 vs kesinti %66,8 · 4'lü −%58,7 vs %59,9. **Kupon ne
kazandırıyor ne kaybettiriyor; sadece kesintiyi ödüyor.** Projenin merkezi bulgusunun
üçüncü bir üründen bağımsız teyidi.

## (c) S1 — MEKANİZMA YOK. Hipotez çürüdü.

Ölçüt önceden şuydu: eşleşmiş ROI farkının %95 GA **alt sınırı**, K94'ün kesinti farkından
(D4 taban +3,0 · D5 taban +1,8 puan) **büyük olmalı**. 16 test (2 pencere × 2 bütçe ×
2 dağıtıcı × 2 ürün):

| pencere · bütçe · dağıtıcı | D4 (4'lü − 6'lı) | D5 (5'li − 6'lı) |
|---|---|---|
| OOS · 1.125 TL · açgözlü | +4,7 [−6,5, +15,1] | +6,5 [−4,3, +17,3] |
| OOS · 1.125 TL · kapsam | −1,5 [−18,2, +13,2] | −1,7 [−18,4, +14,7] |
| OOS · 120 TL · açgözlü | **+21,3 [+7,9, +33,8]** ← tek geçen | +11,6 [−0,3, +23,6] |
| OOS · 120 TL · kapsam | +8,4 [−12,2, +27,4] | −1,7 [−18,9, +14,7] |
| 2026 · 1.125 TL · açgözlü | +3,8 [−20,8, +26,2] | +9,9 [−13,3, +32,7] |
| 2026 · 1.125 TL · kapsam | −18,9 [−48,5, +4,8] | −8,8 [−34,5, +12,1] |
| 2026 · 120 TL · açgözlü | +22,6 [−7,4, +50,0] | +17,5 [−8,6, +42,9] |
| 2026 · 120 TL · kapsam | +13,8 [−22,3, +45,7] | +3,4 [−28,2, +31,9] |

**16 testin 1'i geçti.** α=0,05'te şansa beklenen yanlış pozitif **0,8** — yani gözlenen tam
olarak boş hipotezin öngördüğü kadar. Üstelik geçen hücre **fiyat-güvenli alt kümede
tekrarlamıyor** (aynı hücre 2026'da +22,6 [−7,4, +50,0] → geçmiyor) ve **öteki dağıtıcıda
tekrarlamıyor**. K107'de FDR notunu yazarken tarif ettiğim desenin ta kendisi.
**HÜKÜM: mekanizma yok. Ne kadar fark varsa kesintinin ucuzluğuyla açıklanıyor.**

*Not (ölçütü sertleştiren yönde):* eğer taban olarak K94'ün kalibre farkları yerine (b)'deki
kendi ham farklarım kullanılsaydı taban +6,8/+3,7'ye çıkardı ve tek geçen hücre de düşerdi.
Ölçüt sonradan değiştirilmedi; kayda geçiyor ki hüküm bu yönde daha da güçlü.

## (d) S2 — OYNANAMAZ. 24 hücrenin sıfırında ROI ≥ 0.

| ürün | en iyi hücre | en kötü hücre |
|---|---|---|
| 4'lü | **−%38,5** | −%69,0 |
| 5'li | −%43,6 | −%60,4 |
| 6'lı | −%50,1 | −%70,8 |

Ön-kayıtlı S2 eşiği "mutlak ROI ≥ 0 **ve** GA alt sınırı > −%5" idi. En iyi hücre bile
−%38,5. Kullanıcının çerçevesi *"sürdürülebilir yol"* (K48): **−%38, −%50'den iyi olduğu için
oynanabilir olmaz.** 4'lü Altılı'dan ucuz bir kayıptır, kâr değil.

## (e) S3 — K98-h TAVANI KISA ÜRÜNDE DE GEÇERLİ. Kolun en öğretici sonucu.

Ayak sayısı azaldıkça aynı para çok daha geniş ayak alıyor (642^(1/4)=**4,97 at/ayak** vs
900^(1/6)=**3,08**) ve isabet patlıyor. Ama ödeme tam o oranda düşüyor:

| bütçe · dağıtıcı | ürün | isabet | isabet katı | ort. ödeme | ödeme katı | **çarpım** |
|---|---|---|---|---|---|---|
| 1.125 TL · açgözlü | 4'lü | %63,0 | 4,26× | 696 TL | 0,26× | **1,12** |
| | 5'li | %32,1 | 2,17× | 1.418 TL | 0,53× | **1,16** |
| | 6'lı | %14,8 | 1,00× | 2.655 TL | 1,00× | 1,00 |
| 120 TL · açgözlü | 4'lü | %25,7 | 6,27× | 211 TL | 0,25× | **1,59** |
| | 6'lı | %4,1 | 1,00× | 831 TL | 1,00× | 1,00 |

Sekiz hücrenin hepsinde çarpım **0,73 – 1,59** bandında, medyanı ~1,09. Yani:
**isabeti 4-8 kat artırıyorsun, ödemen 0,15-0,54 katına düşüyor, net elinde hemen hemen
hiçbir şey kalmıyor.** K98-h Altılı'da "kapsamı genişletmek = kalabalığa katılmak" demişti;
burada aynı şey **ayak sayısını azaltarak** yapıldı ve **aynı duvara** çarpıldı. Tavan bir
kupon-şekli özelliği değil, **piyasa özelliği** — kolay tutan bahsi herkes tutuyor.

## (f) KARARLAR

1. **BEKLEYENLER #2 KAPANDI.** 4'lü/5'li kolu **reddedildi**. Yeniden açılması için yeni
   bir mekanizma iddiası **ve** yeni veri gerekir; "bir daha bakalım" gerekçe değildir.
2. **K84'ün devir gözlemi açıklandı.** Devir günlerinde 5 ayak medyanının 201 kat sıçraması
   gerçekti ama **fırsat değildi**: o günler 6/6'nın kimsenin bilemediği günlerdir, yani
   5'li de zordur. Zorluğun göstergesi, açıklığın değil (K94'ün 7'li için söylediğinin aynısı).
3. **K75 farklı bir açıdan doğrulandı.** K75 "kısa çarpımda bakılmadı" boşluğuyla kapanmıştı;
   o boşluk artık kapalı. Ayak başına kenar (K74) **hiçbir çarpım uzunluğunda** paraya
   dönüşmüyor.
4. **12 negatif Altılı testinden sonra kalan tek yapısal fikir de öldü.** Ürün kolu
   (K94'te kesinti tarafından, K108'de kupon tarafından) tamamen kapandı.

## (g) DOKUNULMAYANLAR

`kod/nli_backtest.py` yeni ve salt-okunur; hiçbir dosyaya yazmaz. Canlı seçim/dağıtım/config
koduna, `altili_backtest.py`'ye, defter/paper akışına **dokunulmadı**. `altili_backtest.py`'nin
6-ayak fonksiyonları kopyalanmadı, genelleştirildi ve eşdeğerliği sınandı (bkz. (b)-a).

---

**K109 — AYAK DÜZEYİ SİCİLİ ÇIKARILDI: bot1 ailesi gerçekten SÜRPRİZ yakalıyor (yapısal, gerçek),
ama "+%19,4 ganyan ROI" bir YANILSAMA çıktı — ORAN SÜRÜKLENMESİ TUZAĞI bulundu ve kayda geçti.**
18 Ağu 2026. Araç: `kod/ayak_analiz.py` (salt-okunur). Kullanıcının sorusu: *"Altılı tutması
önemli değil — koşu bazında en başarılı kuponlar hangileri ve NEDEN?"*

**Kapsam:** 20 Tem – 18 Ağu, **1.896 sonuçlanmış ayak**, 7 aktif config, kupon-anı kapsamı %91.
Kupon anındaki kimlikler `altili_kupon_ani.csv`'den okundu (K97 — yarış anı verisiyle
yargılamak sızıntı olurdu).

## (a) ⚠️ ORAN SÜRÜKLENMESİ TUZAĞI — bu maddenin kendisi bir bulgudur

İlk ölçümde `bot1_900` için **ayak-ganyan ROI +%19,4** çıktı (kamu aynı genişlikte −%24,2;
fark **+43,5 puan**). Bu projede bu büyüklükte pozitif bir sayı hiç görülmemişti, o yüzden
yayımlanmadan önce kırılmaya çalışıldı. **Kırıldı.**

**Kupon anındaki MUHTEMEL oran, kapanışa doğru sistematik olarak kayıyor** (1.002 kazanan ayak,
son kayıt ort. 16 dk kala):

| kupon-anı oranı | n | ortalama değişim |
|---|---|---|
| <4 | 519 | **+%61,1** ← açılıyor |
| 4-8 | 322 | +%1,5 |
| 8-16 | 125 | −%23,9 |
| 16+ | 36 | **−%61,4** ← çöküyor |

Erken muhtemel oran gürültülüdür ve para geldikçe ortalamaya döner. **Sonuç: kupon anında
"sürpriz" görünen at, kapanışta o kadar sürpriz değildir.** Ve bu yanlışlık **taraflıdır** —
tam olarak orana kör config'leri kayırır, çünkü onlar sürekli "yüksek oranlı görünen" atı seçer.

| config | ROI (muhtemel) | ROI (son görülen) | **yanılsama** |
|---|---|---|---|
| **bot1_900** | **+%19,4** | **−%17,9** | **+37,3 puan** |
| **bot1_1800** | **+%4,2** | **−%21,3** | **+25,5 puan** |
| acgozlu900 | −%27,1 | −%22,4 | −4,7 |
| acgozlu_v2 | −%23,4 | −%20,6 | −2,7 |
| orta | −%32,1 | −%15,0 | −17,1 |

Ayrıca dayanıksızdı: 223 isabetin **en büyük 10'u çıkarılınca +%19,4 → −%5,3.**

**KURAL (kayda geçiyor):** *müşterek bahiste ödenen fiyat kapanış fiyatıdır; kupon anındaki
muhtemel oranla hesaplanan hiçbir kazanç **tahsil edilemez**. Muhtemel oran değer hesabında
KULLANILAMAZ.* Mevcut ölçümler bu hatayı taşımıyor (defter `ganyan_kapanis` kullanır; A0 orana
hiç bakmaz; K104 kapanışla ölçtü) — tuzak bugün ilk kez bu yeni ölçüde kuruldu ve yakalandı.

**DÜZELTİLMİŞ HÜKÜM (son görülen fiyatla, olay-bootstrap %95 GA):**

| config | Altılı | ROI | %95 GA | hüküm |
|---|---|---|---|---|
| acgozlu900 | 75 | −%22,4 | [−29,7, −14,7] | negatif, kesin |
| bot1_1800 | 27 | −%21,3 | [−33,2, −7,1] | negatif, kesin |
| acgozlu_v2 | 37 | −%20,6 | [−29,7, −11,1] | negatif, kesin |
| bot1_900 | 63 | −%17,9 | [−27,5, −7,1] | negatif, kesin |
| orta | 80 | −%15,0 | [−26,7, −3,1] | negatif, kesin |
| acgozlu900_15 | 10 | −%6,6 | [−21,7, +10,1] | ayırt edilemiyor |
| orta_15 | 11 | +%12,6 | [−22,8, +43,9] | ayırt edilemiyor |

**Hiçbir config'te pozitif kanıt yok.** Üstelik "son görülen" de kapanış değil (~16 dk kala);
sürüklenme oradan sonra da sürer ve kazananın fiyatını genelde daha da düşürür → **bu ROI'ler
hâlâ iyimser taraftadır.**

## (b) GERÇEK VE YAPISAL BULGU — iki config ailesi birbirinden ciddi biçimde farklı

Ayak isabeti, **kazananın kamu sırasına** göre ayrıştırılınca aileler net ayrılıyor:

| config | kamu 1. (favori) | kamu 5+ (sürpriz) |
|---|---|---|
| acgozlu900 | **%98,3** (118) | %27,9 (147) |
| acgozlu_v2 | **%100,0** (60) | %31,7 (82) |
| orta | %97,5 (122) | **%1,3** (154) |
| **bot1_900** | %77,7 (103) | **%46,0** (137) |
| **bot1_1800** | %71,1 (45) | **%48,3** (58) |

Kazananın oran kovasında aynı yapı:

| config | oran <2 | oran 16+ |
|---|---|---|
| orta | %100,0 | **%0,0** |
| acgozlu900 | %100,0 | %7,4 |
| **bot1_900** | %91,4 | **%44,9** |

**Bu, orana körlüğün ders kitabı davranışıdır ve gerçektir:** bot1 favoride ~20-27 puan
bırakıyor, sürprizde ~18-20 puan kazanıyor. Yani bot1 "daha iyi" değil, **farklı** — ve
temettünün büyük olduğu yerde daha çok bulunuyor. **Ama (a)'da görüldüğü gibi bu, paraya
dönüşmüyor**; çünkü kupon anında sürpriz görünen at kapanışta sürpriz değil.
`orta`'nın %1,3'ü ise ayrı bir uyarıdır: 154 sürpriz ayağın 2'sini tutmuş — **`orta`
neredeyse tanım gereği kalabalığın kendisidir.**

## (c) MARJİNAL KATKI — eklenen HİÇBİR at parasını çıkarmıyor

Kazananın bizim kendi sıralamamızdaki yerinden türetildi (1.726 ayak):

| n. at | bu at kazandırdı | kümülatif isabet | kombo çarpanı | **marjinal verim** |
|---|---|---|---|---|
| 1 | %27,2 | %27,2 | 1,00 | — |
| 2 | %17,3 | %44,5 | 2,00 | **0,82** |
| 3 | %14,4 | %58,9 | 1,50 | **0,88** |
| 5 | %9,3 | %77,9 | 1,25 | **0,91** |
| 8 | %3,9 | %95,2 | 1,14 | **0,91** |
| 10 | %1,3 | %98,3 | 1,11 | **0,91** |

**Hiçbiri 1'i geçmiyor** ve 3. attan sonra **0,87-0,92'de düz gidiyor** — yani "tatlı nokta"
diye bir şey yok, genişletmek her yerde eşit derecede biraz zararlı. Bu, K98-h tavanının ve
K108'in ayak düzeyindeki üçüncü ifadesidir. Üstelik burada maliyet **tek ayak** üzerinden
hesaplandı; kupon 6 ayağın çarpımı olduğu için gerçek maliyet çok daha ağırdır.

## (d) BANKER SİCİLİ — banker yazmak, kalabalığa katılmaktır

| config | banker ayak | isabet | kamu aynı (1 at) | FARK |
|---|---|---|---|---|
| acgozlu900 | 96 | %36,5 | %35,9 | **−1,1** |
| acgozlu_v2 | 53 | %35,8 | %35,8 | **+0,0** |
| bot1_900 | 54 | %31,5 | %28,8 | +3,8 |
| bot1_1800 | 22 | %18,2 | %18,2 | **+0,0** |
| orta | 20 | %55,0 | %52,9 | **+0,0** |
| acgozlu900_15 | 15 | %26,7 | %26,7 | **+0,0** |
| orta_15 | 3 | %33,3 | %33,3 | **+0,0** |

**Yedi config'in beşinde fark tam olarak +0,0** — yani tek at yazdığımızda **kamunun favorisini
yazıyoruz.** Banker, kuponun en pahalı kararıdır (tutmazsa kupon o anda biter) ve orada
sistemin kalabalıktan hiçbir ayrımı yok. K101'in banker takası reddine ek bir gerekçe.

## (e) ADİL KIYAS ÖZETİ (aynı ayak, aynı sayıda at, kamu cetveli)

| config | ayak | ort. genişlik | HAM isabet | FARK (kamuya göre) | VERİM (at/isabet) |
|---|---|---|---|---|---|
| acgozlu900_15 | 60 | 4,13 | %73,3 | +0,0 | 5,64 |
| bot1_1800 | 162 | 4,16 | %63,6 | +0,6 | 6,54 |
| acgozlu_v2 | 222 | 4,05 | %63,5 | +2,3 | 6,38 |
| acgozlu900 | 450 | 4,04 | %63,3 | +1,7 | 6,38 |
| bot1_900 | 378 | 3,70 | %61,1 | +2,5 | 6,06 |
| orta_15 | 66 | 2,20 | %56,1 | +4,5 | **3,92** |
| orta | 558 | 2,17 | %45,9 | **−0,9** | 4,73 |

**HAM isabeti genişlik belirler; tek başına kıyas aracı değildir** (K87'nin uyarısı).
FARK sütunu A0'ın (K106) aynı ölçüsüdür ve orada hiçbiri anlamlı çıkmamıştı — burada da
işaretler küçük ve tutarsız. `orta` ayrıca kupon-anı kapsamı %78 olduğu için ön-kayıtlı %90
eşiğinin altında; sayısı okunur, karara bağlanmaz.
**En ucuz isabet `orta_15`'te** (3,92 at/isabet) ama n=66.

## (f) ZAMANLAMA KOLUNA ÖN-KAYITLI TAHMİN (yeni; K105/BEKLEYENLER #4)

(a)'daki sürüklenme, zamanlama kolu için **bir mekanizma** veriyor: kamu fiyatı geç saatte
daha bilgili. bot2 = softmax(α·ln bot1 + γ·ln p_kamu) ve p_kamu kupon anındaki orandan
türetiliyor → **30 dk'daki p_kamu, 15 dk'dakinden daha gürültülü olmalı.**

> **TAHMİN, ŞİMDİ YAZILIYOR:** 15 dk config'leri, 30 dk ikizlerini ayak isabetinde
> **geçmelidir.** Şu anki durum bu yönde ama örneklem hükümsüz: `acgozlu900_15` %73,3 vs
> `acgozlu900` %63,3 (n=60 vs 450) · `orta_15` %56,1 vs `orta` %45,9 (n=66 vs 558).
> **Tetik BEKLEYENLER #4'ün kendi sayısal eşiğidir; bu tahmin o eşik dolmadan
> DEĞERLENDİRİLMEYECEK.** Erken bakmak tam olarak K33'ün yasakladığı şeydir.

## (g) SON İKİ GÜNÜN TAM İSABETLERİ (kullanıcının sorusunun çıkış noktası)

17 Ağu BURSA 1: `acgozlu900` ve `acgozlu900_15` **6/6**. 18 Ağu ANKARA 1: `bot1_900` ve
`bot1_1800` **6/6**. Dört tam isabet iki günde. **Bu bir sinyal değildir** — 42 kupon
kuruldu, dördü tuttu; K98-h'nin ve A0'ın gösterdiği gibi tam isabet sayısı config ayırt
etmez. Bu yüzden kullanıcının sorusu (ayak düzeyi) doğru sorudur ve bu karar onun cevabıdır.

**Dokunulmayanlar:** `kod/ayak_analiz.py` yeni ve salt-okunur. Canlı seçim/dağıtım/config
koduna, defter/paper akışına **dokunulmadı**.

---

**K110 — TAM KOD İNCELEMESİ: üç ölçüm-etkileyen hata bulundu ve düzeltildi. Backtest ROI'leri
21 PUANA kadar iyimsermiş; oran kaydı kapanışı HİÇ görmüyormuş; offline yığın 3-6 hafta
bayatmış. Hepsi kapatıldı, canlı yola dokunulmadı.** 19 Ağu 2026.

Kullanıcı *"tüm sistemin kodunu çok dikkatle kontrol et"* dedi, sonra *"yapalım dediğin her şeyi
çok dikkatle yap, sisteme asla zarar gelmesin"*. Önce emniyet kaydı atıldı (`824e41e`, salt veri,
mükerrer kontrolünden geçirilerek), sonra düzeltmeler yapıldı.

## (a) BACKTEST KUPON BEDELİNİ 1,00 TL SAYIYORMUŞ — gerçek fiyat 1,25 TL

`altili_backtest.degerlendir` iki yerde yanlıştı ve **iki hata birbirini gizliyordu**:

| satır | eski | sorun |
|---|---|---|
| `maliyet = nkombo * birim` | `birim=1.0` varsayılan, `main()` hiç geçersiz kılmıyor | maliyet %20 eksik |
| `getiri += onceki * birim * div` | temettü de `birim` ile çarpılıyor | **birim değiştirmek ROI'yi hiç değiştirmiyordu** |

Temettü, kazanan bir birim kupon başına **mutlak TL**'dir — `birim` ile çarpılmaz. Doğrulandı:
`altili_tam.t6_div` ile `nli_ganyan.tl` **6.723 olayın %99,7'sinde birebir aynı değer**.
Canlı taraf zaten doğru yapıyordu (`bedel = kombo * ro.birim_fiyat(pist)`, ödül = temettü) —
yani **backtest ile canlı sicil hiçbir zaman aynı ölçekte değildi.**

**ÜÇ AŞAMALI DÜZELTMENİN ETKİSİ** (OOS senaryo B, `orta` ayarı 0,75/0,55/96):

| aşama | ROI |
|---|---|
| eskiden basılan (birim=1,00 · Temmuz verisi) | **−%15,4** |
| birim düzeltildi (Temmuz verisi) | −%32,3 |
| birim düzeltildi + **taze veri** | **−%36,5** |

Toplam **21 puan**. Bütün hücrelerde etki 10-17 puan. Kapsamdaki her pist 1,25 TL'dir
(1,00 TL'li pistler tam olarak K4'te dışlananlar), yani istisna yok.

**KAYITTAKİ NE DEĞİŞİYOR:** K52'nin *"backtest OOS −%32"*'si ve K93'ün *"kâğıt −%33,3 vs
backtest −%32, yakınsadı"* cümlesi **iki farklı ölçekten sayı kıyaslamış**. Doğru kıyas
şimdi kuruldu ve **sonucu güçlendiriyor**:

| ölçü (hepsi gerçek tarifeyle) | değer |
|---|---|
| canlı kâğıt Altılı sicili (538 kupon, 10 tam isabet) | **−%50,8** |
| ölçülmüş Altılı kesintisi (K94) | **−%48,6** |
| düzeltilmiş backtest, 18 hücrenin **en iyisi** | −%36,5 |
| düzeltilmiş backtest, tipik hücre | ~−%50 |

**Canlı kâğıt ROI'si kesintinin tam üstüne oturuyor.** Ayrıca görüldü ki *"backtest −%32"*
başlığı **18 hücrenin en iyisiydi** — tipik hücre değil. Kazananın laneti, kendi kaydımızda.

## (b) ORAN KAYDI KAPANIŞ FİYATINI HİÇ GÖRMÜYORMUŞ — ve gerçeği zaten elimizdeymiş

`altili_oran_log.csv`, 374 koşuda son gözlemini **medyan 14,9 dk kala** yapıyor ve
**hiçbir koşuda ≤10 dk'ya inmiyor** (min 10,4). Sebep yapısal: takip 15 dk'da bir koşuyor,
geçişler :01/:16/:31/:46'ya, koşular :00/:30'a düşüyor → son fotoğraf **sistematik olarak
~15 dk erken**. Bu bir hata değil, tasarımın kaçınılmaz sonucu — ama fark edilmemişti.

**Ne kadar fark ediyor** (son gözlem vs resmî kapanış, 3.205 at-koşu):

| ölçü | değer |
|---|---|
| medyan sapma | **+%12,7** |
| %10'dan fazla oynayan | **%85** |
| %25'ten fazla oynayan | **%60** |
| 5–95 persentil | −%51 … **+%151** |

**GERÇEK KAPANIŞ ZATEN VARDI:** `defter.csv.ganyan_kapanis`, sonuç feed'inden gelir, **%99
dolu**. Müşterek bahiste ödenen fiyat budur. `ayak_analiz.son_oran_ekle` artık birincil
kaynak olarak onu kullanıyor; defter'de bulunmayan ayaklarda oran_log yedeğe düşüyor ve
satır işaretleniyor (şu an 1.548 kapanış / 262 yedek).

**K109'UN SAYISI DÜZELTİLDİ.** Dün *"bot1'in +%19,4'ü yanılsamaymış, gerçeği −%18"* yazmıştım.
Yönü doğruydu ama **büyüklüğü hâlâ yanlış fiyatla** hesaplanmıştı. Gerçek kapanışla:

| config | kupon-anı (muhtemel) | **RESMİ KAPANIŞ** | %95 GA | hüküm |
|---|---|---|---|---|
| `bot1_900` | +%18,7 | **−%24,8** | [−34,1 · −15,3] | negatif, kesin |
| `bot1_1800` | +%3,8 | **−%29,6** | [−39,3 · −18,8] | negatif, kesin |
| `acgozlu900` | −%26,6 | −%26,4 | [−34,5 · −17,7] | negatif, kesin |
| `orta` | −%31,0 | −%20,2 | [−31,5 · −8,4] | negatif, kesin |

Ölçülmüş ganyan kesintisi **%28,3** (K104). ROI'ler oraya oturuyor — seçim katmanı ne
kazandırıyor ne kaybettiriyor, yalnızca kesinti ödeniyor. **5 config'te GA tamamen sıfırın
altında**; K109'da fiyat proxy'si yüzünden bu kadar net değildi.

**YAN SONUÇ:** BEKLEYENLER #4'ün *"5 dk kala kursak ne olurdu"* sorusu için veri **zaten var** —
`defter.csv` postaya **medyan 0 dk kala** kaydediyor (%100'ü ≤6 dk) ve içinde bot1/bot2/kamu/oran
dolu. Yeni veri toplamaya, takip sıklığını artırmaya **gerek yok**. Kol ölçülebilir durumda.

## (c) OFFLINE YIĞIN SESSİZCE BAYATLAMIŞ — tazelendi + uyarı kuruldu

| dosya | önce | şimdi |
|---|---|---|
| `ozellikli.csv` | 8 Tem (**41 gün**) | 18 Ağu · 118.800 → **121.810** satır |
| `altili_tam.csv` | 19 Tem (30 gün) | 18 Ağu · 6.747 → **6.867** olay |
| `altili_olasilik.csv` | 20 Tem | 230.820 → **235.006** satır |
| `altili_olasilik_bot1.csv` | 30 Tem (20 gün) | **235.006** satır |
| `nli_ganyan.csv` | 5 Ağu | 27.442 → **27.958** olay |

**Somut zarar:** Ağustos'ta oynanan **272 ayak koşusunun SIFIRI** olasılık dosyalarındaydı →
o gün çalıştırılan her backtest Temmuz dünyasında koşuyordu ve bunu söyleyen hiçbir şey yoktu.
`gunluk.hesapla` K36'dan beri `katilim.csv` için bayatlık uyarıyor; **türetilmiş dosyalar için
aynı koruma yoktu.**

Kök nedenlerden biri: `altili_bot1_test.py` dosyayı **yalnız `--yenile` bayrağıyla** yeniden
üretiyor, aksi halde eskisini okuyup devam ediyordu — sessiz önbellek.

**`kod/tazelik.py` yazıldı.** Türetilmiş dosyanın yaşını basar, 7 günden eskiyse görünür uyarı
verir ve **üretici komutu gösterir**. `altili_backtest` ve `nli_backtest`'in `main()`'lerine
bağlandı. **Import `main()` İÇİNDE** — canlı yol bu modülü asla yüklemez, buradaki bir hata
kupon kurmayı engelleyemez.

Yeniden fit edilen harman katsayıları: İngiliz **α=+0,191 γ=+0,975** · Arap α=+0,217 γ=+0,909
(önce 0,21/0,95 kayıtlıydı). Hikâye değişmiyor: γ baskın, bot2 pratikte kamu.

## (d) K108 TAZE VERİYLE YENİDEN SINANDI — HÜKÜM AYAKTA

4'lü/5'li reddi bayat veriyle verilmişti; taze veriyle tekrarlandı. Eşleşmiş üçlü 990 → **1.033**.
Sonuç **birebir aynı desen**: 16 S1 testinin **1'i** geçiyor (α=0,05'te şansa beklenen 0,8),
geçen hücre yine fiyat-güvenli 2026 alt kümesinde **tekrarlamıyor**. S2: 24 hücrenin hepsi
negatif, en iyisi −%39,2. **BEKLEYENLER #2 kapalı kalıyor.**

## (e) `nli_ganyan.csv`'NİN KAYIP ÜRETİCİSİ YAZILDI — K108 artık doğrulanabilir

Dosyayı K94 üretmiş ama **üretici betik kaydedilmemiş** (geçici betikle üretilip atılmış).
Okuyan vardı, yazan yoktu → ne tazelenebiliyor ne yeniden üretilebiliyordu. K108'in tamamı
buna dayandığı için karar **doğrulanamaz durumdaydı**.

**`kod/nli_ayikla.py` yazıldı ve K94'ün çıktısına karşı doğrulandı:**

| ölçü | sonuç |
|---|---|
| ortak olay | **27.442** |
| yalnız eski dosyada olan | **0** ← hepsi yeniden üretildi |
| temettü aynı | 27.439 / 27.442 |
| **4/5/6'lı üründe temettü farkı** | **0** |
| 4/5/6'lı üründe ayak kodu farkı | 7 / 19.023 (%0,04) |

Kalan farkların hepsi **3'lü**de — en kısa üründe kombo birden fazla pencereye uyabiliyor,
iki sürüm de belirsizliği keyfî çözüyor. **K108'in kullandığı ürünlere etkisi sıfır.**

## (f) VERİ BÜTÜNLÜĞÜ

**32 mükerrer satır** bulundu `defter.csv`'de — 1 Tem 2026, iki koşu, 15:0x'te ve 18:31'de iki
kez yazılmış. O iki koşu kalibrasyon/ROI özetinde **çift sayılıyordu**. 16 geç satır atıldı
(5.676 → 5.660); **en erken kayıt tutuldu** çünkü yarış-öncesi tahmin odur.
`defter._yaz`'a **tekillik koruması** eklendi — upsert deseni ("çözülmüşleri koru" + concat)
yapısal olarak buna açık; artık son savunma hattı var. Test edildi.

**Günlük rapor dosyası her çok-pistli günde ikiye bölünüyormuş.** `takip.py` dosya adını
`'_'.join(pistler)` ile kuruyor, sıra feed'den geliyor ve sabit değil → `2026-08-18_ANKARA_
KOCAELI.txt` **ve** `2026-08-18_KOCAELI_ANKARA.txt`. **20+ günde olmuş**, hiçbir dosyada günün
tamamı yok. `sorted()` eklendi — **yalnız dosya adında**; `pistler` listesinin kendi sırası
değiştirilmedi ki koşu işleme/kupon kurma sırası aynen kalsın. CSV'ler etkilenmemişti.

## (g) KÜÇÜK SERTLEŞTİRMELER

- **Emekli config koruması fonksiyonun içine alındı.** `kupon_hazirla`, `sadece_cfg` verilince
  `KONFIG`'den seçiyordu (`aktif_konfig()`'den değil) → emekli bir ad geçse kupon kurardı.
  Çağıran zaten filtreliyordu, pratik risk yoktu; ama K100'ün kuralı **fonksiyonun kendisine**
  ait olmalı. Artık emekli istenirse uyarıp atlıyor.
- **`ayak_analiz.py`'ye "9) VERİ KALİTESİ" bölümü** eklendi, iki şeyi her çalıştırmada basıyor:
  - **C3:** `dk_grup` *niyeti* kaydeder, *gerçeği* değil. 88 kupon-anının 4'ü (%5) etiketinden
    >5 dk sapmış (hepsi "30 dk" etiketli ama 14-15 dk'da kurulmuş). **Dördü de 15 dk kolu
    açılmadan önce** (≤9 Ağu) → K105'in eşleşmiş verisi temiz (13 Altılı'da fark hep 14,4-15,5 dk),
    ama etiket-gerçek ayrımı `dk_grup`'a göre gruplayan her analizde latent risk.
  - **C4:** berabere durumunda `kazanan` sütunu **bizim tuttuğumuz atı** yazar → "kazanan bizim
    kaçıncı tercihimizdi" tabloları o olaylarda kendine doğru yanlı. Ölçüldü: **586 koşunun
    2'si (%0,34)** → etki ihmal edilebilir, ama artık görünür.

## (h) SAĞLAM ÇIKANLAR (kontrol edildi, sorun yok)

Çıplak `except:` yok · mutable default arg yok · `altili_kupon`/`kupon_ani`/`temettu` 0 mükerrer ·
kamu+bot1+bot2 olasılıkları **527 koşunun hepsinde toplam 1,0000** (sıfır sapma) · berabere
işleme (K64) doğru · sızıntı koruması (K36) çalışıyor · kupon hiç geç kurulmamış · üç zamanlanmış
görev de Ready · A0 canlı veriyle çalışıyor, bayatlıktan etkilenmedi.

## (i) CANLI SİSTEME ZARAR GELMEDİ — doğrulandı

Her düzeltmeden sonra ve en sonda tam kontrol koşuldu:
- **11 canlı modül** (gunluk, defter, paper, altili_canli, takip, bekci, oran_log…) hatasız import
- **KONFIG bozulmamış**: 7 aktif, 4 emekli, dk grupları [30, 15]
- **Dağıtıcılar bit-bit aynı**: 6.000 rastgele kartta kupon imzası `11a80724e9dccd9a`
  (kupon_kur / açgözlü / kalibre) — *kupon mantığı hiç değişmedi*
- **9 veri dosyasında 0 mükerrer**
- **Bekçinin üç denetimi de çalışıyor** (nabız / config kapsaması / defter kapsaması)

`altili_backtest.py`'ye eklenen `rapor_ortak` importu **korumalı** (try/except + yerel yedek
tarife) çünkü canlı yol o modülü `kupon_kur` için import ediyor — orada bir import hatası
**kupon kurulmamasına** yol açardı, ölçülen en pahalı hasar.

---

**K111 — ZAMANLAMA ÖLÇÜLDÜ (BEKLEYENLER #4): geç kurmak DAHA ÇOK TUTTURUYOR ama DAHA AZ
KAZANDIRIYOR. K98-h'nin "tavan"ı zaman ekseninde de geçerli. Aksiyona dönük versiyonda
(1. ayak) hiçbir işaret yok.** 19 Ağu 2026. Araç: `kod/zamanlama_test.py` (salt offline).

Kullanıcı 19 Ağu ISTANBUL 2. Altılı'nın ekran görüntüsünü getirip *"kazanan atın kamusu son
dakikalarda yükseldi, 5 dk kala kursaydık ne olurdu"* diye sordu. Önce **o tek koşu**, sonra
**tüm sicil** ölçüldü.

## (a) TEK KOŞU — okuma tersmiş, ve bu önemli

Kullanıcı görselden *"at son sıralardan yükseldi"* okumuştu. Veri **tam tersini** söylüyor:

| yarışa kala | oran | kamu sırası |
|---|---|---|
| 105 dk | **5,40** | **1. (favori)** |
| 29 dk (kupon anı) | 8,70 | 2. |
| 14 dk | 12,05 | 7. |
| ~0 dk (kapanış) | **25,40** | **10.** |

Görseldeki *"kamu 2."* etiketi **kupon anındaki** sıradır, yarış anındaki değil. At kupon
kurulurken kamunun 2. tercihiydi ve oradan **10.'luğa çöktü** — oranı ~5 katına çıktı.
Para bu attan **çekildi**, ona akmadı. Sistemin sırasının 8.→11. düşmesi de bunun sonucu
(bot2'nin %82'si kamudan gelir).

**Karşı-olgusal (aynı dağıtıcı, aynı bütçe, 5 dk verisi):**

| config | gerçek | 5 dk kala | at 11 |
|---|---|---|---|
| `acgozlu900` · `acgozlu900_15` | **5/6** | 4/6 ↓ | hayır |
| `acgozlu_v2` | 5/6 | 5/6 | hayır |
| diğer dördü | 3-4/6 | değişmedi | hayır |

**Yedi config'in hiçbiri at 11'i yazmıyor; ikisi kötüleşiyor, hiçbiri iyileşmiyor.**
5 dk kala at kamuda 10./12, sistemde 11./12'ydi. Temettü 272.186,93 TL'ydi ama at 25,40'a
kapandı — yani **kalabalık da bilmedi**; ödülün büyüklüğünün sebebi zaten bu.

## (b) BİR TUZAK: "5 dk kala kupon" ÖLÇÜLEMEZ — ve neden

Altılı kuponu 1. ayak başlamadan kurulmak zorundadır. "5 dk kala kursaydık" demek,
**1. ayağa 5 dk kala altı ayağın da o andaki fotoğrafını** kullanmak demektir.
- `defter.csv` her koşuyu **kendi** postasına ~0 dk kala kaydeder → 6. ayağın kaydı
  1. ayaktan **~2,5 saat sonra** alınmıştır. Onu kupon senaryosuna sokmak **K97'de
  düzeltilen sızıntının aynısıdır.** Yapılmadı.
- `oran_log` 1. ayağa en yakın 10,4 dk (medyan 14,9) kala geçiyor; **82 Altılı'nın
  sıfırında** ≤6 dk fotoğraf var (K110).

Bu yüzden soru **ikiye ayrıldı** ve ayrı ayrı okundu.

## (c) YÖNTEM — A0'ın iskeleti, değişen tek şey CETVEL değil ZAMAN

Her (config, ayak) için: **k = o ayakta gerçekten yazdığımız at sayısı** (genişlik sabit).
İki cetvel: kupon anı (`altili_kupon_ani`, config'in kendi dk grubundan) vs 5 dk kala
(`defter`, o koşunun kendi postasına ~0 dk kala). Eşleşmiş McNemar + olay-bootstrap.

**İÇ KONTROL — geçti.** `bot1` orana kördür, zamanla değişmemeli. `bot1_900` ve `bot1_1800`'de
uyumsuz çift **tam sıfır** çıktı. Yöntem doğrulandı.

## (d) SONUÇ

**Z1 — AKSİYONA DÖNÜK (yalnız 1. ayak; "kuponu 25 dk geç kur" demek):**
isabet **%55,9 → %58,2**, fark +2,3 puan, %95 GA **[−2,6, +7,4]**, McNemar **p=0,38**.
Para: −%20,6 → −%20,9. **İŞARET YOK.**

**Z2 — BİLGİ SORUSU (tüm ayaklar; kupon olarak kurulamaz, mekanizmayı ölçer):**

| | kupon anı | 5 dk kala |
|---|---|---|
| ayak isabeti | %56,8 | **%60,3** |
| tutan kazanan | 879 | **933** (+54) |
| **ganyan ROI (resmî kapanış)** | **−%22,9** | **−%25,3** |

Fark **+3,5 puan [+0,8, +5,9]**, McNemar **p=0,0003** — **gerçek bir sinyal.**
Son ~30 dakikanın oran hareketi **gerçekten bilgi taşıyor.**

**AMA PARA İYİLEŞMİYOR, KÖTÜLEŞİYOR.** 54 fazla kazanan tutuluyor ve toplam getiri
**düşüyor** — geç cetvel **daha ucuz atları** tutuyor.

> **Bu, K98-h "tavan"ının ZAMAN eksenindeki hâlidir.** K98-h'de kapsamı genişletmek isabeti
> artırıyor ama temettüyü yarıya düşürüyordu ("kalabalığa katılmak"). Burada aynı şey
> **beklemekle** yapıldı ve **aynı duvara** çarpıldı. Tavan bir kupon-şekli özelliği değil,
> **piyasa özelliği**: kalabalığa yaklaşmanın bedeli, yaklaşma biçiminden bağımsız.

## (e) KAPSAM — ön-kayıtlı eşik TUTMADI, dürüstçe kaydediliyor

İki fotoğrafta da bulunan ayak oranı **%78** (ön-kayıt %90 istiyordu) → **hiçbir config'e
tek tek hüküm verilmedi.** Ölçüt sonuca bakılıp değiştirilmedi.

Kapsamı sıfır olan 6 gün: 20-24 Tem (`kupon_ani` henüz yoktu, K97) ve **16 Ağu** (sessiz gün
kaybı, K107). Yani en büyük boşluklar **tarihsel/yapısal**, koşuya özgü değil.

**Eşleşmiş tasarım eksiklikten etkilenir mi? Hayır** — karşılaştırma aynı ayağın içinde;
bir ayak eksikse **her iki koldan birden** düşüyor. Eksiklik **farkı yanlılaştırmaz**,
yalnızca hangi ayaklar hakkında konuştuğumuzu daraltır (genellenebilirlik, iç geçerlilik değil).

Kayda geçen asimetri: ölçülebilen ayaklarda gerçek isabetimiz %56,4, **ölçülemeyenlerde %63,4**
(+7 puan). Yani ölçemediklerimiz **daha kolay** ayaklar — zamanlamanın etkisinin zaten küçük
olacağı yerler. Hüküm **ortalama zorluktaki** ayaklar için geçerlidir.

## (f) BEKLEYENLER #4 İÇİN NE DEMEK

1. **"Daha geç kur" fikrinin para tarafı ölçüldü ve olumsuz.** Bilgi geliyor (Z2 kesin),
   ama o bilgi **fiyata çoktan girmiş** durumda — tuttuğun at ucuzlamış oluyor.
2. **Aksiyona dönük versiyonda (Z1) hiçbir işaret yok.** Kuponu 25 dk geç kurmanın ölçülebilir
   faydası görülmedi; ne isabette ne parada.
3. **Canlı 15 dk kolu (K105) hakkında karar KULLANICININ.** Bu ölçüm kolun *beklentisini*
   düşürüyor ama kol farklı bir şeyi test ediyor (tüm kupon 30 vs 15 dk, ayak-ayak değil) ve
   kâğıt üzerinde Altılı başına 120 TL. K106'daki ilkeyi koruyorum: veri toplamaya başlamış
   bir kolu teoriyle kapatmam; **karar kullanıcınındır.**
4. **BEKLEYENLER #4'ün "5 dk verisi yok" ön koşulu ARTIK GEÇERSİZ ama "5 dk kupon" da
   ölçülemez** — (b)'deki yapısal sebep. Kolun sorusu ancak canlı kolla veya Z1'in
   büyümesiyle cevaplanır.

## (g) DOKUNULMAYANLAR

`kod/zamanlama_test.py` yeni ve salt-okunur; hiçbir dosyaya yazmaz. Canlı seçim/dağıtım/config
koduna dokunulmadı. Fiyat kaynağı K110 kuralına uyuyor: **resmî kapanış** (`defter.ganyan_kapanis`),
`oran_log` **kullanılmadı**.

---

**K112 — "KAMUYA DAHA ÇOK AĞIRLIK VERELİM Mİ?" ÖLÇÜLDÜ → HAYIR. Ayrıca uzak ayakta "kamu"nun
ne kadar HAM olduğu ilk kez sayıldı ve K92'nin λ'sı gerekçesine kavuştu.** 19 Ağu 2026.
Araç: `kod/kamu_test.py` (salt offline, hiçbir dosyaya yazmaz).

## (a) ÇIKIŞ NOKTASI — kullanıcının somut sorusu

19 Ağu ISTANBUL 2. Altılı'nın 1. ayağında kazanan AFRİKA ATEŞİ, kupon anında **kamuda 2.**
sıradaydı; bot2 onu **8.**'ye koydu, `orta` (2 at yazar) yazmadı, at kazandı, temettü
**272.186,93 TL**. Kullanıcı sordu: *"sistem kamuya yeterince ağırlık vermiyor olabilir mi?"*

**Mekanizma çözüldü.** O koşuda kamu bir tek atı ayırıyordu (#2, oran 2,45); **2.'den 8.'ye
kadar yedi at 8,70–10,80 bandında sıkışıktı** — yani kamu onları birbirinden neredeyse hiç
ayırmıyordu. bot1 ise net konuşuyordu: #8 sahanın **en iyisi** (1.), #11 sahanın **en kötüsü**
(12/12). Kamu ikisi arasında %24 fark görürken bot1 **7 kat** fark görüyordu.
**Kural:** bot1, kamunun kararlı olduğu yerde hiçbir şeyi oynatamaz (#2'ye dokunamadı);
kamunun kararsız olduğu yerde sıralamayı yeniden yazar. O koşuda tam bunu yaptı.

## (b) ÖLÇÜM A — UZAK AYAKTA "KAMU" GERÇEK AMA HAM

TJK, kupon anında uzak ayak için **gerçek bir piyasa** veriyor: para var, oranlar hareket
ediyor (`oran_log` 6. ayağı 195 dk kaladan itibaren izliyor). Dondurulmuş da değil, koşu-anı
verisi de değil. **Ama o piyasa ÖDEYEN piyasa değil.** Kupon anı sıralaması ile **resmî
kapanış** sıralaması (407 ayak):

| ayak | ort. uzaklık | Spearman ρ | **favori AYNI kaldı mı** |
|---|---|---|---|
| 1. | 28 dk | 0,758 | **%56** |
| 2. | 56 dk | 0,647 | %51 |
| 3. | 83 dk | 0,553 | %49 |
| 4. | 109 dk | 0,612 | %58 |
| 5. | 139 dk | 0,543 | %53 |
| **6.** | **163 dk** | **0,575** | **%40** |

**İki sonuç.** (1) 6. ayakta kupon anındaki favori, 10 koşunun 6'sında kapanışta favori
değil. (2) **1. ayakta bile** — postaya sadece 28 dk varken — favori **%44 ihtimalle
değişiyor.** Canlı örnek aynı Altılı'nın 6. ayağı: #2 ÖNDER kupon anında 5,70 ile favoriydi,
**>57'ye çöktü**; kapanışın favorisi #8 KRAKEN (2,95) o an **7. sıradaydı**.

> **K92 GEREKÇESİNE KAVUŞTU.** Uzak ayağın olasılığını λ=0,65 ile düzleştirmemiz gerektiğini
> K92'de **ölçmüştük ama nedenini bilmiyorduk**. Cevap bu: uzak ayakta kamu olasılıkları
> fazla kendinden emin, çünkü arkalarındaki piyasa henüz oluşmamış. λ o aşırı güveni kırıyor.
> Ölçülmüş bir düzeltmenin altında artık **ölçülmüş bir mekanizma** var.

## (c) ÖLÇÜM B — AĞIRLIĞI DEĞİŞTİRSEK NE OLURDU?

`bot2 ~ bot1^α · kamu^γ`. Ölçülen (**K110**, taze veriyle, **elle seçilmedi**): İngiliz
α=**0,19** γ=**0,98**. (K96 0,21/0,95 demişti; K110'da güncel veriyle yeniden ölçüldü.)
α=0 saf kamu demek. 1.495 (config × ayak) çiftinde **genişlik sabit**, değişen tek şey cetvel:

| α | | ayak isabeti | ganyan ROI | ort. kazanan oranı |
|---|---|---|---|---|
| 0,00 | **SAF KAMU** | %56,5 | −%29,9 | **4,90** |
| **0,19** | **BUGÜNKÜ** | **%57,9** | **−%28,9** | 4,84 |
| 0,35 | | %58,4 | −%30,1 | 4,72 |
| 0,50 | | %58,7 | −%31,6 | 4,60 |
| 1,00 | | %58,8 | −%33,6 | 4,46 |
| ∞ | SAF BOT1 | %57,1 | −%33,3 | 4,59 |

**ÖN-KAYITLI KARAR KIYASI (tarama değil — iki nokta):** saf kamu vs bugünkü.
- **İSABET:** yalnız-bugünkü **44**, yalnız-saf-kamu **22**, uyumsuz çift 66,
  McNemar **p=0,0092** → **FARK VAR, bugünkü daha iyi.**
- **PARA:** −%28,9 vs −%29,9, fark **+1,01 puan**, %95 GA **[−0,86, +2,95]** →
  **PARA FARKI KANITI YOK** (GA sıfırı içeriyor).

**HÜKÜM: kamuya daha fazla ağırlık VERİLMEZ.** Ön-kayıt "hem isabette hem parada anlamlı iyi
olmalı" diyordu; saf kamu **ikisinde de** iyi değil, isabette anlamlı **kötü**.

## (d) İKİ YENİ BULGU

**1. bot1'in katkısı ayak düzeyinde GERÇEK.** A0 (K106) "seçim katmanımız kalabalıktan
ölçülebilir biçimde farklı değil" demişti. Bu ölçüm daha temiz bir izolasyon yapıyor (aynı
ayak, aynı genişlik, **yalnız α değişiyor**) ve bot1'in isabete katkısını **p=0,022** ile
yakalıyor (**p=0,0092**). A0 ile çelişmiyor — A0 config'in kendi dağıtıcısı ve genişliğiyle bakıyordu, bu
ise cetveli tek başına izole ediyor.

**2. Ama katkı PARAYA DÖNMÜYOR.** bot1'in sesi arttıkça isabet yükseliyor, **kazanan atların
ortalama oranı düşüyor** (4,90 → 4,46). Daha çok tutturup daha ucuz tutturuyorsun.

> **TAVAN DÖRDÜNCÜ KEZ ÇIKTI.** K98-h: kapsam genişletmek. K108: ayak sayısını azaltmak.
> K111: daha geç kurmak. K112: bot1'in sesini kısmak. **Dördü de aynı sonucu veriyor** —
> isabet artar, ödeme düşer, net değişmez. Tavan bir kupon-şekli özelliği değil, **piyasa
> özelliğidir**: kalabalığa yaklaşmanın bedeli, ona nasıl yaklaştığından bağımsız.

## (e) DİSİPLİN NOTU — neden "en iyi α"yı seçmiyoruz

Taramada α=1,00 en yüksek isabeti (%58,8), α=0,19 en iyi ROI'yi (−%28,9) veriyor. **Hiçbiri
seçilmedi.** 10 değer denendiğinde birinin en iyi çıkması kaçınılmazdır; onu almak
K33/K52'nin yasakladığı hindsight'tır. Karar yalnızca **önceden belirlenmiş iki noktadan**
verildi. Ayrıca α=0,19 zaten **ölçülmüş** bir değer (K110); taramanın ROI optimumunun ona
denk düşmesi ayarın sağlamlığının küçük bir teyidi — **gerekçesi değil.**

**Tek olay hükmü kurmaz da kayda geçer:** AFRİKA ATEŞİ vakası, bot1'in yanıldığı **22
olaydan biriydi**; 44 olayda bot1 sayesinde tutturmuşuz. Tek olaydan gidilseydi sistem
yanlış yöne çevrilecekti. Bu, "ölçmeden konuşma" ilkesinin somut faydasıdır.

## (f) DOKUNULMAYANLAR

`kod/kamu_test.py` yeni ve salt-okunur. **Hiçbir ağırlık, config, dağıtıcı DEĞİŞTİRİLMEDİ.**
Kullanıcı zaten "sadece analiz, işlem yapma" demişti. Fiyat kaynağı K110 kuralına uyuyor:
resmî kapanış (`defter.ganyan_kapanis`), `oran_log` kullanılmadı.

**K113 — 5/6'DA KALAN 112 KUPON TARANDI: "kurtarma bedeli" medyan 2.205 TL, ama aynı sonucu
ÖNCEDEN almak 19.479 TL (9 kat). Hiçbir derinlik kârlı değil.**
Kullanıcı sordu (24 Ağu): 24.08 Bursa 2. Altılı yüksek ödüllüydü ve `acgozlu900_15` 5'te kaldı;
tüm kuponlar taransın, 5'te kalanların Altılı'yı tutturması için bedel ne olmalıydı.
- **KAPSAM:** 11 aktif config, **643 tamamlanmış kupon, 110 Altılı**. İsabet dağılımı
  {0:3, 1:36, 2:114, 3:188, 4:180, 5:112, 6:10} → **10 tane 6/6'ya karşılık 112 tane 5/6**
  (5'te kalmak tutturmaktan 11 kat sık).
- **SORULAN VAKA (24.08 BURSA-2, temettü 365.633 TL):** `acgozlu900_15` 3. ayakta yattı, o ayağa
  **tek at** yazmıştı (banker bayrağı YOK — bütçe artığı). Kazanan #4, kupon anı cetvelinde
  **4. sırada**, saha 10. Olan 900 kombo = 1.125 TL → gereken 3.600 kombo = **4.500 TL**.
- **112 VAKANIN TAMAMI (kupon anı cetveliyle, `altili_kupon_ani.csv`):**
  kaçan ayakta kazananın sırası → medyan **5.**, ortalama 5,3; dağılım
  {1:2, 2:17, 3:14, 4:13, 5:15, 6:17, 7:13, 8:10, 9:4, 10:2, 12:5}. O ayaklara yazdığımız
  medyan **2 at** → tipik olarak **2x derinlik** gerekiyordu.

  | | medyan | ortalama | min | max |
  |---|---|---|---|---|
  | olan bedel | 1.080 TL | 1.026 TL | 20 TL | 2.250 TL |
  | **gereken bedel** | **2.205 TL** | **3.005 TL** | 80 TL | 12.600 TL |

  Yüzdelikler: %25→1.328 · %50→2.205 · %75→3.679 · %90→6.648 · %95→8.784 TL.
  Config medyanları: `orta` 212 · `genis` 456 · `genis900` 1.519 · `bot1_900` 2.250 ·
  `acgozlu900` 2.430 · `acgozlu_v2` 3.370 · `bot1_1800` 4.865 TL.
- **ALDATICI SAYI (kayda geçsin ki bir daha yanlış okunmasın):** 112 vakanın **%84'ünde**
  gereken bedel temettüden düşüktü; hepsi kurtarılsa 336.521 TL verip 4.201.252 TL alınırdı
  (**+3,86 M**). **BU ULAŞILAMAZ** — kaçan ayak ancak yarıştan SONRA bilinir; o kuponlarda
  diğer beş ayak zaten tutmuştu ve o tutma satın alınamaz.
- **İLERİYE BAKAN GERÇEK HESAP** (75 Altılı, kupon anı cetveli tam kurulabilen; tüm ayaklar
  eşit derinlik):

  | derinlik | tutan | ort.kombo | bedel | ödül | ROI |
  |---|---|---|---|---|---|
  | 3 | 2/75 | 729 | 68.344 | 99.372 | +%45,4 |
  | 4 | 5/75 | 4.096 | 384.000 | 123.332 | −%67,9 |
  | **5** | 15/75 | 15.583 | 1.460.938 | 750.687 | **−%48,6** |
  | 6 | 22/75 | 44.531 | 4.174.740 | 2.513.340 | −%39,8 |
  | 8 | 55/75 | 194.292 | 18.214.880 | 11.634.824 | −%36,1 |
  | 10 | 70/75 | 447.181 | 41.923.235 | 13.462.479 | −%67,9 |

  Medyan gereken derinlik 5'ti; onu **önceden** almak Altılı başına **19.479 TL** =
  geriye dönük 2.205 TL'nin **9 KATI**, ve 75 Altılı boyunca −%48,6.
  D=3'teki +%45,4 **2/75'ten** geliyor → K83'teki tuzağın aynısı, sonuç değil gürültü.
- **YAPISAL ENGEL:** gereken sıra dağılımı kuyruklu (medyan 5, kuyruk 12). "Derinlik N alırsam
  kapatırım" diyebileceğin N yok; maliyet 6. kuvvetle, kapsama doğrusala yakın artıyor.
- **SÜRDÜRÜLEBİLİRLİK OKUMASI (kullanıcının çerçevesi):** 5/6 bir "az kaldı" sinyali DEĞİL,
  "beş ayakta şans güldü" demek. K91 aynı sonuca başka yoldan varmıştı (100bin+ ödeyen 77 büyük
  5/6'dan çift bütçeyle yalnız 3'ü dönüşmüştü); bu tarama onu 112 vakada doğruluyor.
- Canlı sistem DEĞİŞMEDİ.

**K114 — 5/6'LARIN ANATOMİSİ: yakan şey BANKER DEĞİL, "banker olmadığı halde tek kalan"
ayaklar. Banker bayrağı %52,1 tutturuyor, bütçe artığı tek-at %30,4.
AYRICA: 31 Tem öncesi geri kurulmuş kupon-anı kayıtları GÜVENİLMEZ.**
Kullanıcı sordu: 5/6'ların kaçı banker ayaktan yattı, kaçında yarış anında 2. seçilen at kazandı.
- **YATAN AYAĞIN TİPİ (112 kupon):**

  | tip | kupon | **farklı yarış** |
  |---|---|---|
  | tek at yazılmış | 45 (%40) | **29** |
  | — gerçek banker (bot2 ≥ BANKER_ESIK) | 7 | **3** |
  | — bütçe artığı (bayrak yok) | 38 | **26** |
  | 2+ at yazılmış | 67 (%60) | — |

  **7 "banker yatışı" aslında 3 ayrı yarıştır** (08.07 İST-2 ayak4 · 18.08 ANK-1 ayak3 ·
  18.08 ANK-2 ayak1); aynı yarışı birden çok config oynadığı için tabloda çoğalıyor.
  → "Banker bizi yakıyor" tezi bu veriyle KURULAMAZ.
- **KAZANAN YARIŞ ANINDA 2. Mİ? — taban oranla birlikte okunmalı.** Defter'de 663 koşuda
  kazananın sistem sırası: 1.:%33 · **2.:%20** · 3.:%14 · 4.:%11 · 5.:%9 · 6.:%6.
  - tek-at ayakları (TEKRARSIZ, 24 yarış): **7 = %29** vs taban %20 → **Fisher p=0,299**,
    şanstan ayırt EDİLEMİYOR. Dağılım {1:1, 2:7, 3:6, 4:4, 5:1, 6:2, 7:2, 11:1}.
  - gerçek banker: **2/3** — n=3, HÜKÜM ÇIKMAZ (açıkça yazılıyor çünkü tablo ikna edici
    görünüyor ve değil).
  - kupon anı cetveliyle (31 Tem sonrası güvenilir 25 vaka): 6 = %24, yine tabana yakın.
- **ASIL BULGU — tek-at ayakların TAM sicili (yatan+tutan, 546 ayak-kupon):**

  | | ayak-kupon | farklı yarış | isabet |
  |---|---|---|---|
  | gerçek banker (bayrak=1) | 96 | 24 | **%52,1** |
  | bütçe artığı (bayrak=0) | 450 | 272 | **%30,4** |
  | çok-atlı ayak | 3312 | 651 | %59,8 |

  Fisher p=0,0001. **Banker bayrağı gerçek bilgi taşıyor** (taban %33 iken tek atla %52,1);
  bütçe artığı tek-atlar tabanın bile ALTINDA. Sorun mekanizma değil, K88'in sonucu:
  genişlik bütçenin 6. kökünden geliyor, model güveninden değil → açgözlü parası yetmediği
  için bir ayağı tek bırakıyor ve o ayak %30 tutuyor.
- **VERİ KALİTESİ BULGUSU (tesadüfen değil, çelişki kovalanarak bulundu):**
  `altili_kupon_ani.csv`'nin geri kurulmuş kayıtları **31 Tem 2026 ÖNCESİNDE GÜVENİLMEZ**:
  beklenen dk_kala'ya göre medyan sapma **45 dk**, %41'i **>60 dk**. 31 Tem SONRASI sapma
  **1 dk** (canlı kayıtlar da 1 dk). Sebep K76: o tarihten önce `oran_log` uzak ayakları hiç
  kaydetmiyordu → "kupon anına en yakın anlık görüntü" saatler sonrasından geliyor.
  **KANIT:** 28.07 KOCAELİ 2. Altılı ayak6 — geri kurulan kayıt sırayı `4 > 9 > 12 > 7` diyor;
  oysa kuponların KENDİSİ `9 > 7 > 4` diyor (açgözlü tek #9, dar {7,9}, orta {4,7,9}).
  Kuponlar doğrudan kanıt, geri kurma tahmindir → o dönemin K sütunu YANLIŞ.
  **KURAL: K sütunu kullanan her analiz tarih >= 2026-07-31 filtresi uygulamalı.**
  Etiket ("geri kurulan") tek başına yetmiyor; tarih eşiği de gerekiyor.
  Bu, K79'un "son ayakta 8. atı tek yazmış" anlatısının neden yanıltıcı olduğunun da
  ikinci bağımsız teyidi (K97 zaten uyarmıştı).

**K115 — "BANKER HAK EDİLSİN" (acgozlu_v3) BACKTEST EDİLDİ → KRİTER GEÇİLEMEDİ, CANLIYA
ALINMADI. Mekanizma çalışıyor ama yalnızca açgözlünün KENDİ kusurunu kapatıyor; kapsamın
zaten olduğu yerin ötesine geçmiyor.** 24 Ağu 2026.
Kullanıcı K114'ten sonra "deneyelim, bir engel var mı" dedi. Engeller söylendi (tek-değişken
ilkesi: `acgozlu_v2` en yeni canlı deney, ikizi bile açılmamıştı; 25 Eyl karar noktası;
K100'deki config kalabalığı) — **offline ölçüme engel yok** denip ölçüldü.
- **TASARIM ÖNCEDEN SABİT:** `kupon_kur_acgozlu_v3(ayak, max_kombo, BANKER_ESIK)` —
  bir ayak ancak `p_tepe >= BANKER_ESIK` ise 1 atta başlayabilir, geçemezse **taban 2**;
  sonra aynı açgözlü dağıtım. **Yeni sabit YOK** (BANKER_ESIK zaten kapsam ailesinde kullanılıyor).
  Varyant/parametre taraması YAPILMADI.
- **KARAR KRİTERİ (sonuç görülmeden koda yazıldı):** v3 önerilir ⟺ **@900'de hem ayak isabeti
  hem 6/6 sayısı `acgozlu900`'den düşük DEĞİL.**
- **SONUÇ (1526 OOS olay, birim 1,25 TL, sadece 6/6 öder):**

  | bütçe | dağıtım | ayak isabet | 6/6 | tek-at hak/haksız | ROI | ort.temettü |
  |---|---|---|---|---|---|---|
  | **900** | açgözlü | **%74,2** | **235** | 87 / **1254** | −63,4 | 2.561 |
  | **900** | **v3** | %73,1 | 227 | 88 / **0** | −63,6 | 2.616 |
  | 900 | kapsam | %70,3 | 192 | 88 / 0 | **−52,5** | 3.615 |
  | 96 | açgözlü | %61,7 | 69 | 88 / **2759** | −68,1 | 831 |
  | 96 | **v3** | %59,2 | 78 | 88 / **0** | **−41,5** | 1.373 |
  | 96 | kapsam | %58,4 | 66 | 88 / 0 | **−39,4** | 1.656 |

  **@900 KRİTER: ayak isabeti KALDI, 6/6 KALDI → GEÇİLEMEDİ, canlıya ALINMAZ.**
  Eşli ayak kıyası @900: yalnız-v3 250, yalnız-açgözlü 353, p=0,0000 (v3 anlamlı KÖTÜ).
- **MEKANİZMA ÇALIŞTI (teşhis sütunu):** v3 hak edilmemiş tek-at ayaklarını **tamamen** sıfırladı
  (@900 1254→0, @96 2759→0), gerçek bankerlere dokunmadı (87-88 sabit). Yani kural amaçladığı
  şeyi yapıyor; işe yaramaması uygulama hatası değil.
- **POST-HOC BULGU (kriter DEĞİL, hipotez): sorun BÜTÇEYE ÖZGÜ.** Eşli bootstrap (4000):
  | bütçe | ROI farkı (v3 − açgözlü) | %95 GA | 6/6 farkı |
  |---|---|---|---|
  | 96 | **+26,4 puan** | **[+9,8 , +45,2] ANLAMLI** | +9 [−7,+25] (sıfırı içerir) |
  | 288 | −2,3 | [−14,1 , +8,7] | −2 (sıfırı içerir) |
  | 900 | −0,2 | [−9,2 , +9,4] | −8 (sıfırı içerir) |
  Hak edilmemiş tek-at, ayakların @96'da **%30'u**, @900'de yalnız **%14'ü** → sıkışık bütçede
  ciddi bir kusur, bol bütçede önemsiz. K88 ile birebir tutarlı (genişlik = bütçenin 6. kökü).
- **KAZANÇ İSABETTEN DEĞİL TEMETTÜDEN GELİYOR:** @96'da 6/6 farkı anlamsız (+9, GA sıfırı
  içeriyor) ama ortalama temettü **831 → 1.373** (+%65). Sebep K65'te zaten yazılıydı: açgözlünün
  tek attığı ayak neredeyse her zaman **kamu favorisi**dir → kalabalık havuz → düşük temettü.
  İkinci atı zorunlu kılmak bunu kırıyor.
- **AMA YENİ ZEMİN KAZANDIRMIYOR (belirleyici nokta):** @96'da doğru kıyas v3 ile açgözlü değil,
  **v3 ile kapsam**tır — çünkü o bütçede canlıda zaten kapsam koşuyor (`orta`).
  kapsam −39,4% vs v3 −41,5% → **v3 kapsamı GEÇMİYOR.** v3'ün @96 "zaferi", açgözlünün kendi
  kendine açtığı çukuru kapatmaktan ibaret; kapsamın zaten durduğu yere geliyor, ötesine değil.
- **KARAR: canlı sistem DEĞİŞMEDİ.** Hiçbir config eklenmedi/çıkarılmadı, hiçbir eşik oynatılmadı.
  `kupon_kur_acgozlu_v3` kodda duruyor (salt backtest; canlıda ÇAĞRILMIYOR), `kod/altili_v3_test.py`
  offline. BEKLEYENLER #9'un ÜÇÜNCÜ adayı KAPANDI.
- **GERİYE KALAN AÇIK ADAY:** #9'un dördüncü adayı `saha900` (genişliği saha büyüklüğüne göre
  dağıt) hâlâ denenmedi. K88'de ölçülen dayanağı duruyor: saha 4-7'den 12+'ya çıkarken kapsam
  ailesi at sayısını değiştirmiyor (kor. −0,15..+0,17) ama isabet %65,4 → %36,4 düşüyor.
  **Denenirse tek-değişken ilkesi gereği v3 gibi TEK BAŞINA ve önceden bağlanmış kriterle.**

**K116 — SAHA-ORANTILI genişlik (BEKLEYENLER #9, dördüncü aday) ÖLÇÜLDÜ → KRİTER GEÇİLEMEDİ,
üstelik ANLAMLI KÖTÜ. K88'in gözlemi doğruydu, önerilen çare yanlış. BEKLEYENLER #9 KAPANIYOR.**
24 Ağu 2026, kullanıcı "yap" dedi (K115'in hemen ardından).
- **TASARIM ÖNCEDEN SABİT:** `kupon_kur_saha(ayak, max_kombo)` — bütçe dolana dek **kapsama
  oranı (k_i/F_i) en düşük** ayağa bir at eklenir. Seçim sırası değişmez (puan-azalan ilk k_i);
  tek değişen **genişliğin dağılımı**. Yeni sabit/parametre YOK, tarama YOK.
  **Hedef doğru seçildi:** K88'de sahayı fiyatlamayan **kapsam** ailesiydi (açgözlü zaten kısmen
  tepki veriyor) → varyant kapsam üzerine kuruldu, kıyas da kapsam ile yapıldı.
- **KARAR KRİTERİ (sonuç görülmeden yazıldı):** @900'de hem ayak isabeti hem 6/6 sayısı
  **KAPSAM@900'den** (yerini alacağı `genis900`) düşük DEĞİL.
- **ÖNCEDEN YAZILAN BEKLENTİ (test dosyasında, sonuçtan önce):** *"saha, olasılık dağılımının
  yayvanlığının KABA vekilidir; gerçek dağılım zaten elimizde. Açgözlüyü geçmesi BEKLENMİYOR."*
  → **Bu beklenti doğrulandı, hatta fazlasıyla: kapsamı bile geçemedi.**
- **SONUÇ @900 (1526 OOS olay):**

  | dağıtım | ort.kombo | ayak isabet | 6/6 | küçük sahaya at | büyük sahaya at | ROI | ort.temettü |
  |---|---|---|---|---|---|---|---|
  | **kapsam** | 765 | **%70,3** | **192** | 2,82 | 3,22 | **−52,5** | 3.615 |
  | **saha** | 834 | %69,4 | 174 | **2,34** | **4,00** | −64,3 | 3.265 |
  | açgözlü | 861 | %74,2 | 235 | 2,84 | 4,57 | −63,4 | 2.561 |

  **KRİTER: ayak isabeti KALDI, 6/6 KALDI → GEÇİLEMEDİ.**
  saha vs kapsam eşli: ROI farkı **−11,8 puan [−24,1 , −0,6] ANLAMLI**;
  6/6 farkı **−18 [−35 , −2] ANLAMLI**; eşli ayak p=0,0002.
- **MEKANİZMA ÇALIŞTI (teşhis sütunları kanıtı):** saha genişliği gerçekten kaydırdı —
  küçük sahaya 2,82→**2,34**, büyük sahaya 3,22→**4,00**. Yani kural amaçladığını yaptı;
  başarısızlık uygulama değil, **fikrin kendisi**.
- **NEDEN İŞE YARAMADI (ders):**
  1. Saha büyüklüğü, olasılık dağılımının yayvanlığının **kaba vekili**. 14 atlık bir koşuda
     ezici bir favori olabilir; saha bunu göremez, olasılık vektörü görür. Açgözlü aynı yönde
     genişliyor (2,84 → 4,57) ama **gerçek bilgiyle** → 235 6/6, saha 174.
  2. **Küçük sahadan at almak pahalıya patladı.** Orada zaten %65 isabetteydik; 2,82'den 2,34'e
     inmek gerçek isabet kaybettirdi. "Zincir en zayıf halkasıyla belirlenir" doğru, ama
     **güçlü halkayı zayıflatarak zayıf halka güçlendirilemez** — küçük sahadaki marjinal at,
     büyük sahadaki marjinal attan hâlâ daha çok satın alıyormuş.
- **K88'İN DURUMU:** gözlem AYAKTA (saha 4-7 → 12+ giderken kapsam ailesi at sayısını
  değiştirmiyor, isabet %65,4 → %36,4 düşüyor). Çürüyen şey **gözlem değil, önerilen çare**.
- **KARAR: canlı sistem DEĞİŞMEDİ.** `kupon_kur_saha` kodda ama canlıda ÇAĞRILMIYOR;
  `kod/altili_saha_test.py` offline.

**>>> BEKLEYENLER #9 KAPANDI (24 Ağu 2026). Dört adayın hepsi sonuçlandı: <<<**
| aday | sonuç |
|---|---|
| 1. "en az 2 at" kaba kuralı | kullanıcı REDDETTİ (31 Tem) — semptomu bastırır |
| 2. λ kalibrasyonu | ÖLÇÜLDÜ, GEÇTİ → `acgozlu_v2` canlıda (K92) |
| 3. `acgozlu_v3` "banker hak edilsin" | ÖLÇÜLDÜ, KALDI (K115) |
| 4. `saha900` saha-orantılı | ÖLÇÜLDÜ, ANLAMLI KÖTÜ (K116) |

**ÜST DÜZEY DERS (üç ardışık dağıtıcı reddi: K90 birleşim · K115 v3 · K116 saha):**
Aynı bütçeyi yeniden dağıtmak kazandırmıyor. Dördünde de mekanizma amaçladığını yaptı ve
dördünde de sonuç ya nötr ya kötü çıktı. Olasılık modeli elindeki bilgiyi zaten çıkarıyor;
o bilgiyi **yeniden düzenlemek** yeni bilgi üretmiyor. Sürdürülebilir kenar arayışı için bu
bir yön kapanışıdır: **dağıtıcı kolu tükendi.** Kalan adresler dağıtımda değil, BİLGİDE veya
ÜRÜNDE: yeni ürün (7'li, K85) ve devir anları (K84/K85) — ikisi de henüz ölçülmedi.

**K117 — SON İKİ ADRES ÖLÇÜLDÜ: 7'Lİ GANYAN ve DEVİR. İKİSİ DE KRİTERİ GEÇEMEDİ.
Devir avantajı GERÇEK ama ULAŞILAMIYOR.** 24 Ağu 2026. Kullanıcı "o ikisini ölçelim" dedi.
- **ÖNCE VERİ ÜRETİLDİ:** `kod/yedili_tablo.py` → `veri/yedili_tam.csv` (YENİ dosya; mevcut
  hiçbir dosya değiştirilmedi). Ham arşivden **395 olay** (30 Oca – 23 Ağu 2026).
  Ayak eşlemesi uydurulmadı: program feed'i *"7'Lİ GANYAN bu koşudan başlar"* diyor.
  **ÇAPRAZ DOĞRULAMA %100:** 385 olayın hepsinde 7'linin son 6 ayağı bilinen bir Altılı'yla
  BİREBİR örtüşüyor → eşleme doğru.
  Tablo: 272 ödeme / **123 devir (%31)**; temettü medyanı **70.807 TL** (Altılı'da 5.589),
  devir medyanı 495.191 TL, en büyük devir 4,98 M.
- **ADİL KIYAS KURULDU — EŞİT PARA, eşit kombo DEĞİL.** Birim: Altılı 1,25 TL, 7'li 2,00 TL
  (K86). 900 kombo Altılı = 1.125 TL → aynı parayla 7'li 562 kombo. Eşit-kombo kıyası 7'liye
  haksız avantaj verirdi. **En güçlü yan:** 7'linin son 6 ayağı zaten bir Altılı → aynı kart,
  aynı koşular, aynı model ile **eşli** "6 mı 7 mi" sorusu.
- **KRİTER A (önceden yazıldı): 7'li kolu ilerletmeye değer ⟺ eşit parada ROI'si aynı
  kartların Altılı ROI'sinden ANLAMLI iyi.** Sonuç (277 olay, EXCL dışı):

  | bütçe/olay | Altılı (6) tutan / ROI | 7'li (7) tutan / ROI | eşli fark %95 GA |
  |---|---|---|---|
  | 1.125 TL | **32** / −24,5% | **12** / −65,8% | −40,7 [−104,5 , +13,6] |
  | 2.250 TL | 43 / −47,5% | 16 / −71,6% | −24,7 [−53,6 , +4,0] |
  | 360 TL | 14 / −47,1% | 5 / −76,8% | −28,4 [−77,4 , +5,9] |

  **GEÇİLEMEDİ.** Üç bütçede de nokta tahmini 25-40 puan KÖTÜ; GA'lar geniş (isabet az) ama
  kriter "anlamlı İYİ" istiyordu, yön hiçbirinde lehte değil.
  **Mekanizma:** 7. ayak isabeti üçte bire düşürüyor (32→12), temettünün 12,7 kat büyük olması
  telafi etmiyor — aynı parayı 7 ayağa bölmek zorundasın. K85'teki "yeni ürün, kalabalık
  kalibre olmamış" umudu, 7. ayağın yapısal maliyetini aşamıyor. Test dosyasındaki
  önceden-yazılmış beklenti ("(A)'nın geçmesi BEKLENMİYOR") doğrulandı.
- **KRİTER B (önceden yazıldı): "devir sonrası oyna" değer ⟺ devirden hemen sonraki olayların
  ROI'si normalden ANLAMLI iyi.** Sonuç: @1.125 TL devir-sonrası −97,9% (73 olayda **1** isabet)
  vs normal −53,4% → fark −41,8 [−98,3 , −10,8]; @2.250 TL +16,1 [−34,2 , +104,4] sıfırı içeriyor.
  **GEÇİLEMEDİ.** İki bütçe zıt yön gösteriyor → isabet sayısı çok az, gürültü.
- **AMA DEVİR AVANTAJI GERÇEK (ölçüldü):** devir-sonrası olayların temettü medyanı
  **96.858 TL**, normal olaylarınki **70.802 TL** → **+%37**. Yani devreden para gerçekten
  bir sonraki oyuna ekleniyor (K86'daki resmî kuralla tutarlı) ve havuz şişiyor.
  **ULAŞILAMAMASININ SEBEBİ:** bizim kısıtımız ödülün büyüklüğü değil, **isabet**. Havuz %37
  şişse de 7 ayağı tutturamıyorsak fark etmiyor. Devir, ödeme tarafını iyileştiriyor; bizim
  darboğazımız giriş tarafında.
- **DÜRÜSTLÜK NOTU (örneklem):** bu kesitte Altılı −24,5% görünüyor; bu sistemin GERÇEK Altılı
  sicili DEĞİL (263 olay, yalnız 2026 ve yalnız 7'li koşulan kartlar; birkaç büyük isabet
  taşıyor). Altılı'nın geniş OOS ölçümü −52,5% (K116). Buradaki Altılı sütunu yalnızca
  **eşli kıyas referansı** olarak okunmalı.
- **KARAR: canlı sistem DEĞİŞMEDİ.** Hiçbir yeni ürün/config açılmadı. `yedili_tam.csv` ve
  iki betik offline duruyor; ileride 7'li verisi büyürse tekrar koşulabilir.

**>>> BUNUN ANLAMI: K116'da kapanan DAĞITICI kolundan sonra, BİLGİ/ÜRÜN kolu da kapandı. <<<**
Projenin ürettiği bütün kenar hipotezleri artık ölçüldü:
| yön | sonuç |
|---|---|
| model/ağırlık (bot1, harman, kamu ağırlığı) | K67 · K96 · K112 — kenar yok |
| dağıtıcı (birleşim · v3 · saha · λ) | K90 · K115 · K116 — yalnız λ geçti, o da 900'e özgü |
| bütçe (900↔1800, derinlik taraması) | K91 · K113 — hiçbir derinlik kârlı değil |
| zamanlama (30 vs 15 dk) | K111 — daha çok tutturuyor, daha az ödüyor |
| başka ürün (4'lü/5'li · 7'li) | K108 · K117 — ikisi de reddedildi |
| yapısal fırsat (devir) | K117 — gerçek ama ulaşılamıyor |
**Açık kalan tek şey ölçüm değil, KARAR: 25 Eylül (BEKLEYENLER ZAMANLI #4).** O tarihe kadar
`acgozlu_v2`'nin ileri ölçümü birikmeye devam ediyor.

**K117 EK — "7'li yapmayacak mıyız?" sorusunun KESİN cevabı: hayır, ve gerekçe istatistik değil
ARİTMETİK. 7'linin büyük temettüsü, TUTTURAMADIĞIMIZ olaylarda yaşıyor.**
K117'de kriter geçilemedi ama GA'lar genişti ("belki örneklem küçüktür" itirazı açıktı).
Kullanıcı sorunca kondisyonel temettü ölçüldü — itiraz kapandı.
- **ÖLÇÜM (bütçe 1.125 TL/olay, aynı kartlar):**

  | | TÜM olayların temettü medyanı | BİZİM TUTTUKLARIMIZIN medyanı | oran |
  |---|---|---|---|
  | Altılı (6) | 29.790 TL | **2.048 TL** | %7 |
  | 7'li (7) | **75.513 TL** | **4.096 TL** | **%5** |

  Yakaladığımız olayların ORTALAMA temettüsü: Altılı **5.859 TL**, 7'li **6.462 TL** —
  neredeyse AYNI.
- **SONUÇ:** 7'linin "12,7 kat büyük temettü" başlığı ürün için doğru, **bizim için değil.**
  Biz her iki üründe de yalnızca ucuz kuyruğa erişiyoruz — favorilerin kazandığı, herkesin
  bildiği, havuzun bölündüğü olaylar (K65 mekanizması). 7. ayak eklemek bize daha büyük
  ödüllere erişim VERMİYOR; sadece daha çok olaydan bizi ELİYOR.
- **ÜÇ ETKİ ÜST ÜSTE:** birim %60 pahalı (2,00 vs 1,25) · isabet 2,7 kat az (32→12) ·
  tuttuğumuzda ödül aynı (5.859 → 6.462). Bu bir örneklem sorunu değil, çarpım.
- **KARAR: 7'li kolu AÇILMIYOR** — ne canlı config, ne kâğıt gözlem akışı.
  Gerekçe: bu sefer mekanizma anlaşıldı, "belki daha çok veriyle döner" durumu yok.
  `veri/yedili_tam.csv` ve iki betik duruyor; ürün olgunlaşır veya soru değişirse zemin hazır.
- **FİKRİ DEĞİŞTİRECEK ŞEY (önceden yazılıyor):** 7'liyi tekrar açmak için bizim tuttuğumuz
  olayların temettüsünün Altılı'dakinden ANLAMLI yüksek çıkması gerekir — yani ucuz kuyruk
  sorununun çözülmesi. Bugün oran %5 ile %7; yön 7'li ALEYHİNE.

**K118 — PORTFÖY GÖZDEN GEÇİRİLDİ: tek emeklilik adayı `bot1_1800`. Ayrıca K90'ın açgözlü
emeklilik kriteri ARTIK HİÇ DOLAMAZ (kusur, kayda geçiyor).** 24 Ağu 2026, kullanıcı sordu:
"bütün kupon türlerini incele, artık yapmayalım dediğin var mı".
- **ÖNCE BİR HESAP HATASI YAKALANDI:** ilk taramada "benzersiz katkı" ve K90 kriteri
  `dropna(how="any")` ile hesaplanmıştı → hiçbir ayakta 11 config'in hepsi birden olmadığı için
  **0 satır** kaldı, kriter 0/0 üzerinden "sağlanıyor" göründü. Düzeltildi: her ayakta
  **o an var olan** config'ler arasında hesaplanıyor.
- **FİİLİ DURUM:** KONFIG'de 11 config var ama **dördü 10 Ağu'da durmuş** (K100 emeklileri:
  dar, genis, genis900, ayrisma900). Koşan **7** config:

  | config | kupon | 6/6 | 5/6 | ayak% | net | benzersiz ayak |
  |---|---|---|---|---|---|---|
  | orta | 110 | 1 | 8 | %46,7 | +5.383 | 5 / 660 |
  | orta_15 | 28 | 0 | 3 | %52,4 | −3.210 | 0 / 168 |
  | acgozlu900 | 92 | 3 | 23 | %64,5 | −65.391 | 13 / 552 |
  | acgozlu900_15 | 27 | 1 | 13 | %71,6 | −14.742 | 0 / 162 |
  | **bot1_900** | 80 | 3 | 17 | %62,1 | **−2.183** | **33 / 480** |
  | bot1_1800 | 44 | 1 | 12 | %65,9 | −61.749 | **4 / 264** |
  | acgozlu_v2 | 54 | 0 | 16 | %65,4 | −58.260 | 5 / 324 |
- **K90 KRİTERİ ÇALIŞTIRILDI → "acgozlu900 KALIR".** Üç şartın üçü de tutmuyor: eşleşmiş kupon
  36 (<40) · açgözlünün benzersiz katkısı 1 (≠0) · eşli skor 4/6 (iki yönlü).
  **AMA KRİTER ARTIK ÖLÜ:** ayrisma900 10 Ağu'da durdu → 40 eşleşmiş kupon eşiği **hiçbir zaman
  dolmayacak.** Kriter yazıldığında ayrışmanın duracağı bilinmiyordu. **Kayda geçiyor ki
  ileride "kriter bekliyor" sanılmasın; açgözlünün rolü artık ayrışmanın kontrolü DEĞİL,
  `acgozlu_v2`'nin kontrolüdür (K92) ve o rol 25 Eylül'e kadar açıktır.**
- **TEK EMEKLİLİK ADAYI: `bot1_1800`.** Eşleşmiş kıyas (44 Altılı, ikisi de kurulmuş):

  | | 6/6 | 5/6 | ayak% | bedel | ödül | ROI |
  |---|---|---|---|---|---|---|
  | bot1_900 | 1 | 7 | %61,0 | 47.591 | **33.451** | −29,7% |
  | bot1_1800 | 1 | 12 | %65,9 | **95.200** | **33.451** | −64,9% |

  **Getiri BİREBİR AYNI** (ikisi de aynı tek 6/6'yı tutturdu); 1800 tam iki katı ödeyip
  tıpatıp aynı parayı geri aldı. Ayak isabeti anlamlı daha iyi (yalnız-1800 14, yalnız-900 1,
  **p=0,0010**) — yani ek bütçe gerçekten ayak yakalıyor, ama 44 Altılı'da **hiçbirini 6/6'ya
  çeviremedi**; onun yerine 5/6 sayısını 7'den 12'ye çıkardı. K91'in backtest bulgusunun
  (bot1'in ikinci 900'ünün marjinal ROI'si −%40) canlı karşılığı.
  **Sorusu iki bağımsız ölçümle cevaplandı; açık sorusu kalmadı.** Portföye benzersiz katkısı
  da en düşük (4/264, bot1_900'de 33/480).
- **DİĞER ALTISI KALMALI — hepsinin AÇIK ve DOLMAMIŞ bir tetiği var:** `orta` (temel + zamanlama
  kontrolü) · `orta_15` ve `acgozlu900_15` (zamanlama kolu, tetik ~60 kupon, şu an 28/27) ·
  `acgozlu900` (v2'nin kontrolü) · `bot1_900` (bot1 kolu, 33 benzersiz ayak, portföyün tek
  gerçek çeşitlendiricisi) · `acgozlu_v2` (en yeni deney, 25 Eylül'e bağlı).
- **KARAR KULLANICIYA BIRAKILDI; canlı sistem BU ADIMDA DEĞİŞMEDİ.**

**K119 — ALTILI SAYFASI SADELEŞTİRİLDİ (kullanıcı istegi, örnek onaylandıktan sonra
uygulandı). `bot1_1800` EMEKLİ EDİLMEDİ.** 24 Ağu 2026.
- **Önce ÖRNEK üretildi, canlıya sonra dokunuldu.** Kullanıcı "değişiklik yapmadan önce örnek
  sayfa göster" dedi → `kod/altili_sayfa_ornek.py` ayrı bir dosyaya yazdı
  (`raporlar/altili_ORNEK.html`), `html_yaz` hiç değişmedi. Onay gelince değişiklikler taşındı,
  örnek üretici ve çıktısı SİLİNDİ.
- **BEŞ DEĞİŞİKLİK:**
  1. **Üst bilgi bloğu (`class=not`) komple kaldırıldı.** İçerdiği her şey KARARLAR'da duruyor
     (K48/K53 kâğıt uyarısı · K52 backtest · K78 tür listesi · K97 iki cetvel açıklaması);
     her gün tekrar okunacak bilgi değildi ve tabloyu aşağı itiyordu. Yerine tek satır
     güncelleme damgası.
  2. **TOPLAM DURUM yeniden sıralandı:** aktifler önce (ACGOZLU_V2 artık ACGOZLU900_15'in
     hemen ardında), **emekliler en sonda**. Yeni yardımcı `_gosterim_sirasi()`.
     **KONFIG'in kendi sırası DEĞİŞMEDİ** — kupon kurma sırası, referans config seçimi ve
     geçmiş sicil ona bağlı; bu yalnızca RAPOR sırasıdır.
  3. **Uyarılar kaldırıldı:** "[DIKKAT: ödülün %X'i TEK biletten]" (K106) ve "Bu toplam bir
     PORTFÖY TAVSİYESİ DEĞİLDİR" notu. Gerekçe kullanıcının: *"kaç kupon kaç tutan verisi var
     nasıl olsa"* — yanındaki `(N kupon, M tam isabet)` sayacı aynı bilgiyi zaten veriyor.
     Uyarıların gerekçeleri K106'da duruyor, silinmedi.
  4. **Gün-gün kâr/zarar + işleyen bakiye SAYFANIN EN ALTINA** taşındı (kuponların üstünü
     tıkıyordu). `_birlesik_blok` (Altılı+ganyan özeti) yerinde bırakıldı.
  5. **Kazanan sırası sütunu SİMETRİK yapıldı.** Eskiden sistem iki anlıydı (`K → Y`) ama kamu
     TEK sayıydı (`kamu 3.`) ve hangi ana ait olduğu yazmıyordu. Kullanıcı bugün tam bunu
     sordu ("kamu sırası yarış anındaki mi?"). Artık:
     `sistem  K → Y` / `kamu  K → Y` — ikisi de kupon anı → yarış anı.
     Kaynaklar: sistem K/kamu K = `kupon_ani_bilgi`, sistem Y/kamu Y = `kazanan_bilgi` (defter).
- **ÖLÜ KOD TEMİZLENDİ:** `_tur_ozeti()` (K78) tek çağrısı kalkınca çağrısız kaldı → 21 satır
  silindi. Fonksiyon KONFIG'den tür listesi metni üretiyordu; o metin artık sayfada yok.
- **DOĞRULAMA (üretilen sayfada sayıldı):** `class=not` 0 · "DIKKAT: odulun" 0 ·
  "PORTFOY TAVSIYESI" 0 · sütun sırası ORTA→ORTA_15→ACGOZLU900→ACGOZLU900_15→**ACGOZLU_V2**→
  BOT1_900→BOT1_1800 · TOPLAM DURUM'da dört emekli en sonda `[EMEKLI]` etiketiyle ·
  gün-gün bloğu kuponlardan SONRA · kazanan hücresi `sistem 3. → -` / `kamu 3. → -`.
- **`bot1_1800` KARARI:** K118'de emeklilik önerilmişti (44 eşleşmiş Altılı'da bot1_900 ile
  BİREBİR aynı getiri, iki katı bedel; tutturduğu tek Altılı'yı — 18.08 ANKARA-1 — bot1_900 da
  1.080 TL eksiğine tutturmuştu). **Kullanıcı "şimdilik devam etsin" dedi → EMEKLİ EDİLMEDİ.**
  Ölçüm KARARLAR'da duruyor; karar ileride yeniden açılabilir.

**K120 — "5'li/4'lü de oynasaydık ne olurdu?" (EK oyun, ikame değil) ÖLÇÜLDÜ: **94.293 TL DAHA
KAYBEDERDİK.** Ayrıca K85'te bir OKUMA HATASI bulundu ve düzeltildi.** 24 Ağu 2026.
Kullanıcı: *"kuponlarımızın birçoğu son 5 ve son 4 ayak tutturmuş... kupon yapsaydık kâr/zarar
durumumuzu nasıl değiştirirdi"*. Gözlem yapısal olarak DOĞRU (program feed'i: *"1. 6'LI GANYAN
bu koşudan başlar"* koşu 1, *"1. 5'Lİ GANYAN bu koşudan başlar"* koşu 2 → 5'li = Altılı'nın
son 5 ayağı; 4'lü son 4, 3'lü son 3).
- **K108'DEN FARKI:** K108 **İKAME** ölçtü ("Altılı yerine 4'lü/5'li oynasak", aynı bütçe
  paylaştırılarak). Bu ise **EK** oyun: mevcut Altılı kuponlarımız aynen dursun, YANINA aynı
  seçimlerle 5'li/4'lü de yatıralım. Farklı soru, ayrı hesap.
- **SONUÇ (canlı sicil, 410/338 kupon-fırsatı, resmî temettülerle):**

  | ürün | birim | fırsat | tutan | bedel | ödül | net | ROI |
  |---|---|---|---|---|---|---|---|
  | 5'li | 1,50 TL | 410 | 23 (%5,6) | 141.729 | 47.802 | **−93.927** | −66,3% |
  | 4'lü | 1,75 TL | 338 | 28 (%8,3) | 41.503 | 41.137 | **−366** | **−0,9%** |
  | 3'lü | 2,00 TL | 338 | 48 (%14,2) | 18.974 | 12.370 | −6.604 | −34,8% |

- **4'LÜ'NÜN −%0,9'U TUZAK (K83/K113'ün aynısı):** ödülün **%35'i TEK olaydan**
  (14.08 İSTANBUL-2, 14.574 TL — acgozlu900 ve acgozlu_v2 yakaladı), en büyük 3'ü **%73**.
  O tek olay çıkarılınca ROI **−%36,0**. Başabaş değil, bir biletin gölgesi.
- **GENEL ETKİ:** Altılı tek başına net **−297.179 TL** (ROI −%61,0). Üçü birlikte
  **−391.472 TL** (ROI −%58,4). **ROI 2,6 puan "iyileşiyor" ama net kayıp 94.293 TL ARTIYOR** —
  bu bir iyileşme değil, seyreltme: daha çok para harcayınca oran yumuşuyor, cep daha çok yanıyor.
  **Karar ölçütü ROI değil NET'tir; net kötüleşiyor.**
- **EN İYİ CONFIG EN ÇOK ZARAR GÖRÜRDÜ:** `bot1_900` Altılı'da −2.183 (başabaşa yakın) iken
  eklemelerle **−19.355**'e inerdi. Kazandıran konfigin üstüne kaybeden akış eklemek onu bozuyor.
- **AYNI KALIP YİNE ÇIKTI (K117 EK ile birebir):** tutturduklarımız, tipik olayın çok altını
  ödüyor — 5'li: bizim isabetlerimizin medyanı **1.426 TL**, tüm fırsatların medyanı **5.492 TL**
  (%26). 4'lü: 549 vs 828. 3'lü: 97 vs 219. **Her üründe yalnız ucuz kuyruğa erişiyoruz**
  (K65 mekanizması: favorilerin kazandığı, herkesin bildiği, havuzun bölündüğü olaylar).

**K85 DÜZELTMESİ — okuma hatası, kayda geçiyor.** K85'te *"`t5_div/t4_div/t3_div` sütunları
Altılı katmanı DEĞİL, ayrı ürünlerin ödemeleridir"* yazmıştım ve kanıt olarak 15/07/2026 ELAZIG
kartını göstermiştim. **Kanıt yanlış okunmuş:**
- Altılı kombosu `12/8,10/8/6/4/12` → son 4 ayak = `8/6/4/12`; kartta `4'LÜ GANYAN(8/6/4/12)`
  **BİREBİR AYNI**. Son 3 = `6/4/12`; `3'LÜ GANYAN(6/4/12)` **BİREBİR AYNI**.
- Ben `SIRALI 5 Lİ BAHİS(6/13/1/2/11)`'e bakıp (o GERÇEKTEN ayrı bir ürün — tek koşuda ilk 5,
  sıralı) sonucu 4'lü/3'lü'ye de genellemiştim. **Genelleme hatalıydı.**
- **DOĞRUSU:** `t5_div/t4_div/t3_div` = **5'Lİ / 4'LÜ / 3'LÜ GANYAN**, yani Altılı'nın SON
  ayaklarında koşan, kendi havuzu olan ürünler. Doğrulama (31/01/2026 İSTANBUL):
  `t5_div=17.836,65` = `2. 5'Lİ GANYAN(11/3/4/8/2)`, `t4_div=1.687,17` = `4'LÜ GANYAN(3/4/8/2)`.
  K108 zaten doğrusunu ölçmüştü (**4.931 üçlünün %100'ünde iç içelik doğrulandı**); K85'in
  yanlış cümlesi kayıtta düzeltilmeden duruyordu.
- **K85'in SONUCU yine de ayakta:** devir günlerindeki 201 kat "para akışı" değil **ortak
  sürpriz**tir — ve düzeltilmiş okumayla gerekçe DAHA GÜÇLÜ: 5'li, Altılı'nın altı ayağından
  **beşini paylaşıyor**; Altılı'yı kimsenin bilememesi ile 5'linin büyük ödemesi aynı koşuların
  sürprizinden geliyor.
- **KARAR: canlı sistem DEĞİŞMEDİ.** 5'li/4'lü/3'lü kolu açılmıyor (K108 ikame olarak reddetmişti,
  K120 ek olarak reddediyor).

**K121 — 25 Ağu uyarısı teşhis edildi: 15 dk kolunda YAPISAL TEK NOKTA ARIZASI. Kod hatası yok,
geçici ağ hatası kritik ana denk geldi.** Bekçi uyarısı: *"KOCAELI 2. Altılı → orta_15 ve
acgozlu900_15 kupon kurmadı"*.
- **OLAY ZİNCİRİ (log + veriyle doğrulandı):**
  1. KOCAELİ 2. Altılı 1. ayak postası **19:00**.
  2. 30 dk penceresi `[18:30, 19:00)` → içine **18:33** geçişi düştü → 5 config kuruldu ✔
  3. 15 dk penceresi `[18:45, 19:00)` → içine **yalnız 18:45** geçişi düşer.
  4. `18:45:02` geçişi koştu ama **`program/index cekilemedi`** → gün mühürlenmedi, geçiş
     TAMAMEN iptal oldu (o saatte `gecis bitti` satırı YOK).
  5. Sonraki geçiş `19:00:34` — posta çoktan geçmiş (`now < ilk_post` şartı bozuk) → pencere kapandı.
  6. → `orta_15` ve `acgozlu900_15` o Altılı'dan düştü.
- **`takip_log.txt`'de `altili kupon hatasi` satırı YOK** → kupon kodu hata vermedi; sorun bir
  üst katmanda, günün pist indeksinin çekilememesinde.
- **YAPISAL SEBEP (asıl bulgu):** Altılı 1. ayak postaları **27/27 = %100 tam çeyrek saatte**
  (:00 12 kez · :30 10 · :45 4 · :15 1). Takip de aynı çeyrek-saat ızgarasında koşuyor.
  Sonuç: **15 dk penceresine her zaman TEK geçiş düşer** (post−15). O geçiş herhangi bir
  sebeple başarısız olursa 15 dk kuponu kaybedilir. 30 dk penceresinde **İKİ** geçiş vardır,
  bu yüzden aynı arızadan etkilenmez. **15 dk kolu tasarımı gereği tek nokta arızasıdır.**
- **`getjson` YENİDEN DENEME YAPMIYOR** (`kod/gunluk.py:48`): tek deneme, 25 sn timeout, her
  istisna `_hata` döner. Tek bir anlık ağ tıkanması kritik geçişi yakıyor.
- **SIKLIK:** `orta_15` başladığından beri 34 Altılı. 31'inde ikisi de kuruldu.
  3 kayıp var ama **ikisi sahte**: 15 Ağu ANKARA-1 (13:00) ve İZMİR-1 (16:15), config'in ilk
  kuponundan (17:31) ÖNCE — yani config henüz yoktu (uyarının kendi metnindeki iyi huylu vaka).
  **Gerçek kayıp: 32'de 1 (%3).**
- **MALİYETİ:** o Altılı, o iki config için deneyden düşer. Zamanlama kolunun tetiği ~60 kupon;
  şu an orta_15 28 → her kayıp tetiği geciktirir. Kâğıt sistem olduğu için para kaybı yok.
- **ÖNERİLEN DÜZELTME (yapılmadı, onay bekliyor):** `getjson`'a **bir kez yeniden deneme**
  (kısa bekleme ile). Deneyi HİÇ değiştirmez — kupon kuralları, zamanlama, konfigler aynı kalır;
  yalnız anlık ağ hatası ölümcül olmaktan çıkar. Aynı düzeltme `oran_log`, `defter` ve sonuç
  çekmeyi de sağlamlaştırır. Alternatif (takibi 5 dk'da bir koşturmak) sistem yükünü artırır ve
  gereksizdir: sorun sıklık değil, tek denemenin kırılganlığı.

**K121 EK — DÜZELTME UYGULANDI: `getjson` artık bir kez yeniden deniyor.** 26 Ağu 2026,
kullanıcı onayı ("ekle"). Yalnız `kod/gunluk.py:getjson` değişti; kupon kuralları, zamanlama,
config'ler, dağıtıcılar, hiçbir veri dosyası DEĞİŞMEDİ.
- **DAVRANIŞ:** `getjson(url, deneme=2, bekle=3.0)`. Ağ istisnası veya **5xx** → 3 sn bekle,
  bir kez daha dene. **4xx → TEK deneme** (404 "o gün o pist yok" demektir; `yerli_pistler`
  bunu normal akışta kullanır, tekrar denemek geçişi boşuna yavaşlatırdı).
  Dönüş sözleşmesi AYNI: başarıda JSON, başarısızlıkta `{"_hata": ...}`.
- **DOĞRULAMA — davranış testi (sahte `urlopen` ile, 5 senaryo, hepsi GEÇTİ):**
  | senaryo | deneme | sonuç |
  |---|---|---|
  | başarılı | 1 | JSON döndü (yol değişmedi) |
  | ağ hatası | 2 | `{_hata: OSError}` |
  | **HTTP 404** | **1** | `{_hata: HTTP 404}` — boşuna denemiyor |
  | HTTP 503 | 2 | `{_hata: HTTP 503}` |
  | **1. patlar, 2. düzelir** | 2 | **JSON döndü** — asıl vaka toparlanıyor |
- **GERÇEK FEED DUMAN TESTİ:** `program/yarislar.json` OK (0,2 sn) · `yerli_pistler(20260825)`
  → KOCAELİ + ANKARA (0,2 sn) · olmayan pist → `HTTP 404` **0,2 sn** (tek deneme teyit edildi,
  gecikme yok).
- **EN KÖTÜ DURUM SINIRI:** 2 × 25 sn timeout + 3 sn ≈ 53 sn/URL. Geçiş aralığı 15 dk, görev
  `ExecutionTimeLimit` 30 dk → sığıyor.
- **YEDEK:** değişiklik öncesi `gunluk.py` scratchpad'e kopyalandı; git geçmişinde de duruyor.
- **ETKİ ALANI:** `getjson`'ı 6 dosya kullanıyor (`altili_canli`, `defter`, `gunluk`,
  `oran_log`, `paper`, `takip`) → düzeltme kupon kurmayı, oran kaydını, defter yazımını ve
  sonuç çekmeyi birlikte sağlamlaştırır.
- **BUNUN ÖLÇTÜĞÜMÜZ ŞEYE ETKİSİ YOK:** hiçbir karar kuralı, eşik veya bütçe değişmedi;
  yalnızca "veri çekilemedi" hali daha az sıklıkla oluşacak.

---

**K122 — ŞEHİR BAZINDA İLK ÖLÇÜM: İSTANBUL'DA KALABALIĞIN GERİSİNDEYİZ, diğer dört pistte
önündeyiz. Fark saha büyüklüğüyle AÇIKLANMIYOR. Post-hoc olduğu için HÜKÜM DEĞİL — ön-kayıtlı
ölçüt yazıldı, yeni veriyle sınanacak.** 26 Ağu 2026. Araç: `kod/pist_analiz.py` (salt offline).

Kullanıcı: *"bildiğimiz koşuları ve tutan altılıları şehir bazında hiç ölçmedik."* Doğruydu —
bu eksen 122 karar boyunca hiç açılmamıştı.

## (a) ÇERÇEVE — neden bu ölçüm karar üretemez

5 pist × birkaç ölçüt bakılıyor; birinin şans eseri "iyi" çıkması **kaçınılmazdır** (K107'nin
FDR notu). Araç baştan Bonferroni referansıyla yazıldı: 5 pist için α=0,05'in karşılığı
**p<0,010**. Bu eşiği geçmeyen hiçbir fark bulgu sayılmaz.

## (b) AYAK DÜZEYİ — aynı ayakta, aynı genişlikte, kamuya karşı (2.850 ayak)

| pist | ayak | ort. saha | **bizim** | **kamu** | fark | p |
|---|---|---|---|---|---|---|
| BURSA | 498 | 10,9 | %59,0 | %56,8 | **+4,0** | 0,025 |
| İZMİR | 396 | 9,7 | %59,3 | %55,6 | **+3,4** | 0,047 |
| ANKARA | 672 | 9,0 | %66,8 | %63,3 | **+2,9** | 0,038 |
| KOCAELİ | 492 | 10,2 | %55,9 | %56,0 | +0,9 | 0,704 |
| **İSTANBUL** | **792** | 10,1 | %58,7 | %62,1 | **−3,2** | 0,020 |

**Tek başına hiçbiri Bonferroni eşiğini geçmiyor.** Ama desen dikkat çekici: dört pistte
kamudan öndeyiz, **İstanbul'da geridiyiz** — ve İstanbul en büyük örneklem.

## (c) İSTANBUL AYKIRISI — POST-HOC, hipotez üretir, doğrulamaz

Deseni gördükten SONRA yapılan kıyas (bu yüzden hüküm değil):

| | ayak | bizim | kamu | fark | McNemar p |
|---|---|---|---|---|---|
| **İSTANBUL** | 741 | %58,8 | %62,1 | **−3,2** | 0,0197 |
| **diğer 4 pist** | 1.939 | %61,2 | %58,5 | **+2,7** | 0,0005 |

Olay-bootstrap: **İstanbul farkı eksi diğer farkı = −6,0 puan, %95 GA [−10,2, −1,7]** →
**sıfırı dışlıyor.**

**SAHA ETKİSİ DEĞİL.** K88 saha büyüdükçe isabetin düştüğünü ölçmüştü; karıştırıcı olabilirdi.
Saha kovası İÇİNDE bakıldı — İstanbul **üç kovanın üçünde de** negatif:

| kova | İSTANBUL | ANKARA | BURSA | İZMİR | KOCAELİ |
|---|---|---|---|---|---|
| saha ≤8 | **−3,8** | +2,3 | +4,4 | +4,9 | +1,2 |
| saha 9-11 | **−2,1** | +1,5 | +0,0 | +3,3 | −1,3 |
| saha ≥12 | **−4,1** | +6,6 | +6,0 | +1,2 | +2,5 |

Yani pist etkisi saha etkisinden bağımsız.

**MEKANİZMA HİPOTEZİ (K112'nin devamı):** İstanbul Türkiye'nin en derin bahis havuzu. K112
"kamu ne kadar olgunsa o kadar zor yenilir" demişti; en kalabalık pistte en verimli piyasayla
karşılaşmak bununla tutarlı. **Ama bu bir açıklama denemesidir, ölçülmüş değildir.**

## (d) PARA — ve ANKARA TUZAĞI

Altılı'da yalnız 6/6 öder → ham ROI **tek bir büyük temettüyle savrulur** ve pistleri
kıyaslamaya elverişsizdir. Kıyaslanabilir ölçü **BAŞABAŞ 6/6 EŞİĞİ**: o pistin medyan
temettüsüyle, harcanan parayı çıkarmak için kuponların yüzde kaçı 6/6 tutmalıydı.

| pist | kupon | 6/6 | **gerçekleşen** | **başabaş için gereken** | medyan temettü | ham ROI |
|---|---|---|---|---|---|---|
| **ANKARA** | 112 | 12 | **%10,7** | %9,3 | 9.582 TL | +%6,8 |
| **BURSA** | 83 | 3 | **%3,6** | %2,3 | 38.383 TL | −%34,2 |
| İSTANBUL | 132 | 4 | %3,0 | %3,8 | 23.352 TL | −%43,0 |
| İZMİR | 66 | 0 | %0,0 | %2,5 | 34.842 TL | −%100 |
| KOCAELİ | 82 | 0 | %0,0 | %1,5 | 59.702 TL | −%100 |

**ANKARA ARTIDA GÖRÜNÜYOR — ATLAMA.** Dört sebep:
1. Ankara'nın sahası en küçük (ort. 9,0 at; %48'i ≤8 atlı) → 6/6 doğal olarak daha kolay
2. Tam da bu yüzden temettüsü en düşük (medyan 9.582 TL) → başabaş eşiği en yüksek (%9,3)
3. 12 isabetin birkaçı çıksa tablo tersine döner
4. **5 pist × birkaç ölçüt bakıldı**; birinin artıda çıkması beklenirdi

Adil kıyasta Ankara'nın kenarı yalnızca **+2,9 puan** ve p=0,038 — eşiği geçmiyor.

**Yapısal okuma:** Ankara = sık ama küçük ödül · Kocaeli = nadir ama büyük ödül. İkisi de
aynı kesinti duvarının arkasında; sadece varyansları farklı.

## (e) BOT1 x PİST

| pist | BOT1 | BOT2 | fark |
|---|---|---|---|
| BURSA | %66,7 | %56,1 | **+10,6** |
| İZMİR | %65,8 | %56,7 | **+9,1** |
| ANKARA | %71,4 | %65,0 | +6,4 |
| KOCAELİ | %60,4 | %54,0 | +6,4 |
| **İSTANBUL** | %57,5 | %59,2 | **−1,8** |

bot1 dört pistte bot2'yi geçiyor, **yalnız İstanbul'da geçmiyor** — (c)'deki desenle aynı
yönde. (Genişlikler farklı olduğu için bu sütunlar birbirinin adil kıyası DEĞİLDİR; yalnız
pist içi desen gösterir.)

## (f) ÖN-KAYITLI ÖLÇÜT — İstanbul kolu (BEKLEYENLER'e yazıldı)

Bugünkü desen **hipotezdir**. Doğrulanması için, bu karardan SONRA biriken veriyle:

> **H:** İstanbul'da kamu-fark'ımız diğer pistlerdekinden düşüktür.
> **Ölçüt:** ≥400 yeni İstanbul ayağı biriktiğinde, olay-bootstrap ile
> (İstanbul farkı − diğer farkı) hesaplanır. **%95 GA tamamen sıfırın altındaysa** desen
> doğrulanmış sayılır; sıfırı içeriyorsa **hipotez düşer ve kol kapanır**.
> **Karar:** doğrulansa bile bu "İstanbul oynamayalım" DEMEK DEĞİLDİR — kâğıt deneyinde
> pist seçmek örneklemi daraltır. Doğrulanırsa yapılacak şey, mekanizmayı (havuz derinliği)
> ölçmektir.

## (g) ARAÇTA DÜZELTİLEN BİR KUSUR

İlk sürümde "6/6suz ROI" diye bir sütun vardı ve hepsinde −%100 çıkıyordu. Hatalı değil ama
**tanım gereği boş**: Altılı'da yalnız 6/6 ödediği için 6/6'sız getiri her zaman sıfırdır.
Yerine **BAŞABAŞ 6/6 eşiği** kondu — bu, pistleri gerçekten kıyaslanabilir kılan tek para
ölçüsüdür. Yanıltıcı bir sütunu raporda bırakmak, yokluğundan kötüdür.

## (h) DOKUNULMAYANLAR

`kod/pist_analiz.py` yeni ve salt-okunur. Config, dağıtıcı, ağırlık, zamanlama — **hiçbiri
değişmedi**. Fiyat kaynağı K110 kuralına uyuyor (resmî temettü + pistin kendi birim tarifesi).


## 2026-08-26 — K123: TJK'nın oynattığı BÜTÜN bahislerin envanteri — beş bahse 123 karar boyunca hiç bakılmamış

**K123 — Ham arşivde 16 bahis türü var; beşine bu projede hiç dokunulmadı ve HEPSİNİN 6 yıllık
temettüsü + kazanan kombinasyonu kayıtlı. Yani hiçbir kol "veri yok" gerekçesiyle kapanamaz.**
Araç: `kod/bahis_tara.py` (salt-okunur, 4.275 dosya, 0 bozuk). 26 Ağu 2026.

Kullanıcı: *"5'li ve 4'lü ganyanın testini yaptık ama TJK'nın oynattığı kalan tüm bahislere
bakmadık."* Doğruydu. K42 (ganyan/plase), K21-K25 (exacta), K94 (kesintiler), K108 (4'lü/5'li),
K117 (7'li) hep tek tek bakmıştı; **bahis listesinin TAMAMI hiç çıkarılmamıştı.**

**Kaynak yapısı:** `veri/ham/sonuclar/*.json` → `kosular[].emiParasalNeticeler_tr`, düz metin.
`BAHISLER_TR` alanı bununla **birebir aynı** (ayrı bilgi yok). Ne birim fiyat ne havuz
büyüklüğü yayımlanıyor — bu K124'ün başına dert olacak.

| bahis | olay | tanım | önceki durum |
|---|---|---|---|
| PLASE İKİLİ | 40.996 | iki at da plase alacak | **hiç bakılmadı** |
| PLASE | 39.245 | ilk m'de (m=2 saha≤7, m=3 saha≥8) | K42/K44 |
| GANYAN | 36.113 | kazanan | K10/K13/K42 |
| SIRALI İKİLİ | 36.097 | ilk 2, sırayla | K21/K22/K25 |
| İKİLİ | 31.091 | ilk 2, sırasız | veri vardı, kupon testi yoktu |
| **ÇİFTE** | **30.745** | **2 ardışık koşunun kazananı** | **hiç bakılmadı** |
| ÜÇLÜ BAHİS | 18.996 | ilk 3, sırayla | veri vardı, kupon testi yoktu |
| 3'LÜ GANYAN | 8.238 | 3 ardışık kazanan | K94 (yalnız kesinti) |
| SIRALI 5 Lİ | 7.071 | tek koşuda ilk 5, sırayla | **hiç bakılmadı** |
| 6'LI GANYAN | 6.933 | Altılı | ana kol |
| 5'Lİ / 4'LÜ | 6.630 / 5.803 | — | K108 reddedildi |
| TABELA BAHİS | 4.586 | tek koşuda ilk 4, sırayla | **hiç bakılmadı** |
| TABELA SIRASIZ | 3.995 | tek koşuda ilk 4, sırasız | **hiç bakılmadı** |
| 7'Lİ PLASE | 3.905 | 7 ayağın her birinde plase | **hiç bakılmadı** |
| 7'Lİ GANYAN | 277 | — | K117 reddedildi |

**DÜRÜSTLÜK NOTU — iki sayım tuzağı:**
1. **PLASE İKİLİ'nin 40.996'sı olay değil SATIR.** Saha≥8'de plase yeri 3 olduğundan tek koşu
   **C(3,2)=3** ayrı PLASE İKİLİ temettüsü yayımlar. Gerçek koşu sayısı ~3 katı az.
2. Tablonun kuyruğundaki `Çıkan 1 Atla: X TL`, `İade N. ÇİFTE`, `Sıralı bilen çıkmamıştır`
   satırları **ayrı bahis türü değil**; kendinden önceki bahsin iade/teselli durumu.
   Ayrıştırıcı bunları ayrı isim sanıyor (~400 satır, gürültü seviyesi ama gerçek bir kol
   kurulursa düzeltilmeli).

**Dosya kodlaması:** 4.275 dosyanın **tamamı geçerli UTF-8**. İlk bakışta görülen bozuk Türkçe
karakterler konsol çıktı kodlamasıydı, veride sorun yok.

---

## 2026-08-27 — K124: kesinti ölçeri kuruldu, ÇAPA İKİ KEZ DÜŞTÜ, ön-kayıtlı kural gereği HİÇBİR KOL KAPANMADI

**K124 — Ölçüt sonuçlar görülmeden yazılıp git'e mühürlendi (`11c180b`), ölçüldü, kapı düştü,
kural uygulandı. İki koşunun ikisi de hüküm üretmedi. Ama düşme NEDENİ tam olarak teşhis
edildi ve bu teşhis K125'i mümkün kıldı.** Araç: `kod/kesinti_tara.py` (salt-okunur).

**Neden kesinti ölçüldü, model değil:** K44'ün "kill-first" konvansiyonu. Kesinti duvarı
%45-58 bandındaysa (K94) model kurmanın anlamı yok — bu projede ölçülmüş **en büyük kenar
3-4 puan.** Kesinti, model kurmadan önce cevaplanacak ve beş kolu birden eleyebilecek soru.

**Yöntem (K73 kimliği):** `temettü = birim × (1−kesinti) / q` → `iade = temettü × q / birim`.
q = kazanan seçime gelen havuz payı; kapanış ganyanı devig edilip Harville ile ilgili bahse
çevriliyor. **Çapa testi:** aynı makine, değeri BAĞIMSIZ yöntemle bilinen GANYAN (%28,3, K13)
ve 6'LI (%48,6, K73) üzerinde koşturulur; ±6 puan tutturamazsa ölçüm güvenilmez ilan edilir.

### (a) BİRİNCİ KOŞU — çapa düştü, arıza tek bir yerdeydi

| | bilinen | ölçülen | fark |
|---|---|---|---|
| GANYAN | %28,3 | %33,0 | +4,7 GEÇTİ |
| **6'LI** | %48,6 | **%99,6** | **+51,0 DÜŞTÜ** |

Kusurlu bileşen **birim fiyat çıkarımıydı**. Ön-kayıt "TJK asgari temettüyü birimin altına
düşürmez → birim = en düşük temettü" diyordu. GANYAN'da 1,00 verdi (doğru), 6'LI'da **141,25**
verdi. Sebep: 6'LI'nın **en ucuz olayı bile 141 TL ödüyor — taban hiç dövülmüyor.**

### (b) TEŞHİS: tabanın dövülüp dövülmediğinin AYIRT EDİCİ İŞARETİ

Taban dövülüyorsa asgari temettü **enflasyonla sürüklenmez.** 6 yıl (2021→2026) asgari temettü:

| bahis | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | okuma |
|---|---|---|---|---|---|---|---|
| GANYAN | 1,05 | 1,05 | 1,05 | 1,05 | 1,05 | 1,05 | **SABİT → taban** (yılda 29-101 olay) |
| PLASE | 1,05 | 1,05 | 1,05 | 1,05 | 1,05 | 1,05 | **SABİT → taban** (yılda 515-1.638 olay) |
| **PLASE İKİLİ** | 2,10 | 2,10 | 2,10 | 2,10 | 2,10 | 2,10 | **SABİT → birim 2,00 TL** |
| İKİLİ | 1,15 | 1,15 | 1,10 | 1,20 | 1,20 | 1,05 | SABİT → birim 1,00 |
| SIRALI İKİLİ | 1,45 | 1,45 | 1,25 | 1,30 | 1,05 | 1,25 | SABİT → birim 1,00 |
| **ÇİFTE** | 1,40 | 1,25 | 1,30 | 1,35 | 1,35 | 1,00 | **SABİT → birim 1,00** |
| 6'LI | 20,5 | 14,9 | 21,1 | 78,1 | 89,9 | 141,2 | **SÜRÜKLENİYOR → taban yok** |
| 3'LÜ / TABELA / SIRALI 5'Lİ / 7'Lİ PLASE / ÜÇLÜ | ↗ | ↗ | ↗ | ↗ | ↗ | ↗ | hepsi sürükleniyor |

**PLASE İKİLİ'nin 2,10'u = 2,00 × 1,05** (TJK'nın asgari getiri kuralı). Altı yıl üst üste,
altında hiç değer yok. **Bu, projede ilk kez bir egzotik bahsin birim fiyatının arşivden
okunması.**

### (c) İKİNCİ KOŞU — birim kaynağı düzeltildi (`91e95d4`), çapa YİNE düştü

Değişiklik yalnız birim kaynağına dokundu; **çapa, tolerans ve karar eşikleri (40/30) aynen
kaldı ve düşebilecek durumdaydı.** Düştü:

| ayak | bahis | bilinen | ölçülen | fark |
|---|---|---|---|---|
| 1 | GANYAN | %28,3 | %33,0 | +4,7 |
| 1 | SIRALI İKİLİ | %26,0 (K21) | %31,1 | +5,1 |
| 3 | 3'LÜ | %45,4 | %49,8 | +4,4 |
| 4 | 4'LÜ | %45,6 | %54,5 | +8,9 |
| 5 | 5'Lİ | %46,8 | %55,2 | +8,4 |
| **6** | **6'LI** | **%48,6** | **%57,3** | **+8,7 → KAPI DÜŞTÜ (tolerans ±6)** |
| 7 | 7'Lİ | %57,6 | %66,9 | +9,3 |
| 1 | PLASE | %14,0 | %3,9 | **−10,1** |

**HÜKÜM UYGULANDI: hiçbir kol kapanmadı, hiçbir kol açılmadı.** Ölçüt sonuca bakılarak
gevşetilmedi — bu, K33/K52 yasağının tam da koruduğu şey.

### (d) AMA DÜŞME BİÇİMİ BİLGİ TAŞIYOR

Yanlılık **rastgele değil**: ganyan ailesinde ayak sayısıyla düzgün büyüyor (+4,4 → +9,3),
plase ailesinde ters yönde sabit (−10,1, Harville'in plase olasılığını şişirmesi — bu
K124'ün 6. maddesinde **önceden** yazılmıştı). Bir termometrenin 5 derece şaştığını bilmek
onu kullanılamaz yapmaz; şaşmasının **öngörülebilir** olması gerekir. K125 tam da bunu sınadı.

### (e) YAN BULGU: ÜÇLÜ BAHİS'in birimi ≥ 1,25 TL

`M = medyan(temettü × q) = 1,249 > 1`. Kesinti negatif olamayacağına göre birim ≥ 1,25 TL.
Arşivden okunabilen tek bilgi bu; tam değer hâlâ bilinmiyor.

---

## 2026-08-27 — K125: ölçer kalibre edildi, BİRİNİ-DIŞARIDA-BIRAK sınavını GEÇTİ → **ÇİFTE AÇILDI**, PLASE İKİLİ ve TABELA SIRASIZ KAPANDI

**K125 — Kesinti duvarı tek bir duvar değilmiş: TJK'nın bahisleri iki ayrı banda ayrılıyor.
BASİT BAHİSLER %24-28 · ZİNCİR/EGZOTİK BAHİSLER %43-57. Ve ÇİFTE — 123 karar boyunca hiç
bakılmamış olan bahis — ucuz bantta: %27,2 [26,4..28,0]. Bu, projenin bugüne kadar
karşılaştığı EN DÜŞÜK çok-ayaklı kesinti.** Araç: `kod/kesinti_kalibre.py` (salt-okunur).
Ölçüt sonuçlar görülmeden yazılıp mühürlendi (`5da0dd1`).

### (a) SINAV — birini-dışarıda-bırak, ve DÜŞEBİLİRDİ

Yanlılık modeli: `yanlilik(N) = +3,95 + 0,82·N` (N = ayak sayısı), 7 bilinen nokta, en küçük
kareler. **Başka hiçbir serbestlik yok** — ikinci derece terim, ağırlık, aykırı-atma yok.
Sınav: her bilinen nokta için model **o nokta olmadan** yeniden fit edilip o bahsin kesintisi
kestirildi. Ölçüt: **7 artığın hepsi ±6,0 puan içinde olmalı** (tolerans K124'ten aynen).

| bahis | ayak | bilinen | LOO kestirim | artık |
|---|---|---|---|---|
| GANYAN | 1 | %28,3 | %28,2 | **−0,1** |
| SIRALI İKİLİ | 1 | %26,0 | %26,6 | +0,6 |
| 3'LÜ | 3 | %45,4 | %43,1 | −2,3 |
| 4'LÜ | 4 | %45,6 | %47,6 | +2,0 |
| 5'Lİ | 5 | %46,8 | %47,3 | +0,5 |
| 6'LI | 6 | %48,6 | %48,3 | −0,3 |
| 7'Lİ | 7 | %57,6 | %57,0 | −0,6 |

**GEÇTİ. En kötü artık ±2,3 puan.** Kendisini kullanmadan yedi bilinen değeri de 2,3 puan
içinde geri veren bir ölçer. K94'ün `k=0,978` çapası "kalibrasyon çapası, doğrulama değil"
uyarısı taşıyordu; bu ölçer LOO ile o uyarıdan kurtuluyor.

### (b) HÜKÜMLER

| bahis | ayak | n | birim | **KALİBRE KESİNTİ** | %90 GA | **HÜKÜM** |
|---|---|---|---|---|---|---|
| **ÇİFTE** | 2 | 3.066 | 1,00 | **%27,2** | [26,4..28,0] | **AÇILIR** |
| PLASE İKİLİ | 1 | 4.667 | 2,00 | %45,7 *(alt sınır)* | [44,8..46,6] | **KAPANIR** |
| TABELA SIRASIZ | 1 | 530 | ≥1,00 | %68,3 *(alt sınır)* | [66,7..69,7] | **KAPANIR** |
| TABELA BAHİS | 1 | 619 | ≥1,00 | %28,5 *(alt sınır)* | [24,1..32,0] | BELİRSİZ |
| SIRALI 5 Lİ | 1 | 881 | ≥1,00 | %33,0 *(alt sınır)* | [28,8..36,7] | BELİRSİZ |
| 7'Lİ PLASE | 7 | 118 | — | — | — | **ÖLÇÜLEMEDİ** |
| GANYAN | 1 | 4.003 | 1,00 | %28,2 | [28,2..28,3] | (çapa) |
| SIRALI İKİLİ | 1 | 4.006 | 1,00 | %26,4 | [25,6..27,2] | (çapa) |
| İKİLİ | 1 | 1.846 | 1,00 | %24,5 | [23,6..26,0] | AÇILIR |
| 3'LÜ / 4'LÜ / 5'Lİ / 6'LI / 7'Lİ | 3-7 | — | K86 | %43,5 / 47,3 / 47,2 / 48,4 / 57,3 | — | KAPANIR |

**İKİ BANT NET:** basit bahisler **%24-28**, zincir/egzotikler **%43-57**. Arada **15 puanlık
boşluk** var ve içine hiçbir bahis düşmüyor. **ÇİFTE, iki ayaklı olmasına rağmen ucuz bantta.**

### (c) ÇİFTE — MODELDEN TAMAMEN BAĞIMSIZ İKİNCİ SINAV

Baş bulgu tek yönteme dayanmasın diye Harville'siz, devig'siz bir sınav yapıldı:
**oran = çifte temettüsü ÷ (ayak1 ganyanı × ayak2 ganyanı)**, 3.068 eşleşen olay
(beraberlikli olaylar dışarıda, kombinasyon gerçek kazananlarla doğrulandı).

| | oran |
|---|---|
| **gözlenen medyan** | **1,505** · %90 GA [1,482 .. 1,525] |
| ÇİFTE ganyan bandındaysa (%27,2) beklenen | 1,416 |
| ÇİFTE egzotik bandındaysa (%48,6) beklenen | 1,000 |

Gözlenen değer ganyan bandı beklentisinin biraz **üstünde**, egzotik bandın **%50 üstünde**.
Ters çevrilince ima edilen ÇİFTE kesintisi **%22,6**. İki bağımsız yöntem (%27,2 ve %22,6)
aynı bandı gösteriyor; egzotik bandı **her ikisi tarafından da dışlanıyor.**

### (d) HÜKMÜN TEK DAYANAĞI: ÇİFTE'nin birimi 1,00 TL

Bu, sonucun **kırılma noktası** ve raporda saklanmıyor:

| birim | 1,00 | 1,25 | 1,50 | 2,00 |
|---|---|---|---|---|
| ÇİFTE kalibre kesinti | **%27,2** | %40,7 | %49,6 | %60,8 |
| hüküm | AÇILIR | KAPANIR | KAPANIR | KAPANIR |

**Birim 1,25 olsaydı kol kapanırdı.** Dayanak (b)'deki taban testi: ÇİFTE'nin asgari temettüsü
6 yıl boyunca 1,40·1,25·1,30·1,35·1,35·1,00 — **enflasyonla sürüklenmiyor**, yani taban
dövülüyor. Aynı 6 yılda 6'lı'nın asgarisi 20,5 → 141,2 TL'ye çıktı. **Bu bir çıkarım, TJK
tarifesinden okunmuş resmî değer değil.** Resmî tarife bulunursa ilk iş bu doğrulanmalı.

### (e) NE AÇILDI, NE AÇILMADI — bu bir kâr iddiası DEĞİL

**Ucuz kesinti gerekli şart, yeterli şart değil.** K13'ün kurucu negatif sonucu tam olarak
şuydu: *"ganyan piyasası dövülemiyor, engel %25,5 kesinti"* — yani bu proje **zaten bir kez
%28'lik bir duvara çarpıp geri döndü.** ÇİFTE'nin %27'si o duvarın aynısı.

Kolu yine de açan **tek** gerekçe şu yapısal boşluk: K73/K74 Altılı havuzunun **kötü kalibre**
olduğunu ölçtü (favori-uzunşanslı yanlılığı güçlü, seçimimiz havuz ortalamasını ~30 puan
yeniyor) ama **%48,6 vergi** onu yutuyordu. ÇİFTE, projede karşılaşılan **tek** bahis ki
*çok-ayaklı havuz verimsizliği* ile *ganyan seviyesinde vergi* aynı üründe buluşuyor.

**Ölçülecek soru:** ÇİFTE havuzu Altılı havuzu kadar kötü kalibre mi? Değilse kol kapanır.
BEKLEYENLER #15'e ön-kayıtlı ölçütle yazıldı.

### (f) NEDEN PLASE İKİLİ KAPANDI — asimetri önceden yazılmıştı

Ham ölçüm %35,5 idi; ama makine PLASE'nin kendi kesintisini **10,1 puan DÜŞÜK** ölçüyor
(Harville plase olasılığını şişiriyor → q şişiyor → kesinti küçük görünüyor). Düzeltilince
**%45,7**. Üstelik bu bir **alt sınır**: PLASE İKİLİ'de iki seçim var, Harville yanlılığı
ikisinde birikir → gerçek kesinti bundan **daha yüksek**. Bu asimetri K124'ün 6. maddesinde
**sonuçlar görülmeden** yazılmıştı; hükmü o madde yönlendirdi, sonuç değil.

Kullanıcıya taramadan önce "**öncelik 1: PLASE İKİLİ**" demiştim (gerekçe: plase en ucuz
kesintimiz). **O gerekçe yanlış çıktı** — plase ucuz ama PLASE İKİLİ ucuz değil; TJK bu
bahsi hem 2,00 TL birimle hem egzotik oranla vergilendiriyor. Sıralamayı kesinti ölçümü
belirledi, sezgi değil.

### (g) KOD KUSURU — bulundu ve düzeltildi

`kesinti_kalibre.py`'nin ilk koşusunda plase ailesi düzeltmesi **ters işaretle** uygulanmıştı
(`kes + duz` yerine `kes − duz` olmalıydı). Bu, PLASE İKİLİ'yi %25,4/BELİRSİZ gösteriyordu.
Ön-kayıtlı ölçüt E zaten "gerçek kesinti ≥ ham **+** 10,1" diyordu; kod yazıya aykırıydı.
Düzeltildi → %45,7/KAPANIR. **Ölçüt değişmedi, kod ölçüte uyduruldu.**

### (h) DOKUNULMAYANLAR

`kesinti_tara.py` ve `kesinti_kalibre.py` yeni ve salt-okunur; hiçbir dosyaya yazmıyorlar.
Config, dağıtıcı, ağırlık, zamanlama, canlı akış — **hiçbiri değişmedi.**


## 2026-08-27 — K126: ÇİFTE H1 kapısı GEÇİLDİ — havuz kalibresiz, ama Altılı'nınkinin çeyreği kadar

**K126 — ÇİFTE havuzunda favori-uzunşanslı yanlılığı VAR ve ön-kayıtlı eşiği geçti
(Ç2−Ç3 = +17,8 puan [+9,5..+26,1], eşik +15). Ama Altılı'daki aynı fark +42,2 puandı: bu
havuz çok daha iyi kalibre.** Araç: `kod/cifte_h1.py` (salt-okunur). Ölçüt mühürlendi.

**Tasarım — sızıntı ayrı tutuldu (K97/K111 tuzağı):** ÇİFTE kuponu ayak 1'den ÖNCE alınır;
ayak 2'nin kapanış oranı o an henüz yoktur. Bu yüzden üç strateji ayrıldı:

| strateji | isabet | iade | %90 GA |
|---|---|---|---|
| Ç1 kapanış fav × kapanış fav — **SIZINTILI ÜST SINIR** | 386 | %76,5 | [69,4..83,4] |
| **Ç2 ayak1 kapanış fav + ayak2 MUHTEMEL fav — UYGULANABİLİR** | 387 | **%76,7** | [69,2..84,1] |
| Ç3 her ayakta rastgele at — **HAVUZ ORTALAMASI** | — | %58,9 | [55,9..61,9] |

3.058 fırsat (2026). Atılan: beraberlik 299, kazanan yok 20, oran eksik 14, diğer 2.

**Ç1 ≈ Ç2 (%76,5 vs %76,7) — sızıntı burada hiç fark etmiyor.** Muhtemel oranın favorisi ile
kapanış favorisi neredeyse hep aynı at. Bu, K111'in bulduğu şeyin ÇİFTE'deki karşılığı.

### ÖLÇÜT GEÇTİ AMA SEÇTİĞİM KIYAS ZAYIFTI — dürüstlük notu

Ön-kayıtta ölçüt olarak **Ç2 − Ç3** (favori eksi rastgele) seçilmişti, çünkü K72 Altılı'da
bunu ölçmüştü. Sonuçları görünce daha bilgilendirici olanın **favori eksi HAVUZ ORTALAMASI**
olduğu anlaşıldı — ve o kıyas çok daha karamsar:

| | ÇİFTE | ALTILI (K72/K73) |
|---|---|---|
| favori iadesi | %76,7 | %82,6 |
| havuz ortalaması (= 1−kesinti) | **%72,8** | ~%51 |
| rastgele | %58,9 | %40,4 |
| **favori − havuz ortalaması** | **+3,9 puan** | **+31,6 puan** |
| favori − rastgele | +17,8 puan | +42,2 puan |

**Yani ÇİFTE havuzunda favoriyi oynamak havuz ortalamasını yalnız 4 puan yeniyor; Altılı'da
32 puan yeniyordu.** Vergi farkı için normalize edilse bile Altılı havuzunun yanlılığı
~3,4 kat büyük. Ön-kayıtlı ölçüt geçti (kural uygulandı, gevşetilmedi) ama **bu geçiş
sanıldığından çok daha zayıf bir sinyal.** Bunu K127'nin sonucunu görmeden yazıyorum.

**Para okuması:** favori çifti oynamak −%23,3 getiriyor. Modelin başabaşa gelmesi için
kalabalığın favorisini **23 puan** geçmesi gerekiyor.

---

## 2026-08-27 — K127: ÇİFTE H2 kapısı DÜŞTÜ → **ÇİFTE KOLU KAPANDI.** Sekizinci bağımsız negatif

**K127 — Model, ÇİFTE'de kalabalığın favorisini yenmiyor: +0,98 puan, %90 GA [−5,07..+7,05]
sıfırı içeriyor. 319 uyumsuz çift var, yani güç kapısı sorunu YOK — ölçüm yapılabildi ve
cevap "hayır" çıktı. Ön-kayıtlı kural gereği KOL KAPANDI.** Araç: `kod/cifte_h2.py`.
2.155 olay (her iki ayağı da model kapsamında olan 2026 ÇİFTE fırsatları).

| kol | isabet | iade | ROI |
|---|---|---|---|
| M model (bot2) | 257 | %75,3 | −%24,7 |
| K kalabalığın favorisi | 257 | %74,4 | −%25,6 |
| *B1 bot1 (oran-kör) — ön-kayıtta "yalnız bağlam"* | *170* | *%90,5* | *−%9,5* |

**BİRİNCİL ÖLÇÜT: M − K = +0,98 puan, %90 GA [−5,07 .. +7,05] → SIFIRI İÇERİYOR → DÜŞTÜ.**

Model ve kalabalık olayların **%85,2'sinde aynı çifti seçiyor.** Ayrıştığı 319 olayda da
fark çıkmıyor. Bu, K104'ün ganyandaki bulgusunun aynısı: model top-pick −%31,0 =
kalabalık favorisi −%31,0, **birebir eşit.**

**Log-loss (hüküm üretmez):** model 3,5401 · kamu 3,5528 · fark **−0,0126** [−0,0180..−0,0073].
Model **istatistiksel olarak daha iyi kalibre** ama fark o kadar küçük ki paraya dönüşmüyor.
Bu, defterdeki tablonun (Bot2 1,8289 vs kamu 1,8275) ÇİFTE'deki yankısı — orada kamu
öndeydi, burada model önde, ikisi de sıfır mertebesinde.

### ZİNCİRİN TAMAMI — ÇİFTE üç kapıdan ikisini geçti, üçüncüde düştü

| kapı | soru | sonuç |
|---|---|---|
| **kesinti** (K125) | vergi ödenebilir mi? | **GEÇTİ** — %27,2, projedeki en ucuz çok-ayaklı |
| **H1** (K126) | havuz kalibresiz mi? | **GEÇTİ** — ama zayıf (+3,9 puan, Altılı'da +31,6) |
| **H2** (K127) | model kalabalığı yeniyor mu? | **DÜŞTÜ** — +0,98 puan, GA sıfırı içeriyor |

**Yapısal okuma:** ÇİFTE, projenin aradığı boşluğun tam adresiydi — ucuz vergi + çok ayak.
Boşluk gerçekten oradaydı. **İçinde bizim kenarımız yoktu.** Engel bu kez kesinti değil;
K13'ün on üç karar önce söylediği şey: **kalabalığın favorisini yenemiyoruz.** ÇİFTE'de
vergiyi %48,6'dan %27,2'ye indirmek işe yaramadı çünkü **kenar sıfır**; sıfırın vergisi de
sıfırdır. Bu, "sistem havuzu yeniyor ama vergiyi yenemiyor" (K73) çerçevesinin **sınırını**
gösteriyor: Altılı'da havuzu yeniyorduk çünkü Altılı havuzu kötüydü. ÇİFTE havuzu iyi.

### POST-HOC DESEN — bot1, ve neden HÜKÜM DEĞİL

Ön-kayıtta `bot1` satırı **"YALNIZ BAĞLAM"** diye işaretlenmişti; hüküm ölçütü M vs K idi ve
düştü. Ama bot1'in −%9,5'i göz ardı edilemeyecek kadar dikkat çekici, o yüzden ölçüldü:

| | fark | %90 GA | %95 GA |
|---|---|---|---|
| bot1 − kamu | **+16,19 puan** | [−2,36 .. +35,49] | [−5,54 .. +39,43] |
| bot1 − bot2 | +15,21 puan | [−2,87 .. +34,15] | [−6,14 .. +38,35] |

**İKİSİ DE SIFIRI İÇERİYOR.** Ve dayanıklılık testi acımasız:

| | bot1 ROI |
|---|---|
| tüm ödemeler | −%9,5 |
| **en büyük TEK ödeme çıkarılırsa** | **−%13,6** |
| en büyük ÜÇ ödeme çıkarılırsa | **−%21,1** |

170 isabetin en büyük beşi 90 / 84 / 75 / 71 / 43 TL. **Üç kupon çıkınca sinyal kalabalığın
seviyesine iniyor.** Bu, K57'de (YURİBOYKA) ve K72'de görülen tuzağın aynısı: birkaç uç
ödemeden strateji üretmek.

**HÜKÜM: kol KAPALI kalır.** bot1 deseni BEKLEYENLER'e ön-kayıtlı ölçütle yazıldı; yeniden
açılması için **yeni veri** gerekir, "bir daha bakalım" değil (Kural 6 / K33).

### DOKUNULMAYANLAR

`cifte_h1.py` ve `cifte_h2.py` yeni ve salt-okunur. Config, dağıtıcı, ağırlık, zamanlama,
canlı akış — **hiçbiri değişmedi.** ÇİFTE için hiçbir canlı/kâğıt kol açılmadı.


## 2026-08-27 — K128: Bot1'in BİÇİMİ/PENCERESİ/HEDEFİ sınandı — **darboğaz bot1 değil, α**

**K128 — Dokuz varyantın hiçbiri ön-kayıtlı kapıdan geçemedi. Ama sonuç "hiçbir şey
değişmiyor" değil: doğrusal-olmayan biçim bot1'i K33'ten beri görülen en büyük ölçüde
iyileştirdi (−0,0046 log-loss, Batch 2'nin 46 katı) — ve o iyileşmenin yalnız ~%12'si Bot2'ye
geçti. Çünkü α=0,19. Model iyileştirme kolunda asıl kısıt bot1'in kalitesi değil, harmanın
ona verdiği ses.** Araç: `kod/model_deney.py` (salt-okunur). Ölçüt mühürlendi (`5e393a7`).

**K33 DELİNMEDİ:** tek bir yeni özellik eklenmedi, FEAT 17'de kaldı. Değişen yalnız üç şey:
eğitim penceresi, fonksiyon biçimi, eğitim hedefi. K33 *"bu malzemelerde daha fazla sinyal
yok"* demişti; *"bu malzemelerdeki sinyali doğrusal bir modelle tam çıkardık"* dememişti.

### (a) ÇAPA — dört değerin dördü de birebir tuttu

| | beklenen | ölçülen |
|---|---|---|
| alpha | +0,1900 | **+0,1900** |
| gamma | +0,9750 | **+0,9750** |
| Bot1 OOS | 1,8594 | **1,8594** |
| Bot2 OOS | 1,6987 | **1,6987** |

Deney tezgâhı üretim modelini birebir yeniden üretiyor → varyant farkları gerçek.

### (b) DOKUZ VARYANT (eğitim 7.259 koşu · val 2.592 · test 4.115)

Hüküm için ÜÇÜ birden gerekliydi: α↑ **ve** Bot2 log-loss↓ **ve** Bonferroni GA (%99,44)
tamamen sıfırın altında.

| varyant | alpha | **Bot1 OOS** | Bot2 OOS | Δ Bot2 | Bonferroni GA | hüküm |
|---|---|---|---|---|---|---|
| **T taban** | +0,190 | 1,8594 | 1,6987 | — | (çapa) | — |
| A1 üstel ağırlık, y.ömür 1 yıl | +0,194 | 1,8580 | 1,6986 | −0,0001 | [−0,0003, +0,0002] | düştü |
| A2 üstel ağırlık, y.ömür 2 yıl | +0,192 | 1,8586 | 1,6986 | −0,0000 | [−0,0002, +0,0001] | düştü |
| A3 üstel ağırlık, y.ömür 3 yıl | +0,191 | 1,8588 | 1,6986 | −0,0000 | [−0,0001, +0,0001] | düştü |
| A4 kayan pencere 2022-23 | +0,190 | 1,8583 | 1,6986 | −0,0001 | [−0,0005, +0,0003] | düştü |
| A5 kayan pencere yalnız 2023 | **+0,201** | 1,8578 | 1,6985 | −0,0002 | [−0,0007, +0,0004] | düştü |
| **B1 + 5 etkileşim terimi** | +0,194 | **1,8548** | **1,6981** | **−0,0006** | [−0,0012, **+0,0000**] | **düştü (kıl payı)** |
| **B2 spline (13×3 düğüm)** | +0,191 | **1,8546** | 1,6982 | −0,0005 | [−0,0017, +0,0007] | düştü |
| **B3 gradient boosting** | **+0,110** | **1,9108** | 1,7013 | **+0,0026** | [+0,0000, +0,0052] | **düştü — DAHA KÖTÜ** |
| **C1 sıra-patlatmalı eğitim** | **+0,220** | 1,8710 | 1,6989 | +0,0002 | [−0,0004, +0,0009] | düştü |

**Dokuzunun dokuzu da düştü.** Yedisi iki temel şartı (α↑ ve log-loss↓) sağladı ama hiçbirinin
güven aralığı sıfırdan ayrılmadı.

### (c) ASIL BULGU — bot1 gerçekten iyileşti, ama Bot2'ye geçmedi

| | Bot1 OOS iyileşmesi | Bot2 OOS iyileşmesi | geçiş oranı |
|---|---|---|---|
| **B1 (etkileşimler)** | **−0,0046** | −0,0006 | **%13** |
| **B2 (spline)** | **−0,0048** | −0,0005 | **%10** |
| *K33 Batch 2 (kıyas)* | *−0,0001* | *−0,00004* | — |

**B1/B2'nin bot1'e katkısı, K33'ün son özellik denemesinin 46 KATI.** Yani doğrusal-olmayan
biçim bu 17 özellikten gerçekten yeni sinyal çıkarıyor — K33'ün göremediği bir eksende.

**Ama geçiş oranı ~%10-13 ve bu tam olarak α=0,19'un söylediği şey.** Harman, bot1'e sesin
beşte birini veriyor; bot1 ne kadar iyileşirse iyileşsin, Bot2'ye ancak beşte biri ulaşıyor.

**Sayıyla:** Bot2'nin piyasa üzerindeki TOPLAM katkısı 1,7053 − 1,6987 = **0,0066**. Bot1'i
başabaş noktasına getirmek için (Bot2 ROI'yi kesintiyi aşacak seviyeye) gereken iyileşme
mertebesi bunun kat kat üstünde. B1 o toplam katkının **%9'unu** ekledi.

### (d) İKİ NET NEGATİF — ve ikisi de bilgi

**B3 (gradient boosting) DAHA KÖTÜ, hem de belirgin:** Bot1 1,8594 → **1,9108**, α 0,190 →
**0,110**, Bot2 +0,0026 kötüleşti. M=300 sabitti (seçim serbestliği bilerek kapatılmıştı) ve
overfit etti. **Okuma: doğrusallık kısıt DEĞİL — veri ağaç için ince.** 7.259 eğitim koşusu,
17 özellik. Modern "gradient boosting atarız" refleksi bu veri boyutunda çalışmıyor. Bu,
B1/B2'nin (kontrollü, az serbestlikli doğrusal-olmayan terimler) neden işe yarayıp B3'ün
neden yaramadığını da açıklıyor.

**C1 (sıra-patlatmalı eğitim) α'yı EN ÇOK yükseltti (+0,220) ama Bot1'i KÖTÜLEŞTİRDİ (1,8710).**
İlginç ve tutarlı bir çift: sıradan öğrenen model, kazanma olasılığında daha *kötü* ama
piyasayla daha *az örtüşük* (α yüksek = bağımsız bilgi fazla). K44 bu eğitimi plase bahsi
için yazmıştı ve bahis başarısız olmuştu; "kazanma olasılığını iyileştirir mi" sorusu ilk kez
soruldu ve cevap **hayır**.

### (e) TAZELİK KOLU (A1-A5) — pratikte sıfır

En agresif varyant bile (A5, yalnız 2023 = eğitim verisinin üçte biri) Bot2'yi 0,0002
oynattı. **Eğitim penceresinin bayatlığı bir sorun değilmiş.** Bu benim en yüksek öncelikli
tahminimdi ve yanlış çıktı — açıkça yazıyorum. Yan bilgi: A5 üçte bir veriyle taban kadar
iyi çalışıyor, yani model veri açlığı çekmiyor; bu da B3'ün overfit'iyle tutarlı.

### (f) NE YAPILMADI

- **Birleştirme yapılmadı** (madde 6). B1+B2 birlikte denenebilirdi ama 2^9 kombinasyonda
  arama overfit kapısıdır; ayrı ön-kayıt ister.
- **Canlıya hiçbir şey alınmadı** (madde 0). `model.py`, `ozellik.py`, `altili_olasilik.py`,
  `gunluk.py`, config'ler, kuponlar — hiçbiri değişmedi. `ozellikli.csv` yalnız okundu.
- Kullanıcı zaten "mevcut kuponlarımıza şimdilik dokunmasın" demişti; dokunulmadı.

### (g) BUNUN AÇTIĞI ASIL SORU

K128 model kolunu kapatmıyor ama **hedefi değiştiriyor**: "bot1'i iyileştir" yerine
"**bot1'in sesini neden bu kadar kısık?**". α bir tercih değil, 2024'te fit edilen bir cevap:
*fiyat verildiğinde bot1'in kattığı bağımsız bilgi kadar.* Onu yükseltmenin tek dürüst yolu
bot1'i piyasadan daha **farklı** kılmak — daha *doğru* kılmak değil. C1'in α=0,220'si tam da
bunun ilk işareti: daha kötü ama daha bağımsız.

BEKLEYENLER #19'a ön-kayıtlı ölçütle yazıldı.


## 2026-08-27 — K129: AGF üçüncü kaynak olarak — **kalibrasyonda BÜYÜK kazanç, kuponda SIFIR.** K74'ün rakamı da tutmadı

**K129 — K74'ün 55 karardır bekleyen "somut adımı" atıldı. Sonuç iki katmanlı: (a) AGF,
kalibrasyonda projenin bugüne kadar gördüğü EN BÜYÜK kazancı veriyor — OOS log-loss
1,7510 → 1,7296, yani K128'in en iyi varyantının **36 KATI**; (b) bu kazanç kupona
çevrilince **yok oluyor** ve ön-kayıtlı para kapısı düştü → **AGF kupon kolu KAPANDI.**
Ayrıca K74'ün başlık rakamı (dip kovada 2,73 kat) 2025-26'da **tutmuyor.****
Araçlar: `kod/agf_harman.py` + `kod/agf_kupon.py` (ikisi de salt-okunur). Ölçütler mühürlendi.

### (a) K74'ÜN TABLOSU 2025-26'DA TUTMUYOR — düzeltme

K74 (tüm yıllar, ham feed) Altılı havuzunun **kötü kalibre** olduğunu bulmuştu: AGF payı
%2'nin altındaki atlar havuzun dediğinin **2,73 katı** kazanıyor. 2025-26'da, AGF'si TAM ve
toplamı ~100 olan 6.695 koşuda aynı tablo:

| AGF payı | at | AGF | GERÇEK | oran |
|---|---|---|---|---|
| ≤%2 | 13.719 | %1,08 | %0,94 | **0,87** *(K74: 2,73)* |
| %2-5 | 13.601 | %3,35 | %3,74 | 1,11 |
| %5-15 | 21.679 | %9,37 | %9,04 | 0,97 |
| %15-30 | 10.986 | %20,61 | %21,74 | 1,05 |
| >%30 | 4.122 | %43,53 | %41,44 | 0,95 |

**AGF DÜZGÜN KALİBRE — sapma yok.** K74'ün 2,73'ü replike olmuyor. K74 normalize ediyordu
(`pay = pay/pay.sum()`, doğrulandı), yani fark oradan değil; büyük olasılıkla **AGF'si eksik
koşuların** dahil edilmesinden (arşivde koşuların %2,5'inde AGF her ata yazılmamış; bir koşu
iki Altılı'nın ayağıysa toplam 200 çıkıyor). Bu betik yalnız TAM ve toplamı ~100 olan
koşuları alıyor. **K74'ün (1) numaralı tablosu şüpheli sayılmalıdır.**

K74'ün (4) numaralı tablosu ise **yönüyle** duruyor ama şiddeti çok daha düşük:

| kamu − AGF | at | AGF | kamu | GERÇEK | AGF oranı |
|---|---|---|---|---|---|
| > +0,10 | 808 | %12,52 | %28,49 | %17,33 | **1,38** *(K74: 3,40)* |
| +0,05..0,10 | 1.763 | %17,11 | %24,02 | %22,12 | 1,29 |
| ~0 | 42.853 | %8,89 | %8,87 | %8,93 | 1,01 |
| < −0,10 | 730 | %52,02 | %37,07 | %43,70 | 0,84 |

Gerçek yine **araya** düşüyor — ama K74'ün aksine **AGF'ye daha yakın.**

### (b) ASIL BULGU — AGF, ganyan kapanışından DAHA İYİ kalibre

Tek başlarına, aynı 6.695 koşuda OOS log-loss (düşük iyi):

| kaynak | log-loss |
|---|---|
| **AGF (Altılı havuzunun kendi fiyatı)** | **1,7817** |
| ganyan kapanış (devig) | 1,8047 |

**AGF, ganyan piyasasını 0,023 yeniyor.** Bu, projenin "ganyan pazarı etkin, Altılı pazarı
değil" (K74/K73) çerçevesinin **tersi**. Mantıklı da: Altılı havuzuna para yatıran oyuncu tam
da bu altı koşuyu çalışmıştır.

### (c) Y0 KALİBRASYON KAPISI — GEÇTİ, hem de çok net

`softmax(α·ln bot1 + γ·ln kamu + δ·ln AGF)`, katsayılar 2024'te fit, test 2025-26:

| | alpha | gamma | **delta (AGF)** |
|---|---|---|---|
| ikili harman (mevcut) | +0,194 | +0,943 | — |
| **üçlü harman** | **+0,048** | +0,474 | **+0,586** |

- δ %95 GA **[+0,483 .. +0,720]** → sıfırı dışlıyor ✓
- OOS log-loss **1,7510 → 1,7296**, fark **−0,0214**, %95 GA [−0,0258 .. −0,0171] ✓

**KIYAS: K128'in dokuz varyantının EN İYİSİ Bot2'yi −0,0006 oynatmıştı. Bu −0,0214.
36 kat.** Bu, projede model tarafında ölçülmüş açık ara en büyük kalibrasyon kazancı.

**Ve α çöküyor: 0,194 → 0,048.** AGF, bot1'in kattığı bilginin neredeyse tamamını içeriyor.
K128'in "bot1'i iyileştir" hedefine ters bir cevap: **bot1'i iyileştirmek değil, AGF'yi
eklemek gerekiyormuş — ama o da bot1'i gereksiz kılıyor.**

### (d) SIZINTI ENDİŞESİ ÖLÇÜLDÜ — neredeyse yok

Ön-kayıtta "arşivdeki AGF SON hâli → iyimser üst sınır" uyarısı vardı. Canlı
`altili_oran_log`'ta (345 koşu, 34 gün) ölçüldü:

| dk_kala | at | Spearman ρ (o an ↔ son) | ort. mutlak fark |
|---|---|---|---|
| 20-40 dk | 2.883 | **0,9999** | 0,05 puan |
| 40-70 dk | 4.968 | 0,9996 | 0,12 puan |
| 70-120 dk | 7.055 | 0,9993 | 0,19 puan |
| 120+ dk | 4.561 | 0,9983 | 0,39 puan |

**AGF pratikte hiç kıpırdamıyor — 3,5 saat önceden bellidir.** Kıyas: ganyan oranı aynı
pencerede medyan **+%12,7** kayıyor, atların %85'i >%10 oynuyor (K110). Yani AGF, ganyan
fiyatının aksine **kupon anında zaten elimizdedir ve sonradan değişmez.** Sızıntı yok.

### (e) Y1 PARA KAPISI — DÜŞTÜ. Kol kapandı.

Aynı olaylar, aynı dağıtıcı (K52 kapsam), aynı bütçe, gerçek temettüler. Tek fark ayak puanı.
Baş hücre üretimin `orta` config'i (kapsam 0,75 · maxKombo 96 · banker 0,70), 449 oynanan olay:

| | ROI | 6/6 | ort. ayak isabeti |
|---|---|---|---|
| ESKİ (bot2) | +%25,7 | 32 | 3,624 |
| YENİ (bot1+kamu+AGF) | −%32,8 | 29 | 3,644 |
| **fark** | **−58,6 puan** %95 GA [−131,2 .. −5,5] | −3 | **+0,020** GA [−0,031, +0,071] |

**Ön-kayıtlı ölçüt: GA'nın tamamı sıfırın üstünde olmalıydı. Değil → DÜŞTÜ → KOL KAPANDI.**

**Ama ROI farkına inanmayın, ikisine de:** ±131 puanlık güven aralığı, 449 olayda 29-32 isabet
demek olan uç varyansın ta kendisi. ESKİ'nin +%25,7'si de gerçek bir kâr değil (K57'nin dersi:
"13 olayda +%1028 ROI ama tamamı tek bir 6/6'dan"). **Okunabilir tek sayı ayak isabeti:
+0,020 ayak/kupon, GA sıfırı içeriyor.**

### (f) YAPISAL DERS — tavan, beşinci kez

Kalibrasyonda **−0,0214** (36 kat) kazanç, kuponda **+0,020 ayak/kupon** (sıfırdan
ayrılamıyor). K98-h'nin tavanı bir kez daha, bu sefer **olasılık kalitesi** ekseninde:

> kapsamı genişlet (K98-h) · ayak azalt (K108) · geç kur (K111) · bot1'in sesini kıs (K112)
> · **olasılığı belirgin biçimde iyileştir (K129)** — beşinde de isabet artıyor, para
> değişmiyor.

**Tavan bir kupon-şekli özelliği değil, hatta bir olasılık-kalitesi özelliği de değil.
Piyasa özelliği.** Altı ayaklı bir çarpımda %2'lik bir olasılık iyileşmesi, kesinti duvarının
yanında ölçülemez kalıyor.

### (g) DOKUNULMAYANLAR

`agf_harman.py` ve `agf_kupon.py` yeni ve salt-okunur; `altili_backtest.py` yalnız import
edildi, **değiştirilmedi.** Config, dağıtıcı, ağırlık, canlı akış, **kuponlar** — hiçbiri
değişmedi. Kullanıcı "mevcut kuponlarımıza şimdilik dokunmasın" demişti; dokunulmadı.

---

## 2026-08-27 — K130: VERİ KUSURU — `ganyan_muhtemel` bir "muhtemel oran" DEĞİL, kapanış fiyatının kopyası

**K130 — `katilim.csv`'de `ganyan_muhtemel` ile `ganyan_kapanis` 6 yılın **%100'ünde** birebir
aynı. Yani modelin "kupon anındaki piyasa" sandığı sütun, aslında **kapanış fiyatı**. Canlı
sistem etkilenmiyor (o `oran_log`'tan gerçek zamanlı oran okuyor) ama **BACKTEST'lerin piyasa
terimi iyimser** ve α'nın anlamı sanıldığından farklı.** K129 çalışırken tesadüfen bulundu.

### (a) ÖLÇÜM

| yıl | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| `muhtemel == kapanis` | %100 | %100 | %100 | %100 | %99,97 | %100 |

n = 342.986 at-satırı. Ortalama mutlak fark **0,0007**.

### (b) SEBEP BULUNDU

`duzlestir.py` iki sütunu iki AYRI kaynaktan okuyor ve ikisi de `GANYAN` alanı:
- satır 107: `ganyan_muhtemel` ← **program** feed'inin `GANYAN`'ı
- satır 159: `ganyan_kapanis` ← **sonuç** feed'inin `GANYAN`'ı

Doğrudan kontrol (26 Ağu 2026 İSTANBUL, 115 ortak at-satırı): program GANYAN = sonuç GANYAN
**%99,1**. Yani **arşivdeki program sayfaları koşudan SONRA çekilmiş** (ya da TJK program
sayfasını kapanış oranıyla günceller) → "program oranı" aslında kapanış oranıdır.

K3'te (satır 176) *"`GANYAN` = canlı muhtemel"* yazılmış ve o günden beri öyle sanılmış.
K1 döneminde (satır 54) *"ganyan muhtemel mi kapanış mı teyit"* diye bir yapılacak vardı —
**hiç yapılmamış.** Şimdi yapıldı.

### (c) NE ETKİLENİYOR, NE ETKİLENMİYOR

**ETKİLENMİYOR — canlı akış.** `altili_canli.py` / `gunluk.py` kuponu kurarken oranları
`oran_log`'tan (gerçek zamanlı, `dk_kala` damgalı) okuyor. Canlı kupon üretimi doğru fiyatla
çalışıyor. K109/K110'un sürüklenme ölçümleri de `oran_log` tabanlıydı → **geçerli.**

**ETKİLENİYOR — backtest'in piyasa terimi.** `model.py` ve `altili_olasilik.py`
`ganyan_muhtemel` kullanıyor; o da kapanış olduğuna göre:
1. **α = 0,19'un anlamı değişiyor:** "bot1, KAPANIŞ fiyatının üstüne %19 katıyor". Bu,
   erken bir muhtemel oranın üstüne katmaktan **çok daha zor** bir sınav. Yani bot1
   sanıldığından *daha* değerli, α'nın küçüklüğü de daha anlaşılır.
2. **Backtest ROI'leri iyimser:** kupon ayak 1'den önce kurulur; ayak 2-6'nın kapanış
   fiyatı o an YOKTUR. K52/K57/K92/K122'nin backtest sayıları bu bilgiyi kullanıyor.
   Bu, K97'nin sızıntısının bir başka yüzü ve **K111'in "tam kupon simülasyonu imkânsız"
   tespitiyle aynı ailedendir** — ama şimdiye kadar `ganyan_muhtemel`'in temiz olduğu
   sanılıyordu.
3. **K3'ün fizibilite gerekçesi çürüdü:** *"muhtemel oran ilk koşudan saatler önce dolu →
   kupon baştan kurulabilir"* (satır 652). O sütun saatler önce dolu değil; sonradan dolmuş.

### (d) HİÇBİR ŞEY DÜZELTİLMEDİ — bilerek

Kullanıcı "mevcut kuponlarımıza şimdilik dokunmasın" dedi ve bu, veri hattına dokunmayı da
kapsar. Ayrıca düzeltmenin doğru yolu belli değil: gerçek bir erken oran **arşivde yok**
(yalnız 2026 Temmuz'dan beri `oran_log`'ta var). Yani geçmiş backtest'ler geriye dönük
temizlenemez. Seçenekler BEKLEYENLER #20'ye ön-kayıtlı ölçütle yazıldı.

**ÖNEMLİ — bu, geçmiş kararları geçersiz KILMAZ:** negatif sonuçlar iyimser bir zeminde
alınmıştı; zemin gerçekte daha kötüyse **negatifler daha da güçlenir.** Riskli olan yalnız
POZİTİF görünen sayılardır (ör. backtest'te artı çıkan ROI hücreleri) — ve zaten hiçbiri
istatistiksel olarak sıfırdan ayrılamamıştı.


## 2026-08-27 — K131: "iyileştirilmiş bot1 ile yeni kupon kuralım" — ÖLÇÜLDÜ, DÜŞTÜ. Ama gerekçe doğruydu

**K131 — Kullanıcının önerisi mantıken doğruydu: α darboğazı yalnız HARMANDA var, saf bot1
kuponunda yok. Ölçüldü. İki cevap çıktı: (a) bot1'i iyileştirmek bot1 kuponunu iyileştirmiyor
(+0,024 ayak/kupon, GA sıfırı içeriyor) — etki doğru yönde ama çok küçük; (b) **bot1 kuponu
zaten bot2 kuponundan çok daha kötü** (−0,657 ayak/kupon, 9 vs 32 altı). Üstüne, beklenmedik
bir yan bulgu: **AGF tek başına ganyan fiyatının yerini tutuyor.**** Araç: `kod/bot1_kupon.py`
(salt-okunur). Ölçüt mühürlendi. 449 OOS olay (2025-26).

**Kullanıcı (27 Ağu):** *"testte isabet artışı getiren şeyleri sadece bot1'e yeni parametrelerle
yeni bir kupon türü için neden kullanmayalım?"* — Soru yerindeydi ve sorulmamıştı.

### (a) ÇAPA — üretim birebir yeniden üretildi

Betiğin sıfırdan kurduğu bot1/bot2, `altili_olasilik_bot1.csv` ile ortalama mutlak fark
**0,00000**. İngiliz α=+0,191 γ=+0,975 · Arap α=+0,217 γ=+0,909 (üretimle aynı).

### (b) SONUÇ TABLOSU (kapsam 0,75 · maxKombo 96, 449 olay, eşit bedel)

| kupon puanı | ort. bedel | **ayak isabeti** | 6/6 | ROI |
|---|---|---|---|---|
| **bot2 (üretim)** | 118 TL | **3,624** | **32** | +%25,7 |
| bot1 (mevcut) | 120 TL | **2,967** | 9 | −%64,7 |
| **bot1+ (etkileşim+spline)** | 120 TL | **2,991** | 8 | −%88,0 |
| bot1+ ⊕ AGF | 114 TL | 3,619 | 30 | −%37,0 |

### (c) HÜKÜMLER (birincil ölçü AYAK İSABETİ; Bonferroni %98,33 GA)

| kıyas | ayak farkı | GA | hüküm |
|---|---|---|---|
| **BİRİNCİL: bot1+ − bot1** | **+0,0245** | [−0,051, +0,102] | **DÜŞTÜ** |
| bot1+⊕AGF − bot1 | +0,6526 | [+0,523, +0,777] | GEÇTİ |
| bağlam: bot1 − bot2 | **−0,6570** | [−0,788, −0,529] | bot1 BELİRGİN KÖTÜ |

K900 hücresinde de aynı: birincil +0,0089 [−0,074, +0,089] → düştü.

### (d) NEDEN — ve mekanizma tam olarak tutuyor

Kullanıcının mantığı doğruydu: **α=0,19 darboğazı harmana özgüdür**, saf bot1 kuponunda
iyileşmenin %100'ü geçer. Ama geçen miktarın kendisi küçük:

K128 bot1'i **−0,0046 log-loss** iyileştirmişti — bu, galip olasılığında ~%0,25'lik bir
düzelme. Altı ayakta beklenen ayak kazancı ~0,02. **Ölçülen: +0,0245.** Yani mekanizma
birebir tutuyor; sorun aktarımda değil, **dozda.**

**K129'un dozu bunun 36 katıydı ve o da kuponda +0,020 vermişti.** İki bağımsız yoldan aynı
duvar: olasılık kalitesindeki iyileşmeler kupona geçmiyor.

### (e) ASIL SÜRPRİZ — AGF, ganyan fiyatının YERİNE geçiyor

`bot1+ ⊕ AGF` harmanında ganyan fiyatı **hiç yok**; yalnız oran-kör model + havuz şekli.
Sonuç: ayak isabeti **3,619** — üretim bot2'nin **3,624**'üyle neredeyse birebir aynı.

Yani **AGF tek başına, devig edilmiş ganyan fiyatının yaptığı işi yapıyor.** (K129 bunu
log-loss'ta göstermişti: AGF 1,7817 vs ganyan kapanış 1,8047; burada kupon düzeyinde de
görünüyor.) Harman ağırlıkları da bunu söylüyor: w_bot1+ = +0,055, w_AGF = **+1,044** —
bot1 yine sesini kaybediyor, sadece partneri değişti.

**Pratik değeri sınırlı ama gerçek:** AGF 3,5 saat öncesinden bellidir ve değişmez (K129,
ρ=0,9999); ganyan oranı ise kupon anıyla kapanış arasında medyan %12,7 kayar (K110).
Yani **AGF, ganyan fiyatının kupon anında sahip OLMADIĞIMIZ hâlinin yerine geçebilecek,
kupon anında sahip OLDUĞUMUZ bir vekil.** Bu, K130'un açtığı sorunun (backtest'in
iyimser fiyat kullanması) olası bir çözümüdür — BEKLEYENLER #20 ile birleştirildi.

### (f) NE OLMADI

ROI sütunu okunmadı ve okunmamalı: aynı tabloda `kapsam0,9·K288` hücresinde bot1+ **+%28,1**,
bot1 **−%81,8** görünüyor — 15 vs 13 isabetle. Bu, K122'nin uyardığı savrulmanın ta kendisi.
Hüküm ayak isabetinden verildi.

**Canlıya hiçbir şey alınmadı, kuponlara dokunulmadı.** `bot1_900`/`bot1_1800` kolları
olduğu gibi duruyor; K131 onların emekliliği hakkında da bir şey söylemez (o karar K118'de
kullanıcıya bırakılmıştı).


## 2026-08-27 — K132: kullanıcı K131'in kusurunu yakaladı — düzeltildi, sonuç değişmedi

**K132 — Kullanıcı sordu: *"sadece bot1 için ölçmedin mi fikrimi, yani kamudan asla sızıntı
olmadan"*. Denetlendi: PUANDA sızıntı yoktu ama **DAĞITICI AYARLARINDA vardı** — K131 bot1'i
bot2'nin eşikleriyle yarıştırmıştı. Ölçek-bağımsız açgözlü dağıtıcıyla ve 3,4 kat daha çok
olayla (1.526) yeniden ölçüldü. **Kusur gerçekti (−0,27 ayak) ama sonucu değiştirmedi.**
Araç: `kod/bot1_kupon2.py` (salt-okunur).**

### (a) DENETİM — iki yerde sızıntı arandı

1. **Puanda: YOK.** `select_scope` yalnız ırk/pist/tek-galip/saha filtreler. FEAT'teki 17
   özelliğin hiçbiri orandan türemiyor. bot1 gerçekten oran-kör. ✓
2. **Dağıtıcıda: VARDI.** `kupon_kur` MUTLAK eşikler kullanıyor (banker ≥0,70 · kapsam ≥0,75)
   ve bunlar **bot2'nin olasılık ölçeğine göre** seçilmiş. bot1'in olasılıkları daha düz →
   banker neredeyse hiç tetiklenmiyor, kupon hep bütçe tavanına çarpıp budanıyor.
   **K131 bot1'i bot2'nin elbisesiyle yarıştırdı.** Kullanıcı "yeni parametrelerle" demişti.

### (b) DÜZELTME — açgözlü (K65) ölçek-bağımsızdır

`kupon_kur_acgozlu` hiçbir mutlak eşik kullanmaz; yalnız bütçe dolana dek kazanç/bedel
oranına göre at ekler. Bu yüzden bot1'i de bot2'yi de aynı biçimde ele alır. Sistemde
zaten vardı (K65), bu ölçüm için uydurulmadı.

| bütçe | puan | ort. bedel | **ayak isabeti** | 6/6 | ROI |
|---|---|---|---|---|---|
| K96 | bot2 | 118 TL | **3,700** | **69** | −%68,1 |
| K96 | bot1 | 118 TL | 3,223 | 23 | −%64,8 |
| K96 | bot1+ | 118 TL | 3,204 | 16 | −%48,5 |
| K900 | bot2 | 1.077 TL | **4,455** | **235** | −%63,4 |
| K900 | bot1 | 1.077 TL | 4,065 | 130 | −%17,1 |
| K900 | bot1+ | 1.078 TL | 4,049 | 131 | −%55,0 |

### (c) HÜKÜMLER (ayak isabeti, Bonferroni %98,33 GA, 1.526 olay)

| | K96 | K900 |
|---|---|---|
| **H1 BİRİNCİL: bot1+ − bot1** | **−0,019** [−0,063, +0,026] **düştü** | **−0,016** [−0,058, +0,027] **düştü** |
| H2: bot1 − bot2 (adil dağıtıcı) | **−0,477** [−0,545, −0,411] | **−0,390** [−0,451, −0,328] |
| H3: kapsam − açgözlü (bot1) | **−0,273** [−0,324, −0,219] | — |

**H3 kullanıcıyı doğruluyor:** kapsam dağıtıcısı bot1'i gerçekten cezalandırıyormuş
(−0,27 ayak). Ama bu handikap kaldırılınca bile **bot1 hâlâ bot2'nin 0,48 ayak gerisinde.**

**H1 iki bütçede de düştü ve işaret K131'dekinin TERSİNE döndü** (+0,024 → −0,019). İkisi de
sıfırdan ayrılamıyor → **bot1'i iyileştirmenin kupona etkisi yok.** 3,4 kat daha büyük
örneklemde de yok.

### (d) TEK UMUT VERİCİ SAYI — ve tek bir bilete dayanıyor

K900'de bot1 **−%17,1**, bot2 **−%63,4**. 46 puanlık fark, GA [−7,7, +150,6] (sıfırı içeriyor).
Dayanıklılık testi (K127'nin yöntemi):

| | bot1 K900 | bot2 K900 |
|---|---|---|
| tüm ödemeler | **−%17,1** | −%63,4 |
| en büyük 1 ödeme çıkarılırsa | **−%49,9** | −%64,7 |
| en büyük 3 çıkarılırsa | **−%65,7** | −%67,0 |
| en büyük 5 çıkarılırsa | −%69,7 | −%68,6 |

bot1'in en büyük ödemesi **539.029 TL** — tek bilet. Çıkarılınca 33 puan buharlaşıyor; üç
çıkarılınca bot2'nin **ALTINA** düşüyor. bot2'nin ROI'si ise oynamıyor (−63,4 → −68,6).

**Hüküm: bot1'in para üstünlüğü bir piyango biletidir.** K57 (YURİBOYKA), K72, K127'nin
aynı deseni — dördüncü kez.

### (e) SONUÇ

Kullanıcının fikri **iki ayrı gerekçeyle** düşüyor, ve ikisi de bağımsız:
1. bot1'i iyileştirmenin kupona etkisi ölçülemiyor (doz çok küçük — K128'in −0,0046
   log-loss'u ~0,02 ayak eder; ölçülen ±0,02, sıfırdan ayrılamıyor).
2. **Başlangıç noktası zaten yarım ayak geride** ve bu, dağıtıcı adil kılınınca da geçerli.

**Kullanıcının haklı olduğu kısım kayda geçti:** dağıtıcı bot1 için yanlış ayarlıydı ve bu
K131'de görülmemişti.

**CANLI KOLLAR ETKİLENMİYOR — kontrol edildi:** `altili_canli.KONFIG`'de `bot1_900` ve
`bot1_1800`'in ikisi de zaten **`dagitim: "acgozlu"`** kullanıyor, `kapsam` değil. Yani K132'nin
bulduğu handikap canlı bot1 kollarında YOK; onlar başından beri ölçek-bağımsız dağıtıcıyla
çalışıyor. Yapılacak bir iş yok; bu satır "acaba onlar da mı bozuk" sorusunu kapatmak için.

**Canlıya hiçbir şey alınmadı, kuponlara dokunulmadı.**


## 2026-08-27 — K133: BEKLEYENLER #19 — birleşim KAPIYI GEÇTİ (oturumun ilk geçişi), ama kupona yine geçmiyor

**K133 — B1 ∪ B2 birleşimi ön-kayıtlı kapının üçünü de sağladı: α 0,190→0,196, Bot2 OOS
1,6987→1,6976, fark −0,0011 %95 GA [−0,0021, −0,0001] sıfırın altında. **GEÇTİ.** Ve
toplanabilirlik 0,99 çıktı — B1 ile B2 **bağımsız**, benim "eşdoğrusaldır" beklentim YANLIŞ.
Ama kupon sorusu K132'de zaten cevaplanmıştı: aynı birleşim kuponda −0,019 ayak (GA sıfırı
içeriyor). Yani **kalibrasyon kapısı geçildi, para kapısı geçilmedi** → #19-A KAPANDI.**
Araç: `kod/model_deney2.py` (salt-okunur). Ölçüt mühürlendi. Çapa 4/4 birebir tuttu.

### (a) #19-A — SONUÇ

| varyant | alpha | Bot1 OOS | Bot2 OOS | Δ Bot2 | %95 GA | hüküm |
|---|---|---|---|---|---|---|
| T taban | +0,190 | 1,8594 | 1,6987 | — | — | — |
| B1 etkileşim | +0,194 | 1,8548 | 1,6981 | −0,0006 | [−0,0010, −0,0002] | GEÇTİ |
| B2 spline | +0,191 | 1,8546 | 1,6982 | −0,0005 | [−0,0013, +0,0004] | düştü |
| **AB = B1 ∪ B2** | **+0,196** | **1,8500** | **1,6976** | **−0,0011** | **[−0,0021, −0,0001]** | **GEÇTİ** |
| C1 sıra-patlatmalı | +0,220 | 1,8710 | 1,6989 | +0,0002 | [−0,0002, +0,0007] | düştü |

*(B1 tek başına da geçiyor; K128'de düşmesinin sebebi 9 varyantlık Bonferroni'ydi. Tutarlı.)*

### (b) BEKLENTİM YANLIŞ ÇIKTI — ve bu iyi haber

BEKLEYENLER #19-A'ya şunu yazmıştım: *"Beklenti: düşük. B1 ve B2 aynı şeyi iki farklı yoldan
yakalıyor → büyük olasılıkla eşdoğrusal."*

**Ölçüm:** B1 tek başına bot1'i −0,0046, B2 −0,0048 iyileştiriyor; **birlikte −0,0094.**
Toplanabilirlik oranı **0,99** → **tam bağımsız.** Etkileşimler ve spline'lar doğrusal-olmayanlığın
iki AYRI yüzünü yakalıyormuş: biri değişkenler ARASI, öteki değişken İÇİ eğrilik.

### (c) AMA BÜYÜKLÜK — abartmamak için

Bot2'nin piyasa üzerindeki **toplam** katkısı 1,7053 − 1,6987 = **0,0066**. AB bunun üstüne
0,0011 ekliyor, yani modelin piyasaya karşı kenarını **~%17 büyütüyor**. Göreli olarak
kayda değer; **mutlak olarak hâlâ mikroskobik.**

Kıyas: K129'da AGF **−0,0214** vermişti (bunun **19 katı**) ve kuponda hiçbir şey değişmemişti.

### (d) KUPON SORUSU ZATEN CEVAPLANMIŞTI

`bot1_kupon.py`'nin `tasarim()`'i **tam olarak** B1 ∪ B2'dir (17 FEAT + 5 etkileşim +
13×3 spline). Yani K131/K132'nin "S2 = bot1+" varyantı bu birleşimin ta kendisiydi:

| | ayak farkı | %98,33 GA |
|---|---|---|
| K132, açgözlü K96 | **−0,019** | [−0,063, +0,026] |
| K132, açgözlü K900 | −0,016 | [−0,058, +0,027] |

**Sıfırdan ayrılamıyor.** → **#19-A KAPANDI:** kalibrasyon kapısı geçildi, para kapısı geçilmedi.
Canlıya alınması için bir gerekçe YOK.

### (e) #19-B — SORULAMADI, kol kapanıyor

"α'yı yükselten şey doğruluk değil, piyasadan FARKLILIK" hipotezi. Beş varyantın betimleyici
tablosu:

| varyant | Bot1 OOS | piyasadan uzaklık | alpha |
|---|---|---|---|
| taban | 1,8594 | 0,2293 | +0,190 |
| B1 | 1,8548 | 0,2287 | +0,194 |
| B2 | 1,8546 | 0,2282 | +0,191 |
| AB | 1,8500 | 0,2275 | +0,196 |
| **C1** | **1,8710** | **0,2323** | **+0,220** |

α~uzaklık korelasyonu +0,871 · α~log-loss +0,826. Ön-kayıtlı ölçüt biçimsel olarak
"destekliyor" diyor **ama bu okuma dürüst değil:**
1. **n=5** ve ölçüt zaten "hüküm üretmez" diye yazılmıştı (madde 5).
2. İki korelasyon **birbirine çok yakın** (0,871 vs 0,826) → ayırt etmiyor.
3. **Desenin tamamını tek nokta (C1) taşıyor.** Diğer dördü uzaklıkta 0,2275-0,2293,
   α'da 0,190-0,196 aralığında sıkışık; C1 çıkarılırsa desen kalmıyor.

**Bu tasarımla soru cevaplanamaz.** Cevaplanabilmesi için doğruluğu SABİT tutup uzaklığı
kasten değiştiren varyantlar üretmek gerekir — ayrı ve pahalı bir iş.

**KARAR: #19-B kapanıyor.** Gerekçe K128'den aynen: bu kol kâr vaadi değildi; AGF 19 kat
büyük bir kazançla bile kuponu oynatmadı, dolayısıyla α'yı birkaç puan yükseltmenin para
karşılığı ölçülemeyecek kadar küçüktür. Yeniden açmak için yeni MEKANİZMA gerekir.

### (f) DOKUNULMAYANLAR

Ölçüm sırasında canlı ANKARA/KOCAELİ kartı akıyordu. `model_deney2.py` yalnız okur; hiçbir
dosyaya yazılmadı, canlı yola/kuponlara dokunulmadı.


## 2026-08-27 — K134: BEKLEYENLER #17 ve #16 — teşhis ilerledi, ikisi de ÖLÇÜLEMEZ olarak kapandı

**K134 — #17 (7'Lİ PLASE): K125'in varsayımı YANLIŞMIŞ, düzeltildi. Ayaklar "plase alanlar"
değil **İLK 2**'dir; buna çıkanlar ve ekürie ortakları eklenir. Doğrulama %26 → **%51,4**.
Pencere (K94 kuralı) DOĞRU çıktı. Ama kalan %48,6 çözülemedi → kalite kapısı (%90) hâlâ
geçilemiyor. #16 (TABELA, SIRALI 5'Lİ): birim fiyatın neden bulunamadığı kesinleşti —
**bu bahisler küçük sahalı koşularda hiç oynatılmıyor**, dolayısıyla taban hiç dövülmüyor.
İkisi de KAPANDI.** Salt-okunur teşhis; canlı kart akarken yapıldı, hiçbir dosyaya yazılmadı.

### (a) #17 — 7'Lİ PLASE ayak tanımı ÇÖZÜLDÜ (kısmen)

K125'te olayların yalnız %26'sı doğrulanıyordu ve ben sebebi "pencere yanlış olabilir" diye
tahmin etmiştim. **Tahminim yanlıştı.** Adaylar tek tek sınandı (3.891 olay, 6 yıl):

| ayak kümesi varsayımı | 7/7 doğrulanan |
|---|---|
| plase alanlar (K125'in varsayımı) | **%0,0** |
| ilk 1 (kazanan) | %0,0 |
| ilk 3 | %0,0 |
| **ilk 2** | **%28,5** |
| ilk 2 + çıkanlar (kosmaz) | %29,7 |
| **ilk 2 + ekürie ortakları** | **%49,0** |
| **ilk 2 + çıkanlar + ekürie** | **%51,4** |

**PENCERE DOĞRUYMUŞ:** kartın bütün 7'li dilimleri tarandı; eşleşen olayların **%100'ü**
varsayılan pencerede (temettünün yayımlandığı koşuda biten 7 ardışık koşu). Başka hiçbir
dilim hiç eşleşmedi. K94'ün kuralı bu bahiste de geçerli.

**Nasıl bulundu:** eşleşmeyen ayaklardaki "fazladan" atların bitiş dereceleri incelendi —
3.:358, 4.:333, 5.:358, 6.:323, 7.:235... **düz dağılım.** Sonuçla ilgisi olmayan bir şey
demek bu; ekürie (birlikte oynanan atlar) imzası. `katilim.csv`'de `ekuri` sütunu vardı ve
doğruladı. Ayrıca "eksik at" (ilk 2'de olup komboda olmayan) sayısı **3.889 olayda yalnız 2**
— yani ilk 2 her zaman kombonun içinde.

**KALAN %48,6 ÇÖZÜLEMEDİ.** Muhtemelen beraberlik ve TJK'nın yayımlamadığı başka ödeme
kuralları. **Kalite kapısı (%90, K124 madde 7) geçilemiyor → kesinti ölçülemez → #17 KAPANDI.**

### (b) #16 — TABELA ve SIRALI 5'Lİ: birim neden bulunamıyor, kesinleşti

Birim fiyatı arşivden okumanın tek yolu tabanın dövülmesi (K124-EK E1). ÇİFTE'de işe yaramıştı.
Burada işe yaramamasının sebebi bulundu — **bu bahisler küçük sahalı koşularda HİÇ oynatılmıyor:**

| bahis | saha ≤6 koşularda olay | saha >6'da asgari temettü (2021→2026) |
|---|---|---|
| GANYAN (kontrol) | var, yılda 23-66 olay, **1,05 sabit** | 1,05 sabit ✓ |
| TABELA BAHİS | **hiç yok** | 6,29 → 3,37 (dalgalı, taban yok) |
| TABELA SIRASIZ | **hiç yok** | 0,21 → 3,15 (sürükleniyor) |
| SIRALI 5 Lİ | **hiç yok** | 13,0 → 325,6 (sürükleniyor) |

Küçük saha yok → temettü hiçbir zaman tabana inmiyor → birim okunamıyor. **Yapısal, geçici
değil.** TJK resmî tarifeyi yayımlamadıkça (K86) bu üç bahsin kesintisi ölçülemez → **#16 KAPANDI.**

*(TABELA SIRASIZ'ın 2021 asgarisi 0,21 TL — hiçbir birim fiyatın altında. O satır ayrıca
iade/teselli kirlenmesi taşıyor; taban yöntemi orada iki ayrı sebeple çalışmıyor.)*

### (c) YAN BULGU — ÜÇLÜ BAHİS'in 2021-22 birimi 1,25 TL

Küçük sahalı koşularda ÜÇLÜ BAHİS'in asgarisi **2021'de 1,31 (8 olay), 2022'de 1,31 (7 olay)**
— yığılma var, yani taban. **1,31 = 1,25 × 1,05.** Bu, K124'ün bağımsız yoldan çıkardığı
"birim ≥ 1,25" alt sınırıyla **birebir tutuyor.** 2023'ten sonra sürüklenmeye başlıyor
(2,36 → 10,50) → tarife yükselmiş, 2026 değeri hâlâ bilinmiyor.

Küçük ama gerçek: **arşivden ikinci kez bir egzotik bahsin birim fiyatı okundu** (birincisi
PLASE İKİLİ 2,00 TL, K124).

### (d) İKİSİNİN DE YENİDEN AÇILMA ŞARTI

TJK'nın resmî 2026 tarifesi bulunursa #16 derhal ölçülebilir. #17 için ayrıca ödeme kuralının
(beraberlik/özel durumlar) belgelenmesi gerekir. **"Bir daha bakalım" gerekçe değildir.**


## 2026-08-27 — K135: BEKLEYENLER #5 (favori-devri kuralı) — ÖLÇÜLDÜ, etkisi SIFIR, canlı koda DOKUNULMADI

**K135 — Kural 4.090 kâğıt ayağında 6 ayağı kurtarırdı (%0,147). Ama **altısında da diğer
ayaklar tutmamıştı** → en iyi ihtimalle 5/6, Altılı'da 5/6 ödemez. **Para sonucuna etkisi TAM
OLARAK SIFIR.** Canlı puanlayıcı değiştirilmedi; yerine kalıcı bir denetim aracı yazıldı:
`kod/devir_kurali.py` (salt-okunur, istendiğinde koşulur).**

### (a) KURAL VE NEDEN ÖNEMSENDİ

Kupona yazdığımız bir at kupon kurulduktan SONRA çıkarsa (KOSMAZ), TJK'da o ayaktaki pay
**posta-favorisine devreder** — bilet o ayakta favoriyi yazmış sayılır. Kâğıt sistemimiz
bunu uygulamıyor: çıkan seçim "ölü seçim" oluyor. K59'dan beri bilinen bir modelleme boşluğu.

### (b) ÖLÇÜM (4.090 sonuçlanmış kâğıt ayağı)

| durum | ayak |
|---|---|
| toplam ayak | 4.090 |
| seçimimizde ÇIKAN at vardı | 155 |
| ...ama kazananı zaten yazmıştık | 91 |
| ...posta-favorisi kazanmadı → fark yok | 58 |
| **...kural ayağı KURTARIRDI** | **6 (%0,147)** |

### (c) ASIL SORU — o 6 ayak para eder miydi?

Bir ayak ancak diğer beşi de tuttuysa değerlidir. Altısı da tek tek bakıldı:

| tarih | pist | config | kurtulan ayak | diğer 5'ten kaç tuttu | sonuç |
|---|---|---|---|---|---|
| 27.07 | BURSA | dar | 4 | 1/5 | 2/6 olurdu |
| 27.07 | BURSA | orta | 4 | 2/5 | 3/6 olurdu |
| 27.07 | BURSA | acgozlu900 | 4 | 2/5 | 3/6 olurdu |
| 21.08 | BURSA | bot1_900 | 1 | 4/5 | 5/6 olurdu |
| 26.08 | İSTANBUL | bot1_900 | 6 | 4/5 | 5/6 olurdu |
| 26.08 | İSTANBUL | bot1_1800 | 6 | 4/5 | 5/6 olurdu |

**Hiçbiri 6/6 olmuyor.** Altılı'da yalnız 6/6 ödediği için **para etkisi sıfır.**

### (d) KARAR — canlı koda DOKUNULMADI, bilinçli

Kullanıcı "sistemde asla hasar olmasın" dedi ve kart o sırada canlı akıyordu. Sıfır faydası
ölçülmüş bir değişiklik için çalışan bir puanlayıcıya (`sonucla_altili`) dokunmak kötü takas.
Ayrıca kuralın yokluğu **muhafazakâr**: sicili olduğundan kötü gösterir, asla yanlış-pozitif
üretmez (K59'da da böyle yazılmıştı; şimdi sayıyla doğrulandı).

**Yerine ARAÇ yazıldı.** `kod/devir_kurali.py` aynı hesabı istenildiğinde yapar ve şu satırı
üretirse alarm verir: *"*** 6/6 OLURDU — CANLI KURALA EKLENMESİ TARTIŞILMALI ***"*.
**Yeniden açma tetiği budur:** araç o satırı üretirse #5 yeniden açılır.

### (e) NE ÖĞRENİLDİ

Sicilimiz **ayak isabeti** sütununda kupon başına ~%0,15 karamsar. 6 ayaklık bir kuponda
bu, kupon başına 0,009 ayak — ölçüm gürültüsünün çok altında. Yani K122/K131/K132'nin ayak
isabeti kıyasları bu kusurdan etkilenmiyor.


## 2026-08-27 — K136: BEKLEYENLER #20 yapıldı — uyarı koda yazıldı, iyimserliğin BÜYÜKLÜĞÜ ölçüldü

**K136 — K130'un bulduğu kusur için önerilen "1 + 2" uygulandı. (1) Dört dosyaya uyarı
eklendi — **yalnız yorum**, AST eşitliği kanıtlanarak, atomik yazımla, canlı kart akarken.
(2) İyimserliğin büyüklüğü ölçüldü: **backtest'in 6/6 sayısı, kupon anında ulaşılabilecek
olanın ~%43 üstünde.** Canlı akışa ve kuponlara dokunulmadı.**

### (a) PARÇA 1 — uyarı koda yazıldı (davranış DEĞİŞMEDİ, kanıtlandı)

`model.py` · `altili_olasilik.py` · `altili_backtest.py` · `duzlestir.py` — dördüne de aynı
22 satırlık uyarı bloğu eklendi.

**GÜVENLİK YÖNTEMİ (canlı kart akıyordu, ANKARA/KOCAELİ, 4 koşu bekliyordu):**
1. Her dosyanın **AST'si önce ve sonra karşılaştırıldı**; eşit değilse yazılmayacaktı.
   Dördünde de **birebir aynı** çıktı → davranış değişmediği kanıtlandı, tahmin edilmedi.
2. Yazım **atomik** yapıldı (`os.replace`) → çalışan bir süreç asla yarım dosya göremez.
3. Doğrulama: 88 satır eklendi, **hepsi yorum**, **0 satır silindi**, canlı yolun kullandığı
   on modülün onu da (`takip`, `gunluk`, `altili_canli`, `bekci`, `rapor_ortak` dahil)
   sorunsuz import edildi.

### (b) PARÇA 2 — iyimserlik NE KADAR? Ölçüldü.

**Ganyan oranı kupon anıyla kapanış arasında çok kayıyor** (canlı `oran_log`, 486 koşu):

| dk_kala | at | Spearman ρ (o an ↔ son) | medyan mutlak değişim | %10'dan fazla oynayan |
|---|---|---|---|---|
| 20-40 dk | 4.295 | **0,832** | **%27,7** | **%79,3** |
| 40-70 dk | 7.684 | 0,780 | %33,3 | %84,9 |
| 70-120 dk | 11.790 | 0,712 | %38,2 | %86,9 |
| 120+ dk | 8.845 | 0,647 | %43,7 | %88,0 |

**Kıyas (K129):** AGF aynı pencerede ρ=**0,9999**, ortalama fark **0,05 puan**.
İki fiyat aynı yarışa bakıyor ama biri fırtına, öteki kaya.

**BÜYÜKLÜK KESTİRİMİ.** K111 aynı ekseni ayak düzeyinde ölçmüştü: kupon anı oranıyla ayak
isabeti **%56,8**, geç oranla **%60,3** (+3,5 puan, %95 GA [+0,8, +5,9], McNemar p=0,0003).
Backtest altı ayağın altısında da geç (kapanış) oranı kullandığına göre:

> (0,603 / 0,568)^6 = **1,43**
> → **backtest'in 6/6 sayısı, kupon anında ulaşılabilecek olanın ~%43 üstünde.**

**Bu bir kestirimdir, ölçüm değil:** K111 "5 dk kala" ile kıyaslamıştı, kapanış onun biraz
ötesi; ayrıca ayaklar bağımsız varsayıldı. Mertebe sağlam, nokta değeri değil.

### (c) NE YAPILMADI — ve neden

**Backtest'in fiyat kaynağı DEĞİŞTİRİLMEDİ.** `altili_backtest.py` canlı yolun da kullandığı
tek kaynak; oradaki bir hata günlük kupon üretimini bozar. Kullanıcı "sistemde asla hasar
olmasın" dedi ve kart akıyordu. Ayrıca geçmiş geriye dönük temizlenemez: gerçek erken oran
arşivde **yok**, yalnız Temmuz 2026'dan beri `oran_log`'ta var.

**Yerine kalıcı DÜZELTME NOTU:** bundan sonra backtest'ten çıkan her 6/6 sayısı ve ROI,
*"kupon anında bu kadarına ulaşılamazdı"* kaydıyla okunmalıdır. Kaba düzeltme çarpanı
**6/6 için ~1/1,43**. Bu not `altili_backtest.py`'nin başındaki uyarı bloğunda duruyor.

### (d) GEÇMİŞ KARARLAR İÇİN NE DEĞİŞİR

**Negatif sonuçlar GÜÇLENİR.** Hepsi iyimser bir zeminde alınmıştı; gerçek zemin daha
kötüyse "işe yaramıyor" hükümleri daha da sağlamlaşır. K52, K57, K65, K68, K92, K98, K101,
K108, K117, K120 — hiçbiri etkilenmiyor.

**Risk yalnız ARTI görünen hücrelerde.** Örnek: K131/K132'de `orta` hücresi bazı kesitlerde
+%25,7 ROI gösteriyordu. Bu sayılar zaten sıfırdan ayrılamıyordu (GA çok geniş) ve şimdi
ayrıca ~%43 şişkin oldukları biliniyor. **Hiçbir pozitif iddia bu sayılara dayandırılmamıştı**
— K122 zaten "ham ROI pistleri kıyaslamak için KULLANILAMAZ" demişti.


## 2026-08-27 — K137: BEKLEYENLER #21 ve #3 yapıldı — AGF gözlem raporu + defter.html K55 diline geçti

**K137 — İki rapor işi de tamamlandı, canlı kart akarken, sisteme hasar vermeden.
#21: AGF "ikinci görüş" **ayrı bir sayfa** olarak üretildi (`raporlar/agf_gozlem.html`) —
`altili_canli.py` ve `rapor_ortak.py`'ye **hiç dokunulmadı**. #3: `defter.py`'nin `html_yaz`'ı
K55 ortak görsel diline geçirildi; verinin **birebir aynı kaldığı kanıtlandı.****

### (a) #21 — AGF gözlem raporu: sütun yerine AYRI SAYFA, bilinçli

Kullanıcı "raporlarda ikinci bir görüş sütunu" istemişti. Sütunu mevcut rapora eklemek
`altili_canli.py`'yi (65 KB, günlük kupon üreticisi) ya da `rapor_ortak.py`'yi (üç raporun
ortak temeli) değiştirmeyi gerektiriyordu. Kullanıcı **"sistemde asla hasar olmasın"** dedi ve
kart o sırada canlı akıyordu. **Aynı bilgi, sıfır riskle:** `kod/agf_rapor.py` hiçbir mevcut
dosyayı okumaz-yazmaz, yalnız YENİ bir çıktı üretir.

**İlk sonuçlar (187 ayak · 41 Altılı · 14 gün):**

| | değer |
|---|---|
| AGF'nin 1. atı kazandı | %28,9 |
| bizim seçimimiz tuttu | %50,8 *(biz 2-3 at yazıyoruz, doğrudan kıyas değil)* |
| **AYRIŞMA** (AGF'nin favorisi bizde yok) | **54 ayak** |
| &nbsp;&nbsp;ayrışmada AGF haklı | **9** |
| &nbsp;&nbsp;ayrışmada BİZ haklı | **27** |

**Ayrıştığımız yerde biz 3 kat daha sık haklıyız.** Bu, K129'un "AGF'yi kupona katmak parayı
değiştirmiyor" bulgusuyla tutarlı ve sayfanın uyarı kutusuna yazıldı: **bu bir karar kuralı
değildir.** AGF'nin ilginç yanı doğruluğu değil, **kupon anında zaten belli olması**
(ρ=0,9999; ganyan oranı aynı pencerede medyan %27,7 kayıyor).

### (b) #3 — defter.html K55 görsel diline geçti

`defter.py`'nin `html_yaz` fonksiyonunda **beş blok** değişti: (1) `rapor_ortak` import edildi,
(2) kendi CSS'i yerine **`ro.ORTAK_CSS`** (altili.html ve paper.html'in kullandığı tek kaynak)
+ deftere özel ek sınıflar, (3) her koşu `.kart` kutusuna alındı, (4) tabloya **`sis.sira` ve
`kamu sira`** sütunları eklendi (değerler zaten hesaplanıyordu, yalnız kazanan satırında
gösteriliyordu), (5) kart kapatıldı.

**GÜVENLİK YÖNTEMİ — kart canlı akarken uygulandı:**
1. `rapor_ortak`'ın yalnız stdlib+pandas kullandığı doğrulandı → **döngüsel import riski yok.**
2. Yama önce **projenin içinde geçici bir kopyaya** (`kod_sinav/`) uygulandı — orada `KOK`
   doğru çözülüyor, yani gerçek veriyle test edildi.
3. Çıktı **geçici bir yola** yazdırıldı ve eski defter.html ile karşılaştırıldı:

| | eski | yeni |
|---|---|---|
| `<div>` dengesi | 688/688 | **2088/2088** ✓ |
| tablo | 700/700 | **700/700** ✓ |
| `<tr>` satırı | 7.467 | **7.467** ✓ |
| at satırı | 6.767 | **6.767** ✓ |
| kazanan kaydı | 687 | **687, birebir aynı liste** ✓ |

**Veri birebir aynı; yalnız sunum değişti.** Ancak bundan sonra gerçek dosyaya uygulandı
(atomik yazım), sözdizimi doğrulandı, yedi canlı modülün yedisi de import edildi, geçici
klasör silindi ve `defter.html` yeniden üretilip tekrar doğrulandı.

### (c) BU OTURUMDA CANLI SİSTEME NE YAPILDI — tam liste

| dosya | değişiklik | kanıt |
|---|---|---|
| `model.py` · `altili_olasilik.py` · `altili_backtest.py` · `duzlestir.py` | **yalnız yorum** (K130 uyarısı, 88 satır) | AST önce/sonra **birebir aynı** |
| `defter.py` | `html_yaz` sunumu (5 blok) | çıktı verisi **birebir aynı** (yukarıdaki tablo) |
| **başka hiçbir dosya** | — | — |

`altili_canli.py`, `gunluk.py`, `takip.py`, `bekci.py`, `rapor_ortak.py`, `ozellik.py`,
config'ler, **kuponlar** — hiçbirine dokunulmadı. Bütün yazımlar atomik yapıldı, böylece
çalışan süreç asla yarım dosya göremez.


## 2026-08-27 — K138: "bot1 kuponlarında düşüş var" DENETLENDİ — düşüş YOK, kusur da YOK

**K138 — Kullanıcı son bir haftada bot1 kollarında düşüş gördüğünü söyledi ve git üzerinden
denetim istedi. Üç eksende bakıldı: (a) kod, (b) veri, (c) bot1'in kendi çıktısı. **Üçünde de
hiçbir sorun yok** ve düşüş de yok: son 7 gün aslında ortalamanın ÜSTÜNDE (bot1_900 3,78 vs
3,71 · bot1_1800 4,06 vs 3,91). Algının kaynağı son ÜÇ kupon (4-3-2), ve öyle bir seri
rastgele %19 olasılıkla zaten gelir.** Salt-okunur denetim.

### (a) KOD — çekirdek fonksiyon fonksiyon karşılaştırıldı

Bir hafta öncesi (`207eb99`, K112) ile bugün, **AST parmak iziyle** (yorum/docstring/boşluk
farkları gözardı; yalnız çalışan kod):

| dosya | sonuç |
|---|---|
| `model.py` | 10 blok, **hepsi aynı** ✓ |
| `ozellik.py` | 8 blok, **hepsi aynı** ✓ |
| `altili_olasilik.py` | 3 blok, **hepsi aynı** ✓ |
| `duzlestir.py` | 10 blok, **hepsi aynı** ✓ |
| `takip.py` | 11 blok, **hepsi aynı** ✓ |
| `altili_canli.py` | 4 blok değişti — hepsi **rapor/görüntü** (`html_yaz`, `toplam_blok`, `_gosterim_sirasi`, `_tur_ozeti`; K119 sadeleştirmesi) |
| `gunluk.py` | 1 blok — `getjson` (K121-EK: ağ hatasında bir kez yeniden dene) |
| `altili_backtest.py` | 2 **YENİ** dağıtıcı (`kupon_kur_acgozlu_v3`, `kupon_kur_saha`) — K115/K116'da ölçüldü, **ikisi de reddedildi ve hiç aktifleşmedi** |

Ayrıca doğrudan karşılaştırıldı: **`KONFIG` birebir aynı** (bot1_900 ve bot1_1800 dahil),
`BANKER_ESIK`/`AYRISMA_W`/`EXCL` aynı, **`FEAT` (17 özellik) birebir aynı**.

**Puanlama yolunda tek bir satır bile değişmemiş.** bot1'in kullandığı dağıtıcı
(`kupon_kur_acgozlu`) da değişmemiş.

*(Bugün K136'da dört dosyaya eklenen K130 uyarısı da bu denetime dahildi ve AST'yi
değiştirmediği burada bir kez daha doğrulandı.)*

### (b) VERİ — taze, hatasız

`katilim.csv` **0 gün eski** (bugün güncellendi), `defter.csv` bugünü içeriyor.
`takip_log.txt`'de son 7 günde **tek bir hata/uyarı satırı yok**. Bekçi üç kontrolü de
geçiyor (nabız, config kapsaması, defter kapsaması).

*(`nli_ganyan.csv` 7 gün eski ama o yalnız K94/K108'in offline ölçüm dosyası; canlı yolun
kullandığı bir şey değil.)*

### (c) BOT1'İN KENDİ ÇIKTISI — istatistiksel olarak aynı

Sessiz bozulma (dejenerasyon) aranıyorsa bakılacak yer olasılık dağılımının kendisidir:

| ölçü | 27 Ağu | tarihsel ort. (25 Tem→) |
|---|---|---|
| bot1 tepe olasılık | 0,247 | **0,247** |
| bot1 entropi | 2,147 | **2,156** |
| bot1–kamu uzaklığı | 0,323 | **0,304** |
| bot1'in 1.'si = kamunun 1.'si | %22 | %33 *(günlük salınım %7-%50)* |

**Hiçbir kayma yok.** bot1 her zamanki dağılımı üretiyor.

### (d) DÜŞÜŞ VAR MI? — hayır, tersine

**Ayak isabeti, son 7 gün vs öncesi:**

| config | öncesi | son 7 gün | fark |
|---|---|---|---|
| bot1_900 | %61,8 (n414) | %61,7 (n115) | −0,1 |
| bot1_1800 | %65,2 (n198) | %66,1 (n115) | +0,9 |

**Kupon düzeyinde (6 ayaktan kaç tuttu), son 7 gün ORTALAMANIN ÜSTÜNDE:**

| config | tüm sicil | son 7 gün |
|---|---|---|
| bot1_900 | 3,71 | **3,78** |
| bot1_1800 | 3,91 | **4,06** |

### (e) O HÂLDE ALGI NEREDEN GELİYOR — son üç kupon

| tarih | bot1_900 | bot1_1800 |
|---|---|---|
| 25 Ağu ANKARA-1 | **6/6** | **6/6** |
| 25 Ağu ANKARA-2 | 5 | **6/6** |
| 26 Ağu İSTANBUL-1 | 3 | 3 |
| 26 Ağu İSTANBUL-2 | 4 | 4 |
| 27 Ağu ANKARA-1 | **2** | **2** |

Son üç kupon: **4-3-2 (ort 3,00)**, öncesi 3,75. Ama dağılım geniş: bot1_900'ün 87 kuponunda
std **1,12** ve ayak dağılımı 1:2 · 2:9 · 3:26 · 4:28 · 5:18 · 6:4.

**Bootstrap: rastgele 3 kuponun bu kadar kötü çıkma olasılığı %19** (bot1_1800 için %7).
Yani beş seride bir görülecek bir şey. **Üstelik iki gün önce arka arkaya iki 6/6 vardı** —
aynı gürültünün öteki yüzü.

### (f) HÜKÜM

**Sistemde değişiklik gerektirecek hatalı bir durum YOK.** Kod, veri ve çıktı üçü de temiz;
düşüş 7 günlük ölçekte yok, 3 kuponluk ölçekte var ve o ölçek karar vermeye elverişli değil.

**Genel kural (kayda geçiyor):** bot1 kuponunun tek bir kuponluk standart sapması **1,12
ayak**. Üç kupona bakarak yön okumak, gürültüyü sinyal sanmaktır — bu, K57 (tek YURİBOYKA),
K72 ve K132'nin (tek 539.029 TL'lik bilet) aynı tuzağı, ters yönden.


## 2026-08-28 — K139: "Telegram bildirimi gelmedi" — boru SAĞLAM çıktı, asıl kusur GÖRÜNÜRLÜK yokluğuydu

**K139 — Kullanıcı "altılı kuruldu bildirimi gelmedi" dedi. Denetlendi: bildirim yolunun her
bileşeni çalışıyor ve test gönderimi başarılı. Asıl kusur başkaydı — **`gonder()` bütün
hataları sessizce yutuyor, dönüş değerini kimse okumuyordu**, dolayısıyla "gitti mi gitmedi
mi" sorusu **geriye dönük cevaplanamıyordu.** Görünürlük eklendi ve canlı akışta doğrulandı.**

### (a) DENETİM — her bileşen tek tek sınandı (mesaj göndermeden)

| kontrol | sonuç |
|---|---|
| 27 Ağu'da kupon kuruldu mu | ✓ 4 Altılı × 7 config = 28 kupon, 8 log satırı |
| `bildir_kupon` çağrıldı mı | ✓ 8 kez (her log satırı = bir çağrı) |
| mesaj kurulabiliyor mu | ✓ kuru çalıştırıldı: 2.547 karakter, sınır 3.900, hata yok |
| bot token (`getMe`, salt-okunur) | ✓ geçerli — `Bygr_bot` |
| hedef sohbet (`getChat`, salt-okunur) | ✓ geçerli |
| at isimlerinde HTML kıran karakter | ✓ **arşivin tamamında sıfır** (`<`, `>`, `&`) |
| canlı gönderim | ✓ **başarılı** (message_id 254) |

**Yani boru sağlamdı.** Ve K136/K137'nin bugünkü değişiklikleri 19:43 sonrasıydı;
bildirimler 13:31-18:46 arasındaydı → sebep onlar değil.

### (b) ASIL KUSUR — iki sessiz yol

```python
    except Exception:
        return False          # telegram_at.gonder: HER hatayi yutuyor
```
Dönüş değerini de hiçbir çağıran okumuyordu. **Ve** `bildir_kupon` patlarsa hata
`print(...)`'e gidiyordu — zamanlanmış görev `pythonw` ile koştuğu için print **hiçbir yere**
gitmiyor.

Sonuç: 27 Ağu'nun 8 bildiriminin gönderilip gönderilmediği **tespit edilemez** durumdaydı.

**Bu, K107'nin `takip.py`'de kapattığı hata sınıfının ta kendisi** — o taramada üç sessiz
hata bulunup `_gorunur_log`'a bağlanmıştı; **telegram yolu atlanmış.**

### (c) YAPILAN

1. **`telegram_at.gonder()`** — her sonuç `veri/takip_log.txt`'ye (takip.py ile AYNI dosya,
   kullanıcı tek yere bakıyor) yazılıyor: başarıda karakter sayısı, başarısızlıkta HTTP kodu
   ve gövdesi. **Sözleşme değişmedi:** bool döner, asla hata fırlatmaz. Log yazımı kendi
   `try`'ı içinde — log patlarsa gönderim etkilenmez. Config yoksa süreçte **bir kez** uyarır
   (botu kurmamış biri için log şişmesin).
2. **`altili_canli.py`** — `_tg_log` yardımcısı + iki `print` log'a çevrildi
   (`kupon_zamani_kur` ve `sonucla_altili`'nin except blokları).

### (d) GÜVENLİK — canlı kart akarken yapıldı (28 Ağu, 15 koşu bekliyordu)

- Hata yolları **projenin içinde geçici kopyada** sınandı: config yok → bir kez loglandı,
  ikinci çağrı tekrarlamadı; bozuk token → detayıyla loglandı; ikisinde de `False` döndü.
- **AST denetimi:** `altili_canli.py`'de yalnız **3 blok** değişti — `_tg_log` (yeni),
  `kupon_zamani_kur`, `sonucla_altili`. Başka hiçbir fonksiyona dokunulmadı.
- 7 canlı modülün 7'si de import oldu. Yazımlar **atomik** (`os.replace`).

### (e) CANLI DOĞRULAMA

```
15:15:56  telegram: gonderildi (128 karakter)     <- test
15:16:07  telegram: gonderildi (1157 karakter)    <- GERCEK kupon bildirimi
15:16:55  altili: 2 kupon kuruldu (raporlar/altili.html)
```

Üretimdeki tarama 2 kupon kurdu, bildirimi gönderdi ve **artık log'da görünüyor**.

### (f) AÇIK KALAN — ve dürüstçe söylenmeli

`telegram: gonderildi` **Telegram API'sinin 200 döndüğü** anlamına gelir; cihaza ulaştığı
anlamına gelmez. 27 Ağu'nun 8 bildirimi için hâlâ kayıt yok — o gün için soru **cevapsız
kalacak.** Bundan sonrası için cevaplanabilir; asıl kazanç bu.

**Ders (kayda geçiyor):** "sessizce False dön" bir kolaylık değil, bir kör nokta. K107 bunu
takip yolunda kapatmıştı; yan yollarda (bildirim, rapor) taranmamıştı. Benzer `except: pass`
kalıpları için ayrı bir tarama yapılabilir.


## 2026-09-02 — K140: TÜM aktif kupon türlerinin tam istatistiği + son 14 gün kıyası — DÜŞÜŞ YOK, hafif ARTIŞ var

**K140 — Kullanıcı "son iki haftada başarı oranında düşüş var gibi geliyor" dedi ve tüm aktif
kupon türlerinin ayak + kupon istatistiğini istedi. Yedi aktif config'in TAMAMI incelendi
(4.938 kâğıt ayak, 2020-07-20 → 2026-09-02). **Hiçbir config'te düşüş yok.** Havuzlanmış ayak
isabeti öncesi %57,9 → son14 %63,1 (+5,2pp, %95 GA [+2,0,+8,4]pp — sıfırı DIŞLIYOR, yani
istatistiksel olarak ANLAMLI bir ARTIŞ). Kompozisyon etkisi ayrıştırıldığında (config-eşitlikli
ortalama) artış küçülüyor ama yine POZİTİF: +2,26pp, cluster-GA [−0,71,+4,88]pp.**
Araç: `kod/kupon_istatistik.py` (salt-okunur, `altili_canli.KONFIG`'den aktif listeyi okur).

### (a) AKTİF 7 CONFIG — AYAK İSABETİ, tüm sicil

| config | aile | ayak(n) | isabet | oran | öncesi | son14 | fark |
|---|---|---|---|---|---|---|---|
| orta | kamu | 816 | 390 | %47,8 | %46,0 (n570) | %52,0 (n246) | +5,9pp |
| orta_15 | zaman | 318 | 167 | %52,5 | %55,1 (n78) | %51,7 (n240) | −3,3pp |
| acgozlu900 | kamu | 708 | 462 | %65,3 | %63,4 (n462) | %68,7 (n246) | +5,1pp |
| acgozlu900_15 | zaman | 312 | 221 | %70,8 | %73,6 (n72) | %70,0 (n240) | −3,5pp |
| bot1_900 | temel | 636 | 392 | %61,6 | %60,8 (n390) | %63,0 (n246) | +2,2pp |
| bot1_1800 | temel | 420 | 277 | %66,0 | %63,2 (n174) | %67,9 (n246) | +4,6pp |
| acgozlu_v2 | kalibre | 480 | 317 | %66,0 | %63,7 (n234) | %68,3 (n246) | +4,7pp |

**Yedi config'in %95 GA'sının HİÇBİRİ sıfırı dışlamıyor** (tek tek anlamlı değil, n küçük) —
ama işaretler 5/7'de pozitif, 2/7'de (yalnız `_15` zaman-kolu ailesi) hafif negatif.

### (b) KUPON DÜZEYİ — 6 ayaktan kaçı tuttu (tam sicil)

| config | kupon | ort.ayak/kupon | 6/6 sayı | 6/6 oran |
|---|---|---|---|---|
| orta | 136 | 2,868 | 2 | %1,5 |
| orta_15 | 53 | 3,151 | 1 | %1,9 |
| acgozlu900 | 118 | 3,915 | 5 | %4,2 |
| acgozlu900_15 | 52 | 4,250 | 2 | %3,8 |
| bot1_900 | 106 | 3,698 | 4 | %3,8 |
| bot1_1800 | 70 | 3,957 | 4 | %5,7 |
| acgozlu_v2 | 80 | 3,962 | 2 | %2,5 |

Kupon-düzeyi son14/öncesi kıyası (madde C tablosu): **7 config'in 7'sinde de "fark yok" ya da
hafif pozitif** — hiçbirinde GA'nın tamamı sıfırın ALTINDA değil, yani **hiçbir config'te
istatistiksel düşüş yok.**

### (c) HAVUZLANMIŞ (D) — asıl sürpriz: düşüş değil, ANLAMLI ARTIŞ

| | öncesi | son14 | fark | %95 GA |
|---|---|---|---|---|
| ayak isabeti | %57,9 (n=1.980) | %63,1 (n=1.710) | **+5,2pp** | **[+2,0,+8,4]pp** |
| kupon ort.ayak | 3,476 (n=330) | 3,786 (n=285) | **+0,309** | **[+0,126,+0,495]** |
| 6/6 oranı | %2,7 | %3,9 | +1,2pp | — |

**İkisi de GA'sı tamamen sıfırın üstünde — istatistiksel olarak anlamlı ARTIŞ.**

### (d) GÜNLÜK KIRILIM — tek günün şişirmesi değil, 3 haftalık istikrarlı trend

7-günlük yürüyen ortalama: 22 Tem %53,3 → 6 Ağu %52,2 → 16 Ağu %60,2 → 20 Ağu %65,1 →
2 Eyl %60,5. **Yumuşak, sürekli bir yükseliş** — tek bir günün (ör. bir 6/6 patlaması)
ortalamayı çektiği bir sıçrama değil, haftalar süren kademeli bir iyileşme.

### (e) DÜRÜSTLÜK KONTROLÜ — kompozisyon etkisi ayrıştırıldı

Havuzlanmış +5,2pp'nin bir kısmının **kompozisyon kayması**ndan gelebileceği kontrol edildi:
`acgozlu_v2` (08-08), `bot1_1800` (08-11), `orta_15`/`acgozlu900_15` (08-15/16) zamanla
eklendi; "öncesi" döneminde bu yüksek-isabetli config'lerin ağırlığı azdı, "son14"te 7'si de
eşit temsil ediliyor. Bunu ayrıştırmak için **config-eşitlikli** (her config'in kendi farkının
ağırlıksız ortalaması) ve **cluster-bootstrap** (config'leri yeniden örnekleyen) kontrol yapıldı:

> config-eşitlikli ortalama fark: **+2,26pp**, cluster-GA [−0,71, +4,88]pp

**Kompozisyon etkisi gerçek ve büyüklüğün bir kısmını açıklıyor** (5,2pp → 2,26pp) ama
**yön değişmiyor: hâlâ pozitif, sıfıra çok yakın olsa da negatife hiç yaklaşmıyor.**
Yedi config'in tek tek farkları: +6,1 · −3,5 · +5,3 · −3,6 · +2,2 · +4,7 · +4,6 (pp) — beşi
pozitif, ikisi (yalnız `_15` zaman-kolu ailesi) hafif negatif, hiçbiri büyük negatif değil.

### (f) HÜKÜM

**Kullanıcının "düşüş var" izlenimi veriyle doğrulanmadı — tam tersi yönde bir sinyal var.**
Hiçbir aktif config'te istatistiksel düşüş yok; havuzlanmış ölçüde anlamlı, config-eşitlikli
ölçüde sınırda-pozitif bir artış var. Bu, K138'in "son 3 kupona bakıp yön okumak gürültüyü
sinyal sanmaktır" dersiyle aynı ailede bir bulgu — bu kez ters yönde bir izlenim düzeltildi.

**Not — bu bir "kâr artıyor" iddiası DEĞİL.** Ayak/kupon isabeti kesintiyi (%48,6) aşmıyor;
K122'nin uyardığı gibi ham ROI'ye bakılmadı çünkü 6/6 varyansıyla savrulur. Ölçülen yalnız
**isabet** — ve isabette düşüş yok.

Salt-okunur; canlıya/kuponlara hiçbir dokunuş yok.


## 2026-09-02 — K140-EK: SİSTEMİN BAĞIMSIZ DEĞERLENDİRMESİ ("Kesinti Duvarı")

**KAYIT NOTU:** Bu değerlendirme 2 Eylül'de üretildi ve önce yalnız bir Artifact sayfası
olarak yayımlandı (`claude.ai/code/artifact/b5aa3074-…`). **K141, K142, K143 ve K145 ona atıf
yapıyordu ama KARARLAR'da kaydı yoktu** — dört sarkan atıf oluşmuştu. Aynı gün, geriye dönük
olarak buraya işlendi. *(Ders: bir çıktı KARARLAR'a girmeden başka kararlar ona atıf yapamaz;
proje hafızası tek kaynak olmalı.)*

**Tez: yöntem örnek alınacak kadar sağlam, öncül büyük olasılıkla imkânsız. Proje kendi
ölçümleriyle kendi tezini çürüttü ve bunu henüz yüksek sesle söylemedi.**

### (1) YAPISAL — sistem piyasanın %96 kopyası

Canlı defterde **769 gerçek koşu** (1 Tem – 2 Eyl), tek kazananlı:

| ölçüm | değer |
|---|---|
| sistem ve piyasa **aynı** atı seçti | **735 (%96)** |
| sistemin haklı çıktığı koşu | 16 |
| piyasanın haklı çıktığı koşu | 18 |
| sistem − piyasa isabet farkı | **−0,26 puan** %95 GA [−1,69, +1,17] |

Mimarinin doğrudan sonucu: Bot2 = `softmax(α·ln bot1 + γ·ln kamu)`, **α=0,19 · γ=0,98** —
harman kendi modeline beşte bir söz hakkı veriyor ve bu fit edilmiş bir cevap.

### (2) YAPISAL — para hükmü zaten verilmiş

| | kupon | bedel | ödül | net | ROI |
|---|---|---|---|---|---|
| aktif 7 kol | 615 | 557.188 | 226.559 | **−330.628** | **−%59,3** |
| emekliler dahil (11) | 823 | 660.936 | 233.281 | **−427.655** | **−%64,7** |

Kesinti duvarı **−%48,6** (K73). %95 GA **[−81,3 , −33,3]** → duvar aralığın **içinde**,
yani "vergiden de kötüyüz" savunulamaz. Savunulabilir olan: **615 kupon sonra sistem vergiyi
ödemekten ayırt edilemiyor** (bootstrap örneklemlerinin %82'si vergiden kötü).
En büyük 3 ödül çıkarılınca ROI −%59,3 → **−%77,0**.

### (3) YÖNTEM — deney kendi sorusunu cevaplayamaz

6/6 nadir (~%3,3) → ROI olağanüstü gürültülü. Gözlenen dağılımdan simülasyon:

| kupon | %95 GA genişliği | gereken bahis |
|---|---|---|
| 615 (bugün) | ±38 puan | 557 bin ₺ |
| 5.000 | ±14 puan | 4,5 milyon ₺ |
| **15.000** | **±7,6 puan** | **13,6 milyon ₺** |

**±5 puanlık kenarı ayırt etmek ~15.000 kupon ≈ 13,6M ₺ ≈ ~3 yıl.** Yani "para kazandırıyor
mu?" sorusu mevcut tasarımla **cevaplanamaz**; deney bir-iki mertebe yetersiz güçte.

### (4) YÖNTEM — ölçü kayması

Proje cevaplanamayan sorudan (ROI) cevaplanabilir soruya (ayak isabeti) kaydı. Her adım tek
tek doğruydu, ama toplamda beş bağımsız eksende aynı sonuç: **kapsamı genişlet (K98-h) ·
ayak azalt (K108) · geç kur (K111) · modelin sesini kıs (K112) · olasılığı gerçekten
iyileştir (K129)** → beşinde de isabet arttı, para değişmedi (K111'de kötüleşti).
Proje buna "tavan" dedi ama **tavanın kendisinden bir sonuç çıkarmadı.**

### (5) YÖNTEM — en önemli kararın ölçütü yazılmamış → **K142'de KAPATILDI**

25 Eylül *"karar için sicil o güne kadar birikecek"* diye yazılmıştı; eşik yok, kural yok.
Projenin en önemli kararı ön-kayıt disiplininin dışındaydı ve pencere kapanmıştı.
**K142 bunu kapattı** (post-hoc olduğu beyan edilerek, çıkar çatışması notuyla).

### (6) YÖNTEM — çokluluk hesaplanmadı → **K143'te ÖLÇÜLDÜ, İDDİA GERİ ALINDI**

*"Birikmiş güveni olduğundan yüksek gösterir"* denmişti. K143 ölçtü: düzeltmeden düşen
bulgulara proje **zaten dayanmamıştı**. Bu madde **çürüdü ve geri alındı.**

### (7) VERİ — tek bilet sorunu yapısal

**539.029 ₺'lik tek temettü, beş ayrı kararda** (K57, K98, K132, K138 ve türevleri) aynı rolü
oynuyor: bot1'i kârlı gösteren şeyin tamamı o bilet. Beş kez tekrarlanan bir gözlem artık
uyarı değil, **ölçüm imkânsızlığı kanıtı**: ödül dağılımı bu örneklemde ROI'yi tanımsız kılıyor.

### (8) NE ÇOK İYİ YAPILMIŞ — dengeli olmak için zorunlu

- **Ön-kayıt fiilen uygulanıyor** — K124'te çapa iki kez düştü, iki kez de hüküm verilmedi
- **Kill-first kapısı işliyor** — kesinti %40 üstündeyse model kurulmuyor; aylarca emek kurtardı
- **Hatalar örtülmüyor** — bu oturumda üçü bulunup yazıldı (işaret hatası, yanlış kıyas ölçütü,
  K74'ün replike olmayan rakamı)
- **Canlıya asla bozuk kod gitmedi** — AST denklik ya da çıktı denkliği kanıtlanarak, atomik
  yazımla, hem de kart canlı akarken
- **Gerçek veri kusurları bulundu** — K130: `ganyan_muhtemel` altı yılın %100'ünde kapanışın
  kopyasıymış; backtest 6/6 sayılarını ~%43 şişiriyor

> **Sorun yöntemde değil — yöntemin uygulandığı sorunun kendisinde.**

### (9) 25 EYLÜL İÇİN ÖNERİ (o gün karar KULLANICININ)

1. Ölçütü yaz, ön-kayıt olmadığını kabul ederek → **yapıldı (K142)**
2. Kâğıt deneyini "kanıt toplama" olmaktan çıkar; **gözlemevi** olarak sürdür
3. **Canlı paraya geçme** — %96 örtüşmenin vergisini ödemek için sebep yok (K93/K98 ile aynı yön)
4. "Modeli iyileştirelim" kolunu yeni bir **mekanizma iddiası** olmadan açma
5. Asıl çıktının ne olduğunu kabul et: **6 yıllık temiz TJK arşivi · 16 bahsin ölçülmüş
   kesintisi · 146 kararlık araştırma günlüğü** — üçü de gerçek, üçü de bahis kazanmaya bağlı değil

### (10) DEĞERLENDİRMENİN KENDİ SİCİLİ

Yedi bulgudan **ikisi aynı gün kapandı**: (5) K142 ile, (6) K143 ile — ve (6) **yanlış çıktı**.
Kalan beşi (96% örtüşme · −%64,7 ROI · güç yetersizliği · ölçü kayması · tek bilet) duruyor.

## 2026-09-02 — K141: Dış teknik öneri listesi denetlendi — 9 madde alındı, ~50 madde ertelendi

**K141 — Kullanıcı `BEKLEYENLER_ÖNERİ_TEKNİK` başlıklı ~60 maddelik bir teknik yol haritası
getirdi ve analiz istedi. Denetim üç eksende yapıldı: (a) olgu doğruluğu — atıflar test
edilebilir olduğu için tek tek sınandı, **10 maddede yanlış** çıktı; (b) kapsam — dünkü K141-öncesi
değerlendirmenin yedi bulgusundan **yalnız birini** ele alıyor ve **25 Eylül karar noktasını hiç
anmıyor**; (c) ölçek — ~45 iş günü öneriyor, proje ise **2 aylık**. Buna karşılık belgenin
"yapılmaması gerekenler" bölümü gerçekten iyi ve projenin bulgularıyla tutarlı.
**9 madde alındı (~5 gün), gerisi gerekçeli ertelendi.**

### (a) OLGU DENETİMİ — 10 yanlış

| iddia | gerçek |
|---|---|
| "5,5 yıl birikim" · "5 yılda 140 karar" · "token 5 yıldır aynı" · "5 yıl sonra geri dönerse" | Proje **2 aylık** (ilk karar 29 Haz 2026, ilk commit 2 Tem 2026). 5,5 yıl olan **yarış verisinin** kapsamı. Hata 4+ yerde, birkaç öneriyi (D6 token rotasyonu, F3 "gelecekteki geliştirici") doğrudan doğuruyor |
| "K39'da KOCAELİ 2. Altılı 15 dk penceresi" | O olay **K121**; K39 dayanıklılık/parse kararı |
| "K82 hasar raporundaki 'PC kapalı' sorunları" | K82 **kesintinin sessiz maliyeti** hakkında; PC arızasıyla ilgisi yok |
| "K73/K75 havuz yanlılığı ölçüldü, **mekanizması ölçülmedi**" | K75 zaten mekanizma araştırması ve **K112 mekanizmayı teslim etti**: *"ölçülmüş bir düzeltmenin altında artık ölçülmüş bir mekanizma var"* |
| "5 aktif config" (C5) | **7** aktif config |
| "12+ test yapıldı" (B4) | Yalnız hüküm kelimeleri: 19 GEÇTİ · 12 DÜŞTÜ · 22 KAPANDI |
| "`model.predict` vektörize edilsin" (G3) | **Böyle bir fonksiyon yok** |
| "`takip.ayristir_dk_grup` test edilsin" (E1) | **Yok.** Gerçekleri `dk_gruplari` / `grup_konfig`, hem de `altili_canli.py`'de |
| "altili_tam.csv 6,7 MB · defter.csv 5,4 MB" (D3) | Gerçek **608 KB** ve **1,0 MB** — 11 ve 5 kat sapma |
| "Open-Meteo ile going/hava özelliği ekle" (A7-D1) | Projede **zaten** going/hava/sıcaklık/nem var; **K33 `going_uygunluk`'u test edip eşdoğrusal diye reddetti**. Üstelik belgenin **kendi !5 kuralına** aykırı |

**Doğru çıkanlar:** K17=DBAKIR↔DIYARBAKIR · K107=sessiz gün kaybı · K130 · K86/K134 ·
KARARLAR ~376 KB · ozellikli.csv 121k satır · K96'nın α/γ sayıları. Yani belge projeyi
**okumuş** ama yer yer örüntü tamamlamış.

### (b) KAPSAM — asıl kusur

**~60 maddede "25 Eylül" bir kez bile geçmiyor.** Projenin 23 gün sonraki en önemli kararı
(devam / talep-üzerine / arşivle) belgenin dışında; liste **devam edileceğini aksiyom** sayıyor.

Aynı gün yapılan bağımsız değerlendirmenin yedi bulgusundan kaçını ele alıyor:

| bulgu | belgede |
|---|---|
| sistem piyasanın %96 kopyası (769 canlı koşu) | — |
| −427.655 ₺ · ROI −%64,7 · vergiden ayırt edilemiyor | — |
| deney ~20 kat yetersiz güçte (±5 puan için ~15.000 kupon / 13,6M ₺ / ~3 yıl) | — |
| ölçü kayması (ROI → ayak isabeti) | — |
| **25 Eylül'ün ölçütü yazılmamış** | — |
| çokluluk hesaplanmamış | **B4** ✓ |
| tek bilet sorunu yapısal | — |

**Yedide bir.**

### (c) ÖLÇEK — 45 iş günü, 2 aylık projeye

Tahminlerin toplamı **~45 iş günü ≈ 9 hafta.** Proje 2 aylık. Yani öneri, projeyi
sağlamlaştırmak için **projenin var olduğu süreden fazla** zaman harcamayı öneriyor —
kâğıt parayla çalışan, ölçülmüş kenarı sıfır olan, arşivlenmesi masada olan bir sistem için.

**Kategori hatası:** mypy strict · pre-commit · GitHub Actions CI · sürüm etiketleme ·
feature flag · PR şablonu — bunlar **çok kişili, üretimde, SLA'lı bir ürün** için doğru
pratikler. Burada olan şey tek kişilik bir araştırma defteri. Belge hiçbir yerde *"bir hata
gerçekte neye mal oluyor?"* diye sormuyor; cevap K135'te ölçülmüştü: favori-devri kusurunun
para etkisi **tam olarak sıfır**.

### (d) BELGENİN İYİ YANI — Bölüm K

**"Yapılmaması gerekenler" bölümü belgenin en değerli parçası** ve bir yapılacaklar listesinde
en nadir şey: yapılmayacaklar listesi. Beş maddesi de projenin kendi bulgularıyla tutarlı —
!1 (yeni model mimarisi: K33/K96/K102/K128 ile uyumlu) · !2 (sentiment) · !3 (yabancı veri
harmanı) · !4 (geçmişe veri toplama) · !5 ("belki" gerekçeli config: K33/K52/K100/K105 ruhu).
**Bu bölüm aynen kabul ediliyor ve projenin kendi kuralları arasına yazılıyor.**

### (e) HÜKÜM

**9 madde alındı** (~5 gün, hepsi ucuz ve yüksek değer/maliyet): B4 · A3 · A6 · D4 · D3 ·
C3 · C4 · E5 · I3 → BEKLEYENLER **#22**'ye ön-kayıtlı tetikleriyle yazıldı.

**~50 madde ertelendi** — hiçbiri kötü fikir değil; bu projenin bu aşamasında yanlış maliyet.
Erteleme gerekçesi #22'nin sonunda kayıtlı, böylece belge kaybolmuyor ama liste de şişmiyor.

**Ders (kayda geçiyor):** dışarıdan gelen bir yol haritası, projenin **vokabülerini** kullanıyor
diye projenin **tarihini** doğru bildiği varsayılmamalı. Atıflar test edilebilirdi ve
test edilince onda biri yanlış çıktı. Aynı disiplin (çapa testi) belgelere de uygulanmalı.


## 2026-09-02 — K142: 25 Eylül karar ölçütü YAZILDI (post-hoc olduğu açıkça beyan edilerek)

**K142 — Projenin en önemli kararının ölçütü yoktu; yazıldı ve BEKLEYENLER ZAMANLI-4'e
mühürlendi. Tam bir ön-kayıt DEĞİL — sicilin bugüne kadarki kısmı bilinerek yazıldı ve bu
açıkça beyan edildi. Kısmen ön-kayıtlı: kalan 23 günün verisi ve üç testin (#4, #11, #6)
sonucu bilinmiyor, kural onlara bağlı.**

### (a) NEDEN ŞİMDİ

2 Eylül değerlendirmesi projenin kendi standardına göre en ağır çelişkisini buldu: her şey
ön-kayıtla yapılıyor ama *"bu proje devam etsin mi"* kararı **"karar için sicil o güne kadar
birikecek"** diye yazılmıştı — eşik yok, kural yok. 23 gün kalmıştı.

Ön-kayıt penceresi kapanmıştı (sicil biliniyordu). İki kötü seçenek vardı: (a) hiç ölçüt
yazmayıp o gün duruma bakmak, (b) sahte bir ön-kayıt yazmak. **Üçüncü yol seçildi:** ölçütü
şimdi yaz, **neyin bilindiğini açıkça listele**, ve kuralı **henüz bilinmeyene** bağla.

### (b) ÇIKAR ÇATIŞMASI KAYDA GEÇTİ

Ölçütü öneren taraf (Claude) aynı gün "arşiv modu" yönünde görüş bildirmişti. Bu yüzden
kuralın ilk basamağı (**S1 — kenar dirildi mi?**) kasten **geniş** tutuldu: üç ayrı yoldan
biri bile sağlanırsa kural "GÜNLÜK DEVAM" der. Kenar gerçekten varsa kural onu yakalar.

### (c) KURALIN YAPISI

| basamak | soru | sonuç |
|---|---|---|
| **S1** | Kenar iddiası dirildi mi? (3 alternatif ölçüden biri %95 GA ile pozitif, ya da #4/#11 DOĞRULANDI çıktı) | **GÜNLÜK DEVAM** + yeni ön-kayıtlı kol |
| **S2** | Yakın vadede (≤30 gün) dolacak açık ön-kayıtlı tetik var mı? | **GÜNLÜK DEVAM**, o tetiğe kadar; dolunca ölçüt yeniden koşar |
| **S3** | Aksi hâlde | **ARŞİV MODU**: `kazi.py` + `katilim.csv` DEVAM, **kupon simülasyonu DURUR** |

**Kuralın dişi:** hiçbir dalda "süresiz günlük kupon" yok. Her uzatmanın tetiği ve son
tarihi var.

**Getirilen ayrım (üçlemede yoktu):** veri toplama ile kupon simülasyonu **ayrılabilir**
işlerdir. Arşiv ucuz ve yeri doldurulamaz (TJK arşivi kapanırsa geri gelmez); kupon
simülasyonu yalnız kâğıt deneyine hizmet eder. "Arşivle" kararı ikisini birden durdurmak
zorunda değil.

**Kullanıcı muafiyeti açıkça yazıldı:** ölçüt araştırma gerekçesini yönetir, kullanıcının
tercihini değil. "Hoşuma gidiyor, çalışsın" meşrudur — ama o zaman sistem **hobi olarak**
çalışır ve yeni K kararı üretmez.

---

## 2026-09-02 — K143: Proje seviyesinde çokluluk düzeltmesi (22-A) — **endişem doğrulanmadı**

**K143 — 2 Eylül değerlendirmesi "146 karar boyunca çokluluk hiç hesaplanmadı, birikmiş
güven olduğundan yüksek görünüyor" demişti. Ölçüldü. **Sonuç beklediğimin tersi: projenin
hiçbir hükmü düzeltmeden düşmüyor**, çünkü proje zaten marjinal p-değerlerine dayanarak
hiçbir şey benimsememiş. Kendi eleştirimin bu maddesini geri alıyorum.**
Araç: `kod/coklu_test.py` (salt-okunur).

### (a) YÖNTEM — körlemesine düzeltme YAPILMADI

KARARLAR.md'de raporlanmış 36 p-değeri elle sınıflandırıldı; körlemesine BH uygulamak
yanıltıcı olurdu çünkü hepsi aynı aileden değil:

| aile | n | düzeltme uygulanır mı |
|---|---|---|
| **1 · kenar iddiası** ("şu varyant tabanı yeniyor mu") | 22 | **EVET** |
| 2 · çapa/kontrol (anlamSIZlık isteniyor) | 1 | hayır — düzeltme null'u korumayı kolaylaştırır, testi zayıflatmaz |
| 3 · mekanizma/veri tespiti | 2 | hayır — kenar iddiası değil |
| 4 · eşik/güç örneği (sonuç değil) | 2 | hayır |

### (b) AİLE 1 SONUCU (22 test)

11'i nominal anlamlı. Düzeltmesiz beklenen sahte-pozitif: **1,1**.
Bonferroni eşiği p<0,00227 · BH (q=0,05) eşiği p≤0,014 → **8 test ayakta**.

### (c) ASIL SORU — "iyileşme bulduk" iddiaları sağ çıkıyor mu?

7 test iyileşme iddiası taşıyor, 7'si de nominal anlamlıydı:

| p | bulgu | BH | Bonf |
|---|---|---|---|
| 0,0003 | K111: geç kurmak daha çok tutturuyor | ✓ | ✓ |
| 0,0010 | bot1_1800 daha çok ayak yakalıyor | ✓ | ✓ |
| 0,0092 | α kıyası: bugünkü ağırlık daha iyi | ✓ | · |
| 0,014 | açgözlü ipucu (n=12) | ✓ | · |
| 0,022 | bot1'in isabete katkısı | **düştü** | · |
| 0,031 | kapsam merdiveni geniş→geniş900 | **düştü** | · |
| 0,038 | Ankara kenarı (+2,9 puan) | **düştü** | · |

**BH sonrası 4/7, Bonferroni sonrası 2/7 ayakta.**

### (d) VE İŞTE ASIL BULGU — hiçbir hüküm değişmiyor

Düşen üçüne tek tek bakıldığında:
- **Ankara kenarı (p=0,038):** proje bunu **zaten reddetmişti** — K122 kendi eşiğini
  p<0,010 diye önceden koymuştu ve 0,038 onu geçmiyordu.
- **açgözlü ipucu (p=0,014):** proje bunu **"ipucu, kanıt değil"** diye işaretlemiş ve
  kod değiştirmemişti (K80: *"Karar: ŞİMDİLİK KOD DEĞİŞMİYOR"*).
- **kapsam merdiveni / bot1 katkısı:** ikisi de bir kolu **benimsemek** için kullanılmadı.

Ayakta kalan dördü de projenin **zaten üzerine bir şey inşa etmediği** bulgular:
K111 (geç kurmak parayı kötüleştiriyor → kol kapandı), bot1_1800 (K118'de emeklilik
adayı ilan edildi), α kıyası (mevcut durumu koruyor).

> **Proje, marjinal anlamlılığa dayanarak hiçbir şey benimsememiş.** Çokluluk boşluğu
> *yöntemsel olarak* gerçekti ama *pratikte* hiçbir yanlış sonuca yol açmamış.

### (e) KENDİ ELEŞTİRİMİ DÜZELTİYORUM

2 Eylül değerlendirmesinde şöyle yazmıştım: *"geçmişte 'geçti' damgası almış herhangi bir
bulgu — özellikle sınırda olanlar — proje ölçeğinde düzeltilse muhtemelen ayakta kalmazdı…
birikmiş güveni olduğundan yüksek gösterir."*

**Bu iddia ölçüldü ve tutmadı.** Sınırda bulgular gerçekten düşüyor — ama proje onlara zaten
güvenmemişti. Değerlendirmenin 7 bulgusundan biri (çokluluk) böylece **kapandı**; kalan altısı
(96% örtüşme, −%64,7 ROI, güç yetersizliği, ölçü kayması, yazılmamış ölçüt, tek bilet)
duruyor — biri de bugün K142 ile kapatıldı.

### (f) TEK GERÇEK KAYIP

**"bot1'in isabete katkısı" (p=0,022) BH'den düşüyor.** Bu bulgu K112'de α tartışmasında
kullanılmıştı. Hüküm değişmiyor (α zaten değiştirilmedi) ama **bulgu zayıf işaretlenmeli.**


## 2026-09-02 — K144/K145: 22-I ve 22-G yapıldı — ve #11'in "Ekim ortası" notu YANLIŞMIŞ

**K144 — Açık deneylerin tetik doluluk tablosu kuruldu (BEKLEYENLER 22-I) ve ilk çalıştırmada bir kayıp
yakaladı: **#11 İSTANBUL maddesi kendi notunda "Ekim ortası" diyordu; gerçek doluş ~7 Eylül.**
Yani madde, sırası geldiği hâlde kenarda bekliyordu. K145 (22-G) — 16 kayıtlı karar
düzeltmesinin haritası çıkarıldı.** Araçlar: `kod/deney_durum.py`, `kod/duzeltme_haritasi.py`
(ikisi de salt-okunur, yeni HTML çıktısı üretir, mevcut hiçbir rapora dokunmaz).

### (a) K144 — TETİK DURUMU (2 Eylül)

| madde | tetik | durum | doluluk | tahmini doluş |
|---|---|---|---|---|
| **#4** zamanlama (`orta_15`) | sayısal | 53/60 kupon | **%88** | **~5 Eylül** |
| **#4** zamanlama (`acgozlu900_15`) | sayısal | 52/60 kupon | **%87** | **~5 Eylül** |
| **#11** İSTANBUL aykırısı | sayısal | 252/400 ayak | **%63** | **~7 Eylül** |
| #18 ÇİFTE bot1 deseni | sayısal | ~61/1.000 fırsat | %6 | ~4 Aralık |
| ZAMANLI-4 karar noktası | tarih | 25 Eyl 2026 | — | 23 gün |
| #6 ağırlık yeniden fit | tarih | 25 Eyl 2026 | — | 23 gün |
| ZAMANLI-6 dış yedek | tarih | 27 Eki 2026 | — | 55 gün |

**BULGU: 25 Eylül'den önce ÜÇ tetik doluyor** (#4 iki config + #11). Kararın önüne bunların
sonucu gelecek — yani 25 Eylül'de S1 (kenar dirildi mi?) sorusu **boş elle** sorulmayacak.

**#11'İN NOTU YANLIŞTI.** Madde *"~400 yeni ayak ≈ 2,5-3 hafta (Ekim ortası)"* diyordu; ama
26 Ağustos + 3 hafta = **16 Eylül**, Ekim ortası değil. Aritmetik ile sonuç birbirini
tutmuyordu ve madde bu yüzden "sırası gelmedi" diye kenarda duruyordu. Ölçülen hızla doluş
**~7 Eylül**. Bu, aracın var oluş gerekçesinin ilk çalıştırmada kanıtlanmasıdır.

**ARACIN KENDİ HATASI DA AYNI GÜN YAKALANDI:** ilk sürüm hızı her tetiğin kendi başlangıcı
yerine kupon dosyasının TAMAMININ aralığından hesaplıyordu → #18 için "216 gün (Nisan 2027)"
dedi. Doğrusu ~93 gün (4 Aralık) ve bu, BEKLEYENLER'in kendi "Kasım sonu" tahminiyle uyumlu.
Düzeltildi, gerekçe `tahmin_gun` docstring'ine yazıldı.

**K145 — DÜZELTME HARİTASI: hangi karar hangisini düzeltti (BEKLEYENLER 22-G).**

| tür | n | anlamı |
|---|---|---|
| **ölçüm** | 5 | sayı yanlıştı, araç/kod hatası düzeltildi |
| **kapsam** | 4 | bulgu doğru ama iddia edilen alandan dar çıktı |
| **varsayım** | 4 | inanılan bir şey ölçülünce çürüdü |
| **aşırı** | 2 | ifade fazla güçlüydü, geri çekildi |
| **veri** | 1 | veri hattında kusur bulundu |

Öne çıkanlar: **K130→K3** (ganyan_muhtemel aslında kapanış) · **K129→K74** (2,73 replike
olmadı) · **K134→K125** (7'Lİ PLASE ayak tanımı) · **K104→K93** (kesinti eşleşmesi kısmen
tesadüf) · **K143→2 Eyl değerlendirmesi** (çokluluk iddiam geri alındı) ·
**K144→K122** (#11'in tetik tahmini).

**Neden elle küre edildi:** serbest metinden otomatik çıkarım kırılgandır ve sessizce yanlış
cevap verir — bedeli aynı gün `deney_durum.py`'de ödendi. Kırılgan otomasyon yerine açık
kayıt tercih edildi; yeni düzeltme olduğunda `D` listesine eklenir.

### (c) 25 EYLÜL KARAR PAKETİNİN DURUMU

K142'de ölçüt yazıldı · K143'te çokluluk kapatıldı · K144'te tetik tablosu · K145'te düzeltme
haritası. **Kalan:** #4 ve #11 sonuçları (Eylül başı, kendiliğinden), #6 ağırlık fit (25 Eyl),
ve isteğe bağlı 22-C/22-E (arşiv sigortası).


## 2026-09-02 — K146-K151: BEKLEYENLER #22'nin kalan altı maddesi yapıldı

**25 Eylül'e kadar beklemesi gerekmeyen her şey bitirildi. Altı yeni salt-okunur araç;
hepsi ilk çalıştırmada temiz çıktı, ikisi bilgi üretti, biri kendi kusurunu yakaladı.**

**K146 — Disk projeksiyonu · `kod/disk_projeksiyon.py` (BEKLEYENLER 22-E)**

Geçmiş ortalamayla ileri hız AYRI ölçüldü (günlük yazan dosyalar yalnız 2 aylık, toplam
ortalama onları hafife alır):

| bileşen | boyut | hız |
|---|---|---|
| veri/ham (arşiv) | 1.106 MB | 195 MB/yıl |
| türetilen CSV | 183 MB | 32 MB/yıl |
| **günlük yazanlar** | 56 MB | **326 MB/yıl** (1,7× arşiv) |
| TOPLAM | **1.404 MB** | **554 MB/yıl** |

**40 GB disk ~70 yıl yeter.** Disk sorun DEĞİL; ertelenen listedeki "sıkıştırma/arşivleme"
(G2) böylece **gereksizleşti**. Asıl risk boyut değil, tek kopya.

**K147 — İdempotans denetimi · `kod/idempotans_denetim.py` (BEKLEYENLER 22-D)**

**takip.py iki kez çalıştırılmadı** — canlıya kasten çift yazma denemesi kabul edilemez.
Yerine iki bağımsız kanıt: (a) 45 günlük sicilde 5 tabloda **tek yinelenen satır yok**
(44.402 satırlık oran_log dahil), (b) **7 korumanın 7'si de kodda mevcut** (tek-instans
kilidi, gün mührü, sonuçla mührü, kupon mührü, boş-satır doldurma ×2, posta koruması).

**Açık kalan:** iki FARKLI makinede eşzamanlı çalışma. Tek-instans kilidi yalnız aynı
makinede korur — göç senaryosunda ayrıca ele alınmalı.

**K148 — Karar arama aracı · `kod/karar_ara.py` (BEKLEYENLER 22-F)**

`karar_ara.py K129` (tam metin) · `karar_ara.py bot1 kâr` (VE mantığı, bağlam satırıyla) ·
`--liste` (dizin) · `--tam`. Türkçe-duyarsız (İ/ı/ş/ğ normalize).
*Yan bulgu:* katı ayrıştırıcı **142** karar sayıyor; daha önce kullanılan kaba grep 146
diyordu. Doğru sayı 142.

**K149 — AST diff genelleştirildi · `kod/ast_diff.py` (BEKLEYENLER 22-H)**

Varsayılanlar eklendi: argümansız çağrı **çekirdek 12 dosyayı** HEAD ile çalışma ağacı
arasında kıyaslar. `--hepsi`, iki-commit kıyası, dosya seçimi, çıkış kodu (0/1).
Rapor/görüntü dosyaları çekirdek dışında — değişmeleri beklenen, gürültü yapar.
**Bugün çalıştırıldı: 12 dosyanın 150 bloğunda davranış değişikliği YOK.**

**K150 — Yeniden üretilebilirlik · `kod/yeniden_uretim.py` (BEKLEYENLER 22-C)**

Tam klon testi yapılmadı (2 saatlik kazı + TJK'ya gereksiz yük); zincirin her halkası ayrı
doğrulandı. Bağımlılıklar: `kod/*.py`'nin dış bağımlılığı yalnız **numpy/pandas/scipy**,
üçü de `requirements.txt`'de ve **sürümler sabitlenmiş** — eksik yok.

**ASIL ÇIKTI — telafi edilebilirlik haritası:**

| telafi | dosyalar |
|---|---|
| ✓ EVET | kod, KARARLAR/BEKLEYENLER (GitHub), katilim, ozellikli, olasılık, altili_tam, temettü — **hepsi ham'dan yeniden üretilir** |
| ! ŞARTLI | `veri/ham/` — TJK açık kaldığı sürece ~2 saatte iner; **kapanırsa telafisi yok** |
| ✗ **HAYIR** | **defter.csv · altili_kupon.csv · altili_kupon_ani.csv · altili_oran_log.csv** |

Telafisi olmayan dördü **kupon ANINDAKİ** tahmin/seçim/oran fotoğrafıdır; arşivde yalnız
kapanış oranı var, kupon anı hiçbir yerde yeniden bulunamaz. **K92 (uzak-ayak λ), K111
(zamanlama) ve K129 (AGF kararlılığı) tamamen bunlara dayanıyor.**

> **İYİ HABER — kontrol edildi: dördü de git'te izleniyor ve GitHub'a itilmiş durumda.**
> Yani telafisi olmayan veri (birkaç MB) **zaten makine dışında güvende**. ZAMANLI #6'nın
> acil kısmı çözülmüş; kalan risk yalnız `veri/ham` (1,1 GB, şartlı telafi edilebilir).

**K151 — Sessiz veri bozulma tarayıcısı · `kod/veri_kalite.py` (BEKLEYENLER 22-B)**

**Eşikler çıktı görülmeden yazılıp git'e mühürlendi** (22-B'nin şartıydı, `f0a…` commit).
Sekiz kontrol; hiçbiri "makul görünen sayı" değil, hepsi tanım ya da matematik:
olasılık toplamı · oran>1 · varış tanımı · çapraz-tablo · sessiz gün · kritik NA ·
yinelenen · **sütun ikizi** (K130'un tam karşılığı; bilinen ikiz kayıtlı, yenisi alarm).

**Sekiz kontrolün sekizi de TEMİZ.**

**İLK ÇALIŞTIRMADA KENDİ KUSURUNU YAKALADI — ve ayrım önemli:** D4 önce 84 "kusur" buldu.
Teşhis: hepsi **bugünün** kuponlarıydı, `katilim.csv` ise dünde bitiyordu (arşiv güncellemesi
ertesi sabah koşar). Veri bozuk değil, **kontrol yanlış tanımlanmıştı.**

> **Eşik DEĞİŞMEDİ** (hâlâ %100 eşleşme şart). Değişen **kapsam**: yalnız arşivin görme
> fırsatı bulduğu günler denetleniyor. Bu bir eşik gevşetmesi değil, **popülasyon tanımının
> düzeltilmesi**. Ayrım bilerek kayda geçiriliyor — ön-kayıtlı bir eşiği "sonuca bakıp"
> gevşetmek ile mis-spesifiye bir kontrolü düzeltmek aynı şey değildir.

### TOPLU DURUM

BEKLEYENLER **#22'nin dokuz maddesinin dokuzu da tamam** (22-A K143 · 22-G K145 · 22-I K144 ·
22-B/C/D/E/F/H bugün). **25 Eylül'e kadar yapılabilecek iş kalmadı.**
Kalanlar tetiğe bağlı: #4 (~5 Eyl) · #11 (~7 Eyl) · #6 + ZAMANLI-4 (25 Eyl) · #18 (~4 Ara).

---

**K152 — İSTANBUL AYKIRISI ÖN-KAYITLI SINAMADAN GEÇEMEDİ: desen tekrarlanmadı, İŞARET
TERSİNE DÖNDÜ. BEKLEYENLER #11 KAPANDI.** 7 Eyl 2026. Araç: `kod/istanbul_onkayit.py`
(salt-okunur; kıyas birimi `pist_analiz.kamu_kiyas`'tan **içe aktarıldı**, kopyalanmadı).

**Tetik doldu:** K122'den (26 Ağu) sonra **420 yeni İstanbul ayağı** (eşik 400). Ölçüt
26 Ağustos'ta, sonuç görülmeden yazılmıştı ve burada **değiştirilmedi**.

| | K122 (post-hoc, ESKİ veri) | K152 (ÖN-KAYITLI, YENİ veri) |
|---|---|---|
| δ = (İstanbul farkı) − (diğer farkı) | **−6,0** puan | **+1,90** puan |
| %95 GA | [−10,2, −1,7] · sıfırı dışlıyordu | **[−2,90, +6,48]** · sıfırı içeriyor |

**HÜKÜM: DÜŞTÜ, KOL KAPANDI.** Ölçüt "GA tamamen sıfırın altındaysa doğrulanır" diyordu;
GA sıfırı içeriyor. Dahası **işaret ters döndü** — İstanbul yeni veride kamuyu **+0,95 puan
yeniyor**, diğer pistler ise −0,95 puan geride. Yeni veride asıl negatif pist ANKARA
(−4,76); IZMIR +3,81. Yani "hangi pist sapıyor" sorusunun cevabı pencereden pencereye
değişiyor — bu, **gerçek bir pist etkisinin değil, gürültünün imzasıdır**.

**Bu maddenin asıl değeri buydu.** K122 deseni gördüğünde GA sıfırı dışlıyordu ve
inandırıcıydı; K122 buna rağmen **hüküm kurmadı**, ön-kayıt yazıp yeni veri bekledi.
On iki gün sonra desen yok oldu. **Ön-kayıt disiplini bir yanlış bulguyu tam olarak
tasarlandığı gibi engelledi** — projede bunun ilk temiz örneği.

**Yeniden açılması için** yeni MEKANİZMA iddiası **ve** yeni veri gerekir (Kural 6 / K33).
"Tekrar bakalım" gerekçe değildir.

---

**K153 — ZAMANLAMA CANLI KOLU (30 vs 15 dk): İKİ ÇİFTTE DE İŞARET YOK. Simülasyonun YÖNÜ
tuttu, BÜYÜKLÜĞÜ tutmadı; geniş kupondaki fark GENİŞLİK ARTEFAKTI çıktı.** 7 Eyl 2026.
Araç: `kod/zamanlama_onkayit.py` (salt-okunur).

**Tetik doldu:** `orta_15` **68 kupon**, `acgozlu900_15` **67** (eşik ~60). K106'nın
*"25 Eyl'de tetik dolmayacak"* tahmini **yanlış çıktı** — 18 gün önce doldu (K144 bunu
2 Eylül'de zaten görmüştü).

| çift | ayak | 30 dk | 15 dk | net | McNemar | olay-bootstrap %95 GA |
|---|---|---|---|---|---|---|
| `orta` ↔ `orta_15` (DAR) | 408 | %50,5 | %51,7 | **+5 ayak** | p=0,576 | **[−1,96, +4,41]** |
| `acgozlu900` ↔ `_15` (GENİŞ) | 402 | %68,4 | %69,7 | **+5 ayak** | p=0,511 | **[−1,49, +3,73]** |

**İÇ KONTROL GEÇTİ:** iki kolun aynı atları yazdığı ayaklarda (272 ve 217) sonuç
uyumsuzluğu **tam sıfır** → eşleştirme sağlam.

**(a) Simülasyonun yönü tuttu, büyüklüğü tutmadı.** K105-b `orta` için +5 ayak öngörmüştü —
ama **108 ayakta**, yani **+4,63 puan**. Canlıda +5 ayak **408 ayakta**, yani **+1,23 puan**.
Simülasyon etkiyi ~**4 kat abartmış**; gerçek büyüklük GA'nın üst ucunun (+4,41) dışında
kalıyor. Ham "+5" sayısının iki yerde de aynı çıkması **tesadüf**, kıyaslanabilir büyüklük
puandır.

**(b) GENİŞ kupondaki fark ZAMANLAMADAN DEĞİL, GENİŞLİK KAYMASINDAN geliyor.** Açgözlü
dağıtıcı bütçeyi olasılığa göre paylaştırır; olasılık değişince genişlik de kayar
(402 ayağın **176'sında** genişlik farklı). Genişliği **birebir aynı** olan 226 ayakta test
tekrarlandı: **net −2 ayak** — işaret **tersine döndü**. `orta`'da ise ayıklama sağlam:
eşit genişlikteki 380 ayakta net **+6**, yön korunuyor. Bu ayrım betiğe **kalıcı olarak
eklendi**, çünkü açgözlü aileyle yapılacak her eşleşmiş kıyasta aynı tuzak vardır.

**(c) PARA — K111'in dersi tekrarlandı.** `acgozlu900_15` daha çok 5/6 üretti (27 vs 22)
ama **daha az** 6/6 (3 vs 4) ve ROI **−%76,8** (30 dk: −%61,6). Geç kurmak yine
**daha ucuz atları** tutturdu. `orta` çiftinde para pratikte aynı (−%73,2 / −%73,5).

**HÜKÜM: canlı zamanlama 30 dk KALIR.** Ne isabette ne parada 15 dk lehine ölçülebilir bir
şey yok; geniş kuponda görünen fark artefakt. **15 dk kollarını kapatma kararı KULLANICININ**
(K111-f3 ilkesi): veri toplamaya başlamış bir kolu teoriyle kapatmam. Kâğıt maliyeti
Altılı başına ~1.190 TL.

**AÇIK KALAN:** 10 dk grubu hâlâ yok (takip 15 dk'da bir koşuyor). Ayrıca bu ölçüm
**68 olayla** ±3 puanlık bir çözünürlüğe sahip; ±1 puanlık bir etkiyi göremez.

---

**K154 — KULLANICI MUAFİYETİ KULLANILDI: kupon simülasyonu hiçbir koşulda durmayacak.
S1 ÖLÇÜLMEDEN 18 GÜN ÖNCE ilan edildi — bu, sonucu görüp kaçmak DEĞİL.** 7 Eyl 2026.

Kullanıcının ifadesi: *"hiçbir koşulda kupon yapımı durmayacak, devam edecek."*

**(a) ZAMANLAMA, KARARIN KENDİSİ KADAR ÖNEMLİ.** K142 muafiyeti açıkça yazmıştı ama
kullanılabileceği iki an vardı: **ölçümden önce** ya da **olumsuz sonucu görünce**.
İkincisi ön-kaydı çöpe atardı — "kural bana uymadı, kuralı iptal ediyorum". Karar 25 Eylül'e
**18 gün kala**, S1 kodu daha yeni mühürlenmişken, sonuç **bilinmezken** verildi. Bu meşru
bir tercih beyanıdır ve kayda öyle geçer.

**(b) NEYİ DEĞİŞTİRİR.** ZAMANLI-4'ün **S3 dalı** — *"kupon simülasyonu (7 config) DURUR"* —
geçersizdir. 25 Eylül kararı artık kupon akışını durduramaz. Kuralın "dişi" bu noktada
kullanıcı tercihiyle sökülmüştür ve bu **açıkça** yazılmaktadır; sessizce yumuşatılmamıştır.

**(c) NEYİ DEĞİŞTİRMEZ.** S1 ve #6 **yine koşacak** (kodları 7 Eyl'de mühürlendi:
`kod/s1_olcum.py`, `kod/agirlik_refit.py`). Sonuçları hâlâ belirleyici — ama artık
*"kupon dursun mu"* sorusunu değil, *"bu bir araştırma deneyi mi, yoksa hobi akışı mı"*
sorusunu belirliyorlar. K142'nin kendi ayrımı: veri toplama, kupon simülasyonu ve araştırma
kolu **üç ayrı iştir**. Kullanıcı ikincisini süresiz açtı; birincisi zaten açıktı; üçüncüsü
25 Eylül'de karara bağlanacak.

**(d) "YENİ K KARARI ÜRETMEZ" MADDESİNİN OKUNUŞU.** K142 hobi modunda *"yeni K kararları
üretmez"* diyor. Okuyuşum: bu, **akışın rutin işleyişi** için geçerlidir — her gün kupon
kurulması artık kendiliğinden karar üretmez. **Kasıtlı ölçümler** (S1, #6, #18 ve bundan
sonra açılacak ön-kayıtlı kollar) karar üretmeye devam eder; yoksa muafiyet, projeyi
ölçmekten de men etmiş olurdu ki metin bunu demiyor. Bu okuyuş burada **açıkça** kayda
geçiyor ki kullanıcı katılmıyorsa düzeltebilsin.

**(e) İKİNCİ DERECEDEN SONUÇ — VERİ KAYBI ARTIK KALICI.** 7 Eylül'de ~%8'lik bir sessiz
kayıp ölçülmüştü (74 koşu "posta geçti → işlenmedi"). O gün **ertelenmişti**, gerekçesi:
*"arşiv moduna geçilirse kupon kaydı durur, konu anlamsızlaşır."* Bu gerekçe **K154 ile
geçersiz oldu** — akış süresiz devam edecekse kayıp da süresiz birikiyor. Madde yukarı
taşındı ve aynı gün ölçüldü (K155).

---

**K155 — SESSİZ VERİ KAYBININ KÖKÜ BULUNDU: koruma kodu değil, GÖREV ARALIĞI. 15 dk'da bir
koşan geçiş, 8 dakikalık işleme penceresini ıskalıyor. ÖLÇÜLDÜ, DEĞİŞTİRİLMEDİ — karar
kullanıcının.** 7 Eyl 2026. K154(e)'nin doğurduğu madde.

**(a) BÜYÜKLÜK.** 18 Tem–7 Eyl arası **74 koşu** `"posta geçti → işlenmedi (defter koruması)"`
ile atlandı. Haftalık kayıp %4,7–16,5 arasında salınıyor, **trend yok** — kronik ve sabit.
Saat bazında en yüksek 16:00 (%17,3) ve 17:00 (%11,4).

**(b) KORUMA KODU SUÇLU DEĞİL.** `takip.py`'deki kapı K36'nın kuralı: `now > post + 3dk` ise
koşu **işlenmez**, çünkü yarış sonrası "tahmin" kaydetmek sızıntıdır. Bu doğru ve korunmalı.

**(c) KÖK SEBEP — ARİTMETİK.** Ölçüldü:

| | |
|---|---|
| işleme penceresi | `[posta−5dk, posta+3dk]` = **8 dakika** (`--dk` varsayılanı **5**) |
| görev aralığı | **15 dakika** (`TJK Takip`, `MSFT_TaskDailyTrigger rep=PT15M dur=PT12H`) |
| geçiş süresi | medyan **0 sn**, %90 **1 sn**, maks 56 sn — geçiş pahalı DEĞİL |

**74 kaçağın 57'sinde (%77) pencerede HİÇ geçiş yok.** Kalan 17'sinde geçiş koştu ama koşu
işlenemedi (geçici çekme hatası). Yani baskın sebep tek: **aralık pencereden geniş.**

Sistem yine de %92 yakalıyor, çünkü postaların %96'sı `:00` (379) ve `:30` (399) dakikasında
ve görev de çeyrek saatlere hizalı. **Kayıp, hizanın bozulduğu anlarda oluşuyor** — kaçan
bir geçiş, uykuya giren PC, ya da saniyelik kayma.

**(d) ELENEN HİPOTEZ (kayda geçiyor).** İlk tahminim *"12 saatlik pencere akşam kapanıyor,
geç yarışlar kaçıyor"*du. **YANLIŞ:** son geçişin medyanı **22:37**, 52 günün 51'inde
20:00'den sonra da geçiş var. Akşam saatlerinin kaybı en düşük (19h %3,5 · 20h %4,8).

**(e) NEDEN ŞİMDİ ÖNEMLİ.** 7 Eylül sabahı bu madde **ertelenmişti**, gerekçesi "arşiv moduna
geçilirse konu kapanır". K154 o gerekçeyi geçersiz kıldı: akış süresiz sürecekse kayıp da
süresiz birikiyor — yılda ~**500 koşu**.

**(f) DEĞİŞİKLİK YAPILMADI. İki yol var ve ikisinin de bedeli var:**

| yol | etki | bedel |
|---|---|---|
| **görev aralığı 15 dk → 5 dk** | pencere kesin yakalanır | TJK'ya giden istek **3 katına** çıkar; `oran_log` yoğunluğu da 3 katına çıkar → **veri üretme süreci deney ortasında değişir** (K76/K111 buna dayanıyor) |
| **`--dk` 5 → 20** | pencere 23 dk olur, aralıktan geniş | kayıt anı postaya 20 dk kalaya çekilir → **defter'in anlamı değişir**; K111 zamanlamanın ölçülebilir olduğunu gösterdi, yani bu bedava değil |

İkisi de **canlı sistemin davranışını değiştirir**; kullanıcının duran talimatı *"sisteme asla
zarar gelmesin / risk varsa yapma"*. O yüzden **ölçüm yapıldı, müdahale yapılmadı**; seçim
kullanıcınındır. Not: 5 dk'lık aralık K105'in *"10 dk grubu YOK"* eksiğini de kapatırdı —
yani birinci yolun bir yan **kazancı** da var.

---

**K155-EK — KAYBIN BÜYÜKLÜĞÜ ÖLÇÜLDÜ VE K155'İN ÇERÇEVESİ DAR OLANA DÜZELTİLDİ: arşiv ve
kuponlar etkilenmiyor, kaybolan yalnız TAHMİN DEFTERİ satırı.** 7 Eyl 2026.

K155 kaybı *"74 koşu · ~%8 · yılda ~500"* diye yazdı. Sayı doğru ama **çerçeve genişti** —
"veri kaybı" gibi okunuyordu. Kullanıcı *"yolları anlamadım"* deyince kaybın **ne olduğu**
ölçüldü ve çerçeve daraldı:

| kaçan 74 koşunun | sayı |
|---|---|
| arşivde (`katilim.csv`) **var** | **72 / 74** |
| Altılı kuponunda **ayak olarak var** (kupon kurulmuş) | **51 / 74** |
| tahmin defterinde (`defter.csv`) kaydı var | 16 / 74 |

**Kaybolan tek şey: ~58 koşuluk "yarıştan önce ne tahmin etmiştik" satırı.** `defter.csv`
795 koşu içeriyor → defterin **~%7'si** eksik. Ham arşiv ve Altılı kupon akışı **sağlam**;
ikisi de ayrı yollardan besleniyor.

**NEDEN ÖNEMLİ:** K155 iki tamir yolu sunmuştu ve ikisinin de bedeli "geçmişle geleceği
kıyaslanamaz kılmak"tı (Yol 1 `oran_log` yoğunluğunu, Yol 2 `defter`in anlamını değiştirir).
Kazanç doğru ölçülünce oran değişti: **fatura, tamir ettiği şeyden büyük.**

**TAVSİYE: Yol 3 — dokunma.** Gerekçe: telafisi olmayan veri (K150'nin dört dosyası) hiç
etkilenmiyor; eksik olan, %93'ü zaten dolu ve arşivden kısmen yeniden kurulabilir bir defter.

**AYRI TUTULAN FİKİR:** Yol 1'in yan kazancı (K105'in *"10 dk grubu YOK"* eksiği) gerçek.
Ama o bir **tamir** değil **yeni bir kol**; 25 Eylül'den sonra, S1 ölçümü bittikten ve
`oran_log` yoğunluğunu değiştirmenin bir ölçümü bozmayacağı netleştikten sonra konuşulur.
BEKLEYENLER #23'e o şekilde yazıldı.

---

**K156 — AKTİF YEDİ CONFIG'İN CANLI SİCİLİ: ayak sıralaması GENİŞLİKTEN ibaret, 6/6
sıralaması OKUNAMIYOR. Tek gerçek ayrım bot1 ile bot2 arasında.** 8 Eyl 2026.
Kullanıcı: *"aktif tüm kuponlarımızı, toplam kupon sayılarını da hesaba katarak, hem ayak
hem altılı tutturma olarak hesapla."* 734 tamamlanmış kupon, 20 Tem – 8 Eyl.

## (a) AYAK İSABETİ — sıralama var, ama bilgi yok

| config | kupon | ayak | isabet | %95 GA | at/ayak |
|---|---|---|---|---|---|
| acgozlu900_15 | 71 | 419 | %69,5 | 65–74 | 4,09 |
| acgozlu_v2 | 99 | 587 | %65,8 | 62–69 | 4,16 |
| bot1_1800 | 89 | 527 | %65,5 | 61–69 | 4,16 |
| acgozlu900 | 137 | 815 | %65,0 | 62–68 | 4,11 |
| bot1_900 | 125 | 743 | %61,5 | 58–65 | 3,71 |
| orta_15 | 72 | 425 | %52,0 | 47–57 | 2,17 |
| orta | 155 | 923 | %48,0 | 45–51 | 2,17 |

**Sıralama genişliğin kopyası.** ~4 at yazan beş config %61-70'te, ~2 at yazan ikisi %48-52'de.
Ayak isabeti bir beceri ölçüsü DEĞİL, bir bütçe ölçüsüdür.

## (b) 6/6 — sıralama OKUNAMIYOR

En iyi `bot1_1800` %4,6 (4/87) · en kötü `orta` %1,3 (2/153) → **iki-oran z = 1,56, ayırt
edilemiyor.** Yedi Wilson aralığının hepsi iç içe. 734 kuponda **toplam 22** tam isabet var;
config başına 1-6 olay. **Bu sayılarla config sıralamak yazı-tura sıralamaktır.**

## (c) PARA — tek yön var

Toplam **670.566 ₺ bedel · 227.494 ₺ ödül · net −443.072 ₺ · ROI −%66,1.**
`orta` +%14,3 ile tek artıda görünen, ama **2 kupondan**. Diğer altısı −%35,6 … −%87,4.
Kupon bedelleri arasında **19 kat** fark var (114 ₺ ↔ 2.159 ₺) — farkı yaratan bu.

## (d) ASIL BULGU — ÇOĞU İKİLİ AYNI BAHSİN İKİ KOPYASI

Ayak düzeyinde "iki config aynı atları mı yazıyor" ölçüldü:

| ikili | aynı ayak | biri diğerinin içinde |
|---|---|---|
| bot1_900 / bot1_1800 | **%68** | %97 |
| orta / orta_15 | %67 | %70 |
| acgozlu900 / acgozlu_v2 | **%63** | %83 |
| acgozlu900 / acgozlu900_15 | %52 | %76 |
| **bot1_900 / acgozlu_v2** | **%8** | %43 |
| **bot1_900 / acgozlu900** | **%7** | %38 |

**İki bot2 kuponu oynamak, aynı bahsi iki kez ödemektir.** Gerçek çeşitlendirme yalnız
**bot1 × bot2** ekseninde var. Bu, K71'in "her kupon bir öncekinin KABUĞU" bulgusunun
config ailesi düzeyindeki hâli.

## (e) TEMETTÜ BÜYÜKLÜĞÜ — kim ucuz kuyruğa erişiyor

Tüm Altılı temettülerinin medyanı **30.688 ₺**. Config'lerin tutturduklarının medyanı:
`bot1_900` **25.333** · `orta` 10.006 · `acgozlu900` 8.931 · `acgozlu_v2` 6.609 ·
`bot1_1800` 3.837 · `acgozlu900_15` 2.077 · `orta_15` 2.077.
**Yalnız bot1_900 tipik temettüye yaklaşıyor**; gerisi ucuz kuyrukta (K65/K120 mekanizması).
UYARI: bu, config başına 1-6 olaya dayanır ve K98'in 123 isabetlik ölçümünü (bot1_900 medyanı
2.056 ₺) **çürütmez** — yalnız onunla çelişir ve örneklem küçüklüğü nedeniyle K98 ağır basar.

## (f) acgozlu900 vs acgozlu900_15 — TAKVİM YANILSAMASI (kullanıcı ayrıca sordu)

Ham fark %65,0 vs %69,5 (4,5 puan) **sahte**: `900_15` 16 Ağu'da açıldı, `900`'ün zor geçen
Temmuz-Ağustos başını hiç görmedi. Aynı pencerede fark **1,5 puana** iner (%68,0 vs %69,5).

**Eşleşmiş kıyas (419 ayak, aynı Altılı aynı ayak):** +1,19 puan, yalnız-900 18 / yalnız-900_15 23,
**McNemar p=0,533.** 419 ayağın **219'unda (%52) birebir aynı atlar**. Ayrıldıkları 191 ayakta
fark seçimden değil **genişlikten**: genişliği eşit olan ayaklarda uyumsuzluk **2-0, 900 lehine**.
Para (eşleşmiş 69 kupon, neredeyse aynı bedel): `900` −%62,7 (4 tam) · `900_15` −%77,5 (3 tam,
ama **daha çok 5/6**: 27 vs 22) → K111'in "geç kur, daha çok yaklaş, daha ucuz tuttur" kalıbı.

**HÜKÜM: ikisi ayrı kupon türü değil, aynı kuponun iki saati.** K153'ün ön-kayıtlı sonucuna
bağımsız yoldan varıldı.

---

**K157 — "CANLIDA HANGİ İKİSİ" SORUSU YENİ KISIT ALTINDA YENİDEN CEVAPLANDI; ve AYNI OTURUMDA
VERDİĞİM `acgozlu_v2` ÖNERİSİ GERİ ALINDI.** 8 Eyl 2026. Kullanıcı: *"orta dışındakilerden
hangi ikisiyle oynardın."*

## (a) K98'DEN NEDEN AYRILDIM — gerekçe açıkça yazılıyor

K98 *"bot1 canlı portföye KONMAMALI"* demişti (getirisinin %43'ü tek kupondan; piyango biçimi)
ve tek savunulabilir kupon olarak `orta`yı bırakmıştı. **Soru değişti:** kullanıcı İKİ kupon
istiyor ve `orta`yı dışarıda tuttu. K156(d) gösterdi ki bot1 olmadan ikinci kupon yeni bir
bahis değil, **birincinin kopyası**. Bu kısıt altında bot1 zorunlu hâle geliyor.
K98'in uyarısı geçersiz olmadı — birlikte taşınıyor.

## (b) İLK CEVABIM: `bot1_900` + `acgozlu_v2`. **YANLIŞTI.**

v2'yi K98(d)'nin ön-kayıtlı portföy testine dayanarak seçtim. Kullanıcı *"v2 nasıl daha tercih
edilebilir, anlamadım"* diye sorunca canlı sicile **ayak ayak** bakıldı ve seçim çöktü:

| ayak | acgozlu900 | acgozlu_v2 |
|---|---|---|
| 1 | 4,85 at | **3,44 at** |
| 2 | 4,29 | 3,11 |
| 3-6 | 3,31 / 3,69 / 3,64 / 4,86 | 4,08 / 4,17 / 4,38 / 5,80 |

v2 ilk ayaklardan at kısıp son ayaklara ekliyor. **Bedeli:** kuponlarının **%54'ü daha 1. ayakta
ölüyor** (acgozlu900'de %33); tam tutturma %2,1 vs %4,4; para **yedi config'in en kötüsü**
(−%87,4 vs −%67,4). Son ayaklara verdiği genişliğe çoğu zaman **varamıyor**.
Ayrıca K98(c) zaten yazmıştı: v2'nin üstünlüğü **yalnız @900 bütçesinde** var, @96 ve @288'de
tersine dönüyor — bu, mekanizmadan çok veriye uydurmanın imzasıdır. O notu görüp seçimi hiç
yapmamalıydım.

## (c) DÜZELTİLMİŞ CEVAP: **`bot1_900` + `acgozlu900`**

Canlı sicil: 135 Altılı, **10'unda en az bir 6/6 (%7,4)** — ölçülen bütün ikililerin en yükseği.
ROI −%52,3; en büyük bilet çıkınca −%64,3.

| ikili (canlı) | Altılı | ≥1 tam | ROI |
|---|---|---|---|
| orta_15 + bot1_900 | 123 | 5 (%4,1) | **−%37,9** |
| acgozlu900_15 + bot1_900 | 123 | 7 (%5,7) | −%50,6 |
| **acgozlu900 + bot1_900** | 135 | **10 (%7,4)** | −%52,3 |
| bot1_900 + acgozlu_v2 | 123 | 6 (%4,9) | −%58,4 |
| *iki bot2 içeren her ikili* | | | −%69 … −%88 |

`bot1_1800` yerine `bot1_900`: ikisi zaten %68 aynı kupon, iki katı bedel (K91: ikinci 900'ün
marjinal ROI'si −%40…−60). `acgozlu900_15` yerine `acgozlu900`: K156(f), aynı kuponun iki saati,
`900`'ün iki katı verisi var.

## (d) KAYIT İÇİN: BU BİR TAVSİYE DEĞİL

Soru *"zorunda olsan hangisi"*ydi. Canlı para kararı K98'de verildi (hayır) ve K140-EK'te
güçlendi (%96 örtüşme). En iyi ikili bile −%52; en büyük bilet çıkınca −%64. **Hiçbiri kâr
beklentisi taşımıyor.** Ayrıca kullanıcının kendi çerçevesi (*"vurgun değil sürdürülebilirlik"*)
ile bot1'in piyango biçimi çelişiyor; bu çelişki çözülmedi, kullanıcıya açıkça bırakıldı.

---

**K158 — SESSİZ VERİ KAYBI: KULLANICI "DOKUNMA" DEDİ. Yakalama penceresi ve görev aralığı
DEĞİŞMEYECEK; BEKLEYENLER #23 kapandı.** 8 Eyl 2026.

Kullanıcı: *"karar 23'e de dokunma."* K155-EK'in tavsiyesi (Yol 3) **onaylandı**.

- **Yol 1** (görev aralığı 15 dk → 5 dk) **düştü** — `oran_log` yoğunluğunu 3 katına çıkarır,
  K76/K111'in dayandığı veri üretme süreci deney ortasında değişirdi.
- **Yol 2** (`--dk` 5 → 20) **düştü** — tahmin anını postaya 20 dk kalaya çeker, `defter`in
  anlamını değiştirirdi (K111 bu farkın gerçek olduğunu ölçmüştü).
- **Yol 3 — dokunma: SEÇİLDİ.** Kabul edilen bedel: kaçan ~%8 koşunun *"yarıştan önce ne
  tahmin etmiştik"* satırı kalıcı olarak eksik kalır (defterin ~%7'si). Telafisi olmayan dört
  dosya (K150) zaten etkilenmiyordu; ham arşiv ve Altılı kupon akışı sağlam.

**KAZANILAN:** geçmiş ile gelecek aynı süreçle üretilmeye devam eder — 25 Eylül'ün S1 ölçümü
(`kod/s1_olcum.py`) tek bir veri rejimi üzerinde koşar.

**AYRI TUTULAN, KAPANMADI:** K105'in *"10 dk grubu YOK"* eksiği için açılabilecek kol bu
kararın kapsamı dışındadır — o bir tamir değil yeni bir koldur, tetiği 25 Eylül'den sonrasıdır
ve açılırsa ön-kayıtlı olarak açılır (K33/K52).

**BU KARARI NE ÇÜRÜTÜR:** kaybın defterle sınırlı olmadığı, telafisi olmayan bir dosyaya da
dokunduğu ölçülürse — o zaman fatura yeniden hesaplanır.

---

**K159 — ONLİNE TAHMİNCİLERLE KIYAS: DOĞRU KAYNAKLA ÖLÇÜLDÜĞÜNDE SİSTEMİMİZ AÇIK FARKLA ÖNDE,
GENİŞLİK KONTROLÜNDEN DE GEÇİYOR.** 9 Eylül 2026. Kullanıcı: *"online at yarışı bültenleri ve
tahminciler var, biz bunların Altılı tahminlerini hiç değerlendirmedik."*

## (a) KAYNAK TARAMASI — çoğu kullanışsız çıktı

Denenenler: ganyan.com.tr, sonduzluk.com, puanlibulten.com, ganyantime2.com, agftablosu.com,
bankotahminler.com, altiliganyan.com, kirbacyarisgazetesi.com, sihirlikantarma.org,
iddaatahmin11.com, horseturk.com.

| kaynak | durum |
|---|---|
| ganyan.com.tr (Ferhat Pusa) | 402+ sayfa arşiv ama içerik **VIP üyelik** arkasında, açılmıyor |
| sihirlikantarma.org | genel bilgi sitesi, Altılı'ya özel yapılı format yok |
| kirbacyarisgazetesi.com, agftablosu.com, iddaatahmin11.com | yüzeysel bakıldı, ücretsiz görünüyor ama derinlemesine denenmedi |
| horseturk.com | ücretsiz, tahmin edilebilir URL, 354 sayfa arşiv, temiz format — **iyi aday, bu turda kullanılmadı** |
| **ganyantime2.com** | tek gerçek ücretsiz kaynak gibi göründü, **AMA** ciddi kapsama boşluğu var |
| **bankotahminler.com** | ücretsiz, **açık WordPress REST API**, **17.702 yazı, 2011'e kadar arşiv**, birden çok imzalı tahminci — **kullanılan kaynak** |

## (b) İLK DENEME (ganyantime2.com) — kaynağın kendisi güvenilmez çıktı

"Fanatik Hipodrom Gazetesi" tahminlerini yayınlıyor, format tam bizim ayak/at yapımızla
örtüşüyor (JSON-LD `articleBody`). Ama rastgele denenen 8 günün **5'inde başlık doğru,
içerik tamamen boş** (yalnız reklam linki, tahmin hiç girilmemiş) — **%62,5 boş**. Yalnız 3
günde gerçek veri bulunabildi (27 Ağu, 28 Ağu kısmi, 5 Eyl) → **n=5 olay, 30 ayak**:

| | GAZETE | ACGOZLU900 | ORTA |
|---|---|---|---|
| Ayak isabeti | %56,7 (17/30) | %50,0 | %30,0 |
| 6/6 | 0/5 | 0/5 | 0/5 |

Olay-bootstrap ROI farkı %95 GA'sı **sıfırı içeriyordu** [−11,6, +177,1] (K159 öncesi ölçüm,
sonuç görülmeden bağlanmış bir ölçüt yoktu — bu tur kasıtlı olarak keşif amaçlıydı). Kaynağın
kendisinin güvenilmezliği yüzünden **bu ölçüm karara temel olamaz**, yalnız ikinci denemeyi
tetikledi.

## (c) İKİNCİ DENEME (bankotahminler.com) — n=36 olay, 5 imzalı tahminci

`wp-json/wp/v2/posts?search=ALTILI` ile 20 Tem–8 Eyl penceresinde **57 yazı** bulundu
(Stalingrad, Centaur, Rising, can911, Toroman37, Admin). **51/57 (%89,5) ayrıştırıldı**
(Toroman37'nin 4 yazısı farklı format, atlandı). Kendi arşivimizle (`katilim.csv` kazanan+oran)
ve o gün/seq için kurulmuş `acgozlu900` kuponuyla (`altili_kupon.csv`) eşleşen **36 olay**
kaldı (19'unda o gün/config kuponu yoktu, 9'unda arşiv kaydı yoktu).

**Yöntem doğrulaması:** Stalingrad'ın çift-ızgara formatı ("ŞEHİR 1" / "ŞEHİR 2") kosu-numarası
düzeyinde bizim `seq1` (koşu 1-6) / `seq2` (koşu 4-9) yapısıyla **birebir örtüştüğü** elle
teyit edildi (5 Eylül Ankara örneğinde tüm 12 hücre satır satır doğrulandı).

### Genel sonuç

| | TAHMİNCİLER (havuz) | BİZİM (acgozlu900) |
|---|---|---|
| Ayak-başı isabet | %34,7 (66/190)† | **%63,4** (137/216) |
| 6/6 tam isabet | 0/36 | 2/36 |
| Sürpriz ayak yakalama‡ | %22,2 (8/36) | **%33,3** (12/36) |

† 26 ayakta tahminci "HEPSİ" (fikir yok) yazmış — değerlendirme dışı bırakıldı; dahil edilse
tahminci lehine değil aleyhine olurdu. ‡ her olayın en yüksek kapanış oranlı kazananı.

**Olay-bootstrap (ayak-bağımsız, 10.000 tekrar):** fark (tahminci−biz) **−28,6 puan, %95 GA
[−37,3, −19,6]** — sıfırı içermiyor.

### GENİŞLİK KONTROLÜ — asıl sağlam bulgu

Biz ortalama **4,11 at/ayak**, tahminciler **2,83** yazıyor (K156'nın "genişlik = beceri değil
bütçe" bulgusu burada da akla geldi). Aynı genişlikte kıyaslandı:

| genişlik | TAHMİNCİ | BİZİM |
|---|---|---|
| **1 at (banko)** | **%11,8** (9/76) | **%43,1** (22/51) |
| 3 at (medyan, ikisinde de) | %51,5 (17/33) | %58,3 (14/24) |

**Banko iddiası genişlik farkından bağımsız olarak çöküyor** — ve tek bir tahminciye özgü
değil, üçü ayrı ayrı test edildi: Centaur %15,4 (2/13), Stalingrad %12,5 (4/32), Rising %10,0
(3/30). Ortalama saha büyüklüğü (~10 at) düşünülürse bu, rastgele seçmekten ayırt edilemiyor.
K114'ün "hak edilmemiş" (en zayıf) banker kategorimiz bile %30,4 tutuyordu — bunların hepsinden
daha iyi.

## (d) SINIRLAMALAR (dürüstlük payı)

- Bootstrap **olay-kümelemesi YAPILMADI** (ayak-bağımsız varsayıldı) — GA'yı olduğundan dar
  gösterebilir; ama farkın büyüklüğü (28 puan) bunu fazlasıyla aşıyor.
- Tek config (`acgozlu900`) kullanıldı; `orta`/`bot1_900` ile tekrarlanmadı.
- n=36 hâlâ mütevazı; ±5 puanlık ince bir kenarı ayırt etmeye yetmez — ama burada ölçülen fark
  ince değil.
- horseturk.com ve iddaatahmin11.com gibi diğer adaylar bu turda kullanılmadı; sonuç yalnız
  bankotahminler.com'un beş imzalı tahmincisi için geçerli, "tüm online tahminciler" için
  genellenemez.

## (e) HÜKÜM

**İki farklı ücretsiz kaynak, iki farklı ölçüm yöntemiyle test edildi.** Zayıf kaynakla
(ganyantime2, n=5) belirsiz bir sonuç çıktı; güçlü kaynakla (bankotahminler, n=36, genişlik
kontrollü) net ve tutarlı bir sonuç çıktı: **kendi sistemimiz, aynı genişlikte bile, beş
imzalı tahmincinin hepsinden daha iyi tutturuyor.** Bu, K140-EK'in "sistem piyasanın %96
kopyası" bulgusuyla ÇELİŞMİYOR — piyasayı (kamu/AGF) yenip yenmediğimiz ayrı bir soru; burada
ölçülen yalnız "ücretsiz online tahminciler" karşısındaki durumumuz.

**KARAR (9 Eylül 2026): İZLEME KOLUNA DÖNÜŞTÜRÜLMEYECEK — KAPANDI.** Kullanıcı: *"izleme koluna
dönüştürmeye değecek bir durum yok ölçümlerine göre değil mi"* — doğrulandı. Gerekçe: bir kol
ancak öğrenilecek/yapılacak bir şey varsa açılır (K129/AGF örneğinde olduğu gibi); burada üç
tahmincinin **üçü de** aynı zayıf noktada (banko iddiası rastgele seçmekten ayırt edilemiyor),
**sürpriz yakalamada da** tahminciler bizden kötü çıktı (%22,2 vs %33,3) — "belki bir gün işe
yarar" için hiçbir zemin yok. n=36 hâlâ mütevazı ve horseturk.com/iddaatahmin11.com denenmedi,
ama bu bir kanıt açığı değil, doyurulmamış bir merak; üç bağımsız kaynak zaten aynı yöne işaret
etti. **Yeniden açılması için K33/K52 gereği yeni bir mekanizma iddiası VEYA yeni veri gerekir**
— "bir daha bakalım" tek başına gerekçe değildir.

---

**K160 — SABİT-3 KOLU CANLIYA ALINDI: her ayakta eşit sayıda at (3), üç config, ayrı sayfa.
bot1@15dk ÖLÇÜLDÜ ve AÇILMADI. Çalışan 7 config'e dokunulmadı — kanıtlandı.** 9 Eyl 2026.

Kullanıcı: *"sabit 3 atlı kupon kuralım yarınki koşulardan itibaren"* ve *"çalışan sisteme asla
zarar gelmeyecek onu unutma."*

## (a) NEREDEN GELDİ — genişlik zinciri

K88 "genişlik modelin güveninden değil bütçenin 6. kökünden geliyor" demişti; K156 canlı sicilde
ayak isabetinin **genişliğin kopyası** olduğunu ölçtü; K157 acgozlu_v2'nin kuponlarının %54'ünün
1. ayakta öldüğünü gösterdi. Bu oturumda soru tersine çevrildi: **genişliği hiç dağıtmasak,
her ayağa eşit sayıda at yazsak ne olurdu?**

**Canlı sicilde ölçüldü (432 kupon, K155-EK'in mantıksal-sınır yöntemiyle):**

| config | gerçek ROI | eşit-3 ROI |
|---|---|---|
| acgozlu900 | −%67,0 | **+%18,0 … +%35,1** |
| acgozlu_v2 | −%86,4 | **+%62,0** |
| bot1_900 | −%36,6 | −%32,9 … +%11,6 |
| acgozlu900_15 | −%78,2 | −%69,1 |
| **toplam (432 kupon)** | **−%64,5** | **−%1,0 … +%17,3** |

**Genişlik taraması (aynı yöntem, tam tarih):** sabit-3 −%1,0…+%17,3 · sabit-4 **−%69,1** ·
sabit-5 −%47,0. Bedel k⁶ ile patlarken (729 → 4.096 → 15.625) ayak isabeti çok daha yavaş
büyüyor (%58,7 → %67,6 → %74,4) — **3 tatlı nokta, 4 en kötüsü.** İronik not: gerçek sistemin
ortalama genişliği zaten ~4,0 (K156), yani taranan üç noktanın en kötüsünün bölgesinde duruyor.

## (b) ÇELİŞKİ AÇIKÇA YAZILIYOR — arşiv testi TERS söyledi

`kod/esit_ayak_test.py` (1.526 OOS olay, ön-kayıtlı ölçütle) sabit-3'ü açgözlüye karşı test etti
ve **KRİTER GEÇİLEMEDİ**: 6/6 sayısı 174 vs 235 (61 DAHA AZ), eşli ROI farkı +7,8 puan ama
%95 GA [−3,5 , +20,1] sıfırı içeriyor.

**Bu testin kusuru ölçüldü:** arşivde tek-at (banker) ayakları **%50,0** tutuyor, canlıda
**%36,4**. Sebep K130 — `ganyan_muhtemel` == kapanış oranı, yani arşiv backtestinin piyasa
terimi koşu sonrası bilgiyle kirli ve **tam da tartışılan mekanizmayı** (açgözlünün banker
kararlarını) şişiriyor. Arşiv bu soruda tarafsız hakem değil.

**Hüküm:** iki ölçüm çelişiyor, ikisinin de kusuru var (canlının kusuru azlık, arşivin kusuru
sızıntı). Bu yüzden kol **"kanıtlandı" diye değil, "sızıntısız ölçüm için" açıldı.** Ön-kayıtlı
ölçüt BEKLEYENLER #27'de, sonuç görülmeden yazıldı.

## (c) bot1@15dk ÖLÇÜLDÜ ve AÇILMADI

Kullanıcı sordu: *"bot1 için 15 dk kala kupon kurmaya gerek var mı, kamuya bakmıyor sonuçta."*
Ölçüldü (341 koşu, iki snapshot da olan):

| | top-3 kümesi AYNI | tam sıralama AYNI |
|---|---|---|
| **bot1** | **%97,1** | %94,7 |
| bot2 | %61,6 | %18,8 |

bot1 oran-kör; 15 dakikada değişecek bir mekanizma yok (kalan %2,9 muhtemelen geç scratch/jokey
değişikliği). 6 ayakta ~%84,5 ihtimalle **birebir aynı kombinasyon** çıkardı → K156-d'nin "aynı
bahsin iki kopyası" tuzağı. **Kullanıcının sezgisi doğruydu, kol açılmadı.**

## (d) NE KURULDU

| config | puan | dk | aile | kombo | bedel |
|---|---|---|---|---|---|
| `bot1_sabit3` | bot1 | 30 | temel | 729 | ~911 ₺ |
| `bot2_sabit3` | bot2 | 30 | kamu | 729 | ~911 ₺ |
| `bot2_sabit3_15` | bot2 | 15 | zaman | 729 | ~911 ₺ |

- `kod/altili_backtest.py` → yeni `kupon_kur_esit(ayak_atlari, k=3)`
- `kod/altili_canli.py` → KONFIG'e 3 satır + dispatch'e `elif dagitim == "esit"` dalı
- `kod/altili_sabit3_rapor.py` (YENİ) → `raporlar/altili_sabit3.html` — **ayrı sayfa**
  (kullanıcı: *"altılı takip sayfasına yedirme"*; mevcut sayfa zaten 7 config'i yan yana
  gösteriyor, 3 daha eklemek okunamaz yapardı)
- `kod/takip.py` → iki noktaya (kupon kurma sonrası + sonuçlama sonrası) **ayrı try/except ile
  izole** sayfa üretim çağrısı

## (e) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ — KANITLANDI, iddia edilmedi

1. **Satır düzeyinde saf ekleme:** `git diff` — 38 ekleme, silinen/değişen tek satır import
   listesinin devamı (virgül + yeni isim). Hiçbir mevcut kod satırı değişmedi.
2. **`kod/ast_diff.py`:** yalnız beklenen bloklar değişti — `kupon_kur_esit()` YENİ,
   `KONFIG` ve `kupon_hazirla()` genişledi. Diğer 9 çekirdek dosyanın tamamı "hepsi AYNI".
3. **GERÇEK KUPONLARA KARŞI ÜRETİM TESTİ (en güçlü kanıt):** 8-9 Eylül'ün kayıtlı kuponları
   yeni kodun dağıtıcılarıyla yeniden üretildi → **34/34 BİREBİR AYNI, 0 fark.**
4. **Hata izolasyonu:** yeni sayfa üretimi ayrı try/except içinde; patlarsa ne takip akışı ne
   `raporlar/altili.html` etkilenir.
5. `aktif_konfig()` doğrulandı: 7 mevcut config aynen duruyor, 3 yeni config doğru dk gruplarına
   düştü (30 dk: 7 config · 15 dk: 3 config).

**BİLİNEN YAN ETKİ (dokunulmadı, not ediliyor):** `kod/altili_zaman_test.py` (OFFLINE test,
canlı akışa bağlı DEĞİL) `KONFIG.items()` üzerinde dönüp koşulsuz `ay["kapsam"]` okuyor; yeni
"esit" config'lerde bu alan yok → o script çalıştırılırsa KeyError verir. Canlı sistemi
etkilemez; düzeltmesi ayrı bir iştir.

## (f) BU KARARI NE ÇÜRÜTÜR

BEKLEYENLER #27'nin ön-kayıtlı ölçütü (≥50 kupon, eşlenik kıyası, 6/6 + eşli ROI GA'sı) düşerse
kol kapanır. Ayrıca: sabit-3'ün canlı sicildeki üstünlüğü büyük ölçüde **tek bir olaydan**
geliyordu (19 Ağustos İstanbul, 90.395 ₺ — acgozlu900'ün eşit-3 kârının %61'i). Bu, K106/K157'nin
"tek bilet" uyarısının aynısıdır ve ölçüt tam bu yüzden dayanıklılık kontrolü içeriyor.

---

**K161 — ÜÇ CONFIG EMEKLİ (`orta`, `orta_15`, `bot1_1800`); AKTİF TÜRLERİN TAMAMI —
SABİT-3 DAHİL — TEK SAYFADA TOPLANDI; emekli sicili ayrı arşiv sayfasına taşındı.** 9 Eyl 2026.

Kullanıcı: *"orta ve orta 15 ve bot1-1800 kuponlarını emekli edelim"* ve ardından
*"sabit3 ve aktif kalacak tüm kuponlarımızı gene altılı takip başlığında tek sayfaya toplayalım
… başlığı gene altılı takip olsun ve raporlar klasöründe değil eski yerinde olsun."*

## (a) NEDEN BU ÜÇÜ — sayılar (sonuçlanmış canlı kâğıt sicili)

| config | kupon | 6/6 | bedel | ödül | net | ROI |
|---|---|---|---|---|---|---|
| `orta` | 157 | 2 | 17.981 | 20.011 | **+2.030** | **+%11,3** |
| `orta_15` | 73 | 1 | 8.430 | 2.077 | −6.353 | −%75,4 |
| `bot1_1800` | 91 | 4 | 196.530 | 42.524 | −154.006 | −%78,4 |

- **`bot1_1800` — itirazsız.** [[K118]] 24 Ağu'da emekliliği önermiş, kullanıcı "şimdilik devam
  etsin" demişti. Bugün 91 eşleşmiş Altılı'da: `bot1_900` net −63.542 (2× 6/6), `bot1_1800`
  net −154.006 (4× 6/6). Fazladan ödenen ~90.464 ₺'nin karşılığı, 900'ün yakalamadığı **2 Altılı**
  (31.08 BURSA-2 → 5.598 ₺, 25.08 ANKARA-2 → 2.077 ₺; toplam **7.675 ₺**). K118'in "tek başına
  hiçbirini yakalamadı" cümlesi o tarihte doğruydu, sonra iki kez oldu — **hüküm değişmiyor,
  kayıt düzeltiliyor.**
- **`orta_15` — [[K153]]'ün kullanıcıya bıraktığı karar veriliyor.** Ölçüm: 408 eşleşmiş ayakta
  +5 ayak, McNemar **p=0,576**, %95 GA [−1,96 , +4,41] — sıfırı içeriyor. Eşli pencerede ROI
  −%75,4 vs `orta` −%75,1. 15 dk sorusu **kapanmıyor**: `acgozlu900_15` ve yeni `bot2_sabit3_15`
  ile geniş bantta açık kalıyor; kapanan yalnız DAR banttaki ikizi.
- **`orta` — TEK ARTIDAKİ CONFIG'İ EMEKLİ EDİYORUZ, gerekçesi yazılmalı.** +%11,3'ün tamamı
  **tek olaydan**: 23.07 ANKARA 2. Altılı, 90 ₺'lik kupona **17.934 ₺**. O olay çıkarılınca
  net **−15.904 ₺ (≈ −%88)**. `orta_15` ile birlikte koştuğu 73 Altılı'lık pencerede (15 Ağu →)
  `orta`'nın kendisi **−%75,1** — diğerlerinden farkı yok. [[K106]]/[[K157]]'nin "tek bilet"
  uyarısının bu maddedeki karşılığı: **36-157 kuponluk sicilde net TL tek olayın gürültüsüdür.**

**Kâğıt bütçesine etkisi:** emekli edilenler Altılı başına ~2.390 ₺ (114 + 115 + 2.160), yeni
sabit-3 kolu ~2.733 ₺ (3 × 911). Net değişim **+343 ₺/Altılı** — sabit-3 kolu kendini neredeyse
tam olarak ödedi.

## (b) SAYFA DÜZENİ — [[K160]]'ın "ayrı sayfa" gerekçesi ÇÜRÜDÜ

K160 sabit-3'ü ayrı sayfaya koymuştu, gerekçe: *"mevcut sayfa zaten 7 config'i yan yana
gösteriyor, 3 daha eklemek okunamaz yapardı."* Üç config emekli olunca ve emekliler sayfadan
çıkınca aritmetik değişti: **dün 11 sütun (7 aktif + 4 emekli) → bugün 7 sütun (4 + 3 sabit-3).**
Ayırmanın sebebi kalmadı → `raporlar/altili_sabit3.html` ve `kod/altili_sabit3_rapor.py`
**silindi**, sabit-3 ana sayfaya döndü. Sayfa eski yerinde, eski başlığıyla: `raporlar/altili.html`,
"ALTILI GANYAN — kupon takibi", `altili_goster.bat` ile açılır.

**Ayrı sayfanın tek üstünlüğü ana sayfaya taşındı:** kupon-anı sıralaması artık **her dk grubu
için ayrı satır** basılıyor (30 dk ve 15 dk). Eskiden yalnız 30 dk'lık fotoğraf yazılıyordu;
`acgozlu900_15` kendi 15 dk'lık vektörüyle seçim yaptığı hâlde sayfada o vektör **hiç
görünmüyordu** — "bu kupon neden bunu aldı" sorusu yanlış cetvelle cevaplanıyordu. BOT1 CETVELİ
satırı da artık o dk grubunda bot1 config'i varsa basılıyor ve adı doğru yazılıyor.

**Emekli sicili silinmedi** ([[K100]] kuralı): `raporlar/altili_emekli.html` — 7 emekli tür,
529 kupon, 8× 6/6, bedel 326.690 ₺, ödül 71.333 ₺, net −255.357 ₺; her türün yanında
**durdurma tarihi ve tek cümlelik gerekçesi**. Ana sayfada tek satır özet + bağlantı duruyor.

**KAYIT SÜREKLİLİĞİ KANITI:** GENEL TOPLAM değişiklikten önce ve sonra **birebir aynı** —
bedel 799.813,75 ₺ · ödül 236.768,51 ₺ · net **−563.045,24 ₺**. Sütunlar kalktı, sicil kısalmadı.

## (c) NE DEĞİŞTİ (dosya dosya)

- `kod/altili_canli.py` — KONFIG'de **yalnız 3 `aktif` bayrağı** True→False; `html_yaz` emeklileri
  sütun olarak basmaz + EMEKLİLER özet satırı + arşiv bağlantısı; `_siralama_html` dk grubu başına
  satır (yeni `_kupon_ani_satiri`); yeni `_tarayicida_ac` (sayfa **Chrome**'da açılır, bulunamazsa
  varsayılan tarayıcı — iki dal da try korumalı).
- `kod/altili_emekli_rapor.py` (YENİ) — `raporlar/altili_emekli.html`. Emekli listesini
  `KONFIG`ten türetir (elle liste yok), salt-okunur.
- `kod/takip.py` — sabit-3 sayfa çağrısının yerini emekli arşiv çağrısı aldı (aynı iki nokta,
  aynı ayrı try/except izolasyonu).
- **Silindi:** `kod/altili_sabit3_rapor.py`, `raporlar/altili_sabit3.html`.

## (d) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ — kanıt

`kod/ast_diff.py`: değişen bloklar **yalnız** `takip.py::gecis()` (kanca değişimi), `altili_canli`
modül düzeyi (3 bayrak) ve **dört GÖRÜNTÜ fonksiyonu** (`html_yaz`, `toplam_blok`, `_resmi_satir`,
`_siralama_html`) + iki yeni fonksiyon. **Kupon kuran yolun tamamı — `kupon_hazirla`,
`kupon_zamani_kur`, `sonucla_altili`, `altili_backtest`'in tüm dağıtıcıları — "hepsi AYNI".**
Diğer 10 çekirdek dosyada tek blok değişmedi. `aktif_konfig()` doğrulandı: 7 aktif
(30 dk: `acgozlu900`, `acgozlu900_15`, `bot1_900`, `acgozlu_v2`, `bot1_sabit3`, `bot2_sabit3` ·
15 dk: `acgozlu900_15`, `bot2_sabit3_15`), 7 emekli.

## (e) BU KARARIN BEDELİ — açıkça yazılıyor

Bu emeklilikle canlıda **`kapsam` dağıtıcısı kalmadı** (K100 onu `orta` ile temsil ediyordu) ve
**729 kombinasyonun altında hiçbir kupon türü kalmadı.** Yani "ucuz/dar bant" ekseni canlı
sicilde artık ölçülmüyor; K57/K88'in bu bantla ilgili bulguları arşiv testlerinde donuyor.
Geri açmak **tek bayrak** meselesidir (`"aktif": True`) ve sicil kesintisiz devam eder —
config satırları silinmedi. Sabit-3 (729 kombo, ~911 ₺) bu bandın yerine geçmez; farklı bir soru.

---

**K162 — EKÜRİ (bağlı at) TESPİTİ SİSTEME GİRDİ: sonuçlamada kazanan kümesine katılıyor,
kupon kurarken ikinci slotu boşa harcaması engelleniyor.** 10 Eyl 2026.

Kullanıcı bir ayakta eküri fark etti ve sordu: *"sistem parametrelerimizde eküri tespiti yok mu.
… eküri tespiti eksik olduğu için tutmamış olarak kaydedilen koşular ve kuponlar var mı. ve eküri
tespiti yapılmadığı için ekürileri birlikte yazan ayaklar var mı"*. Önce ölçüldü, sonra yazıldı.

## (a) BULGU: veri elimizdeydi, kimse okumuyordu

`veri/katilim.csv`'de **`ekuri` sütunu var** (39. sütun; 354.461 at-satırının **%5,8'i** bir eküri
grubunda) ve `kod/gunluk.py:149` + `kod/duzlestir.py:177` bunu program feed'inin `EKURI` alanından
dolduruyor. **Ama hiçbir kod tüketmiyordu:** ne `kazananlar_kumesi` (yalnız `SONUC == 1`), ne
dağıtıcılar. Yani eksik olan **veri değil, o veriyi okuyan satırdı.** Yeni kazıma gerekmedi.

## (b) TJK'da eküri GERÇEKTEN bağlı — üç bağımsız kanıt

Kullanıcının öncülü doğrulanmadan kabul edilmedi; 2026 verisinden üç ayrı yoldan sınandı:

1. **Aynı ganyan oranı:** sonuç feed'indeki **1.015** eküri grubunun **1.014'ünde** koşan atların
   ganyanı birebir aynı. Tek istisna boş oran alanı (veri boşluğu, bağlılık kopması değil).
2. **Çoklu bahisler ikili yazılıyor:** `2. ÇİFTE(3/1,12)` · `6. ÇİFTE(7/2,5)` ·
   `1. 3'LÜ GANYAN(2/3/3,5)` — kazanan ayak, eküri çifti olarak kaydediliyor.
3. **Doğrulanan örnekler:** 226469 (#6-#9, ikisi de 2,30) · 226681 (#5-#3, ikisi de 3,15) ·
   227034 (#5-#2, ikisi de 2,45).

## (c) GEÇMİŞTE NE OLDU — ölçüldü, iki ayrı zarar

**(A) "Tutmadı" yazılan ama gerçekte tutan ayak: 10 satır / 3 koşu.**

| tarih | koşu | gerçek kazanan | bizim yazdığımız | etkilenen config |
|---|---|---|---|---|
| 29.07 İSTANBUL 2.Altılı ayak5 | 226469 | #6 | #9 | dar, orta |
| 09.08 İZMİR 1. ve 2.Altılı | 226681 | #5 | #3 | dar, orta, geniş |
| 28.08 İSTANBUL 2.Altılı ayak4 | 227034 | #5 | #2 | orta, orta_15, bot1_900, bot1_1800 |

**KAÇAN ÖDÜL YOK — bu ölçüldü, varsayılmadı.** Tüm sicil eküri-genişletilmiş kazanan kümesiyle
yeniden hesaplandı: **hiçbir kupon 6/6'ya dönmüyor.** En iyi sonuç 28.08 İSTANBUL'da
`bot1_900`/`bot1_1800`/`orta_15` için **0/6 → 5/6**, `orta` için 0/6 → 4/6 — ve 5/6 ödeme yapmaz
([[K52]]). Etkilenen tek büyüklük **ayak isabeti** (hafif düşük kayıtlanmış).

**(B) Eküri ikilisini aynı ayağa boşa yazma: 378 ayak / 323 kupon** (382 grup-örneği; bir ayakta
iki grup birden çakışabiliyor). Config kırılımı (ayak): acgozlu900 93 · acgozlu_v2 62 ·
acgozlu900_15 48 · orta 39 · ayrisma900 27 · bot1_900 26 · genis900 23 · genis 18 · orta_15 18 ·
bot1_1800 16 · dar 12. Geniş config'lerde ~4 atlık ayakta 1 slot israfı; **sabit-3'te o ayak
fiilen 2 ata düşer — %33 genişlik kaybı.** Mevcut 12 sabit-3 kuponunda henüz denk gelmemişti.

## (d) KULLANICI KARARLARI (uygulamadan önce soruldu)

1. **Kapsam: sonuçlama + kupon kurma.** Rapor rötuşu YOK.
2. **Geçmiş: yalnız ileriye dönük.** 10 tarihsel ayak kaydına dokunulmadı.

## (e) NE YAZILDI

- `kazananlar_kumesi` — kazanan kümesi eküri grubuyla genişletilir. Grup **yalnız KOŞAN**
  atlardan kurulur (`KOSMAZ` False): ikilinin biri çekildiyse bağlılık kalmaz, genişletme olmaz.
  **Koşup dereceye giremeyen at gruba DAHİL** — bahis birimi koşuya çıkmakla oluşur (226681'de
  #6 böyleydi, ganyanı #14 ile aynıydı). Mevcut başabaş deseniyle birebir aynı: `secilenler & kaz`.
- `_ekuri_gruplari(g)` (YENİ) — ayağın at tablosundan grupları çıkarır. Kaynak bilerek `g`:
  yalnız koşan+puanlanmış atları içerdiği için çekilmeler kendiliğinden elenir.
- `_ekuri_topla(sec, puanlar, gruplar)` (YENİ) — bir ayakta aynı gruptan ≥2 at seçilmişse,
  **config'in KENDİ puan vektörüne göre** (bot1 config'i bot1 ile) en yükseği kalır; boşalan
  slota sonraki en yüksek puanlı, seçilmemiş ve temsil edilen bir gruba ait olmayan at gelir.
  **Ayak genişliği, kombinasyon ve bedel korunur** — sabit-3 yine tam 729.
- `kupon_hazirla` — dağıtıcı dalının **tamamından sonra tek noktada** çağrılır: her config aynı
  kurala tabi, dolayısıyla sabit-3 ↔ eşleniği kıyası **simetrik** kalır (BEKLEYENLER #27 bozulmaz).

**Geriye dönük etki yok:** `sonucla_altili()` yalnız `sonuclandi`'sı boş satırlara dokunur.
`yeniden_sonucla()` (`--duzelt`, elle) aynı yardımcıyı paylaşır — ileride başka bir sebeple
çalıştırılırsa o 10 ayağı da düzeltir; bu kararda **çalıştırılmadı**.

## (f) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ — kanıtlandı

1. **`kod/ast_diff.py`:** değişen bloklar tam olarak `_ekuri_gruplari` (YENİ), `_ekuri_topla`
   (YENİ), `kazananlar_kumesi`, `kupon_hazirla`. **Diğer 11 çekirdek dosyanın tamamı "hepsi AYNI"**
   — `altili_backtest.py` (dağıtıcılar) ve `defter.py` dahil.
2. **Tarama (en güçlü kanıt):** `_ekuri_topla` geçmiş **5.976 ayağın tamamı** üzerinde çalıştırıldı
   → değiştirdiği ayak sayısı **378**, eküri çakışması olan ayak sayısı **378**. Çakışma
   olmayan **tek bir ayak bile** değişmedi.
3. **Birim testleri:** üç bilinen koşuda genişletilmiş küme doğru ({6,9}/{5,3}/{5,2}); çekilen
   ortak katılmıyor; koşup derece alamayan ortak katılıyor; sabit-3 kombinasyonu 729 kalıyor;
   grup yokken fonksiyon kimlik.
4. **Dar kapı:** her iki değişiklik de "bu koşuda ≥2 koşan atlı eküri grubu var" koşuluna bağlı.
   Eküri olmayan koşularda kod yolu birebir eskisi gibi.

## (g) KAPSAM DIŞI — bilerek bırakıldı

`kod/defter.py::sonucla` **aynı boşluğa sahip**: `kazandi = int(s == 1)`, yani eküri eşleniğini
tahmin edip diğeri kazandığında ganyan kuponu "kaybetti" sayılıyor. Bu, model **kalibrasyonunu**
ve `plase_model` / `s1_olcum` zincirini besliyor; `s1_olcum` 25 Eylül'e kadar **mühürlü**.
Dokunulmadı → BEKLEYENLER #28.

**Rapor rötuşu da yapılmadı** (kullanıcı kararı): sıralama satırındaki yeşil kazanan vurgusu
yalnız fiziksel kazananı işaretlemeye devam ediyor. Eküri ile tutan bir ayakta hücre "tuttu"
görünürken alttaki cetvelde tik diğer numarada olacak — **bilinen, kabul edilmiş kozmetik.**

## (h) BU KARARI NE ÇÜRÜTÜR

TJK eküri bağlılığını kaldırırsa (ya da bir koşuda "eküri bozuldu" ilan edilirse) genişletme
yanlış olur. Nöbetçi ölçü elde: sonuç feed'inde bağlı atların **ganyanı ayrışırsa** bağlılık
kopmuş demektir (bugün 1.014/1.015 aynı). Bu oran düşerse kural yeniden gözden geçirilir.

**K162-EK — GENİŞLETMEYE İKİNCİ KAPI: piyasa da tek birim fiyatlamamışsa eküri sayılmaz.**
10 Eyl 2026, kullanıcı *"bundan sonra eküriler sorunu çözüldü mü kesin olarak"* diye sorunca
kalan sessiz başarısızlık modu arandı ve kapatıldı.

**RİSK:** K162'nin ilk hâli `EKURI` grup kimliğine **koşulsuz** güveniyordu. TJK bir koşuda
bağlılığı bozar ama alan kimliğini feed'de bırakırsa, tutmayan bir ayağı **tutmuş sayardık** —
yani kendi sicilimizi şişirirdik. Bu projede yanılma yönü her zaman aleyhimize olmalı.

**KAPI:** genişletme artık iki şartı birden ister — (1) grupta ≥2 **koşan** at, (2) o atların
sonuç feed'indeki **ganyanı birebir aynı ve boş değil**. Bağlı atlar tek birim fiyatlanır
(2026'da 1.014/1.015 grup böyle); oran ayrışıyorsa bağlılık kopmuş demektir.

**BEDELİ ÖLÇÜLDÜ, BEDAVA:** arşivde genişletmenin fiilen çalıştığı **187** grubun yalnız
**1'inde** kapı devreye girerdi (07.06 İSTANBUL 225456, #12'nin oran alanı BOŞ — gerçek kopma
değil, veri boşluğu). Yani emniyet, ölçüme hiçbir şey kaybettirmeden alındı.
Doğrulama: oran ayrışık ve boş-oran senaryolarının ikisinde de genişletme yapılmıyor (birim test).

**NÖBETÇİ ÖLÇÜ:** "aynı oranlı eküri grubu / tüm eküri grupları" oranı bugün 1.014/1.015.
Bu oran belirgin düşerse TJK bağlılık kuralını değiştirmiş demektir → K162 yeniden açılır.

**K162-EK2 — GANYAN KÂĞIT KUPONU da eküriyi tanıyor; ama PLASE'ye DOKUNULMADI çünkü
plase eküriyi BAĞLAMIYOR (ölçüldü).** 10 Eyl 2026. Kullanıcı: *"paper py yi de ileriye dönük kapat"*.

## (a) Boşluk

`kod/paper.py::sonucla_paper` ganyan kâğıt kuponunu `kaz = son == 1` ile kapatıyordu — yani
eküri eşleniğini oynayıp **bağlı ortağı** kazandığında kupon "kaybetti" sayılıyordu.
Ölçüldü: **7 ganyan kâğıt kuponu** bu yüzden yanlış kaybetmiş (17.07 · 20.07 · 24.07 · 22.08 ·
30.08 ×2 · 05.09; her biri 15 ₺).

**Ödeme tutarı zaten doğruydu:** bağlı atların GANYAN'ı aynı olduğu için `mik * gan` hesabı
değişmiyor — yanlış olan yalnız kazandı/kaybetti testiydi.

## (b) YENİ BULGU — PLASE eküriyi BAĞLAMIYOR

Plase dalını da "mantıken aynıdır" diye düzeltmek cazipti; **önce sınandı ve iddia ÇÜRÜDÜ.**
Aynı koşuda (222444) üç bahis türü üç ayrı davranış gösteriyor:

| bahis | 222444'teki gösterim | bağlı mı |
|---|---|---|
| GANYAN | #1, #3, #9 → hepsi **3,05** | **EVET** |
| ÇİFTE | `5. ÇİFTE(2/1,3,9)` — üçlü tek ayak | **EVET** |
| PLASE | `PLASE(1): 2,80` · `PLASE(3): 17,30` | **HAYIR** |

Bağlı olsalardı plase de tek fiyat olurdu. Bağımsız doğrulama: arşivde **`PLASE(x,y)` ikili
gösterimi HİÇ yok** (ÇİFTE ve 3'LÜ GANYAN'da var), ve aynı eküri grubunda farklı plase ödemesi
olan koşular mevcut (222285: #1 → 6,40 · #3 → 11,90). **Plase'de her at kendi derecesiyle öder.**

→ Plase dalı **kasten değiştirilmedi** ve koda "buraya eküri ekleme, sicili şişirir" uyarısı
gerekçesiyle yazıldı. Bu, K162 zincirinde **genellemenin veriyle durdurulduğu** noktadır.

## (c) Ne yazıldı

- `_ekuri_gruplari_sonuc(k)` (YENİ) — `altili_canli.kazananlar_kumesi` ile **aynı iki kapılı
  kural**: ≥2 koşan at VE ganyanları birebir aynı/boş değil.
- `sonucla_paper` ganyan dalı — bağlı ortak kazandıysa kupon da kazanır.
- **Kasıtlı kopya:** kural `altili_canli.py`'de de duruyor, import EDİLMEDİ. Gerekçe: ganyan
  kâğıt akışı Altılı akışına bağımlı olmasın, biri kırılırsa diğeri ayakta kalsın. Kural
  değişirse **iki yerde birden** değişmeli; tek kaynak K162'dir. (Bu bir tekrar borcudur,
  bilerek alındı ve koda yazıldı.)

## (d) İLERİYE DÖNÜK (kullanıcı kararı) + güvenlik

`sonucla_paper` yalnız `durum == "acik"` satırlara dokunur → kapanmış **1.893** kupon kendiliğinden
korunur, o 7 kupon "kaybetti" olarak kalır. `kod/ast_diff.py`: değişen tek dosya `paper.py`
(1 yeni fonksiyon + `sonucla_paper`); **`defter.py` dahil diğer 11 çekirdek dosya "hepsi AYNI"**
— 25 Eylül'ün mühürlü ölçüm zinciri (`s1_olcum` → `defter.csv`) etkilenmedi.
Doğrulama: 10 kontrolün tamamı geçti (bilinen üç koşuda grup doğru; oran-ayrışık/boş-oran/
çekilmiş-ortak senaryolarında grup dönmüyor; plase kanıtı hâlâ geçerli).

## (e) DURUM ÖZETİ — eküri nerede kapandı, nerede açık

| yer | durum |
|---|---|
| Altılı: sonuçlama + kupon kurma | **KAPALI** (K162, K162-EK) |
| Ganyan kâğıt kuponu (`paper.py`) | **KAPALI** (bu karar, ileriye dönük) |
| Plase | **KAPATILMAYACAK** — plase eküriyi bağlamıyor (b şıkkı) |
| `defter.py` `kazandi` (kalibrasyon) | **AÇIK** — BEKLEYENLER #28, tetik 25 Eylül sonrası |

---

**K163 — AYAK SONUÇLARI ARTIK GÜN SONUNU BEKLEMİYOR. Gün sonu kapısına DOKUNULMADI;
öncesine bir fırsat eklendi.** 10 Eyl 2026. Kullanıcı: *"altılı takibe ayak ve kupon sonuçları
neden geç işleniyor"* → ölçüldü → *"sisteme hiç zarar vermeden yap"*.

## (a) NEDEN GEÇTİ — tek satırlık sebep

`kod/takip.py`'de sonuçlama **günde bir kez**, üç şart birden dolunca çalışıyordu:
`not bekleyen` (günün TÜM koşuları işlendi) **ve** `"SONUCLA" not in done` **ve**
`now > son_post + 40 dk`. Yani ayak ayak değil, **kart bitince toptan**. Bir koşunun sonucu
feed'de dakikalar içinde hazır olduğu hâlde akşama kadar okunmuyordu.

Sebebi tarihsel: `sonucla_altili` kendi başına değil, **`defter.sonucla()`'nın üstüne
bindirilmişti** ([[K53]]). Defter gün sonu mutabakatı yapan bir iş; Altılı o trene binince
onun takvimini de miras almıştı.

## (b) NE KADAR GEÇ — ölçüldü (5.850 sonuçlanmış ayak)

| | |
|---|---|
| Aynı gün sonuçlanan | **%99,8** (12 satır ertesi güne kaldı) |
| **Gün içi bekleme** (ayak bitti → pencere açıldı) | medyan **2,7 saat** · en çok **5,7 saat** |
| 1. ayak (kuponun ilk ayağı) | ortalama **3,8 saat** |
| 6. ayak | ortalama **1,3 saat** |

Yani şikâyet doğruydu ve **gecikme yapısaldı**: erken ayaklar en çok bekliyordu — kupon
1. ayağı 14:00'te tutmuş olsa bile sayfada akşama kadar "bekleniyor" görünüyordu.
Günü aşan tek vaka **21 Temmuz ANKARA** (12 satır) — K54'te kayıtlı feed arızası günü,
`bekleyen` hiç boşalmadığı için kapı açılmamış, ertesi akşam yakalanmıştı.

## (c) NE YAPILDI — gün sonu kapısı KORUNARAK

1. **`sonuclanabilir_var(gecikme_dk=15, pencere_saat=12)` (YENİ, altili_canli)** — ucuz,
   **yan etkisiz** ön-kontrol: yalnız CSV okur, ağ isteği ve yazma yok. Postası 15 dk önce
   geçmiş **ama 12 saatten yeni** açık ayak varsa True.
   **Üst sınır neden var:** feed'den hiç gelmeyen takılı ayaklar (K54/K155 tipi) aksi hâlde
   sonsuza dek "sonuçlanabilir" görünür ve her geçişte **28 saniyelik** `html_yaz`'ı boşa
   çalıştırırdı. Onlar gün sonu çağrısında zaten deneniyor.
2. **`takip.py`'ye AYRI ve İZOLE erken çağrı** — kupon kurma bloğunun ardına, kendi
   try/except'i içinde. **Gün sonu bloğu tek karakter değişmedi**; `defter.sonucla()` aynen
   gün sonunda, günde bir kez, marker'lı çalışmaya devam ediyor.
3. **`_yaz` ATOMİK yapıldı** (`.tmp` → `os.replace`). Gerekçe: yazma sıklığı günde 1'den
   ~koşu başına 1'e çıktı ve `altili_kupon.csv` **telafisi olmayan** veridir ([[K150]]).
   Yarım yazım riski sıfırlandı — bu, K136/K137/K139'un standardının bu dosyaya uygulanmasıdır.
   **Üç çağrı yerini birden korur** (kupon upsert dahil), yani mevcut yol da güvenlendi.
4. **`dolan == 0` ise CSV'ye YAZILMAZ.** Feed'i henüz yayınlanmamış koşu yüzünden boş geçen
   turlarda 1 MB'lik dosya boşuna yeniden yazılmıyor.

## (d) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ — kanıtlandı

1. **`kod/ast_diff.py`:** değişen bloklar tam olarak `takip.py::gecis()`, `_yaz()`,
   `sonucla_altili()` ve YENİ `sonuclanabilir_var()`. **`defter.py` "hepsi AYNI"** →
   25 Eylül'ün mühürlü ölçüm zinciri (`s1_olcum` → `defter.csv`) etkilenmedi.
   `paper.py`, `altili_backtest.py` ve kupon kuran yol (`kupon_hazirla`, `kupon_zamani_kur`)
   da **"hepsi AYNI"**.
2. **`_yaz` çıktısı BİREBİR aynı:** yeni atomik yazım canlı dosyayla **609.754 = 609.754 bayt**,
   bayt bayt özdeş. Artık `.tmp` da geride bırakılmıyor.
3. **Gün sonu kapısı metin olarak sınandı** — koşul, `defter.sonucla()` ve gün sonu
   `sonucla_altili()` çağrısı aynen duruyor.
4. **15 kontrolün tamamı geçti**, pencere sınırları dahil (5 dk → False, 20 dk → True,
   6 saat → True, 20 saat → False, saat çözülemedi → True/muhafazakâr).
5. **CANLI KANIT (10 Eyl 21:20):** İZMİR 2. Altılı 5. ayak 21:00'de koştu; ön-kontrol True
   döndü, sonuçlama çalıştı ve **7 ayak (7 config) anında işlendi**. Eski davranışta bu ayak
   6. ayağın (21:30) bitişi + 40 dk'yı, yani ~22:10'u bekleyecekti.

## (e) BEDELİ, AÇIKÇA

Sonuçlamanın çalıştığı her turda `html_yaz` **~28 saniye** sürüyor (sayfanın kendisi 2,7 MB,
her Altılı için at-bazlı arama yapıyor). Ön-kontrol sayesinde bu kabaca **koşu başına bir kez**
oluyor — günde ~6-9 tur, toplam ~4 dakika CPU. Görev aralığı 15 dk olduğu için sıkışma yok.
Ağ maliyeti: açık ayağı olan (tarih,pist) başına 1 ek sonuç isteği.

## (f) BU KARARI NE ÇÜRÜTÜR

`html_yaz` süresi sayfa büyüdükçe artıyor (2,7 MB / 28 sn). 15 dakikalık görev penceresini
zorlamaya başlarsa iki çıkış var: sayfayı sayfalamak, ya da `html_yaz`'ı erken sonuçlamadan
ayırıp yalnız gün sonunda üretmek. Bugün sorun yok, **ölçü budur: 28 sn / 900 sn.**

---

**K164 — GENİŞLİK TARAMASI k=3…6 KALICI ARAÇ OLDU. Sabit-6 de test edildi: DÜZELTMİYOR.
Tek pozitif hücre TEK BİLETTİR.** 11 Eyl 2026. Kullanıcı önce eski sabit-4/5 hesabını TL olarak
istedi, sonra *"sabit 6'lıyı da test et"* dedi.

## (a) NEDEN YENİDEN HESAPLANDI

[[K160]] genişlik taramasının yalnız **ROI başlıklarını** kaydetmişti (sabit-4 −%69,1 ·
sabit-5 −%47,0); **TL rakamları kalıcı kayda girmemiş**, hesabın betiği de saklanmamıştı.
İkinci kez sıfırdan kurmak zorunda kaldık → bu sefer araç kalıcı: `kod/genislik_taramasi.py`
(salt-okunur, `--k 3,4,5,6`).

## (b) İKİ METODOLOJİK DÜZELTME (K160'ın sayılarından farkın sebebi)

1. **Bedel k⁶ DEĞİL, gerçek kombinasyondur.** Ayakta k'dan az at koşuyorsa sahadaki hepsi
   yazılır; o ayak hem **ucuzlar** hem **kesin tutar**. Ölçüldü: ayakların **%0,8'inde 5'ten,
   %5,6'sında 6'dan az** at var. k⁶ varsaymak k=6'da bedeli şişirip isabeti bedavaya verirdi.
   Artık ikisi de `min(k, sahadaki)` ile, **tutarlı** hesaplanıyor.
2. **"Bilinmez" olay atılır, bantla doldurulmaz.** Bir Altılı ancak 6 ayağının da kupon-anı
   fotoğrafı VE bilinen kazananı varsa sayılır → K155-EK'in iyimser/kötümser bandı yerine
   **tek sayı**. Ayrıca kazanan kümesi artık **EKÜRİ genişletmeli** ([[K162]]).

## (c) SONUÇ — 122 Altılı (bot1@30 + bot2@30, aynı olaylar)

| genişlik | kupon bedeli | toplam bedel | ödül | net | ROI |
|---|---|---|---|---|---|
| sabit-3 | 911 ₺ | 222.345 | 222.529 | **+184** | **%+0,1** |
| sabit-4 | 5.120 ₺ | 1.249.280 | 371.873 | −877.407 | %−70,2 |
| sabit-5 | 19.435 ₺ | 4.742.188 | 2.152.005 | −2.590.183 | %−54,6 |
| sabit-6 | 55.067 ₺ | 13.436.280 | 5.301.826 | **−8.134.454** | %−60,5 |

**Ayak isabeti k ile sürünüyor, bedel patlıyor:** %59,2 → %69,0 → %77,8 → %84,6 iken
kupon bedeli **60 katına** çıkıyor. 6/6 sayısı 12 → 90 (7,5 kat), bedel 60 kat. **Sabit-3 hâlâ
tek savunulabilir nokta** ve k arttıkça durum düzelmiyor — K88/K160'ın aynı sonucu, k=6'ya kadar.

## (d) ⚠️ TEK POZİTİF HÜCRE BİR PİYANGODUR — tuzağa düşmeyin

Tarama `bot2 @15dk sabit-6` için **+%157,0** (net +6.269.357 ₺) basıyor. **Bu bir bulgu DEĞİL:**
tüm ödülün **%86'sı tek olaydan** — 25 Ağustos KOCAELİ 1. Altılı, **8.810.273 ₺**.
**O olay çıkarılınca ROI −%63,6** (net −2.540.916 ₺), yani tablonun geri kalanıyla aynı yerde.
Kıyas: `bot2@30dk sabit-6`'da en büyük olay toplamın %40'ı ve çıkarılınca −%72,2.

Bu, [[K106]]/[[K157]]'nin "tek bilet" uyarısının k=6'daki hâlidir. **Araç bu yüzden en büyük
olayı ayrıca raporlayabilmeli**; bir sonraki koşturmada +%157 görüp heyecanlanmamak için burada
yazılı. 73 kuponluk sicilde net TL, tek olayın gürültüsüdür.

## (e) BU KARARI NE ÇÜRÜTÜR

Örneklem büyüyünce (özellikle 15 dk zemini 73 → 200+ kupon) tek-olay bağımlılığı düşer.
O zaman tarama yeniden koşulur; **ölçüt "ROI pozitif" değil, "en büyük olay çıkarılınca da
pozitif"** olmalıdır — d şıkkı bunu bağlar.

---

**K165 — TELEGRAM SONUÇ BİLDİRİMİ ARTIK TEMETTÜ BİLİNMEDEN GÖNDERİLMİYOR. K163'ün yan etkisi
yakalandı ve kapatıldı.** 12 Eyl 2026. Kullanıcı: *"telegram mesajında sorun var… tutan kuponu
söylemiş ama kazanç sıfır"*.

## (a) VAKA

12 Eyl İZMİR 1. Altılı'da **`bot1_sabit3` 6/6 tutturdu** — sabit-3 kolunun ilk tam isabeti
([[K160]]). Telegram mesajı bunu doğru yazdı ama yanında **"ödül 0,00 TL, net −911,25 TL"**
dedi. Gerçek temettü **1.617,56 TL**, doğru satır: **ödül 1.617,56 TL, net +706,31 TL**.

## (b) KÖK — bu bir [[K163]] yan etkisi

Zincir: 6. ayak postası 18:30 → K163'ün gün-içi sonuçlaması 18:47'de ayakları kapattı →
`bildir_sonuc` aynı anda tetiklendi → ama **TJK Altılı temettüsünü henüz yayınlamamıştı**.
`_kupon_ozet` ödülü `ro.altili_odeme(..., cek=False)` ile **yalnız önbellekten** okur; önbellek
boş olduğu için ödül 0 yazıldı. Temettü ~yarım saat sonra düştü.

**K163 öncesi bu olamazdı:** sonuçlama son postadan 40 dk sonra çalışıyordu, temettü çoktan
yayınlanmış oluyordu. Gün sonu kapısını kaldırınca bildirim, temettünün önüne geçti.

**Defter kendini düzeltti, mesaj düzelmedi.** `altili_kupon.csv` ödül tutmaz; sayfa temettüyü
her üretimde canlı okur → `raporlar/altili.html` şu an doğru (+706,31). Ama **gönderilmiş
Telegram mesajı değişmez.** Kalıcı yanlış bilgi yalnız oradaydı.

## (c) YENİ TETİK — "temettü İLK KEZ öğrenildi"

Eski tetik: *"bu geçişte 6 ayağı da tamamlandı"*. Yeni tetik: *"temettü/devir ilk kez öğrenildi"*.
**Önbelleğin kendisi bildirim işaretidir** — ayrı durum dosyası gerekmez, [[K49]] durumsuzluk
ilkesi korunur:

| önbellek | anlamı | eylem |
|---|---|---|
| doluysa | daha önce öğrenilmişti → bildirilmiştir | GEÇ |
| boşsa, çekince geldi | **ilk kez öğrendik** | **BİLDİR** |
| boşsa, çekince gelmedi | TJK henüz yayınlamadı | sonraki geçiş dener |

## (d) İKİNCİ AÇIK — uygulama sırasında bulundu

İlk denemede tetiği `sonucla_altili` içine koydum. **Yanlıştı:** o fonksiyon başta
`if acik.empty: return 0` ile erken dönüyor. Temettü son ayaktan SONRA yayınlandığı için o ana
gelindiğinde açık ayak kalmamış olabilir → günün **son** Altılı'sı hiç bildirilmezdi.
Üstelik K163'ün `sonuclanabilir_var()` kapısı da o durumda False döner, yani `sonucla_altili`
hiç çağrılmazdı bile.

→ Bildirim **ayrı bir fonksiyona** alındı: `bildirim_gecisi(df=None, gun=3)`. `takip.py` bunu
**her geçişte, sonuçlamadan bağımsız** çağırır. Ucuzdur: `html_yaz` çalıştırmaz, önbelleği
**bir kez** okur, yalnız önbellekte olmayan gruplar için ağ isteği yapar. `gun=3` sınırı,
temettüsü hiç yayınlanmayan bir grubun sonsuza dek her geçişte istek üretmesini engeller.

## (e) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ

1. **Spam riski ölçüldü, sıfır:** tam sonuçlanmış **168 grubun 168'inin** temettüsü zaten
   önbellekte → değişiklik hiçbir eski Altılı'yı yeniden bildirmez. Kod yazılmadan ÖNCE ölçüldü.
2. **`kod/ast_diff.py`:** değişen bloklar yalnız `takip.py::gecis()`, `sonucla_altili()` ve
   YENİ `bildirim_gecisi()`. **`bildir_sonuc` ve `_kupon_ozet`'e dokunulmadı**; `defter.py`,
   `paper.py`, `altili_backtest.py` ve kupon kuran yol **"hepsi AYNI"**.
3. **K163'ün kapıları yerinde:** gün sonu koşulu ve `sonuclanabilir_var()` çağrısı metin olarak
   sınandı, değişmedi.
4. **20 kontrolün tamamı geçti** (Telegram `gonder` sahtelenerek — hiçbir mesaj ağa çıkmadı):
   mesaj metni artık 1.617,56 ₺ yazıyor; `bildirim_gecisi` idempotent (iki kez çağrılınca da
   sessiz), `altili_kupon.csv`'ye dokunmuyor, boş defterle patlamıyor.

## (f) BU KARARI NE ÇÜRÜTÜR

Eğer TJK temettüyü bazı Altılılar için **hiç** yayınlamazsa, o Altılı 3 gün boyunca her geçişte
bir istek üretir ve sonra sessizce düşer — bildirimi hiç gitmez. Bugüne kadar 168/168 yayınlandı;
bu oran bozulursa `gun` sınırı ve "temettüsüz bildir" seçeneği yeniden değerlendirilir.

---

**K164-EK3 — K164'ÜN "SABİT-3 TEK SAVUNULABİLİR NOKTA" SONUCU GÜNCEL VERİYLE SARSILDI.**
20 Eki 2026. Kullanıcı: *"sabit sayılı her ayakta... bir test yapmıştık, bir ay kadar oldu...
o test tarihinden bugüne kadar alınan koşullarla kıyaslasana"*.

## (a) YÖNTEM

K164'ün orijinal kesimi (11 Eyl 2026 üretim) gerçekte **9 Eylül'e kadarki** sonuçlanmış
yarışları görmüştü (sonuç dosyaları yarış gününün ERTESİ sabahı iner — K164-EK2'de belgelendi).
`kod/genislik_taramasi.py --yeni 2026-09-10 --detay` ile aynı 12 hücre üç dönemde ayrıştırıldı:
**ESKİ** (<10 Eyl, orijinal K164 testi) · **YENİ** (10 Eyl – 19 Eki, aradan geçen ~40 gün) ·
**TOPLAM**. Araca bu üçlü ayrımı HTML'de de gösteren iki sütun eklendi (davranış değişikliği
yok — `--yeni` verilmezse çıktı aynen eski).

## (b) BULGU 1 — sabit-4 ve sabit-5: hüküm değişmedi

Üç zeminin altısında da ESKİ ve YENİ dönem **aynı yönde** kaybediyor (bot1@30 sabit-4:
−522.220 ₺ → −295.939 ₺; sabit-5: −1.489.256 ₺ → −790.674 ₺, vb.) — iyileşme/kötüleşme yok,
K164'ün "genişlik arttıkça bedel isabeti geçiyor" hükmü aynen geçerli.

## (c) BULGU 2 — sabit-3'ün TEK pozitif hücresi (bot2@30dk) negatife DÜŞTÜ

K164'te `bot2 @30dk sabit-3` **+34.957 ₺** ile raporun tek pozitif hücresiydi — "sabit-3 hâlâ
tek savunulabilir nokta" sonucunun dayanağı buydu. YENİ dönemde (10 Eyl – 19 Eki, 87 Altılı)
bu hücre **0/87 isabet** yaptı, **−79.279 ₺**. **TOPLAM artık −44.322 ₺ — pozitiften negatife
geçti.** `bot1@30dk sabit-3` zaten negatifti (−34.773 ₺), YENİ dönemde kısmen toparladı
(−23.589 ₺) ama toplam hâlâ eksi (−58.362 ₺). **Üç sabit-3 hücresinin üçü de şu an negatif.**

## (d) BULGU 3 — sabit-6'nın tek pozitif hücresi (bot2@15dk) K164-EK2'nin uyarısını doğruladı

K164-EK zaten uyarmıştı: `bot2@15dk sabit-6`'nın +%157 (sonradan +%94,8) sonucu **tek bir
bilete** (25 Ağu KOCAELİ, 8,8M ₺) dayanıyordu; o olay çıkarılınca −%63,6 idi — "piyangoya
güvenme" notuyla kayda geçmişti. YENİ dönem (85 Altılı, hiçbiri o büyüklükte bir olay
içermiyor) kendi başına **−4.019.147 ₺** yaptı. TOPLAM hâlâ +2.250.210 ₺ görünüyor ama bu
tamamen ESKİ dönemin tek olayının kalıntısı — **uyarı artık gerçek, taze veriyle doğrulandı.**

## (e) SONUÇ

**Sabit-4, sabit-5, sabit-6 — hiçbiri, hiçbir dönemde, kendi başına para kazandırmıyor.**
K164'ün "sabit-3 tek savunulabilir nokta" hükmü ise artık **geçersiz**: simülasyonun üç
sabit-3 hücresi de şu an toplamda negatif. **BU, BEKLEYENLER #27'deki CANLI sabit-3 kolunun
ön-kayıtlı ölçütünü DEĞİŞTİRMEZ** (o ölçüt gerçek kuponların eşlenik kıyasıdır, ayrı bir
örneklem) — ama aynı varsayımı (sabit genişliğin işe yaradığı) farklı bir yöntemle test eden
bu simülasyonun artık o varsayımı DOĞRULAMADIĞI not edilmelidir. Çapraz not BEKLEYENLER
#27'ye eklendi.

## (f) BU KARARI NE ÇÜRÜTÜR

Örneklem küçük (87 Altılı YENİ dönemde) — bir güzel seri sabit-3'ü tekrar pozitife taşıyabilir.
Asıl ölçüt BEKLEYENLER #27'nin canlı kolu ve onun ≥50 kupon eşiğidir; bu simülasyon yalnızca
ek bir gözlemdir, kol kararını kendi başına değiştirmez.

---

**K166 — SİSTEM DURDURULDU (kullanıcı talebi, "şimdilik").** 2 Kas 2026. Kullanıcı: *"projenin
otomatik kupon kurulumunu vb durduralım şimdilik. arka planda çalışan her şey dursun"*.

## (a) NE YAPILDI

Üç Windows Görev Zamanlayıcı görevi **devre dışı bırakıldı** (silinmedi — `Disable-ScheduledTask`,
geri dönüşü `Enable-ScheduledTask`):

| görev | işi | durum |
|---|---|---|
| `TJK Takip` | 15 dk'da bir: kupon kurma, ayak/Altılı sonuçlama, Telegram bildirimi, oran log | **Disabled** |
| `TJK Bekçi` | yardımcı izleme döngüsü | **Disabled** |
| `TJK Veri Commit` | haftalık otomatik git commit (K50) | **Disabled** |

Durdurma anında `TJK Takip`'in bir geçişi çalışıyordu (16:45); zorla kesilmedi — kendi doğal
akışıyla bitmesi (16:48:03, "gecis bitti") beklendi, sonra devre dışı bırakma teyit edildi.
Kesme riski yoktu ama atomik yazma (`os.replace`) zaten bunu güvenli kılıyordu.

## (b) GÜVENLİK

**Hiçbir kod değişmedi.** `kod/takip.py`, `kod/altili_canli.py` ve diğer tüm çekirdek dosyalar
AYNI. Durdurma tamamen görev zamanlayıcı seviyesinde — sistemin kendisi, istendiğinde tek
komutla (üç `Enable-ScheduledTask` çağrısı) **tam olarak durduğu noktadan** devam eder; hiçbir
mantık, config veya veri formatı bu kararla değişmedi.

## (c) BU NOKTADA SİCİLİN DURUMU (anlık görüntü, git'e işlendi)

Durdurma anındaki `veri/` ve `raporlar/` dosyaları — normalde `TJK Veri Commit`'in haftalık
işi olan ama artık o görev de durduğu için elle yapılan — tek commit'te kaydedildi. Bundan
sonraki hiçbir otomatik veri akışı olmayacağı için, bu commit'ten itibaren sicil **donmuş**
sayılmalı; bir sonraki değişiklik, görevler yeniden açılana kadar gelmeyecek.

## (d) YENİDEN BAŞLATMA

```powershell
Enable-ScheduledTask -TaskName "TJK Takip"
Enable-ScheduledTask -TaskName "TJK Bekci"
Enable-ScheduledTask -TaskName "TJK Veri Commit"
```
Üçü de bağımsız; istenirse biri açılıp diğerleri kapalı bırakılabilir (örn. sadece `TJK Veri
Commit`'i açıp kupon kurmadan veri yedeklemeyi sürdürmek).

## (e) GÜNCELLEME (21 Kas 2026) — kısmen yeniden açıldı

Kullanıcı: *"kupon kurmayı aç tekrar"*. **Sadece `TJK Takip` açıldı** (Enable-ScheduledTask) —
kupon kurma, ayak/Altılı sonuçlama, Telegram bildirimi ve oran log hepsi bu görevin içinde,
tek parça. `TJK Bekçi` (yalnız "Takip bugün çalıştı mı" uyarısı, K47 — kupon kurma mantığına
bağımlılığı yok) ve `TJK Veri Commit` (haftalık otomatik commit) **kapalı bırakıldı** — istek
yalnızca kuponu kapsıyordu, diğer ikisi ayrıca istenmedi.

Ara dönemde (2-21 Kasım) `python kod/guncelle.py` elle çalıştırılarak arşiv boşluğu dolduruldu
(ANTALYA'nın ilk iki yarış günü dahil, `katilim.csv` 2026-11-20'ye kadar güncel) — kupon
kurma tekrar başladığında model güncel veriyle çalışıyor, boşluk yok.

## (f) GÜNCELLEME (21 Kas 2026, aynı gün) — tam yeniden açıldı

Kullanıcı: *"ikisini de aç"* (Bekçi + Veri Commit ne yaptığı sorulup anlaşıldıktan sonra).
Üç görev de artık **Ready** — K166 öncesi haline tam döndü. Durdurma kararı (K166) kapandı
sayılır; sistem normal otomatik akışında.

---

## 2026-12-12 — K167-K170: Eşiği dolmuş dört ölçüm koşuldu (S1 · #6 · #27 · #18)

**KAYIT NOTU.** 25 Eylül'ün mühürlü ölçümleri (`s1_olcum.py`, `agirlik_refit.py`) ve tetiği
dolmuş iki ön-kayıtlı kol (#27 sabit-3: ≥50 kupon; #18 ÇİFTE: ≥1.000 yeni fırsat) hiç
KARARLAR'a girmemişti. 12 Ara 2026'da kullanıcı isteğiyle koşuldu. **Yöntem:** canlı klasöre
dokunmamak için klasörün tam kopyası (.venv/.git hariç, 11.530 dosya, ad+boyut birebir)
geçici bir alanda çalıştırıldı; önce/sonra parmak izi alındı — klasörde yalnız TJK Takip'in
kendi 22:31 geçişinin yazdığı 4 dosya değişti. **Hiçbir kod, config, veri veya canlı akış
değişmedi.** #27 ve #18'in mühürlü betiği yoktu; ölçütleri BEKLEYENLER'deki ön-kayıtlı
metinden harfiyen koda döküldü (betikler geçici alandaydı, KALICI DEĞİL — bkz. BEKLEYENLER #31).

---

**K167 — S1 (25 EYLÜL KARARI) SAĞLANDI: S1-a geçti, S1-b geçmedi. Mühürlü kural "GÜNLÜK
DEVAM + yeni ön-kayıtlı kol" der. Fark gerçek ama büyük olasılıkla HAM kupon-anı piyasasını
yeniyor, ödeyen piyasayı değil.** 12 Ara 2026.

## (a) MÜHÜRLÜ KODUN ÇIKTISI (`kod/s1_olcum.py`, değiştirilmeden, tohum 20260925)

| ölçü | kapsam | delta | %95 GA | hüküm |
|---|---|---|---|---|
| S1-a kupon ayağı, biz − kamu (aynı ayak, aynı genişlik), aktif config HAVUZ | 8.471 ayak · 280 olay | **+3,612 puan** | **[+2,563 , +4,689]** | **GEÇTİ** |
| S1-b koşu, sistem top-pick − kamu top-pick (`defter.csv`) | 1.428 koşu | −0,070 | [−1,120 , +0,980] | geçmedi |

S1-b ayrıntı: sistem %32,6 · kamu %32,6 · yalnız sistem 29 · yalnız kamu 30 · McNemar p=1,00.
**Mühürlü hüküm: S1 = SAĞLANDI.** K154 gereği kupon akışı zaten sürüyordu; S1'in artık
belirlediği şey *"araştırma deneyi mi, hobi akışı mı"* (K154-c) → **araştırma kolu açık kalır.**

## (b) KONTROLLER — SONUÇ GÖRÜLDÜKTEN SONRA yapıldı (post-hoc olduğu açıkça beyan edilir)

| kontrol | delta | %95 GA | sonuç |
|---|---|---|---|
| eküri asimetrisi (K162: `tuttu` eküriyle genişliyor, `kamu_kiyas` genişlemiyor) | — | — | **etkisi SIFIR**: eküri sayesinde tutan ayak sayısı 0 |
| 7 Eyl'deki aktif set (mühür anı: acgozlu900, _15, bot1_900, v2, orta, orta_15, bot1_1800) | +2,36 | [+1,37 , +3,34] | yine geçiyor |
| yalnız ≤25 Eyl verisi, bugünkü set | +2,79 | [+1,51 , +4,13] | yine geçiyor |
| ≤25 Eyl + 7 Eyl seti (ölçütün en harfî okunuşu) | +1,42 | [+0,26 , +2,57] | yine geçiyor |

**Mühür kayması (kayda geçiyor):** kod config listesini çalışma anında `aktif_konfig()`'ten
okuyor; 7 Eyl'den sonra sabit-3 kolları girdi, üç config emekli oldu (K160/K161). Yukarıdaki
satırlar hükmün bu kaymaya duyarsız olduğunu gösteriyor.

## (c) FARK NEREDEN GELİYOR — ayak bazında (VERİ)

| ayak | ort. dk kala | bot1 ailesi delta [GA] | bot2 ailesi delta [GA] |
|---|---|---|---|
| 1 | 22-27 | **−1,23 [−7,40 , +4,79]** | +1,69 [+0,30 , +3,15] |
| 2 | 53-58 | +8,62 [+2,24 , +14,95] | +2,58 [+1,05 , +4,12] |
| 3 | 84-90 | +11,74 [+5,94 , +17,40] | +2,18 [+0,62 , +3,86] |
| 4 | 114-120 | +8,87 [+1,96 , +15,76] | +1,50 [+0,28 , +2,84] |
| 5 | 145-150 | +4,18 [−2,45 , +10,54] | +1,80 [+0,30 , +3,43] |
| 6 | 174-180 | +13,20 [+6,55 , +19,81] | +2,29 [+0,79 , +4,01] |

Config bazında (tümü): bot1_sabit3 +8,75 · bot1_900 +6,95 · bot2_sabit3 +3,55 ·
bot2_sabit3_15 +3,02 · acgozlu900 +1,76 · acgozlu900_15 +1,51 · acgozlu_v2 +1,24 —
yedisinin de GA'sı sıfırın üstünde. Emekliler (orta, dar, genis…) sıfırı içeriyor.

## (d) YORUM — HİPOTEZ (Claude), henüz ölçülmedi

S1-a'nın kıyas cetveli **kupon anındaki** kamu olasılığıdır; K112 bunun ham olduğunu ölçmüştü
(6. ayakta kupon-anı favorisi kapanışta %40 aynı). Üç gözlem birlikte "sistem olgunlaşmamış
piyasayı yeniyor, ödeyen piyasayı değil" yorumunu destekliyor: (1) bot1 ailesinde fark en
yakın ayakta (kupona 27 dk) **yok**, uzak ayaklarda büyük; (2) S1-b — yarışa 5 dk kala olgun
piyasaya karşı — **tam eşit** (%32,6 / %32,6); (3) para sicili kesinti duvarının altında
(1.942 kupon, ROI −%77,5). Altılı ödemesi kapanış havuzundan yapıldığı için kupon-anı
cetveline karşı isabet avantajı tanım gereği tahsil edilebilir bir kenar değildir.
**Bu yorum ölçüt DEĞİL**; mühürlü hükmü değiştirmez. Kuralın istediği yeni ön-kayıtlı kol bu
hipotezi sınamalıdır (BEKLEYENLER #30).

## (e) BU KARARI NE ÇÜRÜTÜR

Yeni kolun ön-kayıtlı ölçütü S1-a'daki isabet avantajının **kapanış piyasasına karşı** da
sürdüğünü veya **paraya döndüğünü** gösterirse yorum (d) yanlıştır.

---

**K168 — #6 (AĞIRLIK PENCERESİ) KAPANDI: canlı pencere AYNEN kalır. Mühürlü kodda TARİH
OKUMA HATASI bulundu; tek satır düzeltilerek tekrarlandı, hüküm değişmedi.** 12 Ara 2026.

## (a) HATA
`kod/agirlik_refit.py` satır 80: `pd.to_datetime(d["tarih"], errors="coerce")` — biçim
verilmemiş. `ozellikli.csv`'de tarih GG/AA/YYYY; pandas ilk değerden (01/01/2021) ay-önce
biçim çıkarıyor → **satırların %61,3'ü NaT olup düşüyor, 45.650 satırın tarihi gün↔ay
yer değiştiriyor.** Sınav kümesi 1.212 yerine 516 koşu görüyordu. Canlı sistem ETKİLENMİYOR:
`model.py`, `gunluk.py`, `ozellik.py` `format="%d/%m/%Y"` kullanıyor. Biçimsiz okuyan diğer
yerler (`nli_backtest.py`, `defter.py`, `kupon_ani_geri_kur.py`, `hazirla.py`) ISO/zaman damgası
okuyor — tarandı, sorun yok. 7 Eyl'deki "kör duman testi" yalnız çıkış kodunu okuduğu için
hatayı yakalayamazdı. **Dosya düzeltilMEDİ** (kullanıcı talimatı: koda dokunma) — BEKLEYENLER #31.

## (b) VERİ TAZELİĞİ
`ozellikli.csv` 19 Ağu'dan beri bayattı (K110). Ölçüt "sınav = 2026-07-01 .. çalıştırma günü"
dediği için kopyada `ozellik.py` ile güncel `katilim.csv`'den yeniden üretildi (2021-01-01 ..
2026-12-11).

## (c) SONUÇ

| koşum | sınav koşu | A harman | B−A ΔLL/koşu [%97,5 GA] | C−A ΔLL/koşu [%97,5 GA] | hüküm |
|---|---|---|---|---|---|
| mühürlü kod (hatalı) | 516 | 956 | −0,00049 [−0,00303 , +0,00219] | −0,00333 [−0,01046 , +0,00421] | geçmedi |
| **tek satır düzeltilmiş** | **1.206** | **2.525** | **−0,00020 [−0,00182 , +0,00139]** | **−0,00304 [−0,00837 , +0,00213]** | **geçmedi** |

Düzeltilmiş koşumun A harman kümesi 2.525 koşu — K96'nın aynı ölçümündeki 2.513 ile tutarlı
(düzeltmenin doğru veriyi getirdiğinin sağlaması). Katsayılar (düzeltilmiş): A α=+0,237 γ=+0,937 ·
B α=+0,216 γ=+0,981 · C α=+0,168 γ=+1,077. **Hiçbir kol eşiği geçmedi → canlı pencere aynen
kalır, #6 KAPANIR.** Önceden yazılan beklenti ("DEĞİŞMEYECEK") doğrulandı.

---

**K169 — #27 SABİT-3 KOLU: ÖN-KAYITLI ÖLÇÜT ÜÇ ÇİFTTE DE DÜŞTÜ → KOL KAPANIR.** 12 Ara 2026.

Ölçüt (BEKLEYENLER #27, 9 Eyl): eşleşmiş olaylarda (a) 6/6 sayısı eşleniğinden YÜKSEK **ve**
(b) eşli ROI farkının %95 GA'sı tamamen sıfırın üstünde. Olay-bootstrap 10.000 tekrar, tohum
20260909. Bedel = Π(nat) × pist birim fiyatı (`rapor_ortak.birim_fiyat`), ödül = resmî temettü
(`pist_analiz.yukle`); temettüsü eksik 6/6 yok.

| çift (eşleşmiş olay) | 6/6 | ROI | ROI farkı [%95 GA] | (a) | (b) | hüküm |
|---|---|---|---|---|---|---|
| bot1_sabit3 ↔ bot1_900 (141) | 9 / 9 | −%56,6 / −%81,6 | +25,0 [−17,1 , +90,7] | ✗ | ✗ | **DÜŞTÜ** |
| bot2_sabit3 ↔ acgozlu900 (141) | **0** / 5 | −%100 / −%84,5 | −15,5 [−39,3 , −1,0] | ✗ | ✗ | **DÜŞTÜ** |
| bot2_sabit3_15 ↔ acgozlu900_15 (138) | 1 / 7 | −%97,0 / −%79,9 | −17,1 [−44,6 , +1,4] | ✗ | ✗ | **DÜŞTÜ** |

**Dayanıklılık (tanı):** bot1_sabit3'ün +25 puanı tek bilete dayanıyor (10 Eyl İZMİR 2.,
35.051 ₺) — çıkarılınca fark **−2,3**. bot2_sabit3 eşleniğinden **anlamlı biçimde kötü** (GA
tamamen sıfırın altında). K164-EK3'ün simülasyon uyarısı canlı sicilde de doğrulandı.

**Ölçütün dediği:** "DÜŞER ve kol KAPANIR." **Uygulama (config'leri `aktif: False` yapmak)
BU KARARDA YAPILMADI** — kod değişikliğidir, ayrı kullanıcı onayı gerekir (BEKLEYENLER #27).

---

**K170 — #18 ÇİFTE'de bot1 DESENİ: ÖN-KAYITLI ÖLÇÜT DÜŞTÜ → KOL KAPANIR.** 12 Ara 2026.

Ölçüt (BEKLEYENLER #18, K127): bot1 − kamu favorisi ROI farkı; (a) %95 GA tamamen sıfırın
üstünde **ve** (b) en büyük üç ödeme çıkarılınca fark pozitif. Olay-bootstrap 10.000, tohum
20260827. Fırsat/olay üretimi `cifte_h1`/`cifte_h2` fonksiyonlarıyla, değiştirilmeden.

`altili_olasilik_bot1.csv` 19 Ağu'dan beri bayattı → kopyada `altili_bot1_test.py --yenile`
ile yeniden üretildi; kendi doğrulaması: 235.006 ortak satırda bot2 farkı en fazla 2,1e-13 →
**AYNI** (yeniden üretim doğru). K127 sınırı: 27 Ağu'nun son race_kod'u 227029.

| küme | olay | bot1 ROI | kamu ROI | fark [%95 GA] | ilk 3 ödeme hariç | hüküm |
|---|---|---|---|---|---|---|
| **yalnız YENİ (27 Ağu sonrası, temiz sınama)** | **1.090** | −%31,2 | −%17,4 | **−13,77 [−41,46 , +13,71]** | −6,81 | **DÜŞTÜ** |
| tüm 2026 (K127 gözlemi dahil) | 3.275 | −%18,9 | −%21,6 | +2,75 [−13,75 , +19,41] | −4,29 | DÜŞTÜ |

Eski küme bu koşumda 2.185 olay (K127 raporunda 2.155 — olasılık dosyası tazelendiği için
kapsam biraz genişledi). Yeni dönemde desen **ters döndü**: K127'nin +16 puanı post-hoc bir
gözlemdi ve tekrarlamadı. **ÇİFTE'deki bot1 kolu kapanır.**

---

**K171 — K169'UN UYGULAMASI: ÜÇ SABİT-3 TURU EMEKLİ (`bot1_sabit3`, `bot2_sabit3`,
`bot2_sabit3_15`). Aktif tür sayısı 7 → 4. Kupon kuran kod DEĞİŞMEDİ — kanıtlandı.** 12 Ara 2026.

Kullanıcı onayı: K169 sonrası sunulan seçeneklerden "üç sabit-3 kolunu emekli et + git'e kaydet".

## (a) NE DEĞİŞTİ
- `kod/altili_canli.py` · `KONFIG`: üç satırda `"aktif": True` → `False` + gerekçe yorumu.
  Satırlar SİLİNMEDİ (K100 kuralı). Aktif: acgozlu900, acgozlu900_15, bot1_900, acgozlu_v2.
- `kod/altili_emekli_rapor.py` · `EMEKLI_NOT`: üç türe durdurma tarihi (12.12.2026) + gerekçe.
- README.md ve SISTEM.md config tabloları; BEKLEYENLER #27 kapanış damgası.

## (b) ÇALIŞAN SİSTEME ZARAR GELMEDİĞİ — kanıt
1. Değişiklik önce klasörün KOPYASINDA yapıldı ve sınandı; gerçek dosyalar sınanan kopyayla
   bayt bayt aynı (`cmp`). Yazım atomik (`.tmp` → `os.replace`); o sırada günün koşuları
   bitmişti (son geçiş 22:31, "gun tamam").
2. AST kıyası (`altili_canli.py`, önce/sonra): 48 modül düzeyi bloğun yalnız `KONFIG` değişti —
   `kupon_hazirla`, `kupon_zamani_kur`, `sonucla_altili` ve tüm dağıtıcılar AYNI.
3. `py_compile` temiz; `aktif_konfig()` = 4 tür, `emekli_konfig()` = 10 tür.
4. Kopyada iki sayfa üretildi, ikisi de çökmeden: `altili.html` (EMEKLİLER satırı 10 tür, 949
   kupon) ve `altili_emekli.html` (üç yeni tür, tarih + gerekçeyle). GENEL TOPLAM bedeli
   1.783.538,75 ₺ = eski 1.776.435,00 + bugünkü İSTANBUL 2. Altılı 7.103,75 → hiçbir kupon
   toplamdan düşmedi.

## (c) BEDELİ ve YAN ETKİLERİ
- Sabit-3 sicili DONDU: 141 / 141 / 138 kupon, net −72.493 / −128.183 / −120.743 ₺.
- `s1_olcum.py` ve `pist_analiz.py` havuzu `aktif_konfig()`'ten okur → bundan sonraki koşumlarda
  havuz 4 türe iner. K167'nin rakamları 7 türlü havuzla alınmıştı (karşılaştırırken dikkat).
- Günlük kâğıt harcama ~2.700-5.500 ₺ azalır (BEKLEYENLER #27 maliyet notu).
- `bekci.py` config kapsama alarmı da artık 4 türü denetler.

## (d) BU KARARI NE ÇÜRÜTÜR
Emeklilik bir ölçüt sonucunun uygulamasıdır, yeni bir iddia değildir. Sabit genişliğin işe
yaradığına dair YENİ bir mekanizma iddiası ve YENİ veri gelirse kol yeniden açılabilir
(K33/K52); "bir daha bakalım" gerekçe değildir.

---

**K172 — BEKLEYENLER #31 YAPILDI: `agirlik_refit.py` tarih hatası düzeltildi; K167-K170'in
ölçüm betikleri `kod/`'a eklendi ve kayıtlı sayıları BİREBİR yeniden üretti.** 12 Ara 2026.

Kullanıcı onayı: K171 sonrası sunulan seçeneklerden "#31'i hallet".

## (a) HATA DÜZELTMESİ — `kod/agirlik_refit.py`
Satır 80: `pd.to_datetime(d["tarih"], errors="coerce")` → `format="%d/%m/%Y"` eklendi, üstüne
ASCII gerekçe yorumu. **Ölçüt değişmedi** (eşik, kollar, tohum, sınav dönemi aynı). AST: yalnız
`hazirla` fonksiyonu değişti; K168'de geçici alanda koşulan düzeltilmiş kopyayla tüm fonksiyonlar
AYNI → K168'in düzeltilmiş satırı bu dosyanın çıktısıdır. Mühürlü dosyaya dokunmanın gerekçesi:
mühür ölçütü korur, hatayı değil; düzeltme ölçüt koşulup sonucu kaydedildikten SONRA yapıldı ve
eski davranışın çıktısı da K168'de kayıtlı.

## (b) YENİ BETİKLER (hepsi SALT-OKUNUR, hiçbir dosyaya yazmaz)

| dosya | karar | ne yapar | yeniden üretim (geçici alanda, 12 Ara) |
|---|---|---|---|
| `kod/s1a_kontrol.py` | K167-b | eküri / mühür kayması / ≤25 Eyl kontrolleri + config dökümü | tüm satırlar K167-b ile AYNI |
| `kod/s1a_ayak_dokum.py` | K167-c | S1-a farkının ayak × aile dökümü | tablo K167-c ile AYNI |
| `kod/sabit3_olcut.py` | K169 | #27 ön-kayıtlı ölçütü, harfiyen | çıktı K169 ile AYNI |
| `kod/cifte_bot1_olcut.py` | K170 | #18 ön-kayıtlı ölçütü, harfiyen | çıktı K170 ile AYNI |

**Sabit havuz:** `s1a_kontrol` ve `s1a_ayak_dokum` config setini SABİT okur (K167 anındaki 7
tür). K171 sonrası `aktif_konfig()` 4 tür verdiği için aksi hâlde K167 sayıları üretilemezdi.
Sınama da bunu doğruladı: iki betik K171 düzenlemesi uygulanmış kopyada koşup aynı sayıları verdi.

**Ön şart (betiklerin başında yazılı):** `cifte_bot1_olcut.py` taze `altili_olasilik_bot1.csv`
ister (`altili_bot1_test.py --yenile`); `agirlik_refit.py` taze `ozellikli.csv` ister
(`ozellik.py`). K110'un "türetilmiş veri elle tazelenir" uyarısı bu iki ölçüm için de geçerli.

---

**K173 — #30 ÖN-KAYDI MÜHÜRLENDİ: "S1-a avantajı kapanış piyasasına karşı da sürüyor mu?"
Ölçüt ve betik (`kod/kapanis_kiyas.py`) sonuç görülmeden git'e işlendi.** 12 Ara 2026.

## (a) NEREDEN GELDİ
K142 kuralı S1 sağlanınca yeni bir ön-kayıtlı kol ister; K167 S1'i SAĞLANDI buldu ve (d)'de
"sistem ham kupon-anı piyasasını yeniyor, ödeyen piyasayı değil" hipotezini yazdı. #30 bu
hipotezi sınar.

## (b) KULLANICI KARARLARI (her biri seçenekli soruldu, Claude'un önerisiyle)
1. **Sıra:** önce MEKANİZMA (kapanış cetveline karşı ayak isabeti), avantaj sürerse PARA ayrı
   ön-kayıtla. Gerekçe: avantaj kapanışa karşı kaybolursa para testi gereksiz; doğrudan para
   testi K140-EK'in güç duvarına çarpar.
2. **Veri:** geçmiş birincil (kirlilik beyanlı) + ileri teyit (≥200 Altılı, ~3 ay). Kalıp: #11/K152.
3. **Havuz:** 4 aktif tür — geçmiş ve ileri aşama AYNI havuzu ölçsün diye. S1-a'da dördü de
   kupon-anı cetveline karşı tek başına pozitifti (etki havuzda mevcut).

## (c) ÖLÇÜT
Tam metin BEKLEYENLER #30'da (bu kararla birlikte mühürlendi). Özet: kapanış farkı GA alt ucu
> 0 → SÜRÜYOR; ≤ 0 ve daralma GA alt ucu > 0 → KAYBOLDU; aksi BELİRSİZ. Kapsam kapısı %80.

## (d) MÜHÜRDEN ÖNCEKİ SINAMA (`--sinama`, kapanış ölçüsü HESAPLANMADAN)
- Kapsam %85,7 (6.000 ayak, 280 olay) → kapı geçiliyor.
- ANI cetveli `pist_analiz.kamu_kiyas` ile aynı 5.951 satırı buluyor; isabet %61,805 vs %61,771.
  Fark 8 satır, **sekizinde de** n. ve n+1. atın kamu olasılığı eşit → fark yalnız önceden
  yazılmış eşitlik kuralından (kod hatası değil).

## (e) KİRLİLİK
Ölçütü yazan taraf S1-b'yi ve K167-c'yi gördü; beklenti KAYBOLDU olarak önceden yazıldı.
İleri aşama bu kirliliği taşımaz — hükmün asıl güvencesi odur.

---

**K174 — #30 GEÇMİŞ AŞAMA: AVANTAJ KAYBOLDU. Sistem kupon-anı piyasasını yeniyor (+2,9 puan)
ama KAPANIŞ piyasasından anlamlı biçimde KÖTÜ (−3,9 puan). K167-d hipotezi doğrulandı; para
sorusu açılmaz. Kesinleşmesi ileri aşamaya (≥200 Altılı) bağlı.** 12 Ara 2026.

## (a) MÜHÜRLÜ BETİĞİN ÇIKTISI (`kod/kapanis_kiyas.py --asama gecmis`, K173 mühründen sonra)
Kapsam: 6.000 ayak, 280 olay; ölçülebilir %85,7 (kapı %80 geçildi) → analiz 5.139 ayak, 262 olay.

| cetvel | isabet |
|---|---|
| BİZ (sistemin seçimi) | %64,04 |
| ANI (kupon-anı kamu ilk n) | %61,12 |
| **KAPANIŞ (kapanış oranı en düşük n)** | **%67,91** |

| ölçü | değer | %95 GA |
|---|---|---|
| **kapanış farkı (BİRİNCİL)** | **−3,872 puan** | **[−5,332 , −2,424]** |
| kupon-anı farkı | +2,919 | [+1,946 , +3,886] |
| daralma | +6,791 | [+5,034 , +8,578] |

**Hüküm (ön-kayıtlı): KAYBOLDU** — kapanış farkı GA alt ucu ≤ 0 ve daralma GA alt ucu > 0.

## (b) BETİMLEME (hüküm üretmez)
- bot1 ailesi (1.391 ayak): kapanış farkı −4,03 [−6,09 , −1,97] · kupon-anı farkı +6,54 [+3,73 , +9,29]
- bot2 ailesi (3.748 ayak): kapanış farkı −3,82 [−5,59 , −2,09] · kupon-anı farkı +1,57 [+1,02 , +2,17]
- yarış-anı (defter `kamu`, ~5 dk kala) farkı: −3,62 [−5,10 , −2,12]

## (c) NE ANLAMA GELİYOR
Beklenti (K173'te önceden yazılan) KAYBOLDU idi; sonuç bundan da güçlü: avantaj sıfıra inmiyor,
**işaret değiştiriyor.** Aynı sayıda atla, kapanıştaki kalabalığın sıralaması kazananı sistemden
yaklaşık 4 puan daha sık tutuyor — iki ailede de. Kupon anı ile kapanış arasında piyasa bilgi
topluyor (K112'nin ölçtüğü olgunlaşma) ve bu bilgi sistemin bildiğini aşıyor. Ödeme kapanış
havuzundan yapıldığı için S1-a'nın "kenarı" tahsil edilemez bir yanılsama: sistem, sonradan
herkesin öğreneceği bilgiyi önceden kısmen tahmin ediyor, ama kalabalığın vardığı noktaya
yetişemiyor. Bu, K140-EK'in "%96 kopya" bulgusunu ve −%77,5 sicili mekanizma düzeyinde açıklar.

## (d) K142 / K167 ZİNCİRİNE ETKİSİ
K167'de S1 "SAĞLANDI" — kural araştırma kolunu açık tuttu ve #30'u istedi. #30'un geçmiş aşaması
S1-a'yı açıkladı: dirilen bir kenar değil, ölçüm cetvelinin hamlığı. İleri aşama da KAYBOLDU
derse araştırma kolu kapanır ve akış K154'ün "hobi" statüsüne döner. Ayrışırsa İLERİ kazanır.

## (e) KÜÇÜK KOD DÜZELTMESİ (mühürden SONRA — açıkça kayda geçiyor)
`--asama ileri` veri yokken "eşik dolmadı" yerine çöküyordu (boş tablo kolonsuz dönüyordu).
`hazirla()`'nın dönüş tablosuna kolon listesi eklendi. **Ölçüye etkisi yok:** geçmiş aşama
çıktısı düzeltmeden önce ve sonra **bayt bayt aynı** (`cmp`); ileri aşama artık doğru şekilde
"0 olay < 200" deyip çıkış kodu 2 ile reddediyor.

## (f) BU KARARI NE ÇÜRÜTÜR
İleri aşamada (≥200 yeni Altılı, kirlilik taşımayan veri) kapanış farkı GA alt ucu > 0 çıkarsa.

---

**K175 — #24 ÖN-KAYDI MÜHÜRLENDİ: "İKİLİ'de bot1, kalabalığın favori ikilisini geçiyor mu?"
Ölçüt, betik (`kod/ikili_bot1_olcut.py`) ve tazelenmiş `altili_olasilik_bot1.csv` sonuç görülmeden
git'e işlendi.** 13 Ara 2026.

## (a) NEREDEN GELDİ
#24, K125'in "AÇILIR" dediği ama 123 karar boyunca bakılmayan en ucuz bahis (İKİLİ %24,5). Tetik
"sabit-3 işi bitince" idi; K169/K171 ile bitti. Aynı gece SİB (sabit oranlı) İKİLİ'nin yabancı
yarışlarda %37-45 marjla pahalı olduğu görüldü → #24'ün konusu klasik havuz İKİLİ'si.

## (b) KULLANICI KARARLARI (her biri seçenekli soruldu, Claude'un önerisiyle)
1. **Kol: yalnız bot1.** Bot2 seçimlerinin ~%96'sı kamuyla aynı (K140-EK) → uyumsuz koşu az, güç
   düşük; kalabalıktan gerçekten ayrışan tek kol bot1. Bot2 betimleme.
2. **Bahis: yalnız İKİLİ.** En ucuz; tek hipotez. SIRALI İKİLİ yalnız İKİLİ geçerse.
3. **Dönem: 2024-01-01..2026-12-12.** `altili_olasilik_bot1.csv`'de bot1 ≤2023 ile eğitiliyor
   (kodda doğrulandı) → 2024+ tamamı OOS. En büyük örneklem "tek bilet" riskini küçültür.

## (c) VERİ TAZELEME
`altili_olasilik_bot1.csv` 19 Ağu'dan beri bayattı. Aynı `katilim.csv`'den (cmp: aynı) yeniden
üretildi: eski 235.006 satırın tamamı korundu (bot1 en büyük fark 8,9e-13, bot2 2,1e-13, kamu 0),
13.917 yeni satır eklendi (son race_kod 226854 → 229013).

## (d) ÖLÇÜT
Tam metin BEKLEYENLER #24'te. Özet: B1 = bot1'in en olası iki atı, K = kapanış oranı en düşük iki
at; fark GA alt ucu > 0 ve en büyük üç ödeme çıkınca fark > 0 → DOĞRULANDI; aksi DÜŞTÜ; B1≠K < 6
→ BAKILAMAZ; kalite kapısı %90.

## (e) MÜHÜR ÖNCESİ SINAMA (`--sinama`, getiri HESAPLANMADAN)
11.440 İKİLİ olayı · doğrulanan 11.399 (%99,6) · kombo eşleşmeyen 40 · biçim/eküri 1 · analiz
11.358 (model kapsamı dışı 9, kapanış oranı eksik 32).

## (f) KİRLİLİK
Ölçütü yazan taraf K127/K170'i ve K174'ü gördü; İKİLİ'de bot1–kamu kıyasına bakılmadı.
Beklenti DÜŞTÜ olarak önceden yazıldı.

---

**K176 — #24 İKİLİ: DÜŞTÜ. Bot1 kalabalıktan daha az tutturuyor ama daha çok ödenen ikilileri
tutturuyor; net fark sıfırdan ayırt edilemiyor. Kol kapanır, SIRALI İKİLİ açılmaz.** 13 Ara 2026.

## (a) MÜHÜRLÜ BETİĞİN ÇIKTISI (`kod/ikili_bot1_olcut.py`, K175 mühründen sonra)
Kalite %99,6 (11.399 / 11.440) · analiz 11.358 İKİLİ (2024-01-01..2026-12-12).

| kol | isabet | ROI |
|---|---|---|
| B1 bot1 (en olası iki at) | 1.397 (%12,30) | −%21,6 |
| K kalabalık (kapanış oranı en düşük iki at) | 1.894 (%16,68) | −%24,3 |
| M bot2 (betimleme) | 1.915 (%16,86) | −%25,0 |

B1 ≠ K koşu: 8.017 (güç kapısı rahatça geçildi).
**Fark (B1 − K): +2,76 puan, %95 GA [−3,70 , +9,49]** — sıfırı içeriyor. En büyük 3 ödeme hariç: +0,81.
**Hüküm (ön-kayıtlı): DÜŞTÜ** — (a) koşulu tutmadı.

## (b) NE ANLAMA GELİYOR
- **Kalabalığın İKİLİ'si kesintiyi aynen ödüyor:** K'nin ROI'si −%24,3; K125'in bağımsız ölçtüğü İKİLİ
  kesintisi %24,5. İki ayrı yoldan aynı sayı → havuz bu bahiste de etkin; ölçüm aygıtı tutarlı.
- **Bot1 farklı ama daha iyi değil:** koşuların %71'inde kalabalıktan farklı ikili seçiyor, %26 daha
  az tutturuyor, tutturduklarında daha çok kazanıyor; ikisi birbirini götürüyor. Bu, K109'un ayak
  düzeyinde gördüğü "orana kör olmanın ders kitabı davranışı"nın İKİLİ'deki karşılığı.
- **Bot2 = kalabalık:** M ile K yalnız 1.578 koşuda ayrışıyor (%14); fark −0,68 [−3,73 , +2,28].
- Ucuz-vergi ekseni (K125'in "AÇILIR" dediği iki bahis: ÇİFTE ve İKİLİ) böylece **ikisi de** kenar
  kapısında düştü (K127/K170, K176). Basit bahislerde de sistem kalabalığı yenmiyor.

## (c) KAYIT NOTU — veri dosyası git'te büyük görünüyor
K175 commit'inde `veri/altili_olasilik_bot1.csv` ~483 bin satır değişmiş görünüyor. Satır sonları
aynı (LF); fark sayıların 16-17. basamağında (ör. 0,1190155127510608 → 0,11901551275106063): dosya
farklı numpy sürümüyle üretildi. Değerler K175-c'deki gibi en fazla 8,9e-13 farklı — veri olarak aynı.

## (d) BU KARARI NE ÇÜRÜTÜR
Yeni bir mekanizma iddiası ve yeni veri (K33/K52). Alt-grup taraması (pist, saha, oran kovası)
ön-kayıt gereği YAPILMAYACAK.

---

## 2026-12-14 — K177: #32 Adım 1 — veri hazırlığı, sınama ve BETİK MÜHÜRÜ (`kod/ortak_test.py`)

**K177 — #32'nin betiği sınamadan geçti ve sonuç görülmeden mühürlendi. Çapa birebir tuttu
(K128 alpha 0,1900 · Bot2 OOS 1,6987 · K129 üçlü OOS 1,7296; üçünde de fark 0,0000), nokta-anında
denetiminde fark 0. Ön-kayıtta açık kalan noktalar betikte bağlandı (Y1–Y11); üç kayıt düzeltmesi
var.** 14 Ara 2026.

Kullanıcı onayı: sınama çıktısı gösterildi; sunulan seçeneklerden "Mühürle, sonra ölç".

## (a) YÖNTEM
Klasörün kopyası (K167 yöntemi): .venv/.git/.claude hariç 11.546 dosya. İki ayrı sağlama-toplamı
geçişinde her seferinde BAŞKA dosyalar "farklı" göründü (bağlı klasörün toplu okumada verdiği geçici
hata); her biri tek tek md5 ile yeniden okununca AYNI çıktı → kopya birebir. Veri anlık görüntüsü:
`katilim.csv` md5 9f23643f7d30453e16e2f2893d8f1560 (14 Ara 07:31). Betik bu md5'i bir kapı olarak
denetler; başka bir dosyayla ölçüm koşmaz. Canlı akışa, config'lere, görevlere dokunulmadı.

## (b) SINAMA ÇIKTISI (`python kod/ortak_test.py --sinama`, hiçbir sonuç hesaplanmadan)

| kapı | beklenen | ölçülen | durum |
|---|---|---|---|
| nokta-anında: veri 2026-08-18'de kesilip baştan kuruldu, o güne kadarki satırlar | fark 0 | 121.810 satır × 41 sütun, en büyük fark 0,00e+00 | GEÇTİ |
| çapa K128 alpha (veri ≤ 2026-08-18; 7.259 / 2.592 / 4.115 koşu) | 0,1900 | 0,1900 | TUTTU |
| çapa K128 Bot2 OOS | 1,6987 | 1,6987 | TUTTU |
| çapa K129 üçlü OOS (race_kod ≤ 226854; 3.170 / 5.188 koşu) | 1,7296 | 1,7296 (katsayılar 0,048 · 0,473 · 0,586) | TUTTU |

Kapsam: bot1/GenişBot1 eğitimi 7.259 koşu (2021-23, tüm kapsam) · harman 2024: 1.489 · TEST: 2.977
(2025-01-01..2026-12-13; 14 Ara sonuçları anlık görüntüde yok). F1 38 sütun, F2 122 sütun. 16 adayın
ham doluluğu %74,8–%100 (kazanmayla ilişkisine bakılmadı).

Kör duman (kazananlar RASTGELE, çıktı anlamsız): Adım 2 / 3 / 4 uçtan uca çalıştı (53 / 1 / 27 sn).
Adım 4'ün hızlı bootstrap'ı tek tek yeniden fit ile karşılaştırıldı: fark ≤ 1,1e-16.

## (c) KAYIT DÜZELTMELERİ
1. #32-A'daki "(K129 evreni)" ifadesi birebir DEĞİL: K129'un fiilî evreni Arap koşularını da içeriyordu
   (5.188 test koşusunun 2.291'i) ve AGF'si eksik ATI düşürüp koşuyu tutuyordu. Betik #32-A'nın açık
   tanımını uygular (yalnız İngiliz, AGF tam).
2. K129-(a)/(b)'deki "6.695 koşu" ve tek-kaynak log-loss'ları (AGF 1,7817 · kamu 1,8047), Y0 kapısının
   (1,7296) hesaplandığı kümede TUTMUYOR: o küme 5.188 koşu; aynı ölçüler orada 1,7337 · 1,7574 (ikili
   harman 1,7510 ve üçlü 1,7296 ise birebir). Kapı sonucu değişmez; tabloların hangi kümede hesaplandığı
   DOĞRULANMADI.
3. `going_uygunluk` / `mesafe_uygunluk` kodu git'te YOK (K33 onları git kurulmadan önce sildi). K33
   metninden kuruldu: going kovası = going_agirlik > 0, mesafe kovası = mes_kova, desen zemin_galip_oran.
   2026-06-30'a kadarki kapsamda doluluk %87,8 / %76,6 = K33'ün kaydı. Tanımın birebirliği
   DOĞRULANMADI (tek iz doluluk).

## (d) BETİĞİN BAĞLADIĞI YORUMLAR (tam metin betiğin başında, Y1–Y11)
- **Y1 evren:** İngiliz + EXCL dışı + tek galip + ≥4 at + AGF TAM (bütün atlarda dolu VE
  |toplam − 100| ≤ 0,5) + kamu tam. Toleransın dışında kalan 1.556 koşunun HEPSİNDE bahisten sonra
  çekilmiş (koşmaz) at var; çekilen atın AGF'si eklenince hepsi 100 ± 0,5 (ölçüldü). Bu okuma TEST'ten
  499 koşu çıkarır (geniş okumayla 3.476 olurdu).
- **Y2/Y3:** bot1 ve GenişBot1 AGF kullanmadığı için ikisi de 2021-23 kapsamının tamamında eğitilir;
  M1'in bot1'i K128 tabanının kendisi.
- **Y5:** antrenör 30 gün, jokey×antrenör 365 gün, baba×zemin, anne-baba×zemin YALNIZ önceki günlerden.
- **Y6:** geç çıkışta "Metre" 2,4'e bölünür (1 boy ≈ 2,4 m; Daily Racing Form sözlüğü, Racing TV —
  yaklaşık kabul); alan boşsa 0. Tempo pari ırk × şehir × zemin × mesafe, ≤2024 medyanı.
- **Y7–Y10:** F2'de 28 sürekli özellik K128 spline tabanıyla; ceza = (lambda/2)·Σbeta²; Adım 3
  grupları koşu düzeyinde (going boş koşular yalnız pist testinden çıkar, 72 / 7 koşu); Adım 4'te
  theta, M0 skoru ofset tutularak fit, GA koşu bootstrap'ıyla.
- **Y11:** veri anlık görüntüsü kapısı (md5).

## (e) HATA KAYDI (süreç; ölçüme etkisi yok)
- Bağlı klasör toplu okumada ara sıra geçici hata verdi → **kural:** kopya, tek geçişle değil dosya
  dosya md5 ile doğrulanır.
- `groupby().rolling()` çıktısının satır sırasının girdiyle aynı olduğu varsayıldı; denetimde yanlış
  çıktı, kullanılmadan önce anahtarla birleştirmeye çevrildi → **kural:** sıra varsayma, anahtarla eşle.
- Adım 3'te `race_struct` üç değer döndürürken iki değer açılıyordu; kör duman yakaladı → **kural:**
  mühürden önce her adım kör dumanla uçtan uca koşulur.

## (f) BU KARARI NE ÇÜRÜTÜR
Mühürlü betiğin herhangi bir satırının, açıkça kayda geçirilmeden değişmesi. Ölçüm yalnız bu
commit'teki `kod/ortak_test.py` ve md5'i aynı `katilim.csv` ile koşulur.

---

## 2026-12-14 — K178: #32 ölçüldü — Adım 2 DÜŞTÜ · Adım 3 DÜŞTÜ (4/4) · Adım 4'te H3 harfiyen GEÇTİ ama etkisi ihmal edilebilir

**K178 — Elenen ve hiç kullanılmayan 16 parametre BİRLİKTE de piyasa+AGF'nin üstüne bilgi koymuyor
(Adım 2 DÜŞTÜ; önceden yazılan beklenti doğrulandı). Koşu tipi sıcaklıkları dördü de düştü. Alt
gruplardan yalnız H3 (sınıf düşüren at) ön-kayıtlı ölçütü harfiyen geçti: katsayı sıfırdan ayrılıyor
ve TEST log-loss'u iyileşiyor — ama iyileşme koşu başına 0,00003 nat. K'nin durdurma koşulu bu yüzden
HARFİYEN sağlanmadı; akış içi veri kolu formal olarak kapanmadı.** 14 Ara 2026.

Mühürlü betik `kod/ortak_test.py` (K177, commit fab0268, md5 fc7cb454…), kopyada,
`katilim.csv` md5 aynı. TEST 2.977 koşu (2025-01-01..2026-12-13), harman 2024 1.489 koşu.

## (a) ADIM 2 — `--olc --adim 2`
| | değer |
|---|---|
| F1 ceza seçimi (2023 bot1 LL) | λ=10 (1,8165) · harman 2024 LL 1,6286 |
| F2 ceza seçimi (2023 bot1 LL) | λ=100 (1,8122; ızgaranın üst ucu) · harman 2024 LL 1,6283 → **F2 seçildi** |
| katsayılar (2024) | M0 γ,δ = 0,488 · 0,616 · M1 α,γ,δ = 0,056 · 0,491 · 0,579 · M2 = 0,139 · 0,488 · 0,527 |
| TEST log-loss | M0 1,6864 · M1 1,6866 · M2 1,6871 |
| **BİRİNCİL fark LL(M2) − LL(M1)** | **+0,00048 · %95 GA [−0,00096 , +0,00194] → DÜŞTÜ** (GA üst ucu ≥ 0) |
| betimleme LL(M2) − LL(M0) | +0,00061 · GA [−0,00158 , +0,00280] (paraya dönme kaba eşiği −0,05) |

GenişBot1'de en çok ağırlık alan adaylar (betimleme, hüküm üretmez): sinif_degisim_z 0,165 ·
apranti_z 0,153 · kilo_degisim_z 0,146 · gec_cikis_z 0,138 · jokey_antrenor_365g_z 0,123 ·
baba_zemin_z 0,119 · mesafe_degisim_z 0,110 — hepsi mevcut 17'nin ilk sekizinden küçük.

## (b) ADIM 3 — `--olc --adim 3` (Bonferroni %98,75)
| gruplama | tau (2021-24) | TEST fark | GA | hüküm |
|---|---|---|---|---|
| sınıf ailesi | Handikap 1,073 · KV+G+diğer 0,988 · Maiden 1,047 · Şartlı+Satış 1,033 | +0,00247 | [+0,00077 , +0,00433] | düştü |
| saha | 9-11 1,056 · ≤8 1,036 · ≥12 1,010 | +0,00202 | [+0,00050 , +0,00357] | düştü |
| mesafe | 1500-1900 1,027 · ≤1400 1,047 · ≥2000 1,034 | +0,00202 | [+0,00058 , +0,00344] | düştü |
| pist durumu (2.970 koşu) | normal 1,040 · normal dışı 1,011 | +0,00181 | [+0,00047 , +0,00317] | düştü |

Dördünde de gruplu sıcaklık TEST'i anlamlı biçimde KÖTÜLEŞTİRİYOR. Betimleme: tek genel tau
(1,035-1,038) de aynı yönde; gruplu − genel farkı +0,00011..+0,00061. Okuma (VERİ): 2021-24'te
piyasa+AGF biraz çekingen (tau > 1), 2025-26'da değil; 2024'te fit edilen M0 zaten doğru ayarda.

## (c) ADIM 4 — `--olc --adim 4` (Bonferroni %98,33)
| alt grup | theta (2021-24) | GA | TEST LL M0 → terimli | hüküm |
|---|---|---|---|---|
| H1 son koşusunda startta ≥2 boy kaybeden | −0,1667 | [−0,3326 , −0,0098] | 1,68645 → 1,68735 (+0,00090) | düştü (LL kötüleşti) |
| H2 ilk koşu / zemine ilk çıkış × baba | +0,1144 | [−0,0176 , +0,2440] | 1,68645 → 1,68639 (−0,00006) | düştü (GA sıfırı içeriyor) |
| **H3 sınıf düşüren** | **+0,0874** | **[+0,0101 , +0,1657]** | **1,68645 → 1,68642 (−0,00003)** | **GEÇTİ (harfiyen)** |

## (d) HÜKÜM VE K / M
- **Adım 2 DÜŞTÜ** → "akış içi parametreleri yanlış daraltmadık" hükmü. Kullanıcının 14 Ara sorusunun
  ("tek tek test edip atmak çerçeveyi daraltmış olabilir mi?") cevabı: bu 16 parametre için HAYIR —
  birlikte, doğrusal olmayan biçimde ve cezalı da sınandılar; mevcut bot1'in (M1) ötesine geçmediler.
- **Adım 3 DÜŞTÜ** (4/4).
- **Adım 4: H3 GEÇTİ.** Bu yüzden K'nin "üçü de düşerse kol KAPANIR" koşulu HARFİYEN sağlanmadı.
  M gereği bu canlı para demek değildir; yalnız para sorusunun ön-kaydını AÇABİLİR. Açılıp
  açılmayacağı KULLANICI kararıdır (BEKLEYENLER #32).
- **Ön-kayıt kusuru (açıkça kayda geçiyor):** J'de, F/G ve I'dakinin aksine, en küçük etki eşiği
  (−0,0010) YOKTU. H3'ün iyileşmesi (−0,00003) o eşiğin 33'te biri, paraya dönme kaba eşiğinin (−0,05)
  ~1.700'de biri. Kusur ölçütü yazan tarafa (Claude) aittir; hüküm ölçütün metnine göre verildi,
  sonradan düzeltilmedi.
- **#33'e etkisi:** #32 DÜŞTÜ olduğu için Kol B'nin testinde taban M1'dir (M3 = M1 + Kol B).
- **Betimleme (hüküm üretmez):** TEST'te M1 (bot1'li) M0'dan (yalnız kapanış + AGF) 0,0002 kötü;
  2024 katsayısı alpha = 0,056. K129'un "AGF bot1'i gereksiz kılıyor" bulgusu yeni bölümlemede de
  aynı yönde.

## (e) BU KARARI NE ÇÜRÜTÜR
Adım 2 için: aynı 16 parametreyle, başka bir ön-kayıtlı biçimde (ör. ızgaranın dışında ceza) M1'i
geçen bir model; yeni veri (#33 idman/komiser) ayrı koldur. H3 için: ileri veride (2026-12-14 sonrası)
theta'nın GA'sının sıfırı içermesi ya da log-loss iyileşmesinin kaybolması.

---

## 2026-12-14 — K179: #33 (Kol B) toplama kuralı 1 DEĞİŞTİ + kaynak biçimi çözüldü + toplayıcı yazıldı (`kod/kolb_topla.py`)

**K179 — Kural 1 sabit saatten ("yalnız 22:30–10:30") canlı sistemin kendi kaydına bağlandı: toplayıcı
o günün `takip_log` satırı "gun bitti -> sonucla" yazıldıktan SONRA başlar (satır yoksa 22:30), ertesi
sabah 10:15'te durur. Mühürlü bir ön-kayıt kuralının değişmesidir; gerekçesi veri, karar kullanıcının.**
14 Ara 2026.

Kullanıcı onayı: sunulan seçeneklerden "'Gün bitti'ye bağla". (Önce "22:30'u beklemeyelim, şimdi
başlayalım" dedi; ardından "neden ısrarla 22:30–10:30?" diye sordu.)

## (a) GEREKÇE (VERİ — `veri/takip_log.txt`)
- **10:30** = canlı sistemin günün ilk işi ("guncelle basliyor"): 13 Ara 10:30:17 · 14 Ara 10:30:08.
- **22:30** = en geç biten günü kapsayan sabit saat: "gun bitti -> sonucla" 12 Ara 22:16 · 13 Ara 18:46 ·
  14 Ara 17:46. Bu satırdan sonraki geçişler "islenen 0, bekleyen 0, gun tamam" — iş yapmıyor.
- Kuralın AMACI (canlı akış çalışırken aynı bağlantıyı TJK'ye yüklememek) yeni biçimde aynen korunur;
  geç biten günlerde toplayıcı kendiliğinden bekler. Gece penceresi ~12 saatten ~16 saate çıkar.
- **Claude'un hatası (kayda geçiyor):** "TJK Takip 22:31'e kadar geçiş yapıyor (K171)" dedi. Geçişler
  sürüyor ama gün kapandıktan sonra iş yapmıyor; K171'deki 22:31 boş bir geçişti. Kuralın amacını değil
  metnini savundu.

## (b) KAYNAK BİÇİMİ (kullanıcının Chrome'unda, tarayıcı ölçeğinde ~45 istek, 18:25 sonrası = pencere içi)
- **İdman:** `GET /TR/YarisSever/Query/Data/IdmanIstatistikleri?QueryParameter_IDMANTARIH=GG.AA.YYYY&Era=past&Sort=Id Desc`
  ilk 50 satır; sonrakiler `.../DataRows/IdmanIstatistikleri?...&PageNumber=k` (k=1,2,…; son sayfadan
  sonra HTTP 404). 11 Ara 2026: 477 kayıt, 10 istek, **477 tekil kayıt** (Id sıralamasıyla); "IDMANTARIH
  Desc" sıralaması da 477 tekil ama sayfa başına ~10 sn. Sitede toplam **851.217** idman kaydı (~17.000 sayfa).
  Satırlarda **at kodu YOK**; tek kimlik idman kaydının numarası (3 atta bizim at_kod ile tutmadı) →
  eşleme at adı + ırk + cinsiyet + yaş ile (kesin tanım İKİNCİ MÜHÜR'de). 1 Mart 2021: kayıt yok.
- **Komiser:** liste `.../Data/KomiserRaporlari` + `.../DataRows/KomiserRaporlari?PageNumber=k&Sort=Tarih DESC`
  (50/sayfa, k=223'te 21 satır, k=224 → 404; toplam **11.171** rapor). PDF adresi
  `medya-cdn.tjk.org/raporftp/YarisBilgileri/YYYY/YYYYAAGG<şehir no>.pdf` (Adana 1 · Bursa 4 · Şanlıurfa 6).
- **Erişim:** tjk.org'a Claude'un Linux ortamından da bulut ortamından da bağlantı reddediliyor → toplayıcı
  YALNIZ kullanıcının Windows bilgisayarında, canlı sistemle aynı bağlantıdan çalışabilir.

## (c) TOPLAYICI — `kod/kolb_topla.py` (+ `kolb_topla.bat`, `kolb_gorev_kur.bat`)
- Kural 1: yukarıdaki pencere; her istekten önce denetlenir (takip_log'u YALNIZ OKUR). Pencere mantığı
  gerçek takip_log'una karşı 8 zamanda sınandı, 8/8 doğru.
- Kural 2: iki istek arasında **3 sn** (Claude'un önerisi; kullanıcı süre tahminini gördü, itiraz etmedi).
- Kural 3: üst üste 3 hata → durur + Telegram uyarısı (`telegram_at.gonder`, canlı sistemin kendi botu).
  HTTP 403/429/503 ile duruş "ENGEL" sayılır; 3 engelde kol KAPANIR (#33 DURDURMA) ve betik bir daha
  toplamaz. Bağlantı/zaman aşımı hatası durdurur ama engel sayılmaz (yorum).
- Kural 4: PDF ve her idman sayfası (`.html.gz`) bir kez indirilir; gün bitince gün CSV'si yazılır.
- Kural 5: önce komiser (liste → PDF, yeniden eskiye), sonra idman (dünden 2021-01-01'e doğru).
- Kural 6: yalnız `veri/kolb/` (git dışı, `.gitignore`'a eklendi); kilit dosyası; atomik yazım.
- **Sessiz bozulmaya karşı:** sitenin "Toplam N" sayısı ile ayrıştırılan satır sayısı tutmazsa gün
  YAZILMAZ, toplayıcı durur ve uyarır. Ham HTML'de doğrulandı: 11 Ara "Toplam 477" + 50 `ATADI` hücresi;
  1 Mar 2021 boş sayfa (Toplam yok, hücre yok).
- Kaba süre (VERİ + tahmin): idman yanıtı ~1 sn + 3 sn bekleme → ~17.000 sayfa ≈ 19 saat; komiser
  ~4.500 PDF ≈ 4 saat; toplam ~23 saat → ~16 saatlik pencerelerle ~2 gece.

## (d) HENÜZ YAPILMADI
Windows görevi ("TJK KolB Topla", 30 dk'da bir, pythonw) kurulmadı; kalıcı ayar olduğu için ayrı onay
ister. İKİNCİ MÜHÜR (aday tanımları) veri biçimi indirilip görüldükten sonra, kazanma sütunlarına
bakılmadan yazılacak.

---

## 2026-12-14 — K180: #33 toplayıcı kuruldu ama tjk.org BETİĞE cevap vermiyor (504) — Kol B ASKIDA, karar kullanıcıda

**K180 — "TJK KolB Topla" görevi kullanıcı onayıyla kuruldu ve çalıştı; tjk.org, Windows'taki Python
betiğinin 4 isteğinin 4'üne ~50 sn bekletip HTTP 504 döndü. Aynı adres tarayıcıdan (çerezsiz, önbelleksiz)
186 ms'de 200 dönüyor. Neden DOĞRULANMADI (HİPOTEZ: betik istemcilerine karşı bir filtre). Claude tarayıcı
kılığına girmeyi (kimlik/User-Agent taklidi) ya da toplu çekimi tarayıcı otomasyonuyla yapmayı
REDDETTİ: filtre bilinçliyse bu, sitenin engelini aşmak olur. Toplayıcı `durum.json` "askida" bayrağıyla
durduruldu; görev her 30 dk'da uyanıp hemen çıkıyor.** 14 Ara 2026.

## (a) NE OLDU (VERİ — `veri/kolb/kolb_log.txt`, `veri/kolb/tani_sinama_1.txt`)
- Görev: kullanıcı onayı ("Evet, sen kur"); Claude bilgisayar kullanımıyla `kolb_gorev_kur.bat`'ı çalıştırdı.
  İlk kurulumda görev "pilde başlama / pile geçince dur" ayarıyla geldi (laptop pilde, %72);
  `kolb_gorev_ayar.bat` ile TJK Takip'in ayarına eşitlendi (pilde de çalışır).
- 18:53:15 başladı → 18:54:05 komiser listesinin ilk isteği **504**. İlk sürümde 504'ten sonra betik
  sessizce çöktü (dönen boş cevabı işlemeye çalıştı) → düzeltildi: hata olunca aynı adres geri çekilerek
  (30 sn, 60 sn) yeniden denenir; 3 üst üste hatada durur, aynı pencerede tekrar denemez; beklenmeyen
  hata günlüğe traceback olarak yazılır.
- `--sinama`: 18:56:46, 18:58:06, 18:59:57 → üçü de 504 (her biri ~50 sn bekletme). Durdu.
- Karşılaştırma: aynı adres Chrome'dan çerezsiz + önbelleksiz → 200, 186 ms, 50 PDF bağlantısı.
- ebayi.tjk.org akışında (canlı sistemin kaynağı) idman alanı YOK (program JSON anahtarları tarandı).
- Resmî bir TJK veri servisi arandı, bulunamadı (tek arama; yokluğu doğrulanmadı).

## (b) HATA KAYDI
- `getir` başarısız cevabı çağırana döndürüyordu, çağıran başarılı sanıyordu → pythonw altında sessiz
  çöküş. **Kural:** ağ çağrısı yalnız başarılı cevap döndürür ya da açıkça durdurur; pythonw ile koşan her
  betik beklenmeyen hatayı günlüğe yazar.
- İlk görev pil ayarını denetlemeden kuruldu. **Kural:** yeni Windows görevi kurulurken güç ayarları
  mevcut TJK görevleriyle karşılaştırılır.

## (c) DURUM VE SEÇENEKLER (karar kullanıcının)
Toplanan veri: 0. Engel sayacı 0/3 (504 "engel" sayılmıyor; yalnız 403/429/503). Görev kurulu ama
toplayıcı ASKIDA. Görevi tamamen durdurmak: `kolb_gorev_durdur.bat`. Dürüst yollar: TJK'ye erişim/veri
talebi yazmak ya da Kol B'yi beklemeye almak.

---

## 2026-12-14 — K181: K180'in teşhisi DÜZELDİ — yalnız SORGU sayfaları betiğe kapalı; komiser PDF'leri PDF sunucusundan toplanıyor, idman KAPALI (TJK'ye yazılacak)

**K181 — Betik `www.tjk.org` ana sayfasından ve PDF sunucusundan (`medya-cdn.tjk.org`) 0,2–0,5 sn'de 200
alıyor; yalnız sorgu sayfaları (idman, rapor listesi) 502/504 dönüyor. Komiser PDF adresleri artık rapor
listesinden değil, arşivin gün×hipodrom listesinden üretiliyor (4.506 adres). İdman toplaması TJK'den
erişim gelene kadar KAPALI. Kullanıcı onayı: "İkisini de yap".** 14 Ara 2026.

## (a) TANI (VERİ — `kod/kolb_cdn_test.py`, `kod/kolb_referer_test.py`, aynı dürüst User-Agent)
| istek | sonuç |
|---|---|
| PDF 2026/202612144.pdf | HTTP 200 · 0,5 sn · 79.937 bayt · gerçek PDF |
| PDF 2026/202612131.pdf | HTTP 200 · 0,2 sn · 77.645 bayt · gerçek PDF |
| `www.tjk.org/` | HTTP 200 · 0,2 sn |
| idman sorgusu + Referer (tek deneme) | **HTTP 502 · 27,7 sn** |

K180'deki "site betiğe kapalı" teşhisi YANLIŞTI (Claude): kapalı olan yalnız sorgu sayfaları. Referer
eklemek düzeltmedi; başka bir deneme yapılmadı (tek deneme sözü). Nedeni DOĞRULANMADI.
Kullanıcının sorusu ("daha önce TJK'den yıllarca veri çektik"): o arşivin TAMAMI `ebayi.tjk.org`'dan
(kazi.py, gunluk.py, rapor_ortak.py ve kazi_log'daki bütün adresler) — orada idman/komiser alanı yok.

## (b) ŞEHİR NUMARALARI
Sitenin kendi Komiser Raporları formundaki seçenek değerleri: Adana 1 · İzmir 2 · İstanbul 3 · Bursa 4 ·
Ankara 5 · Şanlıurfa 6 · Elazığ 7 · Diyarbakır 8 · Kocaeli 9 · Antalya 10. Rapor listesinin ilk
sayfasındaki 7 şehrin PDF adresleriyle çapraz doğrulandı (7/7).

## (c) TOPLAYICI DEĞİŞİKLİĞİ (`kod/kolb_topla.py`)
Komiser: arşivden 4.506 adres, yeniden eskiye; 404 dönen adres `komiser_yok.txt`'ye yazılır, bir daha
denenmez. İdman: `IDMAN_ACIK = False`. `durum.json`'daki "askida" bayrağı kaldırıldı; görev bir sonraki
uyanışında (19:20) toplamaya başlar. Kaba süre: 4.506 × (~0,3 sn + 3 sn) ≈ 4 saat → bu gece biter.
