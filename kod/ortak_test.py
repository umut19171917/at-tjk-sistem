# -*- coding: utf-8 -*-
"""
ortak_test.py — BEKLEYENLER #32: ORTAK YENİDEN TEST. Elenen ve hiç kullanılmayan 16 parametre,
madde madde değil, BİRLİKTE. SALT-OKUNUR: yalnız `veri/ortak_test/` altına önbellek yazar.
Canlı akış, config, görev, kupon ve mevcut veri dosyaları DEĞİŞMEZ. KLASÖRÜN KOPYASINDA koşulur.

ÖLÇÜT: BEKLEYENLER #32'deki ön-kayıt (14 Ara 2026, commit f9dd55c). Tam metin orada; bu betik
onu harfiyen koda döker. Ön-kayıtta açık kalan ya da birebir olmayan noktalar MÜHÜRDEN ÖNCE
aşağıdaki gibi bağlandı (sınama çıktısı bunları ayrıca basar):

  Y1  EVREN: İngiliz + EXCL dışı + tek galip + >=4 at (ozellik.select_scope) + AGF TAM (koşunun
      bütün atlarında agf1 dolu VE |toplam - 100| <= 0,5) + kamu TAM (bütün atlarda
      ganyan_muhtemel > 1). NOT: K129'un gerçek evreni Arap koşularını da içeriyordu ve AGF'si
      eksik ATI düşürüp koşuyu tutuyordu; "(K129 evreni)" ifadesi bu yüzden birebir değil.
      Ön-kaydın açık tanımı uygulanır.
  Y2  Evren koşulu AGF'nin KULLANILDIĞI aşamalara uygulanır (harman 2024 ve TEST). bot1 ve
      GenişBot1 AGF kullanmaz; ikisi de mevcut bot1 gibi 2021-23 select_scope koşularının
      TAMAMINDA eğitilir.
  Y3  M1'in bot1'i = model.py / K128 tabanı (17 özellik, cezasız koşul logit). GenişBot1 aynı
      eğitim kümesinde; iki model yalnız özellik/biçim/ceza bakımından ayrışır.
  Y4  going_uygunluk / mesafe_uygunluk kodu git'te YOK (K33, git'ten önce silindi). K33 metninden
      kuruldu: going kovası = going_agirlik > 0; mesafe kovası = mes_kova; desen zemin_galip_oran.
      Kanıt (kazanmaya bakmadan): 2026-06-30'a kadarki kapsamda doluluk %87,8 / %76,6 = K33'ün
      kaydettiği. taki_kalkan (K32, ozellik.build_features) ve kulvar_uygunluk (K102,
      kulvar_tercih_test.kulvar_uygunluk_ekle) kodları BİREBİR çağrılır.
  Y5  Toplam oranlar (antrenör 30 gün, jokey x antrenör 365 gün, baba x zemin, anne-baba x zemin)
      YALNIZ ÖNCEKİ GÜNLERDEN; aynı günün koşuları dahil edilmez (en sıkı nokta-anında okuma).
  Y6  Geç çıkış: "N Boy" = N; "Yarım boy" = 0,5; "N Metre/Mt" = N / 2,4 (1 boy yaklaşık 2,4 m:
      Daily Racing Form sözlüğü, Racing TV — yaklaşık bir kabuldür). Alan boşsa 0 (ön-kayıt).
      Tempo pari: ırk x şehir x zemin x mesafe, <=2024 medyanı (K46: pist-fizik tabloları ırka
      duyarlı). SON800 "a-b" biçimindeyse iki değerin ortası.
  Y7  F2 spline: 13 mevcut sürekli z + 15 sürekli aday z, K128 `spline_genislet` (çeyrek
      düğümler, FIT kümesinden). İkili özellikler ve 5 etkileşim terimi doğrusal kalır.
  Y8  L2 ceza: amaç = -toplam log p(galip) + (lambda / 2) x toplam beta^2. lambda seçimi 2023
      koşularında bot1'in kendi log-loss'u ile (2021-22'de fit).
  Y9  Adım 3 grupları koşu düzeyinde: sınıf ailesi `sinif_ailesi()`; saha = koşan at sayısı;
      mesafe <1500 / 1500-1999 / >=2000; pist durumu going == 'Normal' / diğer — going'i boş
      koşular YALNIZ bu testten çıkar. Ek olarak (hüküm üretmeyen betimleme) tek genel tau satırı.
  Y10 Adım 4: theta, M0 skoru sabit (ofset) tutulup tek terim olarak 2021-24'te fit; GA koşu
      bootstrap ile (her tekrarda yeniden fit). Her bootstrap tohum 20261214 ile yeniden başlar.
  Y11 VERİ: katilim.csv anlık görüntüsü md5 = KATILIM_MD5 (14 Ara 2026 07:31). Ölçüm yalnız bu
      dosyayla koşar (veri kayması kapısı). Bu dosyada 14 Ara sonuçları yok.

KULLANIM (klasörün KOPYASINDA):
    python kod/ortak_test.py --hazirla        # özellik önbelleği -> veri/ortak_test/
    python kod/ortak_test.py --sinama         # kapsam + nokta-anında denetimi + çapa. SONUÇ YOK.
    python kod/ortak_test.py --olc --adim 2   # MÜHÜRDEN SONRA. 3 ve 4 için ayrı ayrı.
    python kod/ortak_test.py --kor --adim 2   # kör duman: kazananlar rastgele -> çıktı anlamsız
"""
import argparse
import hashlib
import json
import platform
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy.optimize import minimize

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
from ozellik import FEAT, load_katilim, build_features, select_scope, zscore_race  # noqa: E402
from model import race_struct, seg_softmax, devig, logloss, prep, fit_clogit        # noqa: E402
from model_deney import ETKILESIM, SUREKLI, spline_genislet                          # noqa: E402
from kulvar_tercih_test import kulvar_uygunluk_ekle                                  # noqa: E402
from duzlestir import zaman_sn                                                       # noqa: E402

# ------------------------------- MUHURLU SABITLER --------------------------------------
TOHUM = 20261214
BOOT = 10_000
ESIK = -0.0010
CEZA = (0.0, 0.1, 1.0, 10.0, 100.0)
AGF_TOL = 0.5
BOY_METRE = 2.4
TEST_BAS, TEST_SON = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-12-14")
KATILIM_MD5 = "9f23643f7d30453e16e2f2893d8f1560"
CAPA_TOL = 0.0005
K128_KESIM = pd.Timestamp("2026-08-18")    # K128'in okudugu ozellikli.csv'nin son gunu
K128_BEKLENEN = {"alpha": 0.190, "Bot2 OOS": 1.6987}
K129_SON_RACE = 226854                     # K129 anindaki altili_olasilik_bot1.csv sonu (K175-c)
K129_BEKLENEN = 1.7296
EPS = 1e-12

ADAY_SUREKLI = ["going_uygunluk", "mesafe_uygunluk", "kulvar_uygunluk",          # reddedilen 3
                "sinif_degisim", "mesafe_degisim", "kilo_degisim", "hp_degisim",  # katilim 8
                "apranti", "fazla_kilo_v", "antrenor_30g", "jokey_antrenor_365g",
                "gec_cikis", "tempo", "baba_zemin", "annebaba_zemin"]           # ham 4
ADAY_IKILI = ["taki_kalkan"]                                                    # reddedilen 1
ADAY = [c + "_z" for c in ADAY_SUREKLI] + ADAY_IKILI                            # 16
IKILI_MEVCUT = [c for c in FEAT if c not in SUREKLI]                            # 4
SUREKLI_GENIS = list(SUREKLI) + [c + "_z" for c in ADAY_SUREKLI]                # 28
ETK_AD = [f"etk_{a}__{b}" for a, b in ETKILESIM]                                # 5
ONBELLEK = KOK / "veri" / "ortak_test"
GRUPLAR = [("sınıf ailesi", "g_sinif"), ("saha", "g_saha"), ("mesafe", "g_mesafe"),
           ("pist durumu", "g_pist")]
ALTGRUP = [("H1 startta >=2 boy kaybeden", "h1"), ("H2 ilk koşu / zemine ilk çıkış x baba", "h2"),
           ("H3 sınıf düşüren", "h3")]


def md5(yol):
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


# ------------------------------------ HAM ALANLAR -----------------------------------------
def boy_coz(s):
    """GECCIKIS_BOY -> boy. Bos/None -> 0 (on-kayit: 'yoksa 0'). Cozulemezse NaN."""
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
    birim = m.group(2).strip()
    if birim.startswith("b"):
        return x
    if birim.startswith("m"):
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


def ham_oku(son_gun):
    """sonuclar JSON'larindan (son_gun dahil) at: GECCIKIS_BOY, ANNEBABA; kosu: SON800."""
    at, kosu = [], []
    for f in sorted((KOK / "veri" / "ham" / "sonuclar").glob("*.json")):
        gun = pd.to_datetime(f.name[:8], format="%Y%m%d", errors="coerce")
        if pd.isna(gun) or gun > son_gun:
            continue
        o = json.loads(f.read_text(encoding="utf-8"))
        for k in o.get("kosular", []):
            kosu.append((k.get("KOD"), k.get("SON800")))
            for a in k.get("atlar", []):
                at.append((k.get("KOD"), a.get("KOD"), a.get("GECCIKIS_BOY"), a.get("ANNEBABA")))
    at = pd.DataFrame(at, columns=["race_kod", "at_kod", "gc_ham", "annebaba"])
    kosu = pd.DataFrame(kosu, columns=["race_kod", "s800_ham"])
    for t in (at, kosu):
        for c in ("race_kod", "at_kod"):
            if c in t:
                t[c] = pd.to_numeric(t[c], errors="coerce")
    at = at.dropna(subset=["race_kod", "at_kod"]).astype({"race_kod": "int64", "at_kod": "int64"})
    kosu = kosu.dropna(subset=["race_kod"]).astype({"race_kod": "int64"})
    at = at.drop_duplicates(["race_kod", "at_kod"])
    kosu = kosu.drop_duplicates("race_kod")
    sozluk = {v: boy_coz(v) for v in at["gc_ham"].unique()}
    at["gec_bu"] = at["gc_ham"].map(sozluk).astype(float)
    at["gc_cozulemedi"] = at["gec_bu"].isna()
    at["annebaba"] = at["annebaba"].astype(str).str.strip().replace({"": np.nan, "None": np.nan})
    sozluk = {v: son800_coz(v) for v in kosu["s800_ham"].unique()}
    kosu["son800_sn"] = kosu["s800_ham"].map(sozluk).astype(float)
    return at[["race_kod", "at_kod", "gec_bu", "gc_cozulemedi", "annebaba"]], \
        kosu[["race_kod", "son800_sn"]]


def pencere_oran(d, anahtar, gun=None):
    """anahtar icin [dt - gun, dt) penceresinde (gun=None: tum gecmis) galip / kosu.
    AYNI GUN ve SONRASI HARIC (Y5)."""
    k = d[anahtar + ["dt", "kazandi"]].dropna(subset=anahtar + ["dt"])
    gl = (k.groupby(anahtar + ["dt"], sort=True, observed=True)["kazandi"]
           .agg(w="sum", n="size").reset_index())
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


def sinif_ailesi(s):
    u = str(s).strip().upper()
    if u.startswith("MAIDEN"):
        return "Maiden"
    if u.startswith("ŞARTLI") or u.startswith("SATIŞ"):
        return "Şartlı+Satış"
    if "HANDIKAP" in u or "HANDİKAP" in u:
        return "Handikap"
    return "KV+G+diğer"


# ---------------------------------- OZELLIK KURULUMU --------------------------------------
def ozellik_kur(son_gun):
    """katilim.csv (son_gun dahil) + ham -> kapsam tablosu: 17 + 16 aday + etkilesim girdileri
    + Adim 3/4 degiskenleri + evren bayragi."""
    kat = pd.read_csv(KOK / "veri" / "katilim.csv", low_memory=False)
    kat = kat[pd.to_datetime(kat["tarih"], format="%d/%m/%Y", errors="coerce") <= son_gun].copy()
    d = load_katilim(df=kat)
    d = build_features(d)                       # taki_kalkan burada (K32 birebir)
    d = kulvar_uygunluk_ekle(d)                 # K102 birebir; (at_kod, dt, race_kod) sirali
    ham_at, ham_kosu = ham_oku(son_gun)
    d = d.merge(ham_at, on=["race_kod", "at_kod"], how="left")
    d["son800_sn"] = d["race_kod"].map(ham_kosu.set_index("race_kod")["son800_sn"])
    for c in ("handikap", "kilo", "mesafe", "fazla_kilo", "apranti_ind"):
        d[c] = pd.to_numeric(d[c], errors="coerce")

    # --- K33 yeniden kurulum (Y4): zemin_galip_oran deseni ---
    d = d.sort_values(["at_kod", "dt", "race_kod"]).reset_index(drop=True)
    d["going_kova"] = (pd.to_numeric(d["going_agirlik"], errors="coerce").fillna(0) > 0).astype(int)
    for ad, kova in (("going_uygunluk", "going_kova"), ("mesafe_uygunluk", "mes_kova")):
        g = d.groupby(["at_kod", kova], sort=False, observed=True)
        n = g.cumcount()
        w = g["kazandi"].cumsum() - d["kazandi"]
        d[ad] = w / n.replace(0, np.nan)

    # --- kosu duzeyi: sinif seviyesi (HP ortalamasi) ve tempo ---
    d["seviye"] = d.groupby("race_kod")["handikap"].transform("mean")
    ks = d.drop_duplicates("race_kod")[["race_kod", "dt", "irk", "sehir", "zemin", "mesafe",
                                         "son800_sn"]]
    par = (ks[ks["dt"].dt.year <= 2024].groupby(["irk", "sehir", "zemin", "mesafe"])["son800_sn"]
             .median().rename("par800").reset_index())
    ks = ks.merge(par, on=["irk", "sehir", "zemin", "mesafe"], how="left")
    d["tempo_bu"] = d["race_kod"].map(ks.set_index("race_kod")["son800_sn"] -
                                      ks.set_index("race_kod")["par800"])

    # --- at basina onceki kosu (shift(1)) ---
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

    # --- toplam oranlar (Y5: yalniz onceki gunler) ---
    d["antrenor_30g"] = pencere_oran(d, ["antrenor_kod"], 30)
    d["jokey_antrenor_365g"] = pencere_oran(d, ["jokey_kod", "antrenor_kod"], 365)
    d["baba_zemin"] = pencere_oran(d, ["baba_kod", "zemin"])
    d["annebaba_zemin"] = pencere_oran(d, ["annebaba", "zemin"])

    # --- kapsam + kosu-ici z ---
    f = select_scope(d)
    for c in ADAY_SUREKLI:
        f[c + "_z"] = zscore_race(f, c)
    f["taki_kalkan"] = pd.to_numeric(f["taki_kalkan"], errors="coerce").fillna(0).astype(int)
    for c in FEAT:
        f[c] = pd.to_numeric(f[c], errors="coerce").fillna(0.0)
    # K128-B1 etkilesim ortaklari (model_deney.yukle birebir)
    f["mesafe_n"] = (f["mesafe"].fillna(1600) - 1600) / 800.0
    f["alan_n"] = (pd.to_numeric(f["alan"], errors="coerce").fillna(9) - 9) / 3.0
    f["going_n"] = pd.to_numeric(f["going_agirlik"], errors="coerce").fillna(0.0)
    for (a, b), ad in zip(ETKILESIM, ETK_AD):
        f[ad] = f[a].to_numpy(float) * f[b].to_numpy(float)

    # --- Adim 4 degiskenleri ---
    f["h1"] = (f["gec_cikis"] >= 2).astype(int)
    f["h2"] = np.where(f["zemin_kosu"] == 0, f["baba_zemin_z"], 0.0)
    f["h3"] = (f["seviye"] < f["onceki_seviye"]).astype(int)

    # --- Adim 3 gruplari (kosu duzeyi) ---
    f["g_sinif"] = f["sinif"].map(sinif_ailesi)
    alan = pd.to_numeric(f["alan"], errors="coerce")
    f["g_saha"] = np.select([alan <= 8, alan <= 11], ["≤8", "9-11"], "≥12")
    f["g_mesafe"] = np.select([f["mesafe"] < 1500, f["mesafe"] < 2000], ["≤1400", "1500-1900"], "≥2000")
    gt = f["going"].astype(str).str.strip()
    f["g_pist"] = np.where(gt.isin(["", "None", "nan"]), None,
                           np.where(gt == "Normal", "normal", "normal dışı"))

    # --- evren (Y1) ---
    f["agf1"] = pd.to_numeric(f["agf1"], errors="coerce")
    f["ganyan_muhtemel"] = pd.to_numeric(f["ganyan_muhtemel"], errors="coerce")
    gk = f.groupby("race_kod")
    f["agf_eksik"] = gk["agf1"].transform(lambda s: s.isna().sum())
    f["agf_top"] = gk["agf1"].transform("sum")
    f["kamu_eksik"] = gk["ganyan_muhtemel"].transform(lambda s: (~(s > 1)).sum())
    f["n_at"] = gk["race_kod"].transform("size")
    f["evren"] = ((f["agf_eksik"] == 0) & ((f["agf_top"] - 100).abs() <= AGF_TOL)
                  & (f["kamu_eksik"] == 0))
    f["yil"] = f["dt"].dt.year
    tut = (["race_kod", "no", "at_kod", "dt", "yil", "tarih", "kazandi", "sonuc", "agf1",
            "ganyan_muhtemel", "ganyan_kapanis", "zemin_kosu", "kariyer_kosu", "sinif", "going",
            "alan", "mesafe",
            "seviye", "onceki_seviye", "gc_cozulemedi", "son800_sn", "evren", "agf_eksik",
            "agf_top", "kamu_eksik", "n_at", "h1", "h2", "h3"] + [g for _, g in GRUPLAR]
           + FEAT + ADAY + ADAY_SUREKLI + ETK_AD)
    return f[tut].sort_values(["race_kod", "no"]).reset_index(drop=True)


# ----------------------------------- MODEL ARACLARI ----------------------------------------
def fit_l2(X, st, sz, win, lam):
    """Kosul logit, L2 cezali (Y8). lam=0 -> model.fit_clogit ile ayni problem."""
    def negll(b):
        p = seg_softmax(X @ b, st, sz)
        ll = np.log(p[win] + EPS).sum()
        grad = X[win].sum(0) - (X * p[:, None]).sum(0)
        return -ll + 0.5 * lam * (b @ b), -grad + lam * b
    return minimize(negll, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B").x


def kosu_kaybi(p, win):
    return -np.log(p[win] + EPS)


def matris(form, fit_df, df):
    """F1: 17 + 16 aday + 5 etkilesim (dogrusal). F2: surekliler spline (Y7) + ikililer + etk."""
    if form == "F1":
        return np.column_stack([df[FEAT + ADAY + ETK_AD].to_numpy(float)])
    _, S, _ = spline_genislet(fit_df, df, SUREKLI_GENIS)
    return np.column_stack([S, df[IKILI_MEVCUT + ADAY_IKILI + ETK_AD].to_numpy(float)])


def genis_bot1(tr, form):
    """Ceza secimi EGITIM ICINDE (2021-22 fit, 2023 ayar), sonra 2021-23 ile yeniden fit."""
    t22 = tr[tr.yil <= 2022].reset_index(drop=True)
    ay = tr[tr.yil == 2023].reset_index(drop=True)
    s22, z22, w22 = race_struct(t22)
    sa, za, wa = race_struct(ay)
    X22, Xay = matris(form, t22, t22), matris(form, t22, ay)
    tablo = []
    for lam in CEZA:
        b = fit_l2(X22, s22, z22, w22, lam)
        tablo.append((lam, logloss(seg_softmax(Xay @ b, sa, za), sa, za, wa)))
    lam = min(tablo, key=lambda r: r[1])[0]
    st, sz, win = race_struct(tr)
    beta = fit_l2(matris(form, tr, tr), st, sz, win, lam)
    return beta, lam, tablo


def kamu_agf(df):
    st, sz, win = race_struct(df)
    kamu = devig(df["ganyan_muhtemel"].to_numpy(float), st, sz)
    agf = df["agf1"].to_numpy(float) / np.repeat(np.add.reduceat(df["agf1"].to_numpy(float), st), sz)
    return kamu, np.clip(agf, 1e-6, None), st, sz, win


def harman(kaynaklar_va, kaynaklar_te, va_yapi, te_yapi):
    """softmax(sum c_k log q_k); katsayilar 2024'te fit. Doner: katsayi, LL24, p_test."""
    sv, zv, wv = va_yapi
    stt, szt, _ = te_yapi
    Xv = np.column_stack([np.log(q + EPS) for q in kaynaklar_va])
    Xt = np.column_stack([np.log(q + EPS) for q in kaynaklar_te])
    c = fit_clogit(Xv, sv, zv, wv)
    ll24 = logloss(seg_softmax(Xv @ c, sv, zv), sv, zv, wv)
    return c, ll24, seg_softmax(Xt @ c, stt, szt)


def bootstrap_ort(x, rng, boot=BOOT, parca=1000):
    n = len(x)
    out = []
    for i in range(0, boot, parca):
        idx = rng.integers(0, n, size=(min(parca, boot - i), n))
        out.append(x[idx].mean(axis=1))
    return np.concatenate(out)


def fit_ofset(o, x, st, sz, win):
    """softmax(o + theta*x) icin tek parametreli MLE (Newton)."""
    th = 0.0
    for _ in range(100):
        e = np.exp(o + th * x - np.repeat(np.maximum.reduceat(o + th * x, st), sz))
        s0 = np.add.reduceat(e, st)
        s1 = np.add.reduceat(e * x, st)
        s2 = np.add.reduceat(e * x * x, st)
        m1, m2 = s1 / s0, s2 / s0
        g = (x[win] - m1).sum()
        h = -(m2 - m1 * m1).sum()
        if h == 0:
            break
        adim = g / h
        th -= adim
        if abs(adim) < 1e-12:
            break
    return th


def boot_ofset(o, x, st, sz, win, th0, rng, boot=BOOT, parca=500):
    """Kosu bootstrap'i ile theta (her tekrarda yeniden fit). x=0 satirlari kosu basina tek
    'yigin' satira indirgenir (sonuc matematiksel olarak ayni, hizli)."""
    R = len(st)
    p0 = seg_softmax(o, st, sz)
    kosu = np.repeat(np.arange(R), sz)
    nz = x != 0
    yigin = np.bincount(kosu[~nz], weights=p0[~nz], minlength=R)
    bilgili = np.bincount(kosu[nz], minlength=R) > 0          # x'i hep 0 olan kosu skora katki vermez
    xw = np.zeros(R)
    xw[kosu[win]] = x[win]
    satir_k = np.r_[kosu[nz], np.arange(R)[bilgili & (yigin > 0)]]
    satir_p = np.r_[p0[nz], yigin[bilgili & (yigin > 0)]]
    satir_x = np.r_[x[nz], np.zeros((bilgili & (yigin > 0)).sum())]
    sira = np.argsort(satir_k, kind="mergesort")
    satir_k, satir_p, satir_x = satir_k[sira], satir_p[sira], satir_x[sira]
    kb = np.r_[0, np.where(np.diff(satir_k) != 0)[0] + 1]
    kid = satir_k[kb]                                         # = bilgili kosular, sirali
    xw_b = xw[kid]
    out = []
    for i in range(0, boot, parca):
        c = min(parca, boot - i)
        W = np.stack([np.bincount(rng.integers(0, R, R), minlength=R)[kid] for _ in range(c)])
        th = np.full(c, th0)
        for _ in range(50):
            e = satir_p[None, :] * np.exp(th[:, None] * satir_x[None, :])
            s0 = np.add.reduceat(e, kb, axis=1)
            s1 = np.add.reduceat(e * satir_x, kb, axis=1)
            s2 = np.add.reduceat(e * satir_x * satir_x, kb, axis=1)
            m1, m2 = s1 / s0, s2 / s0
            g = (W * (xw_b - m1)).sum(1)
            h = -(W * (m2 - m1 * m1)).sum(1)
            adim = np.where(h != 0, g / np.where(h != 0, h, 1), 0.0)
            th = th - adim
            if np.max(np.abs(adim)) < 1e-10:
                break
        out.append(th)
    return np.concatenate(out)


# -------------------------------------- ONBELLEK -------------------------------------------
def onbellek_yaz(f, meta):
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    f.to_pickle(ONBELLEK / "ozellik.pkl")
    (ONBELLEK / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


def onbellek_oku():
    meta = json.loads((ONBELLEK / "meta.json").read_text(encoding="utf-8"))
    if meta.get("katilim_md5") != KATILIM_MD5:
        sys.exit("DUR: önbellek mühürlü veri anlık görüntüsünden üretilmemiş.")
    return pd.read_pickle(ONBELLEK / "ozellik.pkl"), meta


def veri_kapisi():
    m = md5(KOK / "veri" / "katilim.csv")
    print(f"  katilim.csv md5 = {m}  (mühürlü: {KATILIM_MD5}) -> "
          f"{'AYNI' if m == KATILIM_MD5 else 'FARKLI'}")
    return m == KATILIM_MD5


def kor_yap(f):
    """Kor duman: her kosuda kazanani rastgele sec (sonuc bilgisi yok edilir)."""
    rng = np.random.default_rng(1)
    f = f.copy()
    st, sz, _ = race_struct(f)
    kaz = np.zeros(len(f), int)
    kaz[st + (rng.random(len(st)) * sz).astype(int)] = 1
    f["kazandi"] = kaz
    return f


# ---------------------------------------- HAZIRLA ------------------------------------------
def hazirla():
    print("=" * 100)
    print("HAZIRLA — özellik önbelleği (yalnız veri/ortak_test/ altına yazar)")
    print("=" * 100)
    if not veri_kapisi():
        sys.exit("DUR: katilim.csv mühürlü anlık görüntü değil.")
    t = time.time()
    f = ozellik_kur(TEST_SON)
    meta = {"katilim_md5": KATILIM_MD5, "son_gun": str(TEST_SON.date()), "satir": int(len(f)),
            "kosu": int(f.race_kod.nunique()), "sure_sn": round(time.time() - t, 1),
            "python": platform.python_version(), "numpy": np.__version__,
            "pandas": pd.__version__, "scipy": scipy.__version__}
    onbellek_yaz(f, meta)
    print(f"  {meta['satir']:,} at-satırı · {meta['kosu']:,} koşu · {meta['sure_sn']} sn -> {ONBELLEK}")


# ----------------------------------------- SINAMA ------------------------------------------
def capa_k128(fc):
    """model.py / K128 'T taban' tarifi, K128'in veri ufkunda (<= K128_KESIM)."""
    d = fc.copy()
    tr = d[d.yil <= 2023].sort_values("race_kod").reset_index(drop=True)
    va = prep(d[d.yil == 2024])
    te = prep(d[d.yil >= 2025])
    beta = fit_clogit(tr[FEAT].values, *race_struct(tr))
    stv, szv, winv = race_struct(va)
    pfv = seg_softmax(va[FEAT].values @ beta, stv, szv)
    pmv = devig(va.ganyan_muhtemel.values, stv, szv)
    a, g = fit_clogit(np.c_[np.log(pfv + EPS), np.log(pmv + EPS)], stv, szv, winv)
    stt, szt, wint = race_struct(te)
    pft = seg_softmax(te[FEAT].values @ beta, stt, szt)
    pmt = devig(te.ganyan_muhtemel.values, stt, szt)
    pct = seg_softmax(a * np.log(pft + EPS) + g * np.log(pmt + EPS), stt, szt)
    return {"kosu": (tr.race_kod.nunique(), va.race_kod.nunique(), te.race_kod.nunique()),
            "alpha": float(a), "Bot2 OOS": logloss(pct, stt, szt, wint)}


def capa_k129():
    """agf_harman.py (K129) tarifi birebir; K129 anindaki satirlarla sinirli."""
    import agf_harman as A
    d = A.veri()
    d = d[d.race_kod <= K129_SON_RACE].reset_index(drop=True)
    va = d[d.yil == 2024].reset_index(drop=True)
    te = d[d.yil >= 2025].reset_index(drop=True)
    Xv, sv, zv, wv = A.kur(va, ["bot1", "kamu", "agf_p"])
    b3 = A.fit_blend(Xv, sv, zv, wv)
    Xt, stt, szt, wt = A.kur(te, ["bot1", "kamu", "agf_p"])
    return {"kosu": (va.race_kod.nunique(), te.race_kod.nunique()), "katsayi": b3,
            "uclu OOS": logloss(seg_softmax(Xt @ b3, stt, szt), stt, szt, wt)}


def sinama():
    print("=" * 100)
    print("SINAMA (#32 Adım 1) — kapsam + nokta-anında denetimi + çapa. HİÇBİR SONUÇ HESAPLANMAZ:")
    print("M0/M1/M2 log-loss'u, GenişBot1 fiti, tau, theta ve adayların kazanmayla ilişkisi YOK.")
    print("=" * 100)
    ok_veri = veri_kapisi()
    f, meta = onbellek_oku()
    print(f"  sürümler: python {platform.python_version()} · numpy {np.__version__} · "
          f"pandas {pd.__version__} · scipy {scipy.__version__}")

    # ---------------- 1) NOKTA-ANINDA DENETIMI ----------------
    print("\n[1] NOKTA-ANINDA DENETİMİ — veri", K128_KESIM.date(), "gününde kesilip baştan kuruldu;")
    print("    o güne kadarki satırlar tam veriyle kurulanla AYNI olmalı (gelecek bilgisi sızmıyor).")
    t = time.time()
    fc = ozellik_kur(K128_KESIM)
    kol = FEAT + ADAY + ETK_AD + ["h1", "h2", "h3"]
    a = f[f.dt <= K128_KESIM].set_index(["race_kod", "at_kod"])[kol].sort_index()
    b = fc.set_index(["race_kod", "at_kod"])[kol].sort_index()
    ayni_satir = a.index.equals(b.index)
    fark = (a.to_numpy(float) - b.reindex(a.index).to_numpy(float))
    fark = np.nan_to_num(np.abs(fark), nan=np.inf)
    en_buyuk = float(fark.max()) if fark.size else 0.0
    print(f"    satır kümesi aynı: {'EVET' if ayni_satir else 'HAYIR'} ({len(a):,} satır, {len(kol)} sütun)"
          f" · en büyük mutlak fark: {en_buyuk:.2e} -> {'GEÇTİ' if ayni_satir and en_buyuk < 1e-9 else 'DÜŞTÜ'}"
          f"  [{time.time() - t:.0f} sn]")
    ok_nokta = ayni_satir and en_buyuk < 1e-9

    # ---------------- 2) CAPA ----------------
    print("\n[2] ÇAPA (Kapı 0) — tolerans ±", CAPA_TOL)
    r = capa_k128(fc)
    ok_capa = True
    print(f"    K128 tabanı (veri <= {K128_KESIM.date()}, eğitim/harman/test koşu {r['kosu']}):")
    for k, v in K128_BEKLENEN.items():
        tut = abs(r[k] - v) <= CAPA_TOL
        ok_capa &= tut
        print(f"      {k:>9}: beklenen {v:.4f} · ölçülen {r[k]:.4f} · fark {r[k] - v:+.4f} -> "
              f"{'TUTTU' if tut else 'TUTMADI'}")
    r = capa_k129()
    tut = abs(r["uclu OOS"] - K129_BEKLENEN) <= CAPA_TOL
    ok_capa &= tut
    print(f"    K129 üçlü harmanı (race_kod <= {K129_SON_RACE}, harman/test koşu {r['kosu']}, "
          f"katsayılar {np.round(r['katsayi'], 3).tolist()}):")
    print(f"      uclu OOS: beklenen {K129_BEKLENEN:.4f} · ölçülen {r['uclu OOS']:.4f} · fark "
          f"{r['uclu OOS'] - K129_BEKLENEN:+.4f} -> {'TUTTU' if tut else 'TUTMADI'}")

    # ---------------- 3) KAPSAM ----------------
    print("\n[3] KAPSAM — veri", f.dt.min().date(), "..", f.dt.max().date(),
          f"· {len(f):,} at-satırı · {f.race_kod.nunique():,} koşu (İngiliz, izinli pist, tek galip, ≥4 at)")
    k = f.drop_duplicates("race_kod").copy()
    k["bolum"] = np.select([k.yil <= 2022, k.yil == 2023, k.yil == 2024,
                            (k.dt >= TEST_BAS) & (k.dt <= TEST_SON)],
                           ["eğitim 2021-22", "eğitim/ayar 2023", "harman 2024", "TEST"], "dışarıda")
    k["neden"] = np.select([k.agf_eksik == k.n_at, k.agf_eksik > 0,
                            (k.agf_top - 100).abs() > AGF_TOL, k.kamu_eksik > 0],
                           ["AGF hiç yok", "AGF kısmi", f"AGF toplamı 100±{AGF_TOL} dışında",
                            "kamu eksik"], "EVREN")
    tab = pd.crosstab(k["bolum"], k["neden"]).reindex(
        ["eğitim 2021-22", "eğitim/ayar 2023", "harman 2024", "TEST"]).fillna(0).astype(int)
    tab["toplam"] = tab.sum(1)
    print("    koşu sayıları (bot1/GenişBot1 eğitimi TÜM satırları kullanır; harman ve TEST yalnız EVREN):")
    print("    " + tab.to_string().replace("\n", "\n    "))
    te = k[(k.bolum == "TEST") & (k.neden == "EVREN")]
    print(f"    TEST evreninin son günü: {te.dt.max().date()} (ön-kayıt sonu {TEST_SON.date()})")

    print("\n    16 aday — ham doluluk % (koşudan önce bilgi var mı; kazanmayla ilişkiye BAKILMADI):")
    ev = f[f.evren]
    bol = {"eğitim 21-23": f[f.yil <= 2023], "harman 24 (evren)": ev[ev.yil == 2024],
           "TEST (evren)": ev[(ev.dt >= TEST_BAS) & (ev.dt <= TEST_SON)]}
    print(f"    {'aday':>22} " + " ".join(f"{b:>18}" for b in bol))
    for c in ADAY_SUREKLI + ADAY_IKILI:
        print(f"    {c:>22} " + " ".join(f"{100 * x[c].notna().mean():>17.1f}%" for x in bol.values()))
    print(f"    geç çıkış alanı çözülemeyen satır: {int(f.gc_cozulemedi.fillna(False).sum())} · "
          f"SON800 dolu (kendi koşusu): %{100 * f.son800_sn.notna().mean():.1f}")

    print("\n    MODEL BİÇİMLERİ:")
    tr = f[f.yil <= 2023]
    print(f"      M1 bot1: 17 özellik, cezasız (K128 tabanı) · F1 sütun: {matris('F1', tr, tr.head(50)).shape[1]}"
          f" · F2 sütun: {matris('F2', tr, tr.head(50)).shape[1]} · ceza ızgarası {list(CEZA)}")

    print("\n    ADIM 3 grupları — koşu sayısı (2021-24 evren / TEST evren):")
    e14 = k[(k.neden == "EVREN") & (k.yil <= 2024)]
    for ad, g in GRUPLAR:
        a1 = e14[g].value_counts(dropna=False)
        a2 = te[g].value_counts(dropna=False)
        print(f"      {ad:>13}: " + " · ".join(f"{i}: {a1.get(i, 0)}/{a2.get(i, 0)}"
                                              for i in sorted(set(a1.index) | set(a2.index), key=str)))
    print("\n    ADIM 4 alt grupları — x≠0 at-satırı (2021-24 evren / TEST evren):")
    e14r = ev[ev.yil <= 2024]
    ter = ev[(ev.dt >= TEST_BAS) & (ev.dt <= TEST_SON)]
    for ad, h in ALTGRUP:
        print(f"      {ad:>40}: {int((e14r[h] != 0).sum()):,} / {int((ter[h] != 0).sum()):,}")

    print("\n" + "=" * 100)
    print(f"SINAMA ÖZETİ: veri kapısı {'GEÇTİ' if ok_veri else 'DÜŞTÜ'} · nokta-anında "
          f"{'GEÇTİ' if ok_nokta else 'DÜŞTÜ'} · çapa {'TUTTU' if ok_capa else 'TUTMADI'}")
    print("Ölçüm (Adım 2-4) yalnız betik git'e MÜHÜRLENDİKTEN sonra koşulur.")
    print("=" * 100)
    return ok_veri and ok_nokta and ok_capa


# ---------------------------------------- ADIM 2 -------------------------------------------
def adim2(f):
    print("\nADIM 2 — GenişBot1 (M2) mevcut bot1'i (M1) piyasa+AGF üstünde geçiyor mu? (ön-kayıt D-H)")
    tr = f[(f.yil >= 2021) & (f.yil <= 2023)].sort_values(["race_kod", "no"]).reset_index(drop=True)
    st, sz, win = race_struct(tr)
    b1 = fit_clogit(tr[FEAT].to_numpy(float), st, sz, win)
    ev = f[f.evren]
    va = ev[ev.yil == 2024].reset_index(drop=True)
    te = ev[(ev.dt >= TEST_BAS) & (ev.dt <= TEST_SON)].reset_index(drop=True)
    kv, av, sv, zv, wv = kamu_agf(va)
    kt, at, stt, szt, wt = kamu_agf(te)
    p1v = seg_softmax(va[FEAT].to_numpy(float) @ b1, sv, zv)
    p1t = seg_softmax(te[FEAT].to_numpy(float) @ b1, stt, szt)
    print(f"  eğitim {len(st):,} koşu · harman 2024 {len(sv):,} · TEST {len(stt):,} "
          f"({te.dt.min().date()}..{te.dt.max().date()})")
    c0, l0, q0 = harman([kv, av], [kt, at], (sv, zv, wv), (stt, szt, wt))
    c1, l1, q1 = harman([p1v, kv, av], [p1t, kt, at], (sv, zv, wv), (stt, szt, wt))
    formlar = {}
    for form in ("F1", "F2"):
        t = time.time()
        beta, lam, tablo = genis_bot1(tr, form)
        pgv = seg_softmax(matris(form, tr, va) @ beta, sv, zv)
        pgt = seg_softmax(matris(form, tr, te) @ beta, stt, szt)
        c2, l2, q2 = harman([pgv, kv, av], [pgt, kt, at], (sv, zv, wv), (stt, szt, wt))
        formlar[form] = dict(beta=beta, lam=lam, tablo=tablo, c=c2, ll24=l2, q=q2)
        print(f"  {form}: ceza tablosu (2023 bot1 log-loss) " +
              " · ".join(f"λ={a:g}: {b:.4f}" for a, b in tablo) +
              f" -> λ={lam:g} · harman 2024 LL {l2:.4f} [{time.time() - t:.0f} sn]")
    sec = min(formlar, key=lambda k: formlar[k]["ll24"])
    F = formlar[sec]
    print(f"  F1/F2 seçimi (2024 harman log-loss): {sec}")
    k0, k1, k2 = kosu_kaybi(q0, wt), kosu_kaybi(q1, wt), kosu_kaybi(F["q"], wt)
    print(f"  katsayılar (2024): M0 gamma,delta={np.round(c0, 3).tolist()} · "
          f"M1 alpha,gamma,delta={np.round(c1, 3).tolist()} · M2={np.round(F['c'], 3).tolist()}")
    print(f"  TEST log-loss: M0 {k0.mean():.4f} · M1 {k1.mean():.4f} · M2 {k2.mean():.4f}")
    fark = k2 - k1
    b = bootstrap_ort(fark, np.random.default_rng(TOHUM))
    lo, hi = np.percentile(b, [2.5, 97.5])
    if hi >= 0:
        hukum = "DÜŞTÜ"
    elif fark.mean() <= ESIK:
        hukum = "GEÇTİ"
    else:
        hukum = "BELİRSİZ"
    print(f"  BİRİNCİL: fark = LL(M2) - LL(M1) = {fark.mean():+.5f} · %95 GA [{lo:+.5f} , {hi:+.5f}]"
          f" -> **{hukum}**")
    b0 = bootstrap_ort(k2 - k0, np.random.default_rng(TOHUM))
    print(f"  BETİMLEME (hüküm üretmez): LL(M2) - LL(M0) = {(k2 - k0).mean():+.5f} · %95 GA "
          f"[{np.percentile(b0, 2.5):+.5f} , {np.percentile(b0, 97.5):+.5f}] (paraya dönme kaba eşiği -0,05)")
    if sec == "F1":
        adlar = FEAT + ADAY + ETK_AD
        agirlik = np.abs(F["beta"])
    else:
        adlar, agirlik = [], []
        j = 0
        for c in SUREKLI_GENIS:
            adlar.append(c)
            agirlik.append(float(np.sqrt((F["beta"][j:j + 4] ** 2).sum())))
            j += 4
        for c in IKILI_MEVCUT + ADAY_IKILI + ETK_AD:
            adlar.append(c)
            agirlik.append(abs(float(F["beta"][j])))
            j += 1
    sira = np.argsort(-np.asarray(agirlik))
    print("  BETİMLEME — GenişBot1'de ağırlık (|beta| ya da spline normu), ilk 20; * = aday:")
    for i in sira[:20]:
        print(f"      {'*' if adlar[i] in ADAY else ' '} {adlar[i]:>34} {agirlik[i]:.3f}")
    return hukum


# ---------------------------------------- ADIM 3 -------------------------------------------
def m0_skor(f):
    ev = f[f.evren]
    va = ev[ev.yil == 2024].reset_index(drop=True)
    kv, av, sv, zv, wv = kamu_agf(va)
    c = fit_clogit(np.c_[np.log(kv + EPS), np.log(av + EPS)], sv, zv, wv)
    return c


def adim3(f):
    print("\nADIM 3 — koşu tipi: M0'a grup başına sıcaklık (ön-kayıt I). Bonferroni %98,75.")
    c = m0_skor(f)
    ev = f[f.evren]
    out = []
    for ad, g in GRUPLAR:
        e14 = ev[(ev.yil <= 2024) & ev[g].notna()].reset_index(drop=True)
        te = ev[(ev.dt >= TEST_BAS) & (ev.dt <= TEST_SON) & ev[g].notna()].reset_index(drop=True)
        k14, a14, s14, z14, w14 = kamu_agf(e14)
        kt, at, stt, szt, wt = kamu_agf(te)
        lp14 = np.log(seg_softmax(c[0] * np.log(k14 + EPS) + c[1] * np.log(a14 + EPS), s14, z14) + EPS)
        lpt = np.log(seg_softmax(c[0] * np.log(kt + EPS) + c[1] * np.log(at + EPS), stt, szt) + EPS)
        g14 = e14[g].to_numpy()[s14]
        gt = te[g].to_numpy()[stt]
        tau = {}
        for grp in sorted(set(g14), key=str):
            m = g14 == grp
            satir = np.repeat(m, z14)
            ss, zz, ww = race_struct(e14[satir])
            tau[grp] = float(fit_clogit(lp14[satir][:, None], ss, zz, ww)[0])
        tau_satir = np.repeat(np.array([tau.get(x, 1.0) for x in gt]), szt)
        qg = seg_softmax(tau_satir * lpt, stt, szt)
        q0 = np.exp(lpt)
        fark = kosu_kaybi(qg, wt) - kosu_kaybi(q0, wt)
        b = bootstrap_ort(fark, np.random.default_rng(TOHUM))
        lo, hi = np.percentile(b, [0.625, 99.375])
        gecti = fark.mean() <= ESIK and hi < 0
        tg = float(fit_clogit(lp14[:, None], s14, z14, w14)[0])
        fg = kosu_kaybi(qg, wt) - kosu_kaybi(seg_softmax(tg * lpt, stt, szt), wt)
        print(f"  {ad:>13}: tau " + " · ".join(f"{k}={v:.3f}" for k, v in tau.items()) +
              f" | TEST {len(stt):,} koşu · fark {fark.mean():+.5f} GA [{lo:+.5f} , {hi:+.5f}] -> "
              f"{'GEÇTİ' if gecti else 'düştü'} | betimleme: genel tau={tg:.3f}, gruplu − genel {fg.mean():+.5f}")
        out.append(gecti)
    return any(out)


# ---------------------------------------- ADIM 4 -------------------------------------------
def adim4(f):
    print("\nADIM 4 — alt gruplar: M0'a tek terim (ön-kayıt J). Bonferroni %98,33.")
    c = m0_skor(f)
    ev = f[f.evren]
    e14 = ev[ev.yil <= 2024].reset_index(drop=True)
    te = ev[(ev.dt >= TEST_BAS) & (ev.dt <= TEST_SON)].reset_index(drop=True)
    k14, a14, s14, z14, w14 = kamu_agf(e14)
    kt, at, stt, szt, wt = kamu_agf(te)
    o14 = c[0] * np.log(k14 + EPS) + c[1] * np.log(a14 + EPS)
    ot = c[0] * np.log(kt + EPS) + c[1] * np.log(at + EPS)
    out = []
    for ad, h in ALTGRUP:
        x14 = e14[h].to_numpy(float)
        xt = te[h].to_numpy(float)
        th = fit_ofset(o14, x14, s14, z14, w14)
        b = boot_ofset(o14, x14, s14, z14, w14, th, np.random.default_rng(TOHUM))
        lo, hi = np.percentile(b, [100 * 0.05 / 6, 100 * (1 - 0.05 / 6)])
        ll_h = kosu_kaybi(seg_softmax(ot + th * xt, stt, szt), wt).mean()
        ll_0 = kosu_kaybi(seg_softmax(ot, stt, szt), wt).mean()
        gecti = (lo > 0 or hi < 0) and ll_h < ll_0
        print(f"  {ad:>40}: theta {th:+.4f} GA [{lo:+.4f} , {hi:+.4f}] · TEST LL M0 {ll_0:.5f} -> "
              f"{ll_h:.5f} ({ll_h - ll_0:+.5f}) -> {'GEÇTİ' if gecti else 'düştü'}")
        out.append(gecti)
    return any(out)


# ----------------------------------------- ANA AKIS ----------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hazirla", action="store_true")
    ap.add_argument("--sinama", action="store_true")
    ap.add_argument("--olc", action="store_true")
    ap.add_argument("--kor", action="store_true")
    ap.add_argument("--adim", type=int, choices=(2, 3, 4))
    a = ap.parse_args()
    if a.hazirla:
        return hazirla()
    if a.sinama:
        return sinama()
    if (a.olc or a.kor) and a.adim:
        print("=" * 100)
        if a.kor:
            print("KÖR DUMAN — kazananlar RASTGELE. Çıktı yalnız akışın çalıştığını gösterir; ANLAMSIZDIR.")
        else:
            print("ÖLÇÜM — #32 ön-kayıtlı ölçütü, mühürlü betik.")
        print("=" * 100)
        if not veri_kapisi():
            sys.exit("DUR: katilim.csv mühürlü anlık görüntü değil.")
        f, _ = onbellek_oku()
        if a.kor:
            f = kor_yap(f)
        t = time.time()
        {2: adim2, 3: adim3, 4: adim4}[a.adim](f)
        print(f"  [{time.time() - t:.0f} sn]")
        return None
    ap.print_help()
    return None


if __name__ == "__main__":
    main()
