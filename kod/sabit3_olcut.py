# -*- coding: utf-8 -*-
"""
sabit3_olcut.py - BEKLEYENLER #27 / K169: SABIT-3 kolunun ON-KAYITLI olcutu. SALT-OKUNUR.

Olcut 9 Eyl 2026'da (K160) sonuc gorulmeden yazildi; bu betik onu HARFIYEN uygular:
  esleri: bot1_sabit3<->bot1_900 | bot2_sabit3<->acgozlu900 | bot2_sabit3_15<->acgozlu900_15
  eslesmis olaylar (ayni tarih/pist/seq), tamamlanmis kuponlar.
  DOGRULANDI ancak IKISI BIRDEN: (a) 6/6 sayisi esleniginden YUKSEK, VE
                                 (b) esli ROI farkinin %95 GA'si tamamen sifirin USTUNDE.
  Olay-bootstrap 10.000 tekrar, tohum 20260909. Dayaniklilik (tani, kapi degil): en buyuk
  tek odeme cikarilinca fark.
Bedel = prod(nat) x pist birim fiyati (rapor_ortak.birim_fiyat); odul = resmi temettu
(pist_analiz.yukle). K171'de uc tur emekli edildi; sicilleri dondugu icin sonuc artik sabittir.

KULLANIM:  python kod/sabit3_olcut.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
import pist_analiz as P                                            # noqa: E402
import rapor_ortak as ro                                           # noqa: E402

CIFT = [("bot1_sabit3", "bot1_900"), ("bot2_sabit3", "acgozlu900"),
        ("bot2_sabit3_15", "acgozlu900_15")]
TEKRAR = 10000
TOHUM = 20260909


def main():
    _, _, tem, _ = P.yukle()
    k = pd.read_csv(KOK / "veri" / "altili_kupon.csv", low_memory=False)
    for c in ("nat", "tuttu", "seq"):
        k[c] = pd.to_numeric(k[c], errors="coerce")
    kup = {}
    for (t, p, s, c), g in k.groupby(["tarih", "pist", "seq", "config"]):
        if len(g) != 6 or g["tuttu"].isna().any() or g["sonuclandi"].isna().any():
            continue
        bedel = float(np.prod(g["nat"])) * ro.birim_fiyat(p)
        tam = int(g["tuttu"].sum()) == 6
        odul = tem.get((t, p, int(s)), np.nan) if tam else 0.0
        kup[(t, p, int(s), c)] = (bedel, odul, tam)
    rng = np.random.default_rng(TOHUM)

    def roi(X):
        return (X[:, 1].sum() - X[:, 0].sum()) / X[:, 0].sum() * 100

    print("=" * 100)
    print("BEKLEYENLER #27 - SABIT-3 ON-KAYITLI OLCUTU (K160 metni, harfiyen)")
    print("=" * 100)
    for a, b in CIFT:
        ev = sorted({(t, p, s) for (t, p, s, c) in kup if c == a}
                    & {(t, p, s) for (t, p, s, c) in kup if c == b})
        A = np.array([kup[e + (a,)] for e in ev], dtype=float)
        B = np.array([kup[e + (b,)] for e in ev], dtype=float)
        eksik = int(np.isnan(A[:, 1]).sum() + np.isnan(B[:, 1]).sum())
        A[:, 1] = np.nan_to_num(A[:, 1])
        B[:, 1] = np.nan_to_num(B[:, 1])
        fark = roi(A) - roi(B)
        idx = rng.integers(0, len(ev), size=(TEKRAR, len(ev)))
        bs = np.array([roi(A[i]) - roi(B[i]) for i in idx])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        ta, tb = int(A[:, 2].sum()), int(B[:, 2].sum())
        j = int(np.argmax(np.maximum(A[:, 1], B[:, 1])))
        m = np.ones(len(ev), bool)
        m[j] = False
        print(f"\n== {a}  vs  {b}   (eslesmis olay {len(ev)}, temettu eksik {eksik})")
        print(f"   6/6      : {a} {ta}  |  {b} {tb}   -> (a) {'SAGLANDI' if ta > tb else 'saglanmadi'}")
        print(f"   bedel    : {A[:,0].sum():,.0f}  |  {B[:,0].sum():,.0f}")
        print(f"   odul     : {A[:,1].sum():,.0f}  |  {B[:,1].sum():,.0f}")
        print(f"   ROI      : {roi(A):+.1f}%  |  {roi(B):+.1f}%")
        print(f"   ROI farki: {fark:+.1f} puan  %95 GA [{lo:+.1f}, {hi:+.1f}]  -> (b) "
              f"{'SAGLANDI' if lo > 0 else 'saglanmadi'}")
        print(f"   HUKUM    : {'DOGRULANDI' if (ta > tb and lo > 0) else 'DUSTU -> kol KAPANIR'}")
        print(f"   dayaniklilik (en buyuk tek odeme {max(A[j,1],B[j,1]):,.0f} TL, {ev[j]} "
              f"cikarilinca): fark {roi(A[m]) - roi(B[m]):+.1f} puan")


if __name__ == "__main__":
    main()
