# -*- coding: utf-8 -*-
"""
faz0_kanit_testi.py — v2 Faz 0 Ciplak Kanit Testi (SIZINTISIZ, SALT-OKUNUR).
Mevcut v1 dosyalarina (kod/, veri/, raporlar/) HIC DOKUNMAZ.
Yalniz v2/veri/faz0_ham_cache.pkl ve v2/FAZ0_KANIT_SONUCLARI.md uretir.
"""
import json
import pickle
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

KOK = Path(__file__).resolve().parent.parent
V2 = KOK / "v2"
V2_VERI = V2 / "veri"
V2_VERI.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(KOK / "kod"))

from ozellik import FEAT, ZCOLS, EXCL, K, load_katilim, zscore_race  # noqa: E402
from model import race_struct, seg_softmax, devig, logloss            # noqa: E402
from model_deney import ETKILESIM                                     # noqa: E402
from temettu import gan_plase                                         # noqa: E402
from altili_backtest import kupon_kur_acgozlu                         # noqa: E402
from altili_canli import _ekuri_topla                                 # noqa: E402
from duzlestir import zaman_sn, vir_float, SEHIR_MAP                  # noqa: E402
import rapor_ortak as ro                                              # noqa: E402

TOHUM = 20261216
BOOT = 5000
EPS = 1e-12
BOY_METRE = 2.4
DESEN_BAH = re.compile(r"([^()]+?)\(([^)]*)\):\s*([\d.,]+)\s*TL", re.UNICODE)
PAT_ALT_ORD = re.compile(r"(\d+)\.\s*6'LI GANYAN", re.IGNORECASE)

ADAY_SUREKLI = [
    "going_uygunluk", "mesafe_uygunluk", "kulvar_uygunluk",
    "sinif_degisim", "mesafe_degisim", "kilo_degisim", "hp_degisim",
    "apranti", "fazla_kilo_v", "antrenor_30g", "jokey_antrenor_365g",
    "gec_cikis", "tempo", "baba_zemin", "annebaba_zemin",
]
ADAY_IKILI = ["taki_kalkan", "h3_sinif_dusen"]
ADAY_Z = [c + "_z" for c in ADAY_SUREKLI] + ADAY_IKILI
ETK_AD = [f"etk_{a}__{b}" for a, b in ETKILESIM]
ZENGIN_FEAT = FEAT + ADAY_Z + ETK_AD


# ------------------------- YARDIMCI PARSERLAR -------------------------
def _nrm_bah(a):
    return " ".join(re.sub(r"^\s*\d+\.\s*", "", a).strip().split())


def _tl_f(s):
    try:
        return float(s.replace(".", "").replace(",", "."))
    except ValueError:
        return None


def boy_coz(s):
    if s is None:
        return 0.0
    t = str(s).strip().lower()
    if t in ("", "none", "nan"):
        return 0.0
    if t.startswith("yar"):
        return 0.5
    m = re.match(r"^(\d+(?:[.,]\d+)?)\s*(.*)$", t)
    if not m:
        return np.nan
    x = float(m.group(1).replace(",", "."))
    b = m.group(2).strip()
    if b.startswith("b"):
        return x
    if b.startswith("m"):
        return x / BOY_METRE
    return np.nan


def son800_coz(s):
    if s is None:
        return np.nan
    t = str(s).strip()
    if not t:
        return np.nan
    if "-" in t:
        a, b = (zaman_sn(p.strip()) for p in t.split("-", 1))
        return np.nan if a is None or b is None else (a + b) / 2.0
    z = zaman_sn(t)
    return np.nan if z is None else z


def _ekuri_gruplari_sonuc(k):
    grp, oran = {}, {}
    for a in k.get("atlar", []):
        if str(a.get("KOSMAZ", "")).lower() in ("true", "1"):
            continue
        e = a.get("EKURI")
        if e in (None, False, "", "false", "0", 0):
            continue
        try:
            no = int(a.get("NO"))
        except (TypeError, ValueError):
            continue
        grp.setdefault(str(e), set()).add(no)
        oran.setdefault(str(e), set()).add(str(a.get("GANYAN") or "").strip())
    return [v for e, v in grp.items()
            if len(v) >= 2 and len(oran.get(e, set())) == 1 and "" not in oran.get(e, set())]


# ------------------------- 1. HAM JSON ONBELLEK -------------------------
def ham_cache_yukle_veya_kur():
    cache_path = V2_VERI / "faz0_ham_cache.pkl"
    if cache_path.exists():
        print(f"[1/6] Ham cache yukleniyor: {cache_path.name}")
        with open(cache_path, "rb") as f:
            return pickle.load(f)

    print("[1/6] Ham JSON dosyalari (sonuclar + program 2024-26) tek geciste okunuyor...")
    at_rows, kosu_rows = [], []
    temettu_map = {}  # race_kod -> dict(gan, plase, ikili, cifte, ekuri_grp, kazananlar)

    sonuc_files = sorted((KOK / "veri" / "ham" / "sonuclar").glob("*.json"))
    for f in sonuc_files:
        try:
            js = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for k in js.get("kosular") or []:
            try:
                rk = int(k.get("KOD"))
            except (TypeError, ValueError):
                continue
            kosu_rows.append((rk, k.get("SON800")))
            b_tr = k.get("BAHISLER_TR") or ""
            p_tr = k.get("emiParasalNeticeler_tr") or ""
            gan, plase = gan_plase(b_tr)
            if gan is None or not plase:
                g2, pl2 = gan_plase(p_tr)
                if gan is None:
                    gan = g2
                if not plase:
                    plase = pl2

            ikili = {}
            cifte = {}
            for src in (p_tr, b_tr):
                for ad, kombo, para in DESEN_BAH.findall(src):
                    nm = _nrm_bah(ad)
                    val = _tl_f(para)
                    if val is None:
                        continue
                    if nm == "İKİLİ" and "/" in kombo and "," not in kombo:
                        try:
                            parca = frozenset(int(x) for x in kombo.split("/"))
                            if len(parca) == 2 and parca not in ikili:
                                ikili[parca] = val
                        except ValueError:
                            pass
                    elif nm.endswith("ÇİFTE") and "/" in kombo:
                        try:
                            p1, p2 = kombo.split("/", 1)
                            s1 = frozenset(int(x) for x in p1.split(","))
                            s2 = frozenset(int(x) for x in p2.split(","))
                            if (s1, s2) not in cifte:
                                cifte[(s1, s2)] = val
                        except ValueError:
                            pass

            ek_grp = _ekuri_gruplari_sonuc(k)
            kaz = set()
            for a in k.get("atlar") or []:
                try:
                    ak = int(a.get("KOD"))
                    no = int(a.get("NO"))
                except (TypeError, ValueError):
                    continue
                if str(a.get("KOSMAZ", "")).lower() not in ("true", "1"):
                    s_val = pd.to_numeric(a.get("SONUC"), errors="coerce")
                    if pd.notna(s_val) and s_val == 1:
                        kaz.add(no)
                at_rows.append((rk, ak, a.get("GECCIKIS_BOY"), a.get("ANNEBABA")))

            temettu_map[rk] = {
                "gan": gan, "plase": plase, "ikili": ikili,
                "cifte": cifte, "ekuri": ek_grp, "kaz": kaz,
            }

    # Program JSON'larindan (2024-2026) AGF2 + Altili pencereleri
    prog_agf2 = {}     # (rk, no) -> float
    prog_altili = []   # dict(tarih, pist, seq, legs=[rk1..rk6])
    for f in sorted((KOK / "veri" / "ham" / "program").glob("202[456]*.json")):
        ymd = f.name[:8]
        tarih_iso = f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:8]}"
        pist_raw = f.stem.split("_", 1)[1].upper() if "_" in f.stem else ""
        pist = SEHIR_MAP.get(pist_raw, pist_raw)
        if pist in EXCL:
            continue
        try:
            po = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        kos = po.get("kosular") or []
        sira = 0
        for i, k in enumerate(kos):
            try:
                rk = int(k.get("KOD"))
            except (TypeError, ValueError):
                continue
            for a in k.get("atlar") or []:
                try:
                    no = int(a.get("NO"))
                except (TypeError, ValueError):
                    continue
                agf2 = vir_float(a.get("AGF2"))
                if agf2 is not None:
                    prog_agf2[(rk, no)] = agf2
            b = k.get("BAHISLER_TR") or ""
            if "6'LI GANYAN" in b.upper() and i + 6 <= len(kos):
                sira += 1
                m = PAT_ALT_ORD.search(b)
                seq = int(m.group(1)) if m else sira
                legs = []
                ok_l = True
                for kk in kos[i:i + 6]:
                    try:
                        legs.append(int(kk.get("KOD")))
                    except (TypeError, ValueError):
                        ok_l = False
                        break
                if ok_l and len(legs) == 6:
                    prog_altili.append({"tarih": tarih_iso, "pist": pist, "seq": seq, "legs": legs})

    at_df = pd.DataFrame(at_rows, columns=["race_kod", "at_kod", "gc_ham", "annebaba"]).drop_duplicates(["race_kod", "at_kod"])
    kosu_df = pd.DataFrame(kosu_rows, columns=["race_kod", "s800_ham"]).drop_duplicates("race_kod")
    gc_map = {v: boy_coz(v) for v in at_df["gc_ham"].unique()}
    at_df["gec_bu"] = at_df["gc_ham"].map(gc_map).astype(float)
    at_df["annebaba"] = at_df["annebaba"].astype(str).str.strip().replace({"": np.nan, "None": np.nan})
    s8_map = {v: son800_coz(v) for v in kosu_df["s800_ham"].unique()}
    kosu_df["son800_sn"] = kosu_df["s800_ham"].map(s8_map).astype(float)

    obj = {
        "at_df": at_df[["race_kod", "at_kod", "gec_bu", "annebaba"]],
        "kosu_df": kosu_df[["race_kod", "son800_sn"]],
        "temettu_map": temettu_map,
        "prog_agf2": prog_agf2,
        "prog_altili": prog_altili,
    }
    with open(cache_path, "wb") as f:
        pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"    Ham cache yazildi ({len(temettu_map):,} kosu, {len(prog_altili):,} Altili penceresi).")
    return obj


# ------------------------- 2. OZELLIK MUHENDISLIGI (TRAIN <= 2023 KILIDI) -------------------------
def pencere_oran(d, anahtar, gun=None):
    k = d[anahtar + ["dt", "kazandi"]].dropna(subset=anahtar + ["dt"])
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


def ozellik_hazirla(ham):
    print("[2/6] katilim.csv + 35+ nokta-aninda ozellik hesaplaniyor (par/kulvar <= 2023 kilitli)...")
    d = load_katilim()
    # K38 SIZINTI KILIDI: par yalniz <= 2023 egitim yillarindan ve irk ayri
    win = d[(d["sonuc"] == 1) & (d["dt"].dt.year <= 2023) & (~d["sehir"].isin(EXCL))]
    par = win.groupby(["irk", "sehir", "zemin", "mesafe"])["zaman_sn"].median().rename("par")
    d = d.merge(par, on=["irk", "sehir", "zemin", "mesafe"], how="left")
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
    d["form_pos"] = g["sonuc"].transform(lambda s: s.shift(1).rolling(K, min_periods=1).mean())
    d["form_fark"] = g["fark"].transform(lambda s: s.shift(1).rolling(K, min_periods=1).mean())
    d["hiz_son_ort"] = g["hiz"].transform(lambda s: s.shift(1).rolling(K, min_periods=1).mean())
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
    d["zemin_kosu"] = gz.cumcount()
    d["zemin_galip"] = gz["kazandi"].cumsum() - d["kazandi"]
    d["zemin_galip_oran"] = d["zemin_galip"] / d["zemin_kosu"].replace(0, np.nan)

    d["mes_kova"] = pd.cut(d["mesafe"], [0, 1200, 1400, 1700, 2000, 9000],
                           labels=["<=1200", "1300-1400", "1500-1700", "1800-2000", "2000+"])
    d["going_kova"] = (pd.to_numeric(d["going_agirlik"], errors="coerce").fillna(0) > 0).astype(int)
    for ad, kova in (("going_uygunluk", "going_kova"), ("mesafe_uygunluk", "mes_kova")):
        gk2 = d.groupby(["at_kod", kova], sort=False, observed=True)
        d[ad] = (gk2["kazandi"].cumsum() - d["kazandi"]) / gk2.cumcount().replace(0, np.nan)

    d["st_kova"] = pd.cut(d["start"].fillna(0), [0, 3, 6, 9, 12, 99],
                          labels=["1-3", "4-6", "7-9", "10-12", "13+"])
    # kulvar_skor yalniz <= 2023 egitim yillarindan
    tablolar = []
    for irk in ("Ingiliz", "Arap"):
        egit = d[(d["dt"].dt.year <= 2023) & (d["irk"] == irk) & (~d["sehir"].isin(EXCL))]
        kt = egit.groupby(["sehir", "mes_kova", "st_kova"], observed=True)["kazandi"].mean().rename("kulvar_skor").reset_index()
        kt["irk"] = irk
        tablolar.append(kt)
    d = d.merge(pd.concat(tablolar, ignore_index=True), on=["irk", "sehir", "mes_kova", "st_kova"], how="left")

    # at-ozel kulvar uygunluk (K102 benzeri nokta-aninda)
    d["st_bas"] = np.where(pd.to_numeric(d["start"], errors="coerce") <= 4, "ic",
                           np.where(pd.to_numeric(d["start"], errors="coerce") <= 8, "orta", "dis"))
    gkv = d.groupby(["at_kod", "st_bas"], sort=False)
    d["kulvar_uygunluk"] = (gkv["kazandi"].cumsum() - d["kazandi"]) / gkv.cumcount().replace(0, np.nan)

    # trailing jokey / antrenor
    def trailing_rate(df, kod):
        s = df[[kod, "dt", "kazandi"]].copy()
        s = s[s[kod].notna()].sort_values([kod, "dt"], kind="mergesort")
        r = s.set_index("dt").groupby(kod)["kazandi"].rolling("365D")
        s["w"] = r.sum().to_numpy() - s["kazandi"].to_numpy()
        s["c"] = r.count().to_numpy() - 1
        return (s["w"] / s["c"].replace(0, np.nan)).reindex(df.index)

    d["jokey_isabet"] = trailing_rate(d, "jokey_kod")
    d["antrenor_isabet"] = trailing_rate(d, "antrenor_kod")

    # ham SON800, GECCIKIS_BOY, ANNEBABA birlestir
    d = d.merge(ham["at_df"], on=["race_kod", "at_kod"], how="left")
    d["son800_sn"] = d["race_kod"].map(ham["kosu_df"].set_index("race_kod")["son800_sn"])
    for c in ("handikap", "kilo", "mesafe", "fazla_kilo", "apranti_ind"):
        d[c] = pd.to_numeric(d[c], errors="coerce")

    d["seviye"] = d.groupby("race_kod")["handikap"].transform("mean")
    ks = d.drop_duplicates("race_kod")[["race_kod", "dt", "irk", "sehir", "zemin", "mesafe", "son800_sn"]]
    par8 = (ks[ks["dt"].dt.year <= 2023].groupby(["irk", "sehir", "zemin", "mesafe"])["son800_sn"]
              .median().rename("par800").reset_index())
    ks = ks.merge(par8, on=["irk", "sehir", "zemin", "mesafe"], how="left")
    t_map = (ks.set_index("race_kod")["son800_sn"] - ks.set_index("race_kod")["par800"]).to_dict()
    d["tempo_bu"] = d["race_kod"].map(t_map)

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

    d["antrenor_30g"] = pencere_oran(d, ["antrenor_kod"], 30)
    d["jokey_antrenor_365g"] = pencere_oran(d, ["jokey_kod", "antrenor_kod"], 365)
    d["baba_zemin"] = pencere_oran(d, ["baba_kod", "zemin"])
    d["annebaba_zemin"] = pencere_oran(d, ["annebaba", "zemin"])

    # Izinli pist, tek-galip, >=4 at (Ingiliz ve Arap)
    m = d["irk"].isin(["Ingiliz", "Arap"]) & (~d["sehir"].isin(EXCL))
    f = d[m].copy()
    gw = f.groupby("race_kod")["kazandi"].transform("sum")
    f = f[(gw == 1) & (f["alan"] >= 4)].copy()

    f["disi"] = (f["cins"].astype(str).str.lower().str.startswith("k")).astype(int)
    for c in ZCOLS + ADAY_SUREKLI:
        f[c + "_z"] = zscore_race(f, c)
    f["ilk_kosu"] = (f["kariyer_kosu"] == 0).astype(int)
    for c in FEAT + ADAY_IKILI:
        f[c] = pd.to_numeric(f[c], errors="coerce").fillna(0.0)
    for c in ADAY_SUREKLI:
        f[c + "_z"] = pd.to_numeric(f[c + "_z"], errors="coerce").fillna(0.0)

    f["mesafe_n"] = (f["mesafe"].fillna(1600) - 1600) / 800.0
    f["alan_n"] = (pd.to_numeric(f["alan"], errors="coerce").fillna(9) - 9) / 3.0
    f["going_n"] = pd.to_numeric(f["going_agirlik"], errors="coerce").fillna(0.0)
    for (a, b), ad in zip(ETKILESIM, ETK_AD):
        f[ad] = f[a].to_numpy(float) * f[b].to_numpy(float)
    for c in ZENGIN_FEAT:
        f[c] = pd.to_numeric(f[c], errors="coerce").fillna(0.0).clip(-10.0, 10.0)

    f["yil"] = f["dt"].dt.year
    f["tarih_iso"] = f["dt"].dt.strftime("%Y-%m-%d")
    f = f.sort_values(["race_kod", "no"]).reset_index(drop=True)
    return f


# ------------------------- 3. L2 KOSULLU LOGIT & HARMAN -------------------------
def fit_clogit_l2(X, start, sizes, win, lam=0.0):
    def negll(b):
        p = seg_softmax(X @ b, start, sizes)
        ll = np.log(p[win] + EPS).sum() - 0.5 * lam * float(b @ b)
        grad = X[win].sum(0) - (X * p[:, None]).sum(0) - lam * b
        return -ll, -grad
    r = minimize(negll, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B")
    return r.x


def egit_modeller(f):
    print("[3/6] Ingiliz & Arap ZenginBot1 (L2) ve 2024 Harman katsayilari fit ediliyor...")
    modeller = {}
    for irk in ("Ingiliz", "Arap"):
        sub = f[f["irk"] == irk].copy()
        tr_sub = sub[sub["yil"] <= 2022].sort_values(["race_kod", "no"]).reset_index(drop=True)
        va_lam = sub[sub["yil"] == 2023].sort_values(["race_kod", "no"]).reset_index(drop=True)
        st_l, sz_l, w_l = race_struct(va_lam)
        st_t, sz_t, w_t = race_struct(tr_sub)

        best_lam, best_ll = 10.0, 1e9
        for lam in (1.0, 10.0, 50.0, 100.0):
            b = fit_clogit_l2(tr_sub[ZENGIN_FEAT].to_numpy(float), st_t, sz_t, w_t, lam=lam)
            p = seg_softmax(va_lam[ZENGIN_FEAT].to_numpy(float) @ b, st_l, sz_l)
            ll = logloss(p, st_l, sz_l, w_l)
            if ll < best_ll:
                best_ll, best_lam = ll, lam

        tr_all = sub[sub["yil"] <= 2023].sort_values(["race_kod", "no"]).reset_index(drop=True)
        st_a, sz_a, w_a = race_struct(tr_all)
        beta_z = fit_clogit_l2(tr_all[ZENGIN_FEAT].to_numpy(float), st_a, sz_a, w_a, lam=best_lam)
        beta_eski = fit_clogit_l2(tr_all[FEAT].to_numpy(float), st_a, sz_a, w_a, lam=0.0)

        # 2024 VAL harmanlari
        val = sub[sub["yil"] == 2024].sort_values(["race_kod", "no"]).reset_index(drop=True)
        val["agf1_n"] = pd.to_numeric(val["agf1"], errors="coerce")
        val["kamu_ok"] = (val["ganyan_muhtemel"] > 1).astype(int)
        gk = val.groupby("race_kod")
        val_agf_ok = (gk["agf1_n"].transform(lambda s: s.notna().sum()) == gk["race_kod"].transform("size")) & (gk["agf1_n"].transform("sum").between(99, 101))
        val_kam_ok = gk["kamu_ok"].transform("min") == 1

        # H_AGF: ZenginBot1 + AGF (kapanis orani YOK)
        va_a = val[val_agf_ok].copy().reset_index(drop=True)
        sta, sza, wa = race_struct(va_a)
        pz_a = seg_softmax(va_a[ZENGIN_FEAT].to_numpy(float) @ beta_z, sta, sza)
        pa_a = (va_a["agf1_n"] / va_a.groupby("race_kod")["agf1_n"].transform("sum")).to_numpy(float)
        h_agf = fit_clogit_l2(np.c_[np.log(pz_a + EPS), np.log(pa_a + EPS)], sta, sza, wa, lam=0.0)

        # H_TAM: ZenginBot1 + Kamu + AGF
        va_t = val[val_agf_ok & val_kam_ok].copy().reset_index(drop=True)
        stt, szt, wt = race_struct(va_t)
        pz_t = seg_softmax(va_t[ZENGIN_FEAT].to_numpy(float) @ beta_z, stt, szt)
        pm_t = devig(va_t["ganyan_muhtemel"].to_numpy(float), stt, szt)
        pa_t = (va_t["agf1_n"] / va_t.groupby("race_kod")["agf1_n"].transform("sum")).to_numpy(float)
        h_tam = fit_clogit_l2(np.c_[np.log(pz_t + EPS), np.log(pm_t + EPS), np.log(pa_t + EPS)], stt, szt, wt, lam=0.0)

        # H_KAMU: ZenginBot1 + Kamu
        va_k = val[val_kam_ok].copy().reset_index(drop=True)
        stk, szk, wk = race_struct(va_k)
        pz_k = seg_softmax(va_k[ZENGIN_FEAT].to_numpy(float) @ beta_z, stk, szk)
        pm_k = devig(va_k["ganyan_muhtemel"].to_numpy(float), stk, szk)
        h_kamu = fit_clogit_l2(np.c_[np.log(pz_k + EPS), np.log(pm_k + EPS)], stk, szk, wk, lam=0.0)

        modeller[irk] = {
            "lam": best_lam, "beta_z": beta_z, "beta_eski": beta_eski,
            "h_agf": h_agf, "h_tam": h_tam, "h_kamu": h_kamu,
        }
        print(f"    {irk:7s}: lam={best_lam:5.1f} | H_AGF(a,d)=({h_agf[0]:+.3f},{h_agf[1]:+.3f}) | H_TAM(a,g,d)=({h_tam[0]:+.3f},{h_tam[1]:+.3f},{h_tam[2]:+.3f})")

    # Tum f icin zengin_bot1 ve eski_bot1 olasiliklari
    f["zengin_bot1"] = np.nan
    f["eski_bot1"] = np.nan
    for irk, m in modeller.items():
        idx = f.index[f["irk"] == irk]
        sub = f.loc[idx].sort_values(["race_kod", "no"])
        st, sz, _ = race_struct(sub)
        pz = seg_softmax(sub[ZENGIN_FEAT].to_numpy(float) @ m["beta_z"], st, sz)
        pe = seg_softmax(sub[FEAT].to_numpy(float) @ m["beta_eski"], st, sz)
        f.loc[sub.index, "zengin_bot1"] = pz
        f.loc[sub.index, "eski_bot1"] = pe
    return modeller, f


# ------------------------- ISTATISTIK & BOOTSTRAP -------------------------
def istatistik_satir(ad, maliyet_arr, odul_arr):
    m = np.asarray(maliyet_arr, dtype=float)
    o = np.asarray(odul_arr, dtype=float)
    n = len(m)
    if n == 0 or m.sum() <= 0:
        return {"ad": ad, "n": 0, "isabet": 0, "isabet_pct": 0.0, "bedel": 0.0, "ort": 0.0,
                "odul": 0.0, "net": 0.0, "roi": 0.0, "ga_alt": 0.0, "ga_ust": 0.0, "roi_m1": 0.0, "roi_m3": 0.0}
    net_arr = o - m
    isabet = int((o > 0).sum())
    bedel = float(m.sum())
    odul = float(o.sum())
    roi = (odul / bedel - 1.0) * 100.0

    rng = np.random.default_rng(TOHUM)
    idx = rng.integers(0, n, size=(BOOT, n))
    boot_roi = (net_arr[idx].sum(1) / np.maximum(m[idx].sum(1), 1e-9)) * 100.0
    ga_alt, ga_ust = np.percentile(boot_roi, [2.5, 97.5])

    # En buyuk 1 ve 3 odemeyi cikar
    sirali_o = np.argsort(o)[::-1]
    def _ex(k):
        if n <= k:
            return -100.0
        drop = set(sirali_o[:k])
        keep = [i for i in range(n) if i not in drop]
        mk = m[keep].sum()
        return (o[keep].sum() / mk - 1.0) * 100.0 if mk > 0 else -100.0

    return {
        "ad": ad, "n": n, "isabet": isabet, "isabet_pct": isabet / n * 100.0,
        "bedel": bedel, "ort": bedel / n, "odul": odul, "net": odul - bedel,
        "roi": roi, "ga_alt": float(ga_alt), "ga_ust": float(ga_ust),
        "roi_m1": _ex(1), "roi_m3": _ex(3),
    }


def harville_ilk2(p):
    p = np.asarray(p, dtype=float)
    n = len(p)
    out = np.zeros(n)
    for i in range(n):
        s = 0.0
        for j in range(n):
            if j != i and p[j] < 0.999:
                s += p[j] * (p[i] / (1.0 - p[j]))
        out[i] = min(0.999, p[i] + s)
    return out


# ------------------------- 4. CEPHE 1: DUSUK VERGILI 4 OYUN -------------------------
def cephe1_olc(f, modeller, ham):
    print("[4/6] CEPHE 1 (Plase / Ikili / Cifte / Ganyan) olculuyor...")
    tmap = ham["temettu_map"]
    rapor = {"1A": [], "1B": []}

    # --- EVREN 1A: 2025-2026 OOS (YALNIZ AGF + ZenginBot1, K130 kapanis orani YOK) ---
    te = f[f["yil"] >= 2025].copy()
    te["agf1_n"] = pd.to_numeric(te["agf1"], errors="coerce")
    gk = te.groupby("race_kod")
    te = te[(gk["agf1_n"].transform(lambda s: s.notna().sum()) == gk["race_kod"].transform("size"))
            & (gk["agf1_n"].transform("sum").between(99, 101))].copy()
    te["agf_p"] = (te["agf1_n"] / te.groupby("race_kod")["agf1_n"].transform("sum")).clip(lower=1e-6)
    te["p_v2"] = np.nan
    for irk, m in modeller.items():
        idx = te.index[te["irk"] == irk]
        sub = te.loc[idx].sort_values(["race_kod", "no"])
        st, sz, _ = race_struct(sub)
        ha = m["h_agf"]
        s_v2 = ha[0] * np.log(sub["zengin_bot1"].to_numpy(float) + EPS) + ha[1] * np.log(sub["agf_p"].to_numpy(float) + EPS)
        te.loc[sub.index, "p_v2"] = seg_softmax(s_v2, st, sz)

    kosu_1a = {}
    kart_1a = defaultdict(list)
    for rk, g in te.groupby("race_kod", sort=False):
        g = g.sort_values("no")
        nos = g["no"].to_numpy(int)
        pv = g["p_v2"].to_numpy(float)
        qv = g["agf_p"].to_numpy(float)
        tm = tmap.get(int(rk), {})
        kosu_1a[int(rk)] = {
            "nos": nos, "p": pv, "q": qv, "saha": len(nos),
            "kaz": tm.get("kaz", set()), "ekuri": tm.get("ekuri", []),
            "gan": tm.get("gan"), "plase": tm.get("plase", {}), "ikili": tm.get("ikili", {}),
            "cifte": tm.get("cifte", {}),
        }
        kart_1a[(g["tarih_iso"].iloc[0], g["sehir"].iloc[0])].append((int(g["kosu_no"].iloc[0]), int(rk)))

    # 1A PLASE
    pl_kollari = {"1A Plase Top-1 (Secicisiz)": ([], []),
                  "1A Plase Edge>=1.05 & P>=0.25": ([], []),
                  "1A Plase Edge>=1.12 & P>=0.25": ([], []),
                  "1A Plase Edge>=1.20 & P>=0.20": ([], [])}
    # 1A IKILI
    ik_kollari = {"1A Ikili Top-1 (Secicisiz)": ([], []),
                  "1A Ikili EV>=1.05 (1 kombo)": ([], []),
                  "1A Ikili EV>=1.15 (1 kombo)": ([], []),
                  "1A Ikili EV>=1.25 (1 kombo)": ([], [])}

    for rk, kd in kosu_1a.items():
        nos, p, q = kd["nos"], kd["p"], kd["q"]
        if kd["saha"] >= 7 and kd["plase"]:
            p2 = harville_ilk2(p)
            q2 = harville_ilk2(q)
            edge = p2 / np.maximum(q2, 1e-6)
            top_i = int(np.argmax(p2))
            pl_kollari["1A Plase Top-1 (Secicisiz)"][0].append(1.0)
            pl_kollari["1A Plase Top-1 (Secicisiz)"][1].append(float(kd["plase"].get(int(nos[top_i]), 0.0)))
            for lbl, eth, pth in [("1A Plase Edge>=1.05 & P>=0.25", 1.05, 0.25),
                                  ("1A Plase Edge>=1.12 & P>=0.25", 1.12, 0.25),
                                  ("1A Plase Edge>=1.20 & P>=0.20", 1.20, 0.20)]:
                mask = (edge >= eth) & (p2 >= pth)
                if mask.any():
                    cand = np.where(mask)[0]
                    best_i = int(cand[np.argmax(edge[cand])])
                    pl_kollari[lbl][0].append(1.0)
                    pl_kollari[lbl][1].append(float(kd["plase"].get(int(nos[best_i]), 0.0)))

        if kd["ikili"] and kd["saha"] >= 5:
            best_top = (0.0, None)
            best_ev = (0.0, None)
            for i in range(len(nos)):
                for j in range(i + 1, len(nos)):
                    pi = p[i] * p[j] / (1.0 - p[i] + 1e-9) + p[j] * p[i] / (1.0 - p[j] + 1e-9)
                    qi = q[i] * q[j] / (1.0 - q[i] + 1e-9) + q[j] * q[i] / (1.0 - q[j] + 1e-9)
                    ev = pi * (0.755 / max(qi, 1e-4))
                    cmb = frozenset((int(nos[i]), int(nos[j])))
                    if pi > best_top[0]:
                        best_top = (pi, cmb)
                    if ev > best_ev[0]:
                        best_ev = (ev, cmb)
            if best_top[1] is not None:
                ik_kollari["1A Ikili Top-1 (Secicisiz)"][0].append(1.0)
                ik_kollari["1A Ikili Top-1 (Secicisiz)"][1].append(float(kd["ikili"].get(best_top[1], 0.0)))
            for lbl, th in [("1A Ikili EV>=1.05 (1 kombo)", 1.05),
                            ("1A Ikili EV>=1.15 (1 kombo)", 1.15),
                            ("1A Ikili EV>=1.25 (1 kombo)", 1.25)]:
                if best_ev[0] >= th and best_ev[1] is not None:
                    ik_kollari[lbl][0].append(1.0)
                    ik_kollari[lbl][1].append(float(kd["ikili"].get(best_ev[1], 0.0)))

    # 1A CIFTE (yalniz 2025-2026 ardisik kosular, birim=1.00 TL 2026'da dogrulandi)
    cf_kollari = {"1A Cifte Top-1xTop-1 (Secicisiz)": ([], []),
                  "1A Cifte EV>=1.05": ([], []),
                  "1A Cifte EV>=1.15": ([], []),
                  "1A Cifte EV>=1.25": ([], [])}
    for (_, _), seq_list in kart_1a.items():
        seq_list.sort()
        for idx_k in range(len(seq_list) - 1):
            kno1, rk1 = seq_list[idx_k]
            kno2, rk2 = seq_list[idx_k + 1]
            if kno2 != kno1 + 1:
                continue
            d1, d2 = kosu_1a[rk1], kosu_1a[rk2]
            if not d2["cifte"]:
                continue
            # odeme haritasi
            def _cifte_odul(n1, n2):
                for (s1, s2), v in d2["cifte"].items():
                    if n1 in s1 and n2 in s2:
                        return float(v)
                return 0.0
            i1, i2 = int(np.argmax(d1["p"])), int(np.argmax(d2["p"]))
            cf_kollari["1A Cifte Top-1xTop-1 (Secicisiz)"][0].append(1.0)
            cf_kollari["1A Cifte Top-1xTop-1 (Secicisiz)"][1].append(_cifte_odul(int(d1["nos"][i1]), int(d2["nos"][i2])))

            ev_mat = np.outer(d1["p"], d2["p"]) * (0.728 / np.maximum(np.outer(d1["q"], d2["q"]), 1e-4))
            b_idx = np.unravel_index(int(np.argmax(ev_mat)), ev_mat.shape)
            b_ev = float(ev_mat[b_idx])
            for lbl, th in [("1A Cifte EV>=1.05", 1.05), ("1A Cifte EV>=1.15", 1.15), ("1A Cifte EV>=1.25", 1.25)]:
                if b_ev >= th:
                    cf_kollari[lbl][0].append(1.0)
                    cf_kollari[lbl][1].append(_cifte_odul(int(d1["nos"][b_idx[0]]), int(d2["nos"][b_idx[1]])))

    for grup in (pl_kollari, ik_kollari, cf_kollari):
        for lbl, (m_l, o_l) in grup.items():
            rapor["1A"].append(istatistik_satir(lbl, m_l, o_l))

    # --- EVREN 1B: %100 CANLI 5-DK-KALA DEFTER.CSV (2026-07-01 .. 2026-12-15) ---
    dft = pd.read_csv(KOK / "veri" / "defter.csv", low_memory=False)
    dft = dft[dft["sonuclandi"].notna()].copy()
    for c in ("race_kod", "no", "oran", "agf1", "ganyan_kapanis", "kazandi"):
        dft[c] = pd.to_numeric(dft[c], errors="coerce")
    dft = dft.dropna(subset=["race_kod", "no", "oran", "ganyan_kapanis"]).copy()
    f_zb = f[["race_kod", "no", "irk", "zengin_bot1"]].drop_duplicates(["race_kod", "no"])
    dft = dft.merge(f_zb, on=["race_kod", "no"], how="inner", suffixes=("", "_f"))

    # Canli defter kosulari uzerinde H_TAM
    dft["p_v2"] = np.nan
    for rk, g in dft.groupby("race_kod", sort=False):
        if len(g) < 4 or not (g["oran"] > 1).all():
            continue
        irk = str(g["irk"].iloc[0])
        if irk not in modeller:
            continue
        m = modeller[irk]
        st, sz = np.array([0]), np.array([len(g)])
        pz = g["zengin_bot1"].to_numpy(float)
        pm = devig(g["oran"].to_numpy(float), st, sz)
        ag = g["agf1"].to_numpy(float)
        if np.isfinite(ag).all() and 98 <= ag.sum() <= 102:
            pa = ag / ag.sum()
            ht = m["h_tam"]
            sc = ht[0] * np.log(pz + EPS) + ht[1] * np.log(pm + EPS) + ht[2] * np.log(pa + EPS)
        else:
            hk = m["h_kamu"]
            sc = hk[0] * np.log(pz + EPS) + hk[1] * np.log(pm + EPS)
        dft.loc[g.index, "p_v2"] = seg_softmax(sc, st, sz)

    live_kollari = {
        "1B Canli Ganyan Top-1 (Ekuri Dahil)": ([], []),
        "1B Canli Ganyan EV>=1.05 (Oran*P_v2)": ([], []),
        "1B Canli Ganyan EV>=1.15": ([], []),
        "1B Canli Plase Top-1 (saha>=7)": ([], []),
        "1B Canli Plase Edge>=1.05 & P>=0.25": ([], []),
        "1B Canli Plase Edge>=1.12 & P>=0.25": ([], []),
        "1B Canli Ikili Top-1": ([], []),
        "1B Canli Ikili EV>=1.10": ([], []),
    }
    for rk, g in dft.groupby("race_kod", sort=False):
        if g["p_v2"].isna().any():
            continue
        g = g.sort_values("no")
        nos = g["no"].to_numpy(int)
        pv = g["p_v2"].to_numpy(float)
        oran = g["oran"].to_numpy(float)
        kap = g["ganyan_kapanis"].to_numpy(float)
        st, sz = np.array([0]), np.array([len(g)])
        qm = devig(oran, st, sz)
        ag = g["agf1"].to_numpy(float)
        if np.isfinite(ag).all() and ag.sum() > 0:
            qv = 0.5 * qm + 0.5 * (ag / ag.sum())
        else:
            qv = qm

        tm = tmap.get(int(rk), {})
        kaz = tm.get("kaz", set())
        ek_grp = tm.get("ekuri", [])
        if not kaz:
            continue

        def _gan_odul(at_no, idx_at):
            win = (at_no in kaz) or any(at_no in gr and (kaz & gr) for gr in ek_grp)
            return float(kap[idx_at]) if win else 0.0

        top_i = int(np.argmax(pv))
        live_kollari["1B Canli Ganyan Top-1 (Ekuri Dahil)"][0].append(1.0)
        live_kollari["1B Canli Ganyan Top-1 (Ekuri Dahil)"][1].append(_gan_odul(int(nos[top_i]), top_i))

        ev_g = pv * oran
        b_g = int(np.argmax(ev_g))
        for lbl, th in [("1B Canli Ganyan EV>=1.05 (Oran*P_v2)", 1.05), ("1B Canli Ganyan EV>=1.15", 1.15)]:
            if ev_g[b_g] >= th and pv[b_g] >= 0.12:
                live_kollari[lbl][0].append(1.0)
                live_kollari[lbl][1].append(_gan_odul(int(nos[b_g]), b_g))

        if len(nos) >= 7 and tm.get("plase"):
            p2 = harville_ilk2(pv)
            q2 = harville_ilk2(qv)
            edge = p2 / np.maximum(q2, 1e-6)
            ti = int(np.argmax(p2))
            live_kollari["1B Canli Plase Top-1 (saha>=7)"][0].append(1.0)
            live_kollari["1B Canli Plase Top-1 (saha>=7)"][1].append(float(tm["plase"].get(int(nos[ti]), 0.0)))
            for lbl, eth in [("1B Canli Plase Edge>=1.05 & P>=0.25", 1.05),
                             ("1B Canli Plase Edge>=1.12 & P>=0.25", 1.12)]:
                mask = (edge >= eth) & (p2 >= 0.25)
                if mask.any():
                    cand = np.where(mask)[0]
                    bi = int(cand[np.argmax(edge[cand])])
                    live_kollari[lbl][0].append(1.0)
                    live_kollari[lbl][1].append(float(tm["plase"].get(int(nos[bi]), 0.0)))

        if tm.get("ikili") and len(nos) >= 5:
            bt = (0.0, None)
            be = (0.0, None)
            for i in range(len(nos)):
                for j in range(i + 1, len(nos)):
                    pi = pv[i] * pv[j] / (1.0 - pv[i] + 1e-9) + pv[j] * pv[i] / (1.0 - pv[j] + 1e-9)
                    qi = qv[i] * qv[j] / (1.0 - qv[i] + 1e-9) + qv[j] * qv[i] / (1.0 - qv[j] + 1e-9)
                    ev = pi * (0.755 / max(qi, 1e-4))
                    cmb = frozenset((int(nos[i]), int(nos[j])))
                    if pi > bt[0]:
                        bt = (pi, cmb)
                    if ev > be[0]:
                        be = (ev, cmb)
            if bt[1] is not None:
                live_kollari["1B Canli Ikili Top-1"][0].append(1.0)
                live_kollari["1B Canli Ikili Top-1"][1].append(float(tm["ikili"].get(bt[1], 0.0)))
            if be[0] >= 1.10 and be[1] is not None:
                live_kollari["1B Canli Ikili EV>=1.10"][0].append(1.0)
                live_kollari["1B Canli Ikili EV>=1.10"][1].append(float(tm["ikili"].get(be[1], 0.0)))

    for lbl, (m_l, o_l) in live_kollari.items():
        rapor["1B"].append(istatistik_satir(lbl, m_l, o_l))
    return rapor


# ------------------------- 5. CEPHE 2: ALTILI GANYAN -------------------------
def _ekuri_temizle_liste(at_puan, ek_grp):
    """at_puan: [(no, p), ...] -> ayni ekuriden yalniz en yuksek puanli kalir (temsil tek)."""
    if not ek_grp:
        return at_puan
    p_map = dict(at_puan)
    cikar = set()
    for gr in ek_grp:
        mevcut = [n for n in gr if n in p_map]
        if len(mevcut) >= 2:
            tut = max(mevcut, key=lambda n: p_map[n])
            for n in mevcut:
                if n != tut:
                    cikar.add(n)
    return [(n, p) for n, p in at_puan if n not in cikar]


def _paket_olustur(ayak_data, hedef_kombo, eta=0.35, min_kombo=64):
    """
    ayak_data: 6 ayak icin [(no, p_v2, q_agf), ...] (ekuri temizlenmis).
    Hedef: P(c) * (T_est(c)^eta) degerini maksimize eden dikdortgen veya 2-3 parcali ABC paketi.
    """
    # Her ayakta deger skoru = p * (1/max(q, 0.008))^eta
    # Acgozlu sirt cantasi uzerinden dinamik secim
    def _acgozlu_deger(listeler, max_k):
        sir = [sorted(lst, key=lambda x: -(x[1] / (max(x[2], 0.008) ** eta))) for lst in listeler]
        k = [1] * 6
        while True:
            cur = 1
            for x in k:
                cur *= x
            best_i, best_r = None, -1.0
            for i in range(6):
                if k[i] >= len(sir[i]):
                    continue
                if cur // k[i] * (k[i] + 1) > max_k:
                    continue
                _, p_next, q_next = sir[i][k[i]]
                val_next = p_next / (max(q_next, 0.008) ** eta)
                P_i = sum(x[1] for x in sir[i][:k[i]])
                gain = np.log(1.0 + val_next / max(P_i, 1e-9))
                cost = np.log((k[i] + 1) / k[i])
                if gain / cost > best_r:
                    best_r, best_i = gain / cost, i
            if best_i is None:
                break
            k[best_i] += 1
        return [set(no for no, _, _ in sir[i][:k[i]]) for i in range(6)], sir

    tek_sec, sir = _acgozlu_deger(ayak_data, max(min_kombo, int(hedef_kombo)))
    tek_kombo = int(np.prod([len(s) for s in tek_sec]))

    # Tek kuponun beklenen deger skoru
    def _paket_skor(kupon_list):
        birlesik = set()
        # Altili olasiligi + ortalama EV
        # Yaklasik: her ayaktaki birlesik kapsama gore P(6/6) ve çöp filtre kazanci
        import itertools
        tum = set()
        for kup in kupon_list:
            for c in itertools.product(*kup):
                tum.add(c)
        return len(tum), tum

    # Eger hedef_kombo >= 250 ise 2-parcali (Ana + Yikim) paketi dene
    if hedef_kombo >= 250:
        # En zayif/sahte favorili (agf_fav - p_fav en yuksek) 2 ayagi bul
        yikim_skor = []
        for i in range(6):
            by_q = max(ayak_data[i], key=lambda x: x[2])
            by_p = max(ayak_data[i], key=lambda x: x[1])
            fark = by_q[2] - dict((n, p) for n, p, _ in ayak_data[i]).get(by_q[0], 0.0)
            yikim_skor.append((fark, i, by_q[0], by_p[0]))
        yikim_skor.sort(reverse=True)
        _, i_yik, q_fav_no, _ = yikim_skor[0]

        # Parca 1 (%65 butce): normal deger kuponu
        k1, _ = _acgozlu_deger(ayak_data, max(48, int(hedef_kombo * 0.65)))
        # Parca 2 (%35 butce): i_yik ayaginda halkin favorisi DISARIDA birakilarak surpriz/deger arayisi
        alt_data = list(ayak_data)
        kalan = [x for x in ayak_data[i_yik] if x[0] != q_fav_no]
        if len(kalan) >= 2:
            alt_data[i_yik] = kalan
            k2, _ = _acgozlu_deger(alt_data, max(24, int(hedef_kombo * 0.35)))
            # Kiyasla: tek kupon vs 2 parca (eger kombo <= 2000 ise kesin EV hesabi)
            # Pratik kural: 2 parcali paket ayni bütcede tek kuponun disinda yeni degerli kombinasyonlar aciyor mu?
            p_maps = [dict((n, p) for n, p, _ in ad) for ad in ayak_data]
            q_maps = [dict((n, q) for n, _, q in ad) for ad in ayak_data]

            def _ev_toplam(kup_setleri):
                # Kesişen kombinasyonları bir kez say (küçük kuponlarda)
                tot_ev, tot_p = 0.0, 0.0
                if sum(np.prod([len(x) for x in kp]) for kp in kup_setleri) <= 6000:
                    seen = set()
                    import itertools
                    for kp in kup_setleri:
                        for c in itertools.product(*kp):
                            if c in seen:
                                continue
                            seen.add(c)
                            pc = 1.0; qc = 1.0
                            for ai, no in enumerate(c):
                                pc *= p_maps[ai][no]; qc *= max(q_maps[ai][no], 0.005)
                            tot_p += pc
                            tot_ev += pc / (qc ** eta)
                    return tot_ev, len(seen)
                return 0.0, 0

            ev_tek, n_tek = _ev_toplam([tek_sec])
            ev_par, n_par = _ev_toplam([k1, k2])
            if ev_tek > 0 and ev_par > ev_tek * 1.10 and n_par > 0:
                return [k1, k2], n_par, "parcali"

    return [tek_sec], tek_kombo, "tek"


def _kupon_tutar_mi(kupon_list, kaz_kumeleri):
    for kp in kupon_list:
        if all(bool(kp[i] & kaz_kumeleri[i]) for i in range(6)):
            return True
    return False


def cephe2_olc(f, modeller, ham):
    print("[5/6] CEPHE 2 (Altili: Evren 2A Canli + Evren 2B 2025-26 AGF OOS) olculuyor...")
    tmap = ham["temettu_map"]
    tm_csv = pd.read_csv(KOK / "veri" / "altili_temettu.csv")
    tm_csv["tem_n"] = pd.to_numeric(tm_csv["temettu"], errors="coerce")
    tm_csv["dev_n"] = pd.to_numeric(tm_csv["devir"], errors="coerce").fillna(0.0)
    tm_canli = {(r["tarih"], r["pist"], int(r["seq"])): (float(r["tem_n"]), float(r["dev_n"]))
                for _, r in tm_csv.dropna(subset=["tem_n"]).iterrows()}

    alt_tam = pd.read_csv(KOK / "veri" / "altili_tam.csv", low_memory=False)
    alt_tam["tarih_iso"] = pd.to_datetime(alt_tam["tarih"], format="%d/%m/%Y", errors="coerce").dt.strftime("%Y-%m-%d")
    alt_tam["tem_n"] = pd.to_numeric(alt_tam["t6"], errors="coerce") if "t6" in alt_tam.columns else pd.to_numeric(alt_tam.get("temettu"), errors="coerce")
    alt_tam["dev_n"] = (pd.to_numeric(alt_tam["devir"], errors="coerce").fillna(0.0)
                        if "devir" in alt_tam.columns else 0.0)
    tm_arsiv = {}
    for _, r in alt_tam.dropna(subset=["tem_n"]).iterrows():
        tm_arsiv[(r["tarih_iso"], str(r["pist"]).upper(), int(r["seq"]))] = (float(r["tem_n"]), float(r["dev_n"]))

    # f uzerinden race_kod -> satir tablosu
    f_rk = {int(rk): g.sort_values("no") for rk, g in f.groupby("race_kod", sort=False)}
    olay_2a, olay_2b = [], []

    # 2024 kalibrasyon esiklerini bul (yikim_skoru p25/p75 ve temettu olcegi)
    val_yikim, val_tb, val_tgercek = [], [], []
    for pa in ham["prog_altili"]:
        if not pa["tarih"].startswith("2024-"):
            continue
        key = (pa["tarih"], pa["pist"], pa["seq"])
        tem_info = tm_arsiv.get(key)
        if not tem_info or tem_info[0] <= 0:
            continue
        legs_g = []
        ok = True
        for rk in pa["legs"]:
            g = f_rk.get(rk)
            if g is None or g["zengin_bot1"].isna().any():
                ok = False; break
            ag = np.array([ham["prog_agf2"].get((rk, int(n)), np.nan) if pa["seq"] == 2 else np.nan for n in g["no"]], float)
            if not np.isfinite(ag).all():
                ag = pd.to_numeric(g["agf1"], errors="coerce").to_numpy(float)
            if not np.isfinite(ag).all() or not (98 <= ag.sum() <= 102):
                ok = False; break
            ag = ag / ag.sum()
            m = modeller[str(g["irk"].iloc[0])]
            st, sz = np.array([0]), np.array([len(g)])
            ha = m["h_agf"]
            pv = seg_softmax(ha[0] * np.log(g["zengin_bot1"].to_numpy(float) + EPS) + ha[1] * np.log(ag + EPS), st, sz)
            legs_g.append((g["no"].to_numpy(int), pv, ag))
        if not ok:
            continue
        yik = sum(max(0.0, float(ag[np.argmax(ag)] - pv[np.argmax(ag)])) + 0.5 * float(np.abs(pv - ag).sum())
                  for _, pv, ag in legs_g) + (0.5 if tem_info[1] > 0 else 0.0)
        bek_q = float(np.prod([float((pv * ag).sum()) for _, pv, ag in legs_g]))
        tb = (0.514 * 1.25 + tem_info[1] * 0.0001) / max(bek_q, 1e-7)
        val_yikim.append(yik); val_tb.append(tb); val_tgercek.append(tem_info[0])

    q25_yik = float(np.percentile(val_yikim, 25)) if val_yikim else 0.6
    q75_yik = float(np.percentile(val_yikim, 75)) if val_yikim else 1.2
    olcek_t = float(np.median(np.array(val_tgercek) / np.maximum(np.array(val_tb), 1.0))) if val_tb else 1.0
    print(f"    2024 Kalibrasyon -> yikim p25={q25_yik:.3f}, p75={q75_yik:.3f}, T_bulten olcek={olcek_t:.2f}x")

    # --- EVREN 2A: CANLI KUPON ANI (altili_kupon_ani.csv, dk_grup==30) ---
    ani = pd.read_csv(KOK / "veri" / "altili_kupon_ani.csv", low_memory=False)
    for c in ("seq", "dk_grup", "ayak", "race_kod", "no", "bot1", "bot2", "kamu", "oran", "dk_kala"):
        ani[c] = pd.to_numeric(ani[c], errors="coerce")
    ani30 = ani[ani["dk_grup"] == 30].copy()

    olog = pd.read_csv(KOK / "veri" / "altili_oran_log.csv", low_memory=False)
    olog["race_kod"] = pd.to_numeric(olog["race_kod"], errors="coerce")
    olog["no"] = pd.to_numeric(olog["no"], errors="coerce")
    olog["agf1"] = pd.to_numeric(olog["agf1"], errors="coerce")
    agf_olog = olog.dropna(subset=["agf1"]).groupby(["race_kod", "no"])["agf1"].first().to_dict()

    son_2a = {
        "v1 acgozlu900 (kontrol)": ([], [], []),
        "v1 bot1_900 (kontrol)": ([], [], []),
        "v2 Saf Kalibrasyon (AGF+ZenginBot1 900)": ([], [], []),
        "v2 Cuzdan Kolu (150-1500 TL Dinamik EV)": ([], [], []),
        "v2 Hucum Kolu (300-4500 TL Dinamik EV)": ([], [], []),
        "v2 Hucum - Yalniz A Sinifi Bultenler": ([], [], []),
    }
    paket_tipleri = {"tek": 0, "parcali": 0}

    for (tarih, pist, seq), pen in ani30.groupby(["tarih", "pist", "seq"]):
        if pen["ayak"].nunique() != 6:
            continue
        tem_info = tm_canli.get((tarih, pist, int(seq)))
        if not tem_info or tem_info[0] <= 0:
            continue
        tem_tl, dev_tl = tem_info
        birim = ro.birim_fiyat(pist)

        v1_b2_ayak, v1_b1_ayak, v2_ayak, kaz_kum = [], [], [], []
        ok = True
        for a in range(1, 7):
            sr = pen[pen["ayak"] == a].sort_values("no")
            if sr.empty or sr["race_kod"].isna().any():
                ok = False; break
            rk = int(sr["race_kod"].iloc[0])
            tm = tmap.get(rk, {})
            kaz = tm.get("kaz", set())
            if not kaz:
                ok = False; break
            ek_grp = tm.get("ekuri", [])
            kaz_gen = set(kaz)
            for gr in ek_grp:
                if kaz & gr:
                    kaz_gen |= gr
            kaz_kum.append(kaz_gen)

            g_f = f_rk.get(rk)
            if g_f is None or g_f["zengin_bot1"].isna().any():
                ok = False; break
            zb_map = dict(zip(g_f["no"].astype(int), g_f["zengin_bot1"].astype(float)))
            irk = str(g_f["irk"].iloc[0])
            m = modeller[irk]

            nos = sr["no"].to_numpy(int)
            b2_v1 = sr["bot2"].to_numpy(float)
            b1_v1 = sr["bot1"].to_numpy(float)
            km_v1 = sr["kamu"].to_numpy(float)
            dk_k = float(sr["dk_kala"].iloc[0]) if pd.notna(sr["dk_kala"].iloc[0]) else 90.0

            ag = np.array([agf_olog.get((rk, int(n)), np.nan) for n in nos], float)
            if not np.isfinite(ag).all():
                ag_f_map = dict(zip(g_f["no"].astype(int), pd.to_numeric(g_f["agf1"], errors="coerce")))
                ag = np.array([ag_f_map.get(int(n), np.nan) for n in nos], float)
            if not np.isfinite(ag).all() or ag.sum() <= 0:
                ag = km_v1.copy()
            ag = np.maximum(ag / ag.sum(), 1e-6)
            zb = np.array([zb_map.get(int(n), 1e-4) for n in nos], float)
            st, sz = np.array([0]), np.array([len(nos)])

            if dk_k <= 45 and np.isfinite(km_v1).all() and (km_v1 > 0).all():
                ht = m["h_tam"]
                sc = ht[0] * np.log(zb + EPS) + ht[1] * np.log(km_v1 + EPS) + ht[2] * np.log(ag + EPS)
            else:
                ha = m["h_agf"]
                sc = ha[0] * np.log(zb + EPS) + ha[1] * np.log(ag + EPS)
            pv2 = seg_softmax(sc, st, sz)

            v1_b2_ayak.append(_ekuri_temizle_liste(list(zip(nos, b2_v1)), ek_grp))
            v1_b1_ayak.append(_ekuri_temizle_liste(list(zip(nos, b1_v1)), ek_grp))

            # v2 ekuri temizleme (hem p hem q korunarak)
            p_temiz = _ekuri_temizle_liste(list(zip(nos, pv2)), ek_grp)
            q_map = dict(zip(nos, ag))
            v2_ayak.append([(n, p_val, q_map[n]) for n, p_val in p_temiz])

        if not ok:
            continue

        # Bulten sinifi (A/B/C) ve Taban Tahmini Ikramiye
        yik = sum(max(0.0, float(max(x[2] for x in ad) - dict((n, p) for n, p, _ in ad).get(max(ad, key=lambda x: x[2])[0], 0.0)))
                  + 0.5 * float(sum(abs(p - q) for _, p, q in ad)) for ad in v2_ayak) + (0.5 if dev_tl > 0 else 0.0)
        sinif = "A" if yik >= q75_yik else ("C" if yik <= q25_yik else "B")
        bek_q = float(np.prod([sum(p * q for _, p, q in ad) for ad in v2_ayak]))
        t_bulten = olcek_t * (0.514 * 1.25) / max(bek_q, 1e-7) + dev_tl * 0.0005

        # Kol 0: v1 kontrolleri (900 kombo acgozlu)
        k_v1b2 = kupon_kur_acgozlu(v1_b2_ayak, 900)
        m_v1b2 = int(np.prod([len(s) for s in k_v1b2])) * birim
        o_v1b2 = tem_tl if _kupon_tutar_mi([k_v1b2], kaz_kum) else 0.0
        son_2a["v1 acgozlu900 (kontrol)"][0].append(m_v1b2)
        son_2a["v1 acgozlu900 (kontrol)"][1].append(o_v1b2)
        son_2a["v1 acgozlu900 (kontrol)"][2].append(sinif)

        k_v1b1 = kupon_kur_acgozlu(v1_b1_ayak, 900)
        m_v1b1 = int(np.prod([len(s) for s in k_v1b1])) * birim
        o_v1b1 = tem_tl if _kupon_tutar_mi([k_v1b1], kaz_kum) else 0.0
        son_2a["v1 bot1_900 (kontrol)"][0].append(m_v1b1)
        son_2a["v1 bot1_900 (kontrol)"][1].append(o_v1b1)
        son_2a["v1 bot1_900 (kontrol)"][2].append(sinif)

        # Kol 1: v2 Saf Kalibrasyon (900 kombo acgozlu)
        k_v2_900 = kupon_kur_acgozlu([[(n, p) for n, p, _ in ad] for ad in v2_ayak], 900)
        m_v2_900 = int(np.prod([len(s) for s in k_v2_900])) * birim
        o_v2_900 = tem_tl if _kupon_tutar_mi([k_v2_900], kaz_kum) else 0.0
        son_2a["v2 Saf Kalibrasyon (AGF+ZenginBot1 900)"][0].append(m_v2_900)
        son_2a["v2 Saf Kalibrasyon (AGF+ZenginBot1 900)"][1].append(o_v2_900)
        son_2a["v2 Saf Kalibrasyon (AGF+ZenginBot1 900)"][2].append(sinif)

        # Kol 2: v2 Cuzdan (150 - 1500 TL)
        b_cuz = float(np.clip(0.035 * t_bulten, 150.0, 1500.0))
        if sinif == "C":
            b_cuz = min(b_cuz, 320.0)
        pak_c, kom_c, tip_c = _paket_olustur(v2_ayak, b_cuz / birim, eta=0.35)
        paket_tipleri[tip_c] += 1
        m_c = kom_c * birim
        o_c = tem_tl if _kupon_tutar_mi(pak_c, kaz_kum) else 0.0
        son_2a["v2 Cuzdan Kolu (150-1500 TL Dinamik EV)"][0].append(m_c)
        son_2a["v2 Cuzdan Kolu (150-1500 TL Dinamik EV)"][1].append(o_c)
        son_2a["v2 Cuzdan Kolu (150-1500 TL Dinamik EV)"][2].append(sinif)

        # Kol 3: v2 Hucum (300 - 4500 TL)
        b_huc = float(np.clip(0.08 * t_bulten, 300.0, 4500.0))
        if sinif == "C":
            b_huc = min(b_huc, 500.0)
        pak_h, kom_h, _ = _paket_olustur(v2_ayak, b_huc / birim, eta=0.40)
        m_h = kom_h * birim
        o_h = tem_tl if _kupon_tutar_mi(pak_h, kaz_kum) else 0.0
        son_2a["v2 Hucum Kolu (300-4500 TL Dinamik EV)"][0].append(m_h)
        son_2a["v2 Hucum Kolu (300-4500 TL Dinamik EV)"][1].append(o_h)
        son_2a["v2 Hucum Kolu (300-4500 TL Dinamik EV)"][2].append(sinif)

        if sinif == "A":
            son_2a["v2 Hucum - Yalniz A Sinifi Bultenler"][0].append(m_h)
            son_2a["v2 Hucum - Yalniz A Sinifi Bultenler"][1].append(o_h)
            son_2a["v2 Hucum - Yalniz A Sinifi Bultenler"][2].append(sinif)

    tab_2a = [istatistik_satir(k, v[0], v[1]) for k, v in son_2a.items()]

    # --- EVREN 2B: 2025-2026 GENIS AGF OOS (~600+ ALTILI, KAPANIS ORANI YOK) ---
    son_2b = {
        "2B v2 Saf AGF+ZenginBot1 (900 kombo)": ([], []),
        "2B v2 Cuzdan Kolu (150-1500 TL)": ([], []),
        "2B v2 Hucum Kolu (300-4500 TL)": ([], []),
        "2B v2 Hucum - Yalniz A Sinifi": ([], []),
    }
    for pa in ham["prog_altili"]:
        if not (pa["tarih"].startswith("2025-") or pa["tarih"].startswith("2026-")):
            continue
        key = (pa["tarih"], pa["pist"], pa["seq"])
        tem_info = tm_canli.get(key) or tm_arsiv.get(key)
        if not tem_info or tem_info[0] <= 0:
            continue
        tem_tl, dev_tl = tem_info
        birim = ro.birim_fiyat(pa["pist"])
        v2_ayak, kaz_kum = [], []
        ok = True
        for rk in pa["legs"]:
            g = f_rk.get(rk)
            tm = tmap.get(rk, {})
            kaz = tm.get("kaz", set())
            if g is None or not kaz or g["zengin_bot1"].isna().any():
                ok = False; break
            ek_grp = tm.get("ekuri", [])
            kaz_gen = set(kaz)
            for gr in ek_grp:
                if kaz & gr:
                    kaz_gen |= gr
            kaz_kum.append(kaz_gen)

            ag = np.array([ham["prog_agf2"].get((rk, int(n)), np.nan) if pa["seq"] == 2 else np.nan for n in g["no"]], float)
            if not np.isfinite(ag).all():
                ag = pd.to_numeric(g["agf1"], errors="coerce").to_numpy(float)
            if not np.isfinite(ag).all() or not (98 <= ag.sum() <= 102):
                ok = False; break
            ag = np.maximum(ag / ag.sum(), 1e-6)
            m = modeller[str(g["irk"].iloc[0])]
            st, sz = np.array([0]), np.array([len(g)])
            ha = m["h_agf"]
            pv = seg_softmax(ha[0] * np.log(g["zengin_bot1"].to_numpy(float) + EPS) + ha[1] * np.log(ag + EPS), st, sz)
            nos = g["no"].to_numpy(int)
            p_temiz = _ekuri_temizle_liste(list(zip(nos, pv)), ek_grp)
            q_map = dict(zip(nos, ag))
            v2_ayak.append([(n, p_val, q_map[n]) for n, p_val in p_temiz])
        if not ok:
            continue

        yik = sum(max(0.0, float(max(x[2] for x in ad) - dict((n, p) for n, p, _ in ad).get(max(ad, key=lambda x: x[2])[0], 0.0)))
                  + 0.5 * float(sum(abs(p - q) for _, p, q in ad)) for ad in v2_ayak) + (0.5 if dev_tl > 0 else 0.0)
        sinif = "A" if yik >= q75_yik else ("C" if yik <= q25_yik else "B")
        bek_q = float(np.prod([sum(p * q for _, p, q in ad) for ad in v2_ayak]))
        t_bulten = olcek_t * (0.514 * 1.25) / max(bek_q, 1e-7) + dev_tl * 0.0005

        k900 = kupon_kur_acgozlu([[(n, p) for n, p, _ in ad] for ad in v2_ayak], 900)
        son_2b["2B v2 Saf AGF+ZenginBot1 (900 kombo)"][0].append(int(np.prod([len(s) for s in k900])) * birim)
        son_2b["2B v2 Saf AGF+ZenginBot1 (900 kombo)"][1].append(tem_tl if _kupon_tutar_mi([k900], kaz_kum) else 0.0)

        b_c = float(np.clip(0.035 * t_bulten, 150.0, 1500.0))
        if sinif == "C": b_c = min(b_c, 320.0)
        pak_c, kom_c, _ = _paket_olustur(v2_ayak, b_c / birim, eta=0.35)
        son_2b["2B v2 Cuzdan Kolu (150-1500 TL)"][0].append(kom_c * birim)
        son_2b["2B v2 Cuzdan Kolu (150-1500 TL)"][1].append(tem_tl if _kupon_tutar_mi(pak_c, kaz_kum) else 0.0)

        b_h = float(np.clip(0.08 * t_bulten, 300.0, 4500.0))
        if sinif == "C": b_h = min(b_h, 500.0)
        pak_h, kom_h, _ = _paket_olustur(v2_ayak, b_h / birim, eta=0.40)
        m_h = kom_h * birim
        o_h = tem_tl if _kupon_tutar_mi(pak_h, kaz_kum) else 0.0
        son_2b["2B v2 Hucum Kolu (300-4500 TL)"][0].append(m_h)
        son_2b["2B v2 Hucum Kolu (300-4500 TL)"][1].append(o_h)
        if sinif == "A":
            son_2b["2B v2 Hucum - Yalniz A Sinifi"][0].append(m_h)
            son_2b["2B v2 Hucum - Yalniz A Sinifi"][1].append(o_h)

    tab_2b = [istatistik_satir(k, v[0], v[1]) for k, v in son_2b.items()]
    return tab_2a, tab_2b, paket_tipleri


# ------------------------- 6. RAPOR YAZIMI -------------------------
def _md_tablo(satirlar):
    L = [
        "| Strateji / Kol | n | İsabet (%) | Ort. Kupon | Toplam Bedel | Toplam Ödül | Net (TL) | ROI % | %95 GA | ROI[-1] | ROI[-3] |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for r in satirlar:
        L.append(
            f"| {r['ad']} | {r['n']:,} | {r['isabet']:,} ({r['isabet_pct']:.1f}%) | "
            f"{r['ort']:,.1f} | {r['bedel']:,.1f} | {r['odul']:,.1f} | {r['net']:+,.1f} | "
            f"**{r['roi']:+.1f}%** | [{r['ga_alt']:+.1f}%, {r['ga_ust']:+.1f}%] | "
            f"{r['roi_m1']:+.1f}% | {r['roi_m3']:+.1f}% |"
        )
    return "\n".join(L)


def main():
    t0 = time.time()
    ham = ham_cache_yukle_veya_kur()
    f = ozellik_hazirla(ham)
    modeller, f = egit_modeller(f)
    r1 = cephe1_olc(f, modeller, ham)
    tab_2a, tab_2b, ptip = cephe2_olc(f, modeller, ham)

    print("[6/6] FAZ0_KANIT_SONUCLARI.md yaziliyor...")
    md = [
        "# v2 Faz 0 Çıplak Kanıt Testi Sonuçları (Sızıntısız)",
        f"\n- **Çalıştırma Süresi:** {time.time() - t0:.1f} sn · **Bootstrap:** {BOOT:,} tekrar (tohum `{TOHUM}`)",
        f"- **Eğitim Kilidi:** `ZenginBot1` (35+ özellik + 5 etkileşim) & pist `par/kulvar` yalnız `<=2023`; harman & eşikler yalnız `2024`; test `2025–2026`.",
        f"- **Paketleme Dağılımı (Evren 2A Cüzdan):** Tek kupon `{ptip['tek']}` · Parçalı (2 alt kupon) `{ptip['parcali']}`\n",
        "## CEPHE 1A — Düşük Vergili 4 Oyun (2025–2026 OOS · Yalnız AGF + ZenginBot1, K130 Yok)",
        _md_tablo(r1["1A"]),
        "\n## CEPHE 1B — Düşük Vergili Oyunlar (%100 Canlı 5-Dk-Kala `defter.csv`, 2026-07..12)",
        _md_tablo(r1["1B"]),
        "\n## CEPHE 2A — Altılı Ganyan (%100 Canlı Karar Anı `altili_kupon_ani.csv`, 2026-07..12)",
        _md_tablo(tab_2a),
        "\n## CEPHE 2B — Altılı Ganyan (2025–2026 Geniş OOS · Yalnız AGF + ZenginBot1, K130 Yok)",
        _md_tablo(tab_2b),
    ]
    out_path = V2 / "FAZ0_KANIT_SONUCLARI.md"
    out_path.write_text("\n".join(md), encoding="utf-8")
    print(f"TAMAM -> {out_path} ({time.time() - t0:.1f} sn)")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
