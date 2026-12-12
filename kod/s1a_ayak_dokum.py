# -*- coding: utf-8 -*-
"""
s1a_ayak_dokum.py - K167-c: S1-a farkinin AYAK BAZINDA dokumu. SALT-OKUNUR.

Soru: S1-a'nin +3,6 puani nereden geliyor? Kupon-ani kamu cetveli uzak ayakta ham (K112).
Fark bot1 ailesinde en yakin ayakta (kupona ~27 dk) kayboluyor, uzak ayaklarda buyuyorsa,
sistem olgunlasmamis piyasayi yeniyor demektir (K167-d HIPOTEZI). Bu betik o tabloyu uretir.
Havuz SABIT: K167 anindaki 7 aktif tur (s1a_kontrol.SET_K167). K171 uc sabit-3 turunu emekli
ettigi icin aktif_konfig() artik o havuzu vermez; sayilarin yeniden uretilebilmesi icin sabit.

KULLANIM:  python kod/s1a_ayak_dokum.py   (bootstrap 3.000, tohum 2)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
import pist_analiz as P                                            # noqa: E402
from altili_canli import KONFIG                                    # noqa: E402
from s1a_kontrol import SET_K167                                   # noqa: E402

TEKRAR = 3000
TOHUM = 2


def main():
    _, a, _, _ = P.yukle()
    k = pd.read_csv(KOK / "veri" / "altili_kupon.csv", low_memory=False)
    k = k[k["sonuclandi"].notna() & k["tuttu"].notna() & k["config"].isin(SET_K167)]
    for c in ("nat", "tuttu", "kazanan", "race_kod", "seq"):
        k[c] = pd.to_numeric(k[c], errors="coerce")
    k = k[k["nat"].notna() & k["nat"].gt(0)]
    k["dk"] = k["config"].map(lambda c: KONFIG[c].get("dk", 30))
    na = a.groupby(["tarih", "pist", "seq", "dk_grup", "race_kod"])["kamu"].apply(
        lambda s: s.isna().mean())
    print("kupon-ani gruplarinda kamu bos at orani: ort %.3f, >0 olan grup %%%.1f"
          % (na.mean(), 100 * (na > 0).mean()))
    k = P.kamu_kiyas(k, a)
    k = k[k["kamu_tuttu"].notna()].copy()
    anahtar = ["tarih", "pist", "seq", "dk_grup", "race_kod"]
    ak = pd.to_numeric(a.drop_duplicates(anahtar).set_index(anahtar)["dk_kala"], errors="coerce")
    k["dk_kala"] = [ak.get((r.tarih, r.pist, int(r.seq), float(r.dk), int(r.race_kod)), np.nan)
                    for r in k.itertuples()]
    rng = np.random.default_rng(TOHUM)

    def ga(df):
        d = df["tuttu"].astype(float) - df["kamu_tuttu"].astype(float)
        df = df.assign(d=d, o=list(zip(df["tarih"], df["pist"], df["seq"])))
        gr = [g["d"].to_numpy() for _, g in df.groupby("o")]
        bs = np.array([100 * np.concatenate([gr[j] for j in rng.choice(len(gr), len(gr))]).mean()
                       for _ in range(TEKRAR)])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        return (f"n={len(df):5d}  biz %{100*df.tuttu.mean():5.1f}  kamu %{100*df.kamu_tuttu.mean():5.1f}"
                f"  delta={100*d.mean():+6.2f} GA[{lo:+6.2f},{hi:+6.2f}]")

    k["aile"] = k["config"].map(lambda c: "bot1" if "bot1" in c else "bot2")
    for aile, gg in k.groupby("aile"):
        print("\n== aile", aile)
        for ay, g in gg.groupby("ayak"):
            print(f"  ayak {int(ay)}  ort dk_kala {g.dk_kala.mean():6.0f}  ", ga(g))


if __name__ == "__main__":
    main()
