> Sinif A esigi: >= 4 sahte-favori ayagi

# v2 vs v1 Kafa Kafaya Geçmiş Karşılaştırma Testi (Sızıntısız · 2026 Canlı Olayları)

- **Model Eğitim Kilidi:** `v2/veri/model_onbellek.pkl` (`Eğitim <= 2024`, `Harman = 2025`, 2026 verisi hiç görülmedi) · Süre: 16.2 sn
- **Test Zemini:** `v1`'in canlıda gerçekten kurduğu Altılı bültenleri (`altili_kupon_ani.csv` + `altili_kupon.csv` + `altili_temettu.csv`)
- **Tek Ölçüt:** Gerçek Toplam Maliyet, Toplam Ödül ve **Net Kâr/Zarar (ROI %)**

## TABLO A — @30 dk Eşleşmiş Canlı Evren (`n = 242` Altılı · Sınıf dağılımı A:31 / B:209 / C:2)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 acgozlu900 | 242 | 11 (4.5%) | 58 | 259,763.8 TL | 56,012.0 TL | **-203,751.7 TL** | **-78.4%** | 5,092 TL | 203,752 TL |
| v1 bot1_900 | 242 | 11 (4.5%) | 65 | 260,927.5 TL | 62,781.1 TL | **-198,146.4 TL** | **-75.9%** | 5,707 TL | 198,146 TL |
| v1 acgozlu_v2 | 242 | 9 (3.7%) | 61 | 259,873.8 TL | 41,174.0 TL | **-218,699.8 TL** | **-84.2%** | 4,575 TL | 218,700 TL |
| v2 rasyonel_cuzdan | 242 | 17 (7.0%) | 51 | 101,838.8 TL | 26,797.0 TL | **-75,041.7 TL** | **-73.7%** | 1,576 TL | 75,042 TL |
| v2 rasyonel_900 | 242 | 28 (11.6%) | 71 | 260,646.2 TL | 255,032.5 TL | **-5,613.8 TL** | **-2.2%** | 9,108 TL | 175,904 TL |
| v2 yikim_hucum | 242 | 37 (15.3%) | 81 | 435,023.8 TL | 364,053.8 TL | **-70,970.0 TL** | **-16.3%** | 9,839 TL | 237,284 TL |

### @30 dk `yikim_hucum` Sınıf Kırılımı (A / B / C)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v2 yikim_hucum [Sinif A] | 31 | 4 (12.9%) | 11 | 82,485.0 TL | 57,833.2 TL | **-24,651.8 TL** | **-29.9%** | 14,458 TL | 43,006 TL |
| v2 yikim_hucum [Sinif B] | 209 | 33 (15.8%) | 69 | 350,258.8 TL | 306,220.5 TL | **-44,038.2 TL** | **-12.6%** | 9,279 TL | 206,141 TL |
| v2 yikim_hucum [Sinif C] | 2 | 0 (0.0%) | 1 | 2,280.0 TL | 0.0 TL | **-2,280.0 TL** | **-100.0%** | 0 TL | 2,280 TL |

### @30 dk En Büyük Yakalanan Biletler
- **v1 acgozlu900:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-17 BURSA 1. (14,108 TL), 2026-08-26 ISTANBUL 2. (11,141 TL)
- **v1 bot1_900:** 2026-08-18 ANKARA 1. (33,451 TL), 2026-09-25 ISTANBUL 1. (11,770 TL), 2026-10-03 IZMIR 2. (3,795 TL)
- **v1 acgozlu_v2:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-26 ISTANBUL 2. (11,141 TL), 2026-12-13 IZMIR 1. (3,593 TL)
- **v2 rasyonel_cuzdan:** 2026-10-18 ISTANBUL 2. (3,011 TL), 2026-09-26 IZMIR 2. (2,684 TL), 2026-08-22 ANKARA 1. (2,390 TL)
- **v2 rasyonel_900:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-09-26 IZMIR 1. (15,518 TL), 2026-08-15 IZMIR 2. (9,476 TL)
- **v2 yikim_hucum:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-09-26 IZMIR 1. (31,036 TL), 2026-08-11 ANKARA 1. (16,514 TL)

## TABLO B — @15 dk Eşleşmiş Canlı Evren (`n = 212` Altılı · `v2` canlı penceresine en yakın zemin · A:29 / B:179 / C:4)
| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 acgozlu900_15 | 212 | 10 (4.7%) | 60 | 227,537.5 TL | 46,400.7 TL | **-181,136.8 TL** | **-79.6%** | 4,640 TL | 189,955 TL |
| v2 rasyonel_cuzdan | 212 | 11 (5.2%) | 55 | 89,153.8 TL | 17,348.6 TL | **-71,805.2 TL** | **-80.5%** | 1,577 TL | 71,805 TL |
| v2 rasyonel_900 | 212 | 23 (10.8%) | 64 | 228,998.8 TL | 280,512.4 TL | **+51,513.7 TL** | **+22.5%** | 12,196 TL | 140,301 TL |
| v2 yikim_hucum | 212 | 30 (14.2%) | 72 | 382,270.0 TL | 369,626.0 TL | **-12,644.0 TL** | **-3.3%** | 12,321 TL | 174,752 TL |

### @15 dk En Büyük Yakalanan Biletler
- **v1 acgozlu900_15:** 2026-10-24 IZMIR 1. (16,116 TL), 2026-08-17 BURSA 1. (14,108 TL), 2026-11-24 ANTALYA 1. (3,781 TL)
- **v2 rasyonel_cuzdan:** 2026-09-15 KOCAELI 1. (4,325 TL), 2026-08-22 ANKARA 1. (2,390 TL), 2026-08-25 ANKARA 2. (2,077 TL)
- **v2 rasyonel_900:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-10-17 IZMIR 1. (41,764 TL), 2026-10-22 ANKARA 2. (20,620 TL)
- **v2 yikim_hucum:** 2026-12-09 ISTANBUL 2. (180,280 TL), 2026-10-17 IZMIR 1. (41,764 TL), 2026-09-26 IZMIR 1. (31,036 TL)