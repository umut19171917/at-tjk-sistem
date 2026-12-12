# -*- coding: utf-8 -*-
"""
s1a_kontrol.py - K167: S1-a sonucunun KONTROLLERI. SALT-OKUNUR (hicbir dosyaya yazmaz).

S1-a (kod/s1_olcum.py) 12 Ara 2026'da GECTI. Bu betik o sonucu, sonuc GORULDUKTEN SONRA
(post-hoc) uc yonden denetler:
  1) EKURI asimetrisi: `tuttu` K162'den beri ekuriyle genisliyor, `pist_analiz.kamu_kiyas`
     genismiyor. `biz_ham` = kazanan secimde mi (ekurisiz) -> simetrik kiyas.
  2) MUHUR KAYMASI: s1_olcum config listesini calisma aninda aktif_konfig()'ten okur.
     Muhur ani (7 Eyl) seti ile K167 ani seti ayri ayri olculur.
  3) TARIH KESIMI: K142 olcutu "25 Eylul'e kadar biriken sicil" der -> <=2026-09-25 alt kumesi.
Config setleri SABIT YAZILDI: K171 uc sabit-3 turunu emekli etti; aktif_konfig() artik
K167 anindaki 7'li havuzu vermez, sayilarin yeniden uretilebilmesi icin liste burada sabit.

KULLANIM:  python kod/s1a_kontrol.py      (bootstrap 4.000, tohum 1 -> K167-b sayilari)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
import pist_analiz as P                                            # noqa: E402
from altili_canli import KONFIG                                    # noqa: E402

SET_K167 = ["acgozlu900", "acgozlu900_15", "bot1_900", "acgozlu_v2",
            "bot1_sabit3", "bot2_sabit3", "bot2_sabit3_15"]
SET_7EYL = ["acgozlu900", "acgozlu900_15", "bot1_900", "acgozlu_v2",
            "orta", "orta_15", "bot1_1800"]
KESIM = "2026-09-25"
TEKRAR = 4000
TOHUM = 1


def yukle():
    k = pd.read_csv(KOK / "veri" / "altili_kupon.csv", low_memory=False)
    k = k[k["sonuclandi"].notna() & k["tuttu"].notna()]
    for c in ("nat", "tuttu", "kazanan", "race_kod", "seq"):
        k[c] = pd.to_numeric(k[c], errors="coerce")
    k = k[k["nat"].notna() & k["nat"].gt(0)]
    k["dk"] = k["config"].map(lambda c: KONFIG[c].get("dk", 30))
    _, a, _, _ = P.yukle()
    k = P.kamu_kiyas(k, a)
    k = k[k["kamu_tuttu"].notna()].copy()
    k["secim_set"] = k["secim"].astype(str).map(
        lambda s: {int(float(x)) for x in s.split(",") if x.strip()})
    k["biz_ham"] = [1.0 if (pd.notna(z) and int(z) in s) else 0.0
                    for z, s in zip(k["kazanan"], k["secim_set"])]
    k["ekuri_isabet"] = (k["tuttu"] == 1) & (k["biz_ham"] == 0)
    return k


def main():
    k = yukle()
    rng = np.random.default_rng(TOHUM)

    def ga(df, col):
        d = df[col].astype(float) - df["kamu_tuttu"].astype(float)
        df = df.assign(d=d, o=list(zip(df["tarih"], df["pist"], df["seq"])))
        gr = [g["d"].to_numpy() for _, g in df.groupby("o")]
        bs = np.empty(TEKRAR)
        for i in range(TEKRAR):
            s = rng.choice(len(gr), len(gr))
            bs[i] = 100 * np.concatenate([gr[j] for j in s]).mean()
        lo, hi = np.percentile(bs, [2.5, 97.5])
        return (f"n={len(df):5d} olay={len(gr):4d}  delta={100*d.mean():+6.2f}  "
                f"GA[{lo:+6.2f},{hi:+6.2f}]")

    print("=" * 100)
    print("K167 - S1-a KONTROLLERI (post-hoc; hukmu DEGISTIRMEZ, dayanikliligini sinar)")
    print("=" * 100)
    print("ekuri ile tutan ayak (tuttu=1 ama kazanan secimde yok):", int(k["ekuri_isabet"].sum()))
    for ad, kume in [("K167 ANI aktif set (muhurlu kodun 12 Ara'da gordugu)", SET_K167),
                     ("7 EYLUL aktif set (muhur ani)", SET_7EYL)]:
        s = k[k["config"].isin(kume)]
        print("\n==", ad, kume)
        print("  muhurlu tanim (tuttu)     :", ga(s, "tuttu"))
        print("  simetrik (ekurisiz biz)   :", ga(s, "biz_ham"))
        s25 = s[s["tarih"] <= KESIM]
        print(f"  <={KESIM}, muhurlu tanim:", ga(s25, "tuttu"))
        print(f"  <={KESIM}, simetrik     :", ga(s25, "biz_ham"))
    print("\n== config bazinda (tum zaman, muhurlu tanim | simetrik)")
    for c, g in k.groupby("config"):
        if len(g) >= 60:
            print(f"  {c:16s}", ga(g, "tuttu"), " | ", ga(g, "biz_ham"))


if __name__ == "__main__":
    main()
