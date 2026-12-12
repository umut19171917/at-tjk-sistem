# -*- coding: utf-8 -*-
"""
kapanis_kiyas.py - BEKLEYENLER #30 / K173: S1-a avantaji KAPANIS piyasasina karsi da suruyor mu?
SALT-OKUNUR (hicbir dosyaya yazmaz).

=====================================================================================
BU DOSYA 12 ARALIK 2026'DA, SONUC GORULMEDEN YAZILDI VE GIT'E MUHURLENDI (K173).
Olcut metni BEKLEYENLER #30'da; bu betik onu birebir uygular.
=====================================================================================
BIRIM   : kupon ayagi. HAVUZ: acgozlu900, acgozlu900_15, bot1_900, acgozlu_v2 (sabit).
CETVEL  : ayni ayakta sistemin yazdigi at sayisi n kadar:
          BIZ      = sistemin secimi
          ANI      = kupon-ani kamu olasiligi ilk n (altili_kupon_ani.csv, config'in dk grubu)
          KAPANIS  = kapanis orani (defter.csv ganyan_kapanis) en dusuk n
                     (de-vig orantili oldugu icin olasilik sirasi = oran sirasi)
          Esitlikte kucuk `no` once. Kazanan UC cetvelde de ayni: `kazanan` secimde mi
          (ekuri genisletmesi YOK; K167'de ekuri etkisi sifirdi).
OLCU    : kap_fark = BIZ - KAPANIS (puan)  [BIRINCIL]
          ani_fark = BIZ - ANI ;  daralma = ani_fark - kap_fark
ISTATIST: olay (tarih,pist,seq) bootstrap, 10.000, tohum 20261212, %95 cift yanli;
          daralma her ornekte iki farkla birlikte hesaplanir.
HUKUM   : SURUYOR  : alt(kap_fark) > 0                      -> para sorusu ayri on-kayitla acilir
          KAYBOLDU : alt(kap_fark) <= 0 VE alt(daralma) > 0 -> kol kapanir
          BELIRSIZ : digerleri                               -> hukum yok, ileri veri beklenir
KAPI    : olculebilir ayak / tum ayak >= %80, yoksa GECERSIZ. Olculebilir = ANI ve KAPANIS
          cetvelleri kurulabildi (kupon-ani kaydi var VE defter'de en az n atin kapanis orani var).
ASAMALAR: --asama gecmis : 2026-07-20 .. 2026-12-12  (birincil hukum)
          --asama ileri  : 2026-12-13 ..   ; en az 200 olay dolmadan CALISMAYI REDDEDER (cikis 2)
          Iki asama ayni yondeyse hukum kesinlesir; ayrisirlarsa ILERI kazanir.
BETIMLEME (hukum uretmez): bot1/bot2 aile kirilimi; yaris-ani (defter `kamu`, ~5 dk kala) farki.
KIRLILIK: olcutu yazan taraf S1-b'yi ve K167-c ayak dokumunu gordu. Onceden yazilan beklenti:
          KAYBOLDU. Bu yuzden SURUYOR dali tek kosula baglandi (kasten kolay).
--sinama: yalniz kapsam ve ANI cetvelinin pist_analiz.kamu_kiyas ile uyumunu basar;
          KAPANIS olcusunu HESAPLAMAZ (muhurden once kod sinamasi icin).
=====================================================================================
KULLANIM:  python kod/kapanis_kiyas.py --asama gecmis | --asama ileri | --sinama
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
HAVUZ = {"acgozlu900": 30, "acgozlu900_15": 15, "bot1_900": 30, "acgozlu_v2": 30}
BOT1 = {"bot1_900"}
ASAMA = {"gecmis": ("2026-07-20", "2026-12-12"), "ileri": ("2026-12-13", "2099-12-31")}
ILERI_ASGARI = 200
KAPSAM_ESIK = 0.80
TEKRAR = 10000
TOHUM = 20261212


def ilk_n(df, kolon, n, artan):
    """kolon'a gore ilk n atin no kumesi; esitlikte kucuk no once."""
    s = df.sort_values([kolon, "no"], ascending=[artan, True])
    return set(s["no"].head(n).astype(int))


def hazirla(bas, son):
    k = pd.read_csv(KOK / "veri" / "altili_kupon.csv", low_memory=False)
    k = k[k["sonuclandi"].notna() & k["tuttu"].notna() & k["config"].isin(HAVUZ)]
    k = k[(k["tarih"] >= bas) & (k["tarih"] <= son)].copy()
    for c in ("nat", "kazanan", "race_kod", "seq"):
        k[c] = pd.to_numeric(k[c], errors="coerce")
    k = k[k["nat"].notna() & k["nat"].gt(0) & k["kazanan"].notna()].copy()
    k["nat"] = k["nat"].astype(int)
    k["secim_set"] = k["secim"].astype(str).map(
        lambda s: {int(float(x)) for x in s.split(",") if x.strip()})
    k["biz"] = [1.0 if int(z) in s else 0.0 for z, s in zip(k["kazanan"], k["secim_set"])]

    a = pd.read_csv(KOK / "veri" / "altili_kupon_ani.csv", low_memory=False)
    if "dk_grup" not in a.columns:
        a["dk_grup"] = 30
    for c in ("kamu", "no", "race_kod", "dk_grup", "seq"):
        a[c] = pd.to_numeric(a[c], errors="coerce")
    a["dk_grup"] = a["dk_grup"].fillna(30)
    a = a.dropna(subset=["kamu", "no"])
    ani = {key: g for key, g in a.groupby(["tarih", "pist", "seq", "dk_grup", "race_kod"])}

    d = pd.read_csv(KOK / "veri" / "defter.csv", low_memory=False,
                    usecols=["race_kod", "no", "kamu", "ganyan_kapanis"])
    for c in ("race_kod", "no", "kamu", "ganyan_kapanis"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    kap = {int(rk): g.dropna(subset=["ganyan_kapanis"]).query("ganyan_kapanis > 1")
           for rk, g in d.groupby("race_kod")}
    yar = {int(rk): g.dropna(subset=["kamu"]) for rk, g in d.groupby("race_kod")}

    sat = []
    for r in k.itertuples():
        n, z = int(r.nat), int(r.kazanan)
        ga = ani.get((r.tarih, r.pist, int(r.seq), float(HAVUZ[r.config]), int(r.race_kod)))
        gk = kap.get(int(r.race_kod))
        gy = yar.get(int(r.race_kod))
        a_ok = ga is not None and len(ga) > 0
        k_ok = gk is not None and len(gk) >= n
        y_ok = gy is not None and len(gy) >= n
        sat.append({
            "tarih": r.tarih, "pist": r.pist, "seq": int(r.seq), "config": r.config,
            "biz": r.biz, "olculebilir": a_ok and k_ok,
            "ani": (1.0 if z in ilk_n(ga, "kamu", n, False) else 0.0) if a_ok else np.nan,
            "kapanis": (1.0 if z in ilk_n(gk, "ganyan_kapanis", n, True) else 0.0) if k_ok else np.nan,
            "yaris": (1.0 if z in ilk_n(gy, "kamu", n, False) else 0.0) if y_ok else np.nan,
        })
    # K174: veri yokken (ileri asamanin ilk gunleri) bos tablo kolonsuz donuyordu -> groupby
    # cokuyordu. Kolonlar sabitlendi; OLCUYE ETKISI YOK (gecmis asama ciktisi birebir ayni).
    return pd.DataFrame(sat, columns=["tarih", "pist", "seq", "config", "biz", "olculebilir",
                                      "ani", "kapanis", "yaris"])


def boot(df, kolonlar, rng):
    """Olay bootstrap: her ornekte her kolon icin ortalama (puan)."""
    df = df.assign(o=list(zip(df["tarih"], df["pist"], df["seq"])))
    gr = [g[kolonlar].to_numpy(float) for _, g in df.groupby("o")]
    toplam = np.array([g.sum(axis=0) for g in gr])
    say = np.array([len(g) for g in gr])
    idx = rng.integers(0, len(gr), size=(TEKRAR, len(gr)))
    return 100 * toplam[idx].sum(axis=1) / say[idx].sum(axis=1)[:, None], len(gr)


def sinama():
    sys.path.insert(0, str(KOK / "kod"))
    import pist_analiz as P
    bas, son = ASAMA["gecmis"]
    t = hazirla(bas, son)
    print("SINAMA - KAPANIS OLCUSU HESAPLANMAZ")
    print(f"  ayak: {len(t):,} | olculebilir: %{100*t['olculebilir'].mean():.1f} "
          f"(kapi %{100*KAPSAM_ESIK:.0f}) | olay: {t.groupby(['tarih','pist','seq']).ngroups}")
    # ANI cetveli pist_analiz.kamu_kiyas ile ayni mi? (kazanan ham, ayni satirlar)
    k, a, _, _ = P.yukle()
    k = k[k["config"].isin(HAVUZ) & (k["tarih"] >= bas) & (k["tarih"] <= son)]
    k = P.kamu_kiyas(k, a)
    k = k[k["kamu_tuttu"].notna() & k["kazanan"].notna()]
    print(f"  pist_analiz ANI satir: {len(k):,} | bizim ANI dolu satir: {int(t['ani'].notna().sum()):,}")
    print(f"  pist_analiz ANI isabet %{100*k['kamu_tuttu'].mean():.3f} | bizim %{100*t['ani'].mean():.3f}")
    print(f"  BIZ isabet (ham kazanan) %{100*t['biz'].mean():.3f} | altili_kupon tuttu %{100*k['tuttu'].mean():.3f}")
    return 0


def main(argv):
    if "--sinama" in argv:
        return sinama()
    if "--asama" not in argv or argv[argv.index("--asama") + 1] not in ASAMA:
        print(__doc__)
        return 1
    asama = argv[argv.index("--asama") + 1]
    bas, son = ASAMA[asama]
    t = hazirla(bas, son)
    olay_say = t.groupby(["tarih", "pist", "seq"]).ngroups
    print("=" * 100)
    print(f"BEKLEYENLER #30 / K173 - KAPANIS KIYASI   asama: {asama.upper()}  ({bas} .. {t['tarih'].max()})")
    print("=" * 100)
    if asama == "ileri" and olay_say < ILERI_ASGARI:
        print(f"  ESIK DOLMADI: {olay_say} olay < {ILERI_ASGARI}. Erken bakmak on-kaydi bozar.")
        return 2
    kapsam = t["olculebilir"].mean()
    print(f"  ayak {len(t):,} | olay {olay_say} | olculebilir %{100*kapsam:.1f} (kapi %{100*KAPSAM_ESIK:.0f})")
    if kapsam < KAPSAM_ESIK:
        print("  HUKUM: GECERSIZ (kapsam kapisi)")
        return 0
    s = t[t["olculebilir"]].copy()
    s["kap_fark"] = s["biz"] - s["kapanis"]
    s["ani_fark"] = s["biz"] - s["ani"]
    s["daralma"] = s["ani_fark"] - s["kap_fark"]
    rng = np.random.default_rng(TOHUM)
    B, nolay = boot(s, ["kap_fark", "ani_fark", "daralma"], rng)
    lo, hi = np.percentile(B, [2.5, 97.5], axis=0)
    print(f"  analiz: {len(s):,} ayak, {nolay} olay")
    print(f"  isabet: BIZ %{100*s.biz.mean():.2f} | ANI %{100*s.ani.mean():.2f} | KAPANIS %{100*s.kapanis.mean():.2f}")
    for i, ad in enumerate(["kap_fark (BIRINCIL)", "ani_fark", "daralma"]):
        c = ["kap_fark", "ani_fark", "daralma"][i]
        print(f"  {ad:22s}: {100*s[c].mean():+7.3f} puan   %95 GA [{lo[i]:+7.3f}, {hi[i]:+7.3f}]")
    if lo[0] > 0:
        h = "SURUYOR -> hipotez (K167-d) CURUDU; para sorusu ayri on-kayitla acilir"
    elif lo[2] > 0:
        h = "KAYBOLDU -> hipotez (K167-d) DOGRULANDI; para sorusu acilmaz, kol kapanir"
    else:
        h = "BELIRSIZ -> hukum yok; ileri veri beklenir"
    print("\n  HUKUM: " + h)

    print("\n  BETIMLEME (hukum uretmez)")
    for aile, g in s.groupby(s["config"].isin(BOT1).map({True: "bot1", False: "bot2"})):
        Bg, ng = boot(g, ["kap_fark", "ani_fark"], rng)
        l2, h2 = np.percentile(Bg, [2.5, 97.5], axis=0)
        print(f"    aile {aile}: {len(g):,} ayak | kap_fark {100*g.kap_fark.mean():+6.2f} "
              f"[{l2[0]:+6.2f},{h2[0]:+6.2f}] | ani_fark {100*g.ani_fark.mean():+6.2f} [{l2[1]:+6.2f},{h2[1]:+6.2f}]")
    y = s[s["yaris"].notna()].assign(yar_fark=lambda x: x["biz"] - x["yaris"])
    By, _ = boot(y, ["yar_fark"], rng)
    l3, h3 = np.percentile(By[:, 0], [2.5, 97.5])
    print(f"    yaris-ani (defter kamu, ~5 dk) farki: {100*y.yar_fark.mean():+6.2f} [{l3:+6.2f},{h3:+6.2f}]  ({len(y):,} ayak)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
