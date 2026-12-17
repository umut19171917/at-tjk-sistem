# -*- coding: utf-8 -*-
"""
gecmis_sabit_genislik.py — v2 vs v1 vs Saf AGF vs Saf Kamu sabit genislikli (k=3, 4, 5) gecmis testi.
SALT-OKUNUR: v1 dosyalarina dokunmaz. Sonucu v2/GECMIS_SABIT_GENISLIK.md dosyasina yazar.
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
CETVELLER = ["v1_bot1", "v1_bot2", "v2", "saf_agf", "saf_kamu"]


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
    for c in ("seq", "dk_grup", "ayak", "race_kod", "no", "bot1", "bot2", "kamu", "oran", "dk_kala"):
        ani[c] = pd.to_numeric(ani[c], errors="coerce")

    olog = pd.read_csv(V1_KOK / "veri" / "altili_oran_log.csv", low_memory=False)
    olog["race_kod"] = pd.to_numeric(olog["race_kod"], errors="coerce")
    olog["no"] = pd.to_numeric(olog["no"], errors="coerce")
    olog["agf1"] = pd.to_numeric(olog["agf1"], errors="coerce")
    agf_olog = olog.dropna(subset=["agf1"]).groupby(["race_kod", "no"])["agf1"].first().to_dict()

    def kos_zemin(dk_grup_val):
        ani_sub = ani[ani["dk_grup"] == dk_grup_val]
        olaylar = []
        for (trh, pst, seq), pen in sorted(ani_sub.groupby(["tarih", "pist", "seq"])):
            tem_tl = tem_map.get((str(trh), str(pst), int(seq)))
            if not tem_tl or tem_tl <= 0 or pen["ayak"].nunique() != 6:
                continue
            birim = va.birim_fiyat(pst)
            ayak_puan = {c: [] for c in CETVELLER}
            kaz_kum, ok = [], True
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
                pm = ma.devig(oran, gst, gsz) if kamu_ok else sr["kamu"].to_numpy(float)

                ag = np.array([agf_olog.get((rk, int(n)), np.nan) for n in nos], float)
                if not np.isfinite(ag).all():
                    ag = np.array([ag_f_map.get(int(n), np.nan) for n in nos], float)
                agf_ok = np.isfinite(ag).all() and ag.sum() > 50
                pa = np.maximum(ag / ag.sum(), 1e-6) if agf_ok else pm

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

                # Ekuri temizleme her cetvel icin kendi puanina gore
                def _temiz(p_arr):
                    lst = [(int(nos[i]), float(p_arr[i]), 0.0, 0.0) for i in range(len(nos))]
                    t = ka._ekuri_temizle_ayak(lst, ek_grp)
                    return [n for n, _, _, _ in sorted(t, key=lambda x: -x[1])]

                ayak_puan["v1_bot1"].append(_temiz(sr["bot1"].to_numpy(float)))
                ayak_puan["v1_bot2"].append(_temiz(sr["bot2"].to_numpy(float)))
                ayak_puan["v2"].append(_temiz(pv2))
                ayak_puan["saf_agf"].append(_temiz(pa))
                ayak_puan["saf_kamu"].append(_temiz(pm))

            if ok:
                olaylar.append({"birim": birim, "tem": tem_tl, "kaz": kaz_kum, "siralar": ayak_puan})
        return olaylar

    md = [
        "# v2 vs v1 vs Saf AGF vs Saf Kamu — Sabit Genişlik (k = 3, 4, 5) Testi",
        f"\n- **Tarih:** 16 Aralık 2026 · **Süre:** {time.time() - t0:.1f} sn · **Eküri kuralı:** Dahil (her cetvel kendi puanına göre tekilleştirir)",
    ]
    for dk_g, baslik in [(30, "@30 dk Canlı Evren"), (15, "@15 dk Canlı Evren")]:
        olaylar = kos_zemin(dk_g)
        md.append(f"\n## {baslik} (`n = {len(olaylar)}` Altılı · `{len(olaylar)*6}` Ayak)")
        md.append("| Genişlik | Cetvel | Ayak İsabeti | 6/6 İsabet | Toplam Bedel | Toplam Ödül | Net Kâr/Zarar | ROI % |")
        md.append("|---|---|---:|---:|---:|---:|---:|---:|")
        for k_val in (3, 4, 5):
            for c in CETVELLER:
                ayak_tut, ayak_top, n6, bed, od = 0, 0, 0, 0.0, 0.0
                for o in olaylar:
                    sec = [set(o["siralar"][c][i][:k_val]) for i in range(6)]
                    kombo = int(np.prod([len(s) for s in sec]))
                    bed += kombo * o["birim"]
                    tut_say = sum(1 for i in range(6) if (sec[i] & o["kaz"][i]))
                    ayak_tut += tut_say
                    ayak_top += 6
                    if tut_say == 6:
                        n6 += 1
                        od += o["tem"]
                roi = (od / bed - 1.0) * 100.0 if bed > 0 else 0.0
                md.append(
                    f"| sabit-{k_val} | **{c}** | **{ayak_tut/ayak_top*100:.2f}%** ({ayak_tut}/{ayak_top}) | "
                    f"{n6} ({n6/len(olaylar)*100:.1f}%) | {bed:,.0f} TL | {od:,.0f} TL | {od-bed:+,.0f} TL | **{roi:+.1f}%** |"
                )

    out_path = V2_KOK / "GECMIS_SABIT_GENISLIK.md"
    out_path.write_text("\n".join(md), encoding="utf-8")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
