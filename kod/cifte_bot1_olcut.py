# -*- coding: utf-8 -*-
"""
cifte_bot1_olcut.py - BEKLEYENLER #18 / K170: CIFTE'de bot1 deseninin ON-KAYITLI olcutu.
SALT-OKUNUR.

Olcut K127'de (27 Agu 2026) sonuc gorulmeden yazildi; bu betik onu HARFIYEN uygular:
  H: CIFTE'de bot1'in secimi kalabaligin favorisini ROI'de gecer.
  DOGRULANDI ancak (a) bot1-kamu farkinin %95 GA'si tamamen sifirin USTUNDE VE
                   (b) en buyuk UC odeme cikarildiginda da fark pozitif.
  Olay-bootstrap 10.000, tohum 20260827. Firsat/olay uretimi cifte_h1/cifte_h2 fonksiyonlari.
  Iki kume: YALNIZ YENI olaylar (27 Agu sonrasi; temiz sinama) ve tum 2026.

ON SART - TAZE VERI: model kapsami veri/altili_olasilik_bot1.csv'den gelir. Bayatsa yeni
olaylar kapsama girmez. Once:  python kod/altili_bot1_test.py --yenile   (K110 tazeleme sirasi)
K170 sayilari 12 Ara 2026'da tazelenmis dosyayla alindi (eski dosyayla bot2 farki <=2,1e-13).

KULLANIM:  python kod/cifte_bot1_olcut.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
import cifte_h1 as H1                                              # noqa: E402
import cifte_h2 as H2                                              # noqa: E402

K127_TARIH = "2026-08-27"
TEKRAR = 10000
TOHUM = 20260827


def main():
    T, kart = H1.kosular()
    F, _ = H1.firsatlar(T, kart)
    M = H2.model_tablosu()
    kod = {(tuple(v["no"]), v["kazanan"], v["saha"]): rk for rk, v in T.items()}
    olay = []
    for A, B, d in F:
        ra = kod.get((tuple(A["no"]), A["kazanan"], A["saha"]))
        rb = kod.get((tuple(B["no"]), B["kazanan"], B["saha"]))
        if ra is None or rb is None or ra not in M or rb not in M:
            continue
        olay.append((ra, M[ra], M[rb], A["kazanan"], B["kazanan"], d))
    olay.sort(key=lambda x: x[0])
    rng = np.random.default_rng(TOHUM)

    def degerlendir(ol, ad):
        g = {c: np.array([d if (a[c] == wa and b[c] == wb) else 0.0
                          for _, a, b, wa, wb, d in ol]) for c in ("bot1", "kamu")}
        f = g["bot1"] - g["kamu"]
        bs = f[rng.integers(0, len(f), size=(TEKRAR, len(f)))].mean(axis=1)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        top3 = np.argsort(-np.maximum(g["bot1"], g["kamu"]))[:3]
        m = np.ones(len(f), bool)
        m[top3] = False
        f3 = 100 * (g["bot1"][m].mean() - g["kamu"][m].mean())
        print(f"\n== {ad}: {len(ol)} olay")
        print(f"   bot1 ROI {100*g['bot1'].mean()-100:+.1f}%  (isabet {int((g['bot1']>0).sum())})  |  "
              f"kamu favorisi ROI {100*g['kamu'].mean()-100:+.1f}%  (isabet {int((g['kamu']>0).sum())})")
        print(f"   fark {100*f.mean():+.2f} puan  %95 GA [{100*lo:+.2f}, {100*hi:+.2f}]  -> (a) "
              f"{'SAGLANDI' if lo > 0 else 'saglanmadi'}")
        print(f"   en buyuk 3 odeme cikarilinca fark {f3:+.2f} puan  -> (b) "
              f"{'SAGLANDI' if f3 > 0 else 'saglanmadi'}")
        print(f"   HUKUM: {'DOGRULANDI' if (lo > 0 and f3 > 0) else 'DUSTU -> kol KAPANIR'}")

    print("=" * 100)
    print("BEKLEYENLER #18 - CIFTE'de bot1 deseni, ON-KAYITLI olcut (K127 metni, harfiyen)")
    print("=" * 100)
    degerlendir(olay, "TUM 2026 (K127 gozlemi dahil)")
    kt = pd.read_csv(KOK / "veri" / "katilim.csv", usecols=["tarih", "race_kod"], low_memory=False)
    kt["dt"] = pd.to_datetime(kt["tarih"], format="%d/%m/%Y", errors="coerce")
    sinir = int(kt.loc[kt["dt"] <= K127_TARIH, "race_kod"].max())
    eski = [o for o in olay if o[0] <= sinir]
    yeni = [o for o in olay if o[0] > sinir]
    print(f"\nK127 siniri race_kod {sinir}: eski {len(eski)} olay | yeni {len(yeni)} olay (sart >=1.000)")
    degerlendir(yeni, f"YALNIZ YENI olaylar ({K127_TARIH} sonrasi, temiz sinama)")


if __name__ == "__main__":
    main()
