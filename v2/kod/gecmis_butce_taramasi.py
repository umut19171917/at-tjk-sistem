# -*- coding: utf-8 -*-
"""
gecmis_butce_taramasi.py — Rasyonel (acgozlu) v2 kuponunu 900..6000 kombo (~1.125..7.500 TL)
merdiveninde @30 dk ve @15 dk canli olaylarinda test eder. SALT-OKUNUR.
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

V2_KOK = Path(__file__).resolve().parent.parent
V1_KOK = V2_KOK.parent
sys.path.insert(0, str(V2_KOK / "kod"))

import veri_altili as va    # noqa: E402
import model_altili as ma   # noqa: E402
import kupon_altili as ka   # noqa: E402

EPS = 1e-12
KOMBOLAR = [900, 1800, 3000, 4500, 6000]


def _max_dd(bed, od):
    bakiye, zirve, mdd = 0.0, 0.0, 0.0
    for b, o in zip(bed, od):
        bakiye += (o - b)
        if bakiye > zirve:
            zirve = bakiye
        if zirve - bakiye > mdd:
            mdd = zirve - bakiye
    return mdd


def main():
    t0 = time.time()
    arsiv = va.arsiv_oku()
    ob = ma.onbellek_yukle(arsiv_df=arsiv, max_yas_gun=30)

    d_raw = ma._hazirla_df(arsiv)
    d_feat = ma.ozellik_kur(d_raw, ob["tablolar"])
    f_list = []
    for irk in ("Ingiliz", "Arap"):
        f_i = ma.kapsama_indir_ve_z(d_feat, irk)
        f_i = f_i[f_i["dt"].dt.year >= 2026].copy()
        if f_i.empty:
            continue
        m = ob["modeller"][irk]
        st, sz, _ = ma.race_struct(f_i)
        f_i["zengin_bot1"] = ma.seg_softmax(f_i[ma.ZENGIN_FEAT].to_numpy(float) @ m["beta_z"], st, sz)
        f_list.append(f_i)
    f26 = pd.concat(f_list, ignore_index=True)
    f26_rk = {int(rk): g.sort_values("no") for rk, g in f26.groupby("race_kod", sort=False)}

    with open(V2_KOK / "veri" / "faz0_ham_cache.pkl", "rb") as fh:
        tmap = pickle.load(fh)["temettu_map"]

    v1_tem = pd.read_csv(V1_KOK / "veri" / "altili_temettu.csv", low_memory=False)
    v1_tem["tem_n"] = pd.to_numeric(v1_tem["temettu"], errors="coerce")
    tem_map = {(str(r["tarih"]), str(r["pist"]), int(r["seq"])): float(r["tem_n"])
               for _, r in v1_tem.dropna(subset=["tem_n"]).iterrows()}

    ani = pd.read_csv(V1_KOK / "veri" / "altili_kupon_ani.csv", low_memory=False)
    for c in ("seq", "dk_grup", "ayak", "race_kod", "no", "oran", "dk_kala"):
        ani[c] = pd.to_numeric(ani[c], errors="coerce")

    olog = pd.read_csv(V1_KOK / "veri" / "altili_oran_log.csv", low_memory=False)
    olog["race_kod"] = pd.to_numeric(olog["race_kod"], errors="coerce")
    olog["no"] = pd.to_numeric(olog["no"], errors="coerce")
    olog["agf1"] = pd.to_numeric(olog["agf1"], errors="coerce")
    agf_olog = olog.dropna(subset=["agf1"]).groupby(["race_kod", "no"])["agf1"].first().to_dict()

    def kos_zemin(dk_g):
        ani_sub = ani[ani["dk_grup"] == dk_g]
        olaylar = []
        for (trh, pst, seq), pen in sorted(ani_sub.groupby(["tarih", "pist", "seq"])):
            tem_tl = tem_map.get((str(trh), str(pst), int(seq)))
            if not tem_tl or tem_tl <= 0 or pen["ayak"].nunique() != 6:
                continue
            birim = va.birim_fiyat(pst)
            puan_listeleri, kaz_kum, ok = [], [], True
            for a in range(1, 7):
                sr = pen[pen["ayak"] == a].sort_values("no")
                if sr.empty or sr["race_kod"].isna().any():
                    ok = False; break
                rk = int(sr["race_kod"].iloc[0])
                tm = tmap.get(rk, {})
                kaz = tm.get("kaz", set())
                g_f = f26_rk.get(rk)
                if not kaz or g_f is None or g_f["zengin_bot1"].isna().any():
                    ok = False; break
                ek_grp = tm.get("ekuri", [])
                kaz_gen = set(kaz)
                for gr in ek_grp:
                    if kaz & gr:
                        kaz_gen |= gr
                kaz_kum.append(kaz_gen)

                irk = str(g_f["irk"].iloc[0])
                m = ob["modeller"][irk]
                zb_map = dict(zip(g_f["no"].astype(int), g_f["zengin_bot1"].astype(float)))
                ag_f_map = dict(zip(g_f["no"].astype(int), pd.to_numeric(g_f["agf1"], errors="coerce")))

                nos = sr["no"].to_numpy(int)
                oran = sr["oran"].to_numpy(float)
                dk_k = float(sr["dk_kala"].iloc[0]) if pd.notna(sr["dk_kala"].iloc[0]) else 90.0
                zb = np.array([zb_map.get(int(n), 1e-4) for n in nos], float)
                gst, gsz = np.array([0]), np.array([len(nos)])
                kamu_ok = np.isfinite(oran).all() and (oran > 1.0).all()
                pm = ma.devig(oran, gst, gsz) if kamu_ok else None

                ag = np.array([agf_olog.get((rk, int(n)), np.nan) for n in nos], float)
                if not np.isfinite(ag).all():
                    ag = np.array([ag_f_map.get(int(n), np.nan) for n in nos], float)
                agf_ok = np.isfinite(ag).all() and ag.sum() > 50
                pa = np.maximum(ag / ag.sum(), 1e-6) if agf_ok else None

                if dk_k <= 45 and kamu_ok and agf_ok:
                    ht = m["h_tam"]
                    sc = ht[0] * np.log(zb + EPS) + ht[1] * np.log(pm + EPS) + ht[2] * np.log(pa + EPS)
                elif agf_ok:
                    ha = m["h_agf"]
                    sc = ha[0] * np.log(zb + EPS) + ha[1] * np.log(pa + EPS)
                else:
                    hk = m["h_kamu"]
                    sc = hk[0] * np.log(zb + EPS) + hk[1] * np.log(pm + EPS)
                pv2 = ma.seg_softmax(sc, gst, gsz)
                lst = [(int(nos[i]), float(pv2[i]), 0.0, 0.0) for i in range(len(nos))]
                temiz = ka._ekuri_temizle_ayak(lst, ek_grp)
                puan_listeleri.append([(n, p) for n, p, _, _ in temiz])
            if ok:
                olaylar.append({"birim": birim, "tem": tem_tl, "kaz": kaz_kum, "puan": puan_listeleri})
        return olaylar

    md = [
        "# v2 Rasyonel Kupon — Bütçe Merdiveni Testi (900 .. 6.000 Kombo)",
        f"\n- **Tarih:** 17 Aralık 2026 · **Süre:** {time.time() - t0:.1f} sn",
    ]
    for dk_g, baslik in [(30, "@30 dk Canlı Evren"), (15, "@15 dk Canlı Evren")]:
        olaylar = kos_zemin(dk_g)
        md.append(f"\n## {baslik} (`n = {len(olaylar)}` Altılı)")
        md.append("| Tavan Kombo (~TL) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Maks. Nakit Erimesi |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---:|")
        for kmax in KOMBOLAR:
            bed_l, od_l, n6, n5 = [], [], 0, 0
            for o in olaylar:
                sec = ka.acgozlu_dagit(o["puan"], kmax)
                kombo = int(np.prod([len(s) for s in sec]))
                bed = kombo * o["birim"]
                tut_say = sum(1 for i in range(6) if (set(sec[i]) & o["kaz"][i]))
                od = o["tem"] if tut_say == 6 else 0.0
                if tut_say == 6:
                    n6 += 1
                elif tut_say == 5:
                    n5 += 1
                bed_l.append(bed); od_l.append(od)
            t_b, t_o = sum(bed_l), sum(od_l)
            roi = (t_o / t_b - 1.0) * 100.0
            mdd = _max_dd(bed_l, od_l)
            md.append(
                f"| **{kmax:,}** (~{kmax*1.25:,.0f} TL) | {n6} ({n6/len(olaylar)*100:.1f}%) | {n5} | "
                f"{t_b:,.0f} TL | {t_o:,.0f} TL | **{t_o-t_b:+,.0f} TL** | **{roi:+.1f}%** | {mdd:,.0f} TL |"
            )

    out_path = V2_KOK / "GECMIS_BUTCE_TARAMASI.md"
    out_path.write_text("\n".join(md), encoding="utf-8")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
