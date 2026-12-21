# -*- coding: utf-8 -*-
"""
model_altili.py — v2 Modül 2: Dinamik Kayan Eğitim + Günlük Önbellek + Uzak/Yakın AGF Puanlayıcı.
2027 uyumlu: yıl sınırları arşivdeki max_yil'a göre otomatik kayar.
"""
import argparse
import os
import pickle
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import veri_altili as va  # noqa: E402

ONBELLEK_YOL = va.V2_VERI / "model_onbellek.pkl"
EPS = 1e-12
K_FORM = 4

FEAT_17 = [
    "hiz_son_ort_z", "hiz_en_iyi_z", "form_pos_z", "form_fark_z", "kilo_z",
    "handikap_z", "kariyer_galip_oran_z", "zemin_galip_oran_z", "jokey_isabet_z",
    "antrenor_isabet_z", "kulvar_skor_z", "son_yarisdan_gun_z", "yas_z", "disi",
    "ilk_kosu", "jokey_degisim", "taki_ilk",
]
ZCOLS_13 = [
    "hiz_son_ort", "hiz_en_iyi", "form_pos", "form_fark", "kilo", "handikap",
    "kariyer_galip_oran", "zemin_galip_oran", "jokey_isabet", "antrenor_isabet",
    "kulvar_skor", "son_yarisdan_gun", "yas",
]
ADAY_SUREKLI = [
    "going_uygunluk", "mesafe_uygunluk", "kulvar_uygunluk",
    "sinif_degisim", "mesafe_degisim", "kilo_degisim", "hp_degisim",
    "apranti", "fazla_kilo_v", "antrenor_30g", "jokey_antrenor_365g",
    "gec_cikis", "tempo", "baba_zemin", "annebaba_zemin",
]
ADAY_IKILI = ["taki_kalkan", "h3_sinif_dusen"]
ETKILESIM = [
    ("hiz_son_ort_z", "mesafe_n"),
    ("hiz_en_iyi_z", "alan_n"),
    ("form_pos_z", "alan_n"),
    ("zemin_galip_oran_z", "going_n"),
    ("son_yarisdan_gun_z", "mesafe_n"),
]
ETK_AD = [f"etk_{a}__{b}" for a, b in ETKILESIM]
ZENGIN_FEAT = FEAT_17 + [c + "_z" for c in ADAY_SUREKLI] + ADAY_IKILI + ETK_AD


def race_struct(df):
    rc = df["race_kod"].values
    start = np.r_[0, np.where(rc[1:] != rc[:-1])[0] + 1]
    sizes = np.diff(np.r_[start, len(rc)])
    win = (df["kazandi"].values == 1)
    return start, sizes, win


def seg_softmax(s, start, sizes):
    smax = np.maximum.reduceat(s, start)
    e = np.exp(s - np.repeat(smax, sizes))
    den = np.add.reduceat(e, start)
    return e / np.repeat(den, sizes)


def devig(odds, start, sizes):
    inv = 1.0 / odds
    den = np.add.reduceat(inv, start)
    return inv / np.repeat(den, sizes)


def fit_clogit_l2(X, start, sizes, win, lam=0.0):
    def negll(b):
        p = seg_softmax(X @ b, start, sizes)
        ll = np.log(p[win] + EPS).sum() - 0.5 * lam * float(b @ b)
        grad = X[win].sum(0) - (X * p[:, None]).sum(0) - lam * b
        return -ll, -grad
    r = minimize(negll, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B")
    return r.x


def zscore_race(df, col):
    g = df.groupby("race_kod")[col]
    m, s = g.transform("mean"), g.transform("std")
    return ((df[col] - m) / s).fillna(0.0)


def _pencere_oran(d, anahtar, gun=None):
    k = d[anahtar + ["dt", "kazandi"]].dropna(subset=anahtar + ["dt"])
    if k.empty:
        return np.full(len(d), np.nan)
    gl = k.groupby(anahtar + ["dt"], sort=True, observed=True)["kazandi"].agg(w="sum", n="size").reset_index()
    if gun is None:
        gg = gl.groupby(anahtar, sort=False, observed=True)
        gl["W"] = gg["w"].cumsum() - gl["w"]
        gl["N"] = gg["n"].cumsum() - gl["n"]
    else:
        r = (gl.set_index("dt").groupby(anahtar, sort=False, observed=True)[["w", "n"]]
               .rolling(f"{gun}D", closed="left").sum().reset_index()
               .rename(columns={"w": "W", "n": "N"}))
        gl = gl.merge(r, on=anahtar + ["dt"], how="left", validate="one_to_one")
        gl[["W", "N"]] = gl[["W", "N"]].fillna(0.0)
    gl["oran"] = gl["W"] / gl["N"].where(gl["N"] > 0)
    m = d[anahtar + ["dt"]].merge(gl[anahtar + ["dt", "oran"]], on=anahtar + ["dt"], how="left")
    return m["oran"].to_numpy()


def _hazirla_df(df):
    d = df.copy()
    d["dt"] = pd.to_datetime(d["tarih"], format="%d/%m/%Y", errors="coerce")
    for c in ["sonuc", "fark", "kilo", "handikap", "start", "yas", "zaman_sn",
              "ganyan_kapanis", "ganyan_muhtemel", "agf1", "mesafe", "fazla_kilo",
              "apranti_ind", "going_agirlik", "gec_bu", "son800_sn"]:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
        else:
            d[c] = np.nan
    d["kosmaz_b"] = d["kosmaz"].astype(str).str.lower().isin(["true", "1"])
    d = d[~d["kosmaz_b"]].copy()
    if "kazandi" not in d.columns:
        d["kazandi"] = (d["sonuc"] == 1).astype(int)
    else:
        d["kazandi"] = pd.to_numeric(d["kazandi"], errors="coerce").fillna(0).astype(int)
    if "bugun" not in d.columns:
        d["bugun"] = 0
    d = d.sort_values(["dt", "race_kod"]).reset_index(drop=True)
    d["alan"] = d.groupby("race_kod")["at_kod"].transform("size")
    return d


def _pist_tablolari_uret(d, egitim_son_yili):
    """K38: Yalniz <= egitim_son_yili kosularindan par, par800 ve kulvar_skor tablolari."""
    eg = d[(d["dt"].dt.year <= egitim_son_yili) & (~d["sehir"].isin(va.EXCL))].copy()
    eg["mes_kova"] = pd.cut(eg["mesafe"], [0, 1200, 1400, 1700, 2000, 9000],
                            labels=["<=1200", "1300-1400", "1500-1700", "1800-2000", "2000+"])
    eg["st_kova"] = pd.cut(eg["start"].fillna(0), [0, 3, 6, 9, 12, 99],
                           labels=["1-3", "4-6", "7-9", "10-12", "13+"])

    win = eg[eg["sonuc"] == 1]
    par = win.groupby(["irk", "sehir", "zemin", "mesafe"])["zaman_sn"].median().rename("par").reset_index()

    ks = eg.drop_duplicates("race_kod")
    par800 = ks.groupby(["irk", "sehir", "zemin", "mesafe"])["son800_sn"].median().rename("par800").reset_index()

    kulvar_list = []
    for irk in ("Ingiliz", "Arap"):
        kt = (eg[eg["irk"] == irk]
              .groupby(["sehir", "mes_kova", "st_kova"], observed=True)["kazandi"]
              .mean().rename("kulvar_skor").reset_index())
        kt["irk"] = irk
        kulvar_list.append(kt)
    kulvar = pd.concat(kulvar_list, ignore_index=True)
    return {"par": par, "par800": par800, "kulvar": kulvar}


def ozellik_kur(d, tablolar):
    d = d.merge(tablolar["par"], on=["irk", "sehir", "zemin", "mesafe"], how="left")
    wd = d[d["sonuc"] == 1].copy()
    wd["sapma"] = wd["zaman_sn"] - wd["par"]
    ofset = wd.groupby(["dt", "sehir"])["sapma"].mean().rename("gun_ofset")
    d = d.merge(ofset, on=["dt", "sehir"], how="left")
    d["gun_ofset"] = d["gun_ofset"].fillna(0.0)
    d["hiz"] = (d["par"] + d["gun_ofset"]) - d["zaman_sn"]

    d = d.sort_values(["at_kod", "dt", "race_kod"]).reset_index(drop=True)
    g = d.groupby("at_kod", sort=False)
    d["son_yarisdan_gun"] = (d["dt"] - g["dt"].shift(1)).dt.days
    d["kariyer_kosu"] = g.cumcount()
    d["kariyer_galip"] = g["kazandi"].cumsum() - d["kazandi"]
    d["kariyer_galip_oran"] = d["kariyer_galip"] / d["kariyer_kosu"].replace(0, np.nan)
    d["form_pos"] = g["sonuc"].transform(lambda s: s.shift(1).rolling(K_FORM, min_periods=1).mean())
    d["form_fark"] = g["fark"].transform(lambda s: s.shift(1).rolling(K_FORM, min_periods=1).mean())
    d["hiz_son_ort"] = g["hiz"].transform(lambda s: s.shift(1).rolling(K_FORM, min_periods=1).mean())
    d["hiz_en_iyi"] = g["hiz"].transform(lambda s: s.shift(1).cummax())

    prev_jok = g["jokey_kod"].shift(1)
    d["jokey_degisim"] = ((d["jokey_kod"] != prev_jok) & prev_jok.notna()).astype(int)
    prev_taki = g["taki"].shift(1)

    def _kume(x):
        return set(str(x).split()) if pd.notna(x) and str(x).strip().lower() not in ("", "nan") else set()

    cur_s = d["taki"].map(_kume)
    prev_s = prev_taki.map(_kume)
    hp = prev_taki.notna().to_numpy()
    d["taki_ilk"] = [1 if h and (c - p) else 0 for c, p, h in zip(cur_s, prev_s, hp)]
    d["taki_kalkan"] = [1 if h and (p - c) else 0 for c, p, h in zip(cur_s, prev_s, hp)]

    gz = d.groupby(["at_kod", "zemin"], sort=False)
    d["zemin_galip_oran"] = (gz["kazandi"].cumsum() - d["kazandi"]) / gz.cumcount().replace(0, np.nan)

    d["mes_kova"] = pd.cut(d["mesafe"], [0, 1200, 1400, 1700, 2000, 9000],
                           labels=["<=1200", "1300-1400", "1500-1700", "1800-2000", "2000+"])
    d["going_kova"] = (d["going_agirlik"].fillna(0) > 0).astype(int)
    for ad, kova in (("going_uygunluk", "going_kova"), ("mesafe_uygunluk", "mes_kova")):
        gk2 = d.groupby(["at_kod", kova], sort=False, observed=True)
        d[ad] = (gk2["kazandi"].cumsum() - d["kazandi"]) / gk2.cumcount().replace(0, np.nan)

    d["st_kova"] = pd.cut(d["start"].fillna(0), [0, 3, 6, 9, 12, 99],
                          labels=["1-3", "4-6", "7-9", "10-12", "13+"])
    d = d.merge(tablolar["kulvar"], on=["irk", "sehir", "mes_kova", "st_kova"], how="left")

    d["st_bas"] = np.where(d["start"] <= 4, "ic", np.where(d["start"] <= 8, "orta", "dis"))
    gkv = d.groupby(["at_kod", "st_bas"], sort=False)
    d["kulvar_uygunluk"] = (gkv["kazandi"].cumsum() - d["kazandi"]) / gkv.cumcount().replace(0, np.nan)

    def trailing_rate(df, kod):
        s = df[[kod, "dt", "kazandi"]].copy()
        s = s[s[kod].notna()].sort_values([kod, "dt"], kind="mergesort")
        if s.empty:
            return pd.Series(np.nan, index=df.index)
        r = s.set_index("dt").groupby(kod)["kazandi"].rolling("365D")
        s["w"] = r.sum().to_numpy() - s["kazandi"].to_numpy()
        s["c"] = r.count().to_numpy() - 1
        return (s["w"] / s["c"].replace(0, np.nan)).reindex(df.index)

    d["jokey_isabet"] = trailing_rate(d, "jokey_kod")
    d["antrenor_isabet"] = trailing_rate(d, "antrenor_kod")

    d["seviye"] = d.groupby("race_kod")["handikap"].transform("mean")
    d = d.merge(tablolar["par800"], on=["irk", "sehir", "zemin", "mesafe"], how="left")
    d["tempo_bu"] = d["son800_sn"] - d["par800"]

    d = d.sort_values(["at_kod", "dt", "race_kod"]).reset_index(drop=True)
    g = d.groupby("at_kod", sort=False)
    for c in ("mesafe", "kilo", "handikap", "seviye", "gec_bu", "tempo_bu"):
        d["onceki_" + c] = g[c].shift(1)
    d["sinif_degisim"] = d["seviye"] - d["onceki_seviye"]
    d["mesafe_degisim"] = d["mesafe"] - d["onceki_mesafe"]
    d["kilo_degisim"] = d["kilo"] - d["onceki_kilo"]
    d["hp_degisim"] = d["handikap"] - d["onceki_handikap"]
    d["gec_cikis"] = d["onceki_gec_bu"]
    d["tempo"] = d["onceki_tempo_bu"]
    d["apranti"] = d["apranti_ind"]
    d["fazla_kilo_v"] = d["fazla_kilo"]
    d["h3_sinif_dusen"] = (d["seviye"] < d["onceki_seviye"]).astype(int)

    d["antrenor_30g"] = _pencere_oran(d, ["antrenor_kod"], 30)
    d["jokey_antrenor_365g"] = _pencere_oran(d, ["jokey_kod", "antrenor_kod"], 365)
    d["baba_zemin"] = _pencere_oran(d, ["baba_kod", "zemin"])
    d["annebaba_zemin"] = _pencere_oran(d, ["annebaba", "zemin"])
    return d


def kapsama_indir_ve_z(d, irk):
    m = (d["irk"] == irk) & (~d["sehir"].isin(va.EXCL))
    f = d[m].copy()
    gw = f.groupby("race_kod")["kazandi"].transform("sum")
    keep = ((gw == 1) & (f["alan"] >= 4)) | ((f["bugun"] == 1) & (f["alan"] >= 4))
    f = f[keep].copy()
    if f.empty:
        return f

    f["disi"] = (f["cins"].astype(str).str.lower().str.startswith("k")).astype(int)
    for c in ZCOLS_13 + ADAY_SUREKLI:
        f[c + "_z"] = zscore_race(f, c)
    f["ilk_kosu"] = (f["kariyer_kosu"] == 0).astype(int)
    f["mesafe_n"] = (f["mesafe"].fillna(1600) - 1600) / 800.0
    f["alan_n"] = (f["alan"].fillna(9) - 9) / 3.0
    f["going_n"] = f["going_agirlik"].fillna(0.0)
    for (a, b), ad in zip(ETKILESIM, ETK_AD):
        f[ad] = pd.to_numeric(f[a], errors="coerce").fillna(0.0).to_numpy(float) * pd.to_numeric(f[b], errors="coerce").fillna(0.0).to_numpy(float)
    for c in ZENGIN_FEAT:
        f[c] = pd.to_numeric(f[c], errors="coerce").fillna(0.0).clip(-10.0, 10.0)
    return f.sort_values(["race_kod", "no"]).reset_index(drop=True)


def egit_ve_onbellekle(arsiv_df=None):
    t0 = time.time()
    raw = arsiv_df if arsiv_df is not None else va.arsiv_oku()
    d = _hazirla_df(raw)
    max_yil = int(d["dt"].dt.year.max())
    harman_yili = max_yil - 1
    egitim_son_yili = harman_yili - 1
    print(f"Dinamik pencere: Egitim <= {egitim_son_yili} | Harman = {harman_yili} | Canli/Test >= {max_yil}")

    tablolar = _pist_tablolari_uret(d, egitim_son_yili)
    d = ozellik_kur(d, tablolar)

    modeller = {}
    for irk in ("Ingiliz", "Arap"):
        f = kapsama_indir_ve_z(d, irk)
        f = f[~f["sehir"].isin(getattr(va, "EGITIM_EXCL", va.EXCL))].copy()
        f["yil"] = f["dt"].dt.year
        tr_sub = f[f["yil"] <= egitim_son_yili - 1].copy()
        va_lam = f[f["yil"] == egitim_son_yili].copy()
        st_t, sz_t, w_t = race_struct(tr_sub)
        st_l, sz_l, w_l = race_struct(va_lam)

        best_lam, best_ll = 10.0, 1e9
        for lam in (1.0, 10.0, 50.0, 100.0):
            b = fit_clogit_l2(tr_sub[ZENGIN_FEAT].to_numpy(float), st_t, sz_t, w_t, lam=lam)
            p = seg_softmax(va_lam[ZENGIN_FEAT].to_numpy(float) @ b, st_l, sz_l)
            ll = float(-np.log(p[w_l] + EPS).mean())
            if ll < best_ll:
                best_ll, best_lam = ll, lam

        tr_all = f[f["yil"] <= egitim_son_yili].copy()
        st_a, sz_a, w_a = race_struct(tr_all)
        beta_z = fit_clogit_l2(tr_all[ZENGIN_FEAT].to_numpy(float), st_a, sz_a, w_a, lam=best_lam)

        val = f[f["yil"] == harman_yili].copy()
        gk = val.groupby("race_kod")
        val_agf_ok = (gk["agf1"].transform(lambda s: s.notna().sum()) == gk["race_kod"].transform("size")) & (gk["agf1"].transform("sum").between(98, 102))
        val_kam_ok = gk["ganyan_muhtemel"].transform(lambda s: (s > 1).all())

        va_a = val[val_agf_ok].reset_index(drop=True)
        sta, sza, wa = race_struct(va_a)
        pza = seg_softmax(va_a[ZENGIN_FEAT].to_numpy(float) @ beta_z, sta, sza)
        paa = (va_a["agf1"] / va_a.groupby("race_kod")["agf1"].transform("sum")).to_numpy(float)
        h_agf = fit_clogit_l2(np.c_[np.log(pza + EPS), np.log(paa + EPS)], sta, sza, wa)

        va_t = val[val_agf_ok & val_kam_ok].reset_index(drop=True)
        stt, szt, wt = race_struct(va_t)
        pzt = seg_softmax(va_t[ZENGIN_FEAT].to_numpy(float) @ beta_z, stt, szt)
        pmt = devig(va_t["ganyan_muhtemel"].to_numpy(float), stt, szt)
        pat = (va_t["agf1"] / va_t.groupby("race_kod")["agf1"].transform("sum")).to_numpy(float)
        h_tam = fit_clogit_l2(np.c_[np.log(pzt + EPS), np.log(pmt + EPS), np.log(pat + EPS)], stt, szt, wt)

        va_k = val[val_kam_ok].reset_index(drop=True)
        stk, szk, wk = race_struct(va_k)
        pzk = seg_softmax(va_k[ZENGIN_FEAT].to_numpy(float) @ beta_z, stk, szk)
        pmk = devig(va_k["ganyan_muhtemel"].to_numpy(float), stk, szk)
        h_kamu = fit_clogit_l2(np.c_[np.log(pzk + EPS), np.log(pmk + EPS)], stk, szk, wk)

        modeller[irk] = {"lam": best_lam, "beta_z": beta_z, "h_agf": h_agf, "h_tam": h_tam, "h_kamu": h_kamu}
        print(f"  {irk:7s}: lam={best_lam:5.1f} | H_AGF=({h_agf[0]:+.3f},{h_agf[1]:+.3f}) | H_TAM=({h_tam[0]:+.3f},{h_tam[1]:+.3f},{h_tam[2]:+.3f})")

    obj = {
        "tarih": va.tr_simdi().strftime("%Y-%m-%d %H:%M"),
        "egitim_son_yili": egitim_son_yili,
        "harman_yili": harman_yili,
        "tablolar": tablolar,
        "modeller": modeller,
    }
    tmp = ONBELLEK_YOL.with_suffix(".tmp")
    with open(tmp, "wb") as fh:
        pickle.dump(obj, fh, protocol=pickle.HIGHEST_PROTOCOL)
    os.replace(tmp, ONBELLEK_YOL)
    print(f"model_onbellek.pkl yazildi ({time.time() - t0:.1f} sn).")
    return obj


def onbellek_yukle(arsiv_df=None, max_yas_gun=7):
    if ONBELLEK_YOL.exists():
        with open(ONBELLEK_YOL, "rb") as fh:
            obj = pickle.load(fh)
        dt_on = datetime.strptime(obj["tarih"][:10], "%Y-%m-%d")
        if (va.tr_simdi() - dt_on).days <= max_yas_gun:
            return obj
    return egit_ve_onbellekle(arsiv_df=arsiv_df)


def canli_puanla(raw_df, tarih_iso, arsiv_df=None, onbellek=None, seq_map=None, dk_map=None):
    """
    Hizli canli puanlama (~1 sn): yalniz bugunku kosularda yer alan at/jokey/antrenor/kan hatti
    gecmisini filtreleyip ozellik cikarir, kayitli onbellek katsayilariyla puanlar.
    """
    if raw_df is None or raw_df.empty:
        return pd.DataFrame()
    arsiv = arsiv_df if arsiv_df is not None else va.arsiv_oku()
    ob = onbellek if onbellek is not None else onbellek_yukle(arsiv_df=arsiv)

    # K36 tarih kilidi: arsivden bugun ve sonrasini dusur
    hd = pd.to_datetime(arsiv["tarih"], format="%d/%m/%Y", errors="coerce")
    gun = pd.Timestamp(tarih_iso)
    hist = arsiv[hd < gun].copy()
    hist["bugun"] = 0

    # Hiz optimizasyonu: yalniz bugunun kartindaki baglantilarin gecmisini al
    atlar = set(pd.to_numeric(raw_df["at_kod"], errors="coerce").dropna().astype(int))
    joklar = set(pd.to_numeric(raw_df["jokey_kod"], errors="coerce").dropna().astype(int))
    antlar = set(pd.to_numeric(raw_df["antrenor_kod"], errors="coerce").dropna().astype(int))
    babalar = set(pd.to_numeric(raw_df["baba_kod"], errors="coerce").dropna().astype(int))
    annb = set(raw_df["annebaba"].dropna().astype(str))

    m_h = (
        pd.to_numeric(hist["at_kod"], errors="coerce").isin(atlar)
        | pd.to_numeric(hist["jokey_kod"], errors="coerce").isin(joklar)
        | pd.to_numeric(hist["antrenor_kod"], errors="coerce").isin(antlar)
        | pd.to_numeric(hist["baba_kod"], errors="coerce").isin(babalar)
        | hist["annebaba"].astype(str).isin(annb)
    )
    hist_sub = hist[m_h].copy()
    birlesik = pd.concat([hist_sub, raw_df.copy()], ignore_index=True)
    d = _hazirla_df(birlesik)
    d = ozellik_kur(d, ob["tablolar"])

    cikti = []
    for irk in ("Ingiliz", "Arap"):
        f = kapsama_indir_ve_z(d, irk)
        if f.empty:
            continue
        tg = f[f["bugun"] == 1].sort_values(["race_kod", "no"]).reset_index(drop=True)
        if tg.empty:
            continue
        m = ob["modeller"][irk]
        st, sz, _ = race_struct(tg)
        tg["zengin_bot1"] = seg_softmax(tg[ZENGIN_FEAT].to_numpy(float) @ m["beta_z"], st, sz)

        # Kosu basina AGF + dk_kala harmani
        tg["p_v2"] = np.nan
        tg["agf_p"] = np.nan
        tg["kamu"] = np.nan
        for rk, g in tg.groupby("race_kod", sort=False):
            rk_i = int(rk)
            sq = seq_map.get(rk_i, 1) if seq_map else 1
            dk_k = dk_map.get(rk_i, 90.0) if dk_map else 90.0
            gst, gsz = np.array([0]), np.array([len(g)])
            zb = g["zengin_bot1"].to_numpy(float)
            oran = g["ganyan_muhtemel"].to_numpy(float)
            kamu_ok = np.isfinite(oran).all() and (oran > 1.0).all()
            pm = devig(oran, gst, gsz) if kamu_ok else None

            ag2 = pd.to_numeric(g["agf2"], errors="coerce").to_numpy(float) if "agf2" in g.columns else np.full(len(g), np.nan)
            ag1 = pd.to_numeric(g["agf1"], errors="coerce").to_numpy(float)
            ag = ag2 if (sq == 2 and np.isfinite(ag2).all() and ag2.sum() > 50) else ag1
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

            tg.loc[g.index, "p_v2"] = seg_softmax(sc, gst, gsz)
            if pa is not None:
                tg.loc[g.index, "agf_p"] = pa
            if pm is not None:
                tg.loc[g.index, "kamu"] = pm
        cikti.append(tg)

    return pd.concat(cikti, ignore_index=True) if cikti else pd.DataFrame()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--egit", action="store_true", help="Dinamik kayan egitimi calistir ve onbellekle")
    args = ap.parse_args()
    if args.egit:
        egit_ve_onbellekle()
    else:
        ob = onbellek_yukle()
        print(f"Onbellek hazir: tarih={ob['tarih']}, egitim<={ob['egitim_son_yili']}, harman={ob['harman_yili']}")
