# v2 vs v1 Kafa Kafaya Geçmiş Karşılaştırma Testi (Sızıntısız · 2026 Canlı Olayları)

- **Model Eğitim Kilidi:** `v2/veri/model_onbellek.pkl` (`Eğitim <= 2024`, `Harman = 2025`, 2026 verisi hiç görülmedi) · Süre: 15.4 sn
- **Test Zemini:** `v1`'in canlıda gerçekten kurduğu Altılı bültenleri (`altili_kupon_ani.csv` + `altili_kupon.csv` + `altili_temettu.csv`)
- **Tek Ölçüt:** Gerçek Toplam Maliyet, Toplam Ödül ve **Net Kâr/Zarar (ROI %)**

## TABLO A — @30 dk Eşleşmiş Canlı Evren (`n = 242` Altılı · Sınıf dağılımı A:186 / B:54 / C:2)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 acgozlu900 | 242 | 11 (4.5%) | 58 | 259,763.8 TL | 56,012.0 TL | **-203,751.7 TL** | **-78.4%** | 5,092 TL | 203,752 TL |
| v1 bot1_900 | 242 | 11 (4.5%) | 65 | 260,927.5 TL | 62,781.1 TL | **-198,146.4 TL** | **-75.9%** | 5,707 TL | 198,146 TL |
| v1 acgozlu_v2 | 242 | 9 (3.7%) | 61 | 259,873.8 TL | 41,174.0 TL | **-218,699.8 TL** | **-84.2%** | 4,575 TL | 218,700 TL |
| v2 rasyonel_cuzdan | 242 | 21 (8.7%) | 56 | 128,903.8 TL | 36,621.2 TL | **-92,282.6 TL** | **-71.6%** | 1,744 TL | 93,764 TL |
| v2 rasyonel_900 | 242 | 28 (11.6%) | 71 | 260,646.2 TL | 255,032.5 TL | **-5,613.8 TL** | **-2.2%** | 9,108 TL | 175,904 TL |
| v2 yikim_hucum | 242 | 40 (16.5%) | 84 | 587,453.8 TL | 373,530.0 TL | **-213,923.7 TL** | **-36.4%** | 9,338 TL | 368,275 TL |

### @30 dk `yikim_hucum` Sınıf Kırılımı (A / B / C)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v2 yikim_hucum [Sinif A] | 186 | 34 (18.3%) | 66 | 496,052.5 TL | 344,708.9 TL | **-151,343.6 TL** | **-30.5%** | 10,138 TL | 311,131 TL |
| v2 yikim_hucum [Sinif B] | 54 | 6 (11.1%) | 17 | 89,121.2 TL | 28,821.1 TL | **-60,300.2 TL** | **-67.7%** | 4,804 TL | 63,390 TL |
| v2 yikim_hucum [Sinif C] | 2 | 0 (0.0%) | 1 | 2,280.0 TL | 0.0 TL | **-2,280.0 TL** | **-100.0%** | 0 TL | 2,280 TL |

### @30 dk En Büyük Yakalanan Biletler
- **v1 acgozlu900:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-17 BURSA 1. (14,108 TL), 2026-08-26 ISTANBUL 2. (11,141 TL)
- **v1 bot1_900:** 2026-08-18 ANKARA 1. (33,451 TL), 2026-09-25 ISTANBUL 1. (11,770 TL), 2026-10-03 IZMIR 2. (3,795 TL)
- **v1 acgozlu_v2:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-26 ISTANBUL 2. (11,141 TL), 2026-12-13 IZMIR 1. (3,593 TL)
- **v2 rasyonel_cuzdan:** 2026-12-13 IZMIR 1. (3,593 TL), 2026-10-18 ISTANBUL 2. (3,011 TL), 2026-09-26 IZMIR 2. (2,684 TL)
- **v2 rasyonel_900:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-09-26 IZMIR 1. (15,518 TL), 2026-08-15 IZMIR 2. (9,476 TL)
- **v2 yikim_hucum:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-09-26 IZMIR 1. (31,036 TL), 2026-08-11 ANKARA 1. (16,514 TL)

## TABLO B — @15 dk Eşleşmiş Canlı Evren (`n = 212` Altılı · `v2` canlı penceresine en yakın zemin · A:167 / B:41 / C:4)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 acgozlu900_15 | 212 | 10 (4.7%) | 60 | 227,537.5 TL | 46,400.7 TL | **-181,136.8 TL** | **-79.6%** | 4,640 TL | 189,955 TL |
| v2 rasyonel_cuzdan | 212 | 17 (8.0%) | 50 | 113,235.0 TL | 50,980.6 TL | **-62,254.4 TL** | **-55.0%** | 2,999 TL | 63,755 TL |
| v2 rasyonel_900 | 212 | 23 (10.8%) | 64 | 228,998.8 TL | 280,512.4 TL | **+51,513.7 TL** | **+22.5%** | 12,196 TL | 140,301 TL |
| v2 yikim_hucum | 212 | 33 (15.6%) | 77 | 518,120.0 TL | 331,509.6 TL | **-186,610.4 TL** | **-36.0%** | 10,046 TL | 338,431 TL |

### @15 dk En Büyük Yakalanan Biletler
- **v1 acgozlu900_15:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-17 BURSA 1. (14,108 TL), 2026-11-24 ANTALYA 1. (3,781 TL)
- **v2 rasyonel_cuzdan:** 2026-10-22 ANKARA 2. (20,620 TL), 2026-09-15 KOCAELI 1. (4,325 TL), 2026-12-13 IZMIR 1. (3,593 TL)
- **v2 rasyonel_900:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-10-17 IZMIR 1. (41,764 TL), 2026-10-22 ANKARA 2. (20,620 TL)
- **v2 yikim_hucum:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-09-26 IZMIR 1. (31,036 TL), 2026-09-05 ISTANBUL 2. (13,497 TL)