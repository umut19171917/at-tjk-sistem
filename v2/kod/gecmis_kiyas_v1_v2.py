# -*- coding: utf-8 -*-
"""
gecmis_kiyas_v1_v2.py — Gercek uretim v2 kodunu (model_altili + kupon_altili + model_onbellek)
v1'in canlida kurdugu Altililar uzerinde (2026-07..12) birebir eslesmis olaylarda kafa kafaya yaristirir.
SALT-OKUNUR: v1 dosyalarina HIC dokunmaz. Yalniz v2/GECMIS_KIYAS_V1_V2.md yazar.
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


def _max_drawdown(bedel_arr, odul_arr):
    bakiye = 0.0
    zirve = 0.0
    max_dd = 0.0
    for b, o in zip(bedel_arr, odul_arr):
        bakiye += (o - b)
        if bakiye > zirve:
            zirve = bakiye
        dd = zirve - bakiye
        if dd > max_dd:
            max_dd = dd
    return max_dd


def _ozet_satir(ad, kayitlar):
    """kayitlar: list of (tarih, pist, seq, sinif, bedel, odul, max_tut)"""
    if not kayitlar:
        return {"ad": ad, "n": 0, "n6": 0, "n5": 0, "bedel": 0.0, "odul": 0.0,
                "net": 0.0, "roi": 0.0, "ort_odul": 0.0, "max_dd": 0.0, "top3": []}
    bed = [x[4] for x in kayitlar]
    od = [x[5] for x in kayitlar]
    n = len(kayitlar)
    n6 = sum(1 for x in kayitlar if x[6] == 6)
    n5 = sum(1 for x in kayitlar if x[6] == 5)
    t_bed = sum(bed)
    t_od = sum(od)
    roi = (t_od / t_bed - 1.0) * 100.0 if t_bed > 0 else 0.0
    kaz_oduller = [x[5] for x in kayitlar if x[5] > 0]
    ort_od = float(np.mean(kaz_oduller)) if kaz_oduller else 0.0
    dd = _max_drawdown(bed, od)
    top3 = sorted([(x[5], x[0], x[1], x[2]) for x in kayitlar if x[5] > 0], reverse=True)[:3]
    return {
        "ad": ad, "n": n, "n6": n6, "isabet_pct": n6 / n * 100.0, "n5": n5,
        "bedel": t_bed, "odul": t_od, "net": t_od - t_bed, "roi": roi,
        "ort_odul": ort_od, "max_dd": dd, "top3": top3,
    }


def _md_tablo(satirlar):
    L = [
        "| Sistem / Kol | Olay (n) | 6/6 (%) | 5/6 | Toplam Maliyet | Toplam Ödül | Net Kâr/Zarar | ROI % | Ort. İkramiye | Maks. Nakit Erimesi |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in satirlar:
        L.append(
            f"| {r['ad']} | {r['n']:,} | {r['n6']} ({r.get('isabet_pct', 0):.1f}%) | {r['n5']} | "
            f"{r['bedel']:,.1f} TL | {r['odul']:,.1f} TL | **{r['net']:+,.1f} TL** | "
            f"**{r['roi']:+.1f}%** | {r['ort_odul']:,.0f} TL | {r['max_dd']:,.0f} TL |"
        )
    return "\n".join(L)


def main():
    t0 = time.time()
    a_esik = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    ka.A_ESIK = a_esik
    print(f"Sinif A esigi: >= {a_esik} sahte-favori ayagi (veya devir)")
    print("[1/4] v2 model_onbellek (egitim <= 2024, harman = 2025) ve v2_arsiv yukleniyor...")
    arsiv = va.arsiv_oku()
    ob = ma.onbellek_yukle(arsiv_df=arsiv, max_yas_gun=30)

    # 2026 icin nokta-aninda zengin_bot1 hesapla (egitim <= 2024 kilidiyle, 0 sizinti)
    d_raw = ma._hazirla_df(arsiv)
    # Hiz icin 2025-2026 + ilgili gecmis ozellikleri tum arsivden kur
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
    print(f"    2026 nokta-aninda puanlanan kosu: {len(f26_rk):,}")

    print("[2/4] v1 canli verileri (altili_kupon, altili_kupon_ani, altili_oran_log, altili_temettu) okunuyor...")
    with open(V2_KOK / "veri" / "faz0_ham_cache.pkl", "rb") as fh:
        tmap = pickle.load(fh)["temettu_map"]

    v1_kup = pd.read_csv(V1_KOK / "veri" / "altili_kupon.csv", low_memory=False)
    v1_kup = v1_kup.sort_values("kayit_ts").drop_duplicates(["tarih", "pist", "seq", "config", "ayak"], keep="last")
    v1_kup["tuttu_n"] = pd.to_numeric(v1_kup["tuttu"], errors="coerce")
    v1_kup["nat_n"] = pd.to_numeric(v1_kup["nat"], errors="coerce")

    v1_tem = pd.read_csv(V1_KOK / "veri" / "altili_temettu.csv", low_memory=False)
    v1_tem["tem_n"] = pd.to_numeric(v1_tem["temettu"], errors="coerce")
    v1_tem["dev_n"] = pd.to_numeric(v1_tem["devir"], errors="coerce").fillna(0.0)
    tem_map = {(str(r["tarih"]), str(r["pist"]), int(r["seq"])): (float(r["tem_n"]), float(r["dev_n"]))
               for _, r in v1_tem.dropna(subset=["tem_n"]).iterrows()}

    # v1 gercek kupon sonuclari: (tarih, pist, seq, config) -> (bedel, odul, max_tut)
    v1_sonuc = {}
    for (trh, pst, seq, cfg), g in v1_kup.groupby(["tarih", "pist", "seq", "config"]):
        if len(g) != 6 or g["tuttu_n"].isna().any():
            continue
        tem_info = tem_map.get((str(trh), str(pst), int(seq)))
        if not tem_info or tem_info[0] <= 0:
            continue
        tut = int(g["tuttu_n"].sum())
        kombo = float(g["nat_n"].prod())
        bed = kombo * va.birim_fiyat(pst)
        od = tem_info[0] if tut == 6 else 0.0
        v1_sonuc[(str(trh), str(pst), int(seq), str(cfg))] = (bed, od, tut)

    ani = pd.read_csv(V1_KOK / "veri" / "altili_kupon_ani.csv", low_memory=False)
    for c in ("seq", "dk_grup", "ayak", "race_kod", "no", "oran", "dk_kala"):
        ani[c] = pd.to_numeric(ani[c], errors="coerce")

    olog = pd.read_csv(V1_KOK / "veri" / "altili_oran_log.csv", low_memory=False)
    olog["race_kod"] = pd.to_numeric(olog["race_kod"], errors="coerce")
    olog["no"] = pd.to_numeric(olog["no"], errors="coerce")
    olog["agf1"] = pd.to_numeric(olog["agf1"], errors="coerce")
    agf_olog = olog.dropna(subset=["agf1"]).groupby(["race_kod", "no"])["agf1"].first().to_dict()

    def degerlendir_zemin(dk_grup_val, v1_cfg_listesi):
        ani_sub = ani[ani["dk_grup"] == dk_grup_val]
        v1_kayit = {cfg: [] for cfg in v1_cfg_listesi}
        v2_kayit = {"rasyonel_cuzdan": [], "rasyonel_900": [], "yikim_hucum": []}
        sinif_say = {"A": 0, "B": 0, "C": 0}
        sinif_hucum = {"A": [], "B": [], "C": []}
        eslesen_olay = 0

        for (trh, pst, seq), pen in sorted(ani_sub.groupby(["tarih", "pist", "seq"])):
            key3 = (str(trh), str(pst), int(seq))
            tem_info = tem_map.get(key3)
            if not tem_info or tem_info[0] <= 0 or pen["ayak"].nunique() != 6:
                continue
            # v1'deki tum karsilastirilacak config'ler bu olayda tam sonuclanmis mi?
            if not all((*key3, c) in v1_sonuc for c in v1_cfg_listesi):
                continue

            tem_tl, dev_tl = tem_info
            birim = va.birim_fiyat(pst)

            ayak_ham, ek_list, kaz_kum, ok = [], [], [], True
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
                ek_list.append(ek_grp)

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
                elif kamu_ok:
                    hk = m["h_kamu"]
                    sc = hk[0] * np.log(zb + EPS) + hk[1] * np.log(pm + EPS)
                else:
                    sc = np.log(zb + EPS)

                pv2 = ma.seg_softmax(sc, gst, gsz)
                pa_use = pa if pa is not None else (pm if pm is not None else pv2)
                ayak_ham.append([(int(nos[i]), float(pv2[i]), float(pa_use[i]), float(zb[i])) for i in range(len(nos))])

            if not ok:
                continue

            eslesen_olay += 1
            for cfg in v1_cfg_listesi:
                b, o, t = v1_sonuc[(*key3, cfg)]
                v1_kayit[cfg].append((trh, pst, int(seq), "-", b, o, t))

            sinif, _, kuponlar = ka.kuponlari_kur(ayak_ham, ek_list, birim_tl=birim, devir_tl=dev_tl)
            sinif_say[sinif] += 1

            # Kol bazinda birlestir (parcaliysa tum parcalarin maliyeti ve tutan parca odulu)
            kol_grup = {}
            for kp in kuponlar:
                kol_grup.setdefault(kp["kol"], []).append(kp)
            for kol_ad, p_list in kol_grup.items():
                top_bed = sum(kp["bedel_tl"] for kp in p_list)
                top_od = 0.0
                max_tut = 0
                for kp in p_list:
                    tut_say = sum(1 for ai in range(6) if (set(kp["secimler"][ai]) & kaz_kum[ai]))
                    if tut_say > max_tut:
                        max_tut = tut_say
                    if tut_say == 6:
                        top_od += tem_tl
                rec = (trh, pst, int(seq), sinif, top_bed, top_od, max_tut)
                v2_kayit[kol_ad].append(rec)
                if kol_ad == "yikim_hucum":
                    sinif_hucum[sinif].append(rec)

        tablo = ([_ozet_satir(f"v1 {c}", v1_kayit[c]) for c in v1_cfg_listesi]
                 + [_ozet_satir(f"v2 {k}", v2_kayit[k]) for k in ("rasyonel_cuzdan", "rasyonel_900", "yikim_hucum")])
        sinif_tablo = [_ozet_satir(f"v2 yikim_hucum [Sinif {s}]", sinif_hucum[s]) for s in ("A", "B", "C") if sinif_hucum[s]]
        return eslesen_olay, sinif_say, tablo, sinif_tablo

    print("[3/4] @30 dk ve @15 dk eslesmis canli olaylar hesaplaniyor...")
    n30, s30, tab30, stab30 = degerlendir_zemin(30, ["acgozlu900", "bot1_900", "acgozlu_v2"])
    n15, s15, tab15, stab15 = degerlendir_zemin(15, ["acgozlu900_15"])

    print("[4/4] Rapor yaziliyor...")
    md = [
        "# v2 vs v1 Kafa Kafaya Geçmiş Karşılaştırma Testi (Sızıntısız · 2026 Canlı Olayları)",
        f"\n- **Model Eğitim Kilidi:** `v2/veri/model_onbellek.pkl` (`Eğitim <= 2024`, `Harman = 2025`, 2026 verisi hiç görülmedi) · Süre: {time.time() - t0:.1f} sn",
        "- **Test Zemini:** `v1`'in canlıda gerçekten kurduğu Altılı bültenleri (`altili_kupon_ani.csv` + `altili_kupon.csv` + `altili_temettu.csv`)",
        "- **Tek Ölçüt:** Gerçek Toplam Maliyet, Toplam Ödül ve **Net Kâr/Zarar (ROI %)**\n",
        f"## TABLO A — @30 dk Eşleşmiş Canlı Evren (`n = {n30}` Altılı · Sınıf dağılımı A:{s30['A']} / B:{s30['B']} / C:{s30['C']})",
        _md_tablo(tab30),
        "\n### @30 dk `yikim_hucum` Sınıf Kırılımı (A / B / C)",
        _md_tablo(stab30),
        "\n### @30 dk En Büyük Yakalanan Biletler",
    ]
    for r in tab30:
        t3 = ", ".join(f"{trh} {pst} {sq}. ({od:,.0f} TL)" for od, trh, pst, sq in r["top3"]) or "Yok"
        md.append(f"- **{r['ad']}:** {t3}")

    md += [
        f"\n## TABLO B — @15 dk Eşleşmiş Canlı Evren (`n = {n15}` Altılı · `v2` canlı penceresine en yakın zemin · A:{s15['A']} / B:{s15['B']} / C:{s15['C']})",
        _md_tablo(tab15),
        "\n### @15 dk En Büyük Yakalanan Biletler",
    ]
    for r in tab15:
        t3 = ", ".join(f"{trh} {pst} {sq}. ({od:,.0f} TL)" for od, trh, pst, sq in r["top3"]) or "Yok"
        md.append(f"- **{r['ad']}:** {t3}")

    md.insert(0, f"> Sinif A esigi: >= {a_esik} sahte-favori ayagi\n")
    out_path = V2_KOK / ("GECMIS_KIYAS_V1_V2.md" if a_esik == 2 else f"GECMIS_KIYAS_V1_V2_A{a_esik}.md")
    out_path.write_text("\n".join(md), encoding="utf-8")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
