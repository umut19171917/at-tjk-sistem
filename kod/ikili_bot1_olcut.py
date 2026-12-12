# -*- coding: utf-8 -*-
"""
ikili_bot1_olcut.py - BEKLEYENLER #24 / K175: IKILI'de bot1, kalabaligin favori ikilisini geciyor mu?
SALT-OKUNUR (hicbir dosyaya yazmaz).

=====================================================================================
BU DOSYA 13 ARALIK 2026'DA, SONUC GORULMEDEN YAZILDI VE GIT'E MUHURLENDI (K175).
Olcut metni BEKLEYENLER #24'te; bu betik onu birebir uygular.
=====================================================================================
OLAY    : 2024-01-01 .. 2026-12-12, IKILI'nin odendigi her kosu (veri/ham/sonuclar,
          "IKILI(a/b): x TL"). Disari: ADANA, ELAZIG, DIYARBAKIR, SANLIURFA.
KOLLAR  : her kosuda TEK kombinasyon, 1,00 TL (IKILI birimi 2021-26 sabit, K125)
          B1 = bot1 en yuksek iki at (altili_olasilik_bot1.csv; bot1 egitimi <=2023 -> 2024+ OOS)
          K  = kapanis ganyan orani en dusuk iki at (katilim.csv ganyan_kapanis)
          M  = bot2 en yuksek iki at (YALNIZ BETIMLEME)
          Esitlikte kucuk `no` once. Kosmaz atlar disarida.
GETIRI  : secilen iki at = gercek ilk iki ise o kosunun IKILI temettusu, degilse 0.
OLCU    : fark = ort. getiri(B1) - ort. getiri(K), puan.  [BIRINCIL]
ISTATIST: kosu bootstrap, 10.000, tohum 20261213, %95 cift yanli.
HUKUM   : DOGRULANDI : alt(GA) > 0 VE en buyuk 3 odeme (iki kolun kosu basi buyugu) cikinca fark > 0
          DUSTU      : aksi -> kol kapanir; alt-grup taramasi YASAK
          BAKILAMAZ  : B1 ile K'nin farkli ikili sectigi kosu < 6
KALITE  : temettu kaydindaki kombinasyon sonuctaki ilk iki atla birebir eslesmeyen olay
          (beraberlik, ekuri, bicim) disarida; dogrulanan / tum IKILI olayi < %90 -> GECERSIZ.
MODEL KAPSAMI (betimleme): kalite gecen olaylardan bot1 + kapanis orani tum kosanlarda dolu olanlar.
KIRLILIK: olcutu yazan taraf K127/K170 (CIFTE bot1 dustu) ve K174'u gordu; IKILI'de bot1-kamu
          kiyasina bakilmadi. Onceden yazilan beklenti: DUSTU.
--sinama: olay sayisi, kalite, kapsam; GETIRI HESAPLANMAZ.
=====================================================================================
KULLANIM:  python kod/ikili_bot1_olcut.py | --sinama
ON SART :  veri/altili_olasilik_bot1.csv taze olmali (python kod/altili_bot1_test.py --yenile).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
SONUC = KOK / "veri" / "ham" / "sonuclar"
BAS, SON = "2024-01-01", "2026-12-12"
EXCL = {"ADANA", "ELAZIG", "DIYARBAKIR", "SANLIURFA"}
KALITE_ESIK = 0.90
ASGARI_UYUMSUZ = 6
TEKRAR = 10000
TOHUM = 20261213
DESEN = re.compile(r"([^()]+?)\(([^)]*)\):\s*([\d.,]+)\s*TL", re.UNICODE)


def nrm(a):
    return " ".join(re.sub(r"^\s*\d+\.\s*", "", a).strip().split())


def tl(s):
    try:
        return float(s.replace(".", "").replace(",", "."))
    except ValueError:
        return None


def ilk2(df, kolon, artan):
    s = df.sort_values([kolon, "no"], ascending=[artan, True])
    return frozenset(s["no"].head(2).astype(int))


def hazirla():
    d = pd.read_csv(KOK / "veri" / "katilim.csv", low_memory=False,
                    usecols=["race_kod", "tarih", "sehir", "no", "sonuc", "ganyan_kapanis", "kosmaz"])
    d["dt"] = pd.to_datetime(d["tarih"], format="%d/%m/%Y", errors="coerce")
    d = d[(d["dt"] >= BAS) & (d["dt"] <= SON)].copy()
    d = d[~d["kosmaz"].fillna(False).astype(bool)]
    for c in ("race_kod", "no", "sonuc", "ganyan_kapanis"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["race_kod", "no"])
    kos = {int(rk): g for rk, g in d.groupby("race_kod")}

    o = pd.read_csv(KOK / "veri" / "altili_olasilik_bot1.csv", low_memory=False,
                    usecols=["race_kod", "no", "bot1", "bot2"])
    for c in ("race_kod", "no", "bot1", "bot2"):
        o[c] = pd.to_numeric(o[c], errors="coerce")
    mod = {int(rk): g.dropna() for rk, g in o.groupby("race_kod")}

    sayac = Counter()
    olay = []
    bas_d, son_d = BAS.replace("-", ""), SON.replace("-", "")
    for f in sorted(SONUC.glob("*.json")):
        if not (bas_d <= f.name[:8] <= son_d):
            continue
        try:
            js = json.loads(f.read_text(encoding="utf-8"))
        except Exception:                                        # noqa: BLE001
            continue
        for k in js.get("kosular") or []:
            for ad, kombo, para in DESEN.findall(k.get("emiParasalNeticeler_tr") or ""):
                if nrm(ad) != "İKİLİ":
                    continue
                try:
                    rk = int(k.get("KOD"))
                except (TypeError, ValueError):
                    sayac["kod yok"] += 1
                    continue
                g = kos.get(rk)
                if g is not None and str(g["sehir"].iloc[0]).upper() in EXCL:
                    continue
                sayac["tum IKILI olayi"] += 1
                tem = tl(para)
                pc = kombo.split("/")
                if tem is None or len(pc) != 2 or any("," in x for x in pc):
                    sayac["x bicim/ekuri/beraberlik"] += 1
                    continue
                try:
                    kom = frozenset(int(x) for x in pc)
                except ValueError:
                    sayac["x bicim/ekuri/beraberlik"] += 1
                    continue
                if g is None:
                    sayac["x katilim'da yok"] += 1
                    continue
                b1, b2 = g[g["sonuc"] == 1], g[g["sonuc"] == 2]
                if len(b1) != 1 or len(b2) != 1 or frozenset([int(b1["no"].iloc[0]), int(b2["no"].iloc[0])]) != kom:
                    sayac["x kombo sonucla eslesmedi"] += 1
                    continue
                sayac["dogrulanan"] += 1
                m = mod.get(rk)
                kosan = set(g["no"].astype(int))
                if m is None or set(m["no"].astype(int)) < kosan or len(kosan) < 3:
                    sayac["- model kapsami disi"] += 1
                    continue
                if not (g["ganyan_kapanis"] > 1).all():
                    sayac["- kapanis orani eksik"] += 1
                    continue
                m = m[m["no"].isin(kosan)]
                olay.append({
                    "rk": rk, "tem": tem, "kazanan": kom,
                    "B1": ilk2(m, "bot1", False), "M": ilk2(m, "bot2", False),
                    "K": ilk2(g, "ganyan_kapanis", True),
                })
    return olay, sayac


def main(argv):
    olay, sayac = hazirla()
    tum = sayac["tum IKILI olayi"]
    kalite = sayac["dogrulanan"] / tum if tum else 0.0
    print("=" * 100)
    print(f"BEKLEYENLER #24 / K175 - IKILI: bot1 vs kalabalik   ({BAS} .. {SON})")
    print("=" * 100)
    for k in sorted(sayac):
        print(f"  {k:28s}: {sayac[k]:,}")
    print(f"  kalite (dogrulanan / tum)  : %{100*kalite:.1f}  (kapi %{100*KALITE_ESIK:.0f})")
    print(f"  ANALIZ OLAYI (model kapsami): {len(olay):,}")
    if "--sinama" in argv:
        print("  SINAMA - GETIRI HESAPLANMAZ")
        return 0
    if kalite < KALITE_ESIK:
        print("  HUKUM: GECERSIZ (kalite kapisi)")
        return 0
    get = {c: np.array([e["tem"] if e[c] == e["kazanan"] else 0.0 for e in olay]) for c in ("B1", "K", "M")}
    uyumsuz = sum(1 for e in olay if e["B1"] != e["K"])
    fark = get["B1"] - get["K"]
    rng = np.random.default_rng(TOHUM)
    bs = fark[rng.integers(0, len(fark), size=(TEKRAR, len(fark)))].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    top3 = np.argsort(-np.maximum(get["B1"], get["K"]))[:3]
    msk = np.ones(len(fark), bool)
    msk[top3] = False
    f3 = 100 * fark[msk].mean()
    print("-" * 100)
    for c, ad in (("B1", "B1 bot1"), ("K", "K  kalabalik (kapanis)"), ("M", "M  bot2 (betimleme)")):
        v = get[c]
        print(f"  {ad:26s}: isabet {int((v>0).sum()):5,} (%{100*(v>0).mean():5.2f})  ROI {100*v.mean()-100:+6.1f}%")
    print(f"  farkli ikili secilen kosu (B1 != K): {uyumsuz:,}  (asgari {ASGARI_UYUMSUZ})")
    print(f"  FARK (B1 - K)  : {100*fark.mean():+7.2f} puan   %95 GA [{100*lo:+7.2f}, {100*hi:+7.2f}]")
    print(f"  en buyuk 3 odeme cikinca: {f3:+7.2f} puan")
    if uyumsuz < ASGARI_UYUMSUZ:
        h = "BAKILAMAZ"
    elif lo > 0 and f3 > 0:
        h = "DOGRULANDI -> SIRALI IKILI ayri on-kayitla acilir (oynamak DEGIL)"
    else:
        h = "DUSTU -> kol KAPANIR"
    print("\n  HUKUM: " + h)
    mk = get["M"] - get["K"]
    bm = mk[rng.integers(0, len(mk), size=(TEKRAR, len(mk)))].mean(axis=1)
    l2, h2 = np.percentile(bm, [2.5, 97.5])
    print(f"  BETIMLEME: M - K = {100*mk.mean():+.2f} [{100*l2:+.2f}, {100*h2:+.2f}]; "
          f"M != K kosu {sum(1 for e in olay if e['M'] != e['K']):,}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
