# -*- coding: utf-8 -*-
"""
veri_altili.py — v2 Modül 1: ~30 MB Tek Arşiv + Canlı TJK Feed + Kişisel Not Fişi.
v1 kodundan HİÇ import yapmaz; Debian Linux VPS ve Windows'ta tek başına çalışır.
"""
import argparse
import json
import os
import pickle
import re
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

V2_KOK = Path(__file__).resolve().parent.parent
V2_VERI = V2_KOK / "veri"
V2_VERI.mkdir(parents=True, exist_ok=True)

TR_TZ = timezone(timedelta(hours=3))


def tr_simdi():
    return datetime.now(TR_TZ).replace(tzinfo=None)


def tr_bugun():
    return tr_simdi().date()

ARSIV_YOL = V2_VERI / "v2_arsiv.pkl.gz"
NOTLAR_YOL = V2_VERI / "kisisel_notlar.csv"

BASE = "https://ebayi.tjk.org/s/d"
HEAD = {"User-Agent": "Mozilla/5.0 (at_v2 kisisel arastirma)"}

EXCL = {"ELAZIG", "DIYARBAKIR", "SANLIURFA"}
EGITIM_EXCL = {"ADANA", "ELAZIG", "DIYARBAKIR", "SANLIURFA"}
SEHIR_MAP = {
    "İSTANBUL": "ISTANBUL", "ISTANBUL": "ISTANBUL",
    "İZMİR": "IZMIR", "IZMIR": "IZMIR",
    "ŞANLIURFA": "SANLIURFA", "SANLIURFA": "SANLIURFA",
    "DİYARBAKIR": "DIYARBAKIR", "DIYARBAKIR": "DIYARBAKIR",
    "ELAZIĞ": "ELAZIG", "ELAZIG": "ELAZIG",
    "KOCAELİ": "KOCAELI", "KOCAELI": "KOCAELI",
    "ANKARA": "ANKARA", "BURSA": "BURSA",
    "ANTALYA": "ANTALYA", "ADANA": "ADANA",
}
BOY_METRE = 2.4

ARSIV_SUTUNLAR = [
    "race_kod", "tarih", "sehir", "kosu_no", "saat", "mesafe", "zemin", "irk",
    "sinif", "going", "going_agirlik", "at_kod", "at_ad", "no", "start", "yas",
    "cins", "kilo", "fazla_kilo", "apranti_ind", "handikap", "jokey_kod",
    "antrenor_kod", "baba_kod", "annebaba", "taki", "kosmaz", "ekuri",
    "agf1", "ganyan_kapanis", "ganyan_muhtemel", "sonuc", "fark", "zaman_sn",
    "kazandi", "gec_bu", "son800_sn",
]

PAT_ALT_ORD = re.compile(r"(\d+)\.\s*6'LI GANYAN", re.IGNORECASE)
PAT_ALT_TEM = re.compile(r"(?:(\d+)\.\s*)?6['’]LI\s+GANYAN\s*\([^)]*\)\s*:\s*([\d.,]+)\s*TL", re.IGNORECASE)
PAT_DEVIR = re.compile(r"6['’]LI\s+GANYAN.*?DEV[İI]R.*?([\d.,]+)\s*TL", re.IGNORECASE)


def birim_fiyat(pist):
    p = SEHIR_MAP.get(str(pist).strip().upper(), str(pist).strip().upper())
    return 1.00 if p in {"ELAZIG", "SANLIURFA", "DIYARBAKIR"} else 1.25


def vir_float(s):
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return None
    t = str(s).strip()
    if not t or t.lower() in ("none", "nan", "null"):
        return None
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def zaman_sn(s):
    if s is None:
        return None
    t = str(s).strip()
    if not t or t.lower() in ("none", "nan", "derecesiz", "-"):
        return None
    # "1.24.56" -> 1*60 + 24.56 ; "48.12" -> 48.12
    t = t.replace(",", ".")
    parca = t.split(".")
    try:
        if len(parca) == 3:
            return int(parca[0]) * 60.0 + float(f"{parca[1]}.{parca[2]}")
        if len(parca) == 2:
            return float(t)
        return float(t)
    except ValueError:
        return None


def parse_yas(s):
    if s is None:
        return None, None, None
    t = str(s).strip()
    m = re.match(r"(\d+)\s*[yY]?\s*([A-Za-zÇĞİÖŞÜçğıöşü]*)\s*([A-Za-zÇĞİÖŞÜçğıöşü]?)", t)
    if not m:
        return None, None, None
    try:
        yas = int(m.group(1))
    except ValueError:
        yas = None
    renk = m.group(2) or None
    cins = m.group(3) or (t[-1] if t and t[-1].isalpha() else None)
    return yas, renk, cins


def irk_of(grup_tr, grupkisa):
    s = f"{grup_tr or ''} {grupkisa or ''}".lower()
    if "arap" in s or s.strip().endswith("a"):
        return "Arap"
    if "ingiliz" in s or "İngiliz" in f"{grup_tr or ''}" or s.strip().endswith("i"):
        return "Ingiliz"
    return "Diger"


def going_of(hava, active_class):
    if not isinstance(hava, dict):
        return None, 0.0
    ac = str(active_class or "").lower()
    if "turf" in ac or "cim" in ac or "çim" in ac:
        g = hava.get("CIMPIST") or hava.get("CIM")
        ag = vir_float(hava.get("CIMPIST_AGIRLIK") or hava.get("CIM_AGIRLIK"))
    else:
        g = hava.get("KUMPIST") or hava.get("KUM")
        ag = vir_float(hava.get("KUMPIST_AGIRLIK") or hava.get("KUM_AGIRLIK"))
    return g, (ag if ag is not None else 0.0)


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


def _as_int(x):
    try:
        return int(str(x).strip())
    except (ValueError, TypeError):
        return None


def getjson(url, deneme=2, bekle=3.0):
    son = None
    for i in range(max(1, deneme)):
        try:
            req = urllib.request.Request(url, headers=HEAD)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            son = {"_hata": f"HTTP {e.code}"}
            if 400 <= e.code < 500:
                return son
        except Exception as e:
            son = {"_hata": f"{type(e).__name__}"}
        if i + 1 < max(1, deneme):
            time.sleep(bekle)
    return son


def yerli_pistler(ymd, hata_bildir=False, kaynak="program"):
    j = getjson(f"{BASE}/{kaynak}/{ymd}/yarislar.json")
    hata = isinstance(j, dict) and bool(j.get("_hata"))
    venues = []
    if isinstance(j, list):
        venues = [v for v in j if isinstance(v, dict)]
    elif isinstance(j, dict):
        for v in j.values():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                venues = v
                break
    out = []
    for v in venues:
        key = str(v.get("KEY", "")).strip().upper()
        gun = v.get("GUN")
        if (key and key != "KARMA" and gun is not None
                and str(gun).strip() not in ("", "0", "null", "None")
                and str(v.get("SIRA", "")).strip() != "99"):
            out.append((SEHIR_MAP.get(key, key), v.get("AD", "")))
    return (out, hata) if hata_bildir else out


def program_cek(pist, ymd):
    return getjson(f"{BASE}/program/{ymd}/full/{pist}.json")


def sonuc_cek(pist, ymd):
    return getjson(f"{BASE}/sonuclar/{ymd}/full/{pist}.json")


def altili_pencereleri(prog_json):
    kos = prog_json.get("kosular") or []
    out, sira = [], 0
    for i, k in enumerate(kos):
        b = k.get("BAHISLER_TR") or ""
        if "6'LI GANYAN" not in b.upper():
            continue
        pencere = kos[i:i + 6]
        if len(pencere) < 6:
            continue
        sira += 1
        m = pat_m = PAT_ALT_ORD.search(b)
        seq = int(pat_m.group(1)) if pat_m else sira
        out.append((seq, pencere, str(k.get("SAAT", "")).strip()))
    return out


def program_duzlestir(o, sehir, ymd):
    hava = o.get("hava", {}) or {}
    rows = []
    for k in o.get("kosular", []):
        rk = _as_int(k.get("KOD"))
        ac = k.get("ActiveClass")
        going, going_ag = going_of(hava, ac)
        irk = irk_of(k.get("GRUP_TR"), k.get("GRUPKISA"))
        rmeta = {
            "race_kod": rk, "tarih": k.get("TARIH"), "sehir": SEHIR_MAP.get(sehir, sehir),
            "kosu_no": _as_int(k.get("RACENO") or k.get("NO")), "saat": k.get("SAAT"),
            "mesafe": _as_int(k.get("MESAFE")), "zemin": ac,
            "irk": irk, "sinif": k.get("CINSDETAY_TR"),
            "going": going, "going_agirlik": going_ag,
        }
        for a in k.get("atlar", []):
            yas, _, cins = parse_yas(a.get("YAS"))
            rows.append({
                **rmeta,
                "at_kod": _as_int(a.get("KOD")), "at_ad": a.get("AD"),
                "no": _as_int(a.get("NO")), "start": _as_int(a.get("START")),
                "yas": yas, "cins": cins,
                "kilo": vir_float(a.get("KILO")), "fazla_kilo": vir_float(a.get("FAZLAKILO")),
                "apranti_ind": vir_float(a.get("APRANTIKILOINDIRIMI")),
                "handikap": _as_int(a.get("HANDIKAP")),
                "jokey_kod": _as_int(a.get("JOKEYKODU")),
                "antrenor_kod": _as_int(a.get("ANTRENORKODU")),
                "baba_kod": _as_int(a.get("BABAKODU")),
                "annebaba": str(a.get("ANNEBABA") or "").strip() or None,
                "taki": a.get("TAKI"), "kosmaz": a.get("KOSMAZ"), "ekuri": a.get("EKURI"),
                "agf1": vir_float(a.get("AGF1")), "agf2": vir_float(a.get("AGF2")),
                "ganyan_kapanis": None,
                "ganyan_muhtemel": vir_float(a.get("GANYAN")),
                "sonuc": np.nan, "fark": None, "zaman_sn": None,
                "kazandi": 0, "gec_bu": 0.0, "son800_sn": np.nan, "bugun": 1,
            })
    return pd.DataFrame(rows)


def sonuc_duzlestir(o, sehir):
    hava = o.get("hava", {}) or {}
    rows = []
    for k in o.get("kosular", []):
        rk = _as_int(k.get("KOD"))
        ac = k.get("ActiveClass")
        going, going_ag = going_of(hava, ac)
        irk = irk_of(k.get("GRUP_TR"), k.get("GRUPKISA"))
        s800 = son800_coz(k.get("SON800"))
        rmeta = {
            "race_kod": rk, "tarih": k.get("TARIH"), "sehir": SEHIR_MAP.get(sehir, sehir),
            "kosu_no": _as_int(k.get("RACENO") or k.get("NO")), "saat": k.get("SAAT"),
            "mesafe": _as_int(k.get("MESAFE")), "zemin": ac,
            "irk": irk, "sinif": k.get("CINSDETAY_TR"),
            "going": going, "going_agirlik": going_ag,
        }
        for a in k.get("atlar", []):
            yas, _, cins = parse_yas(a.get("YAS"))
            son = _as_int(a.get("SONUC"))
            kap = vir_float(a.get("GANYAN"))
            rows.append({
                **rmeta,
                "at_kod": _as_int(a.get("KOD")), "at_ad": a.get("AD"),
                "no": _as_int(a.get("NO")), "start": _as_int(a.get("START")),
                "yas": yas, "cins": cins,
                "kilo": vir_float(a.get("KILO")), "fazla_kilo": vir_float(a.get("FAZLAKILO")),
                "apranti_ind": vir_float(a.get("APRANTIKILOINDIRIMI")),
                "handikap": _as_int(a.get("HANDIKAP")),
                "jokey_kod": _as_int(a.get("JOKEYKODU")),
                "antrenor_kod": _as_int(a.get("ANTRENORKODU")),
                "baba_kod": _as_int(a.get("BABAKODU")),
                "annebaba": str(a.get("ANNEBABA") or "").strip() or None,
                "taki": a.get("TAKI"), "kosmaz": a.get("KOSMAZ"), "ekuri": a.get("EKURI"),
                "agf1": vir_float(a.get("AGF1")),
                "ganyan_kapanis": kap, "ganyan_muhtemel": kap,
                "sonuc": son if son is not None else np.nan,
                "fark": vir_float(a.get("FARK")),
                "zaman_sn": zaman_sn(a.get("DERECE")),
                "kazandi": 1 if son == 1 else 0,
                "gec_bu": boy_coz(a.get("GECCIKIS_BOY")),
                "son800_sn": s800,
            })
    return pd.DataFrame(rows)


def sonuc_kazananlar_ve_temettu(sonuc_json):
    """-> (kazananlar_map: {rk: set(no)}, ekuri_map: {rk: [set,...]}, altili_temettu: {seq: (tl, devir_tl)})"""
    kaz_map, ek_map, tem_map = {}, {}, {}
    sira = 0
    for k in sonuc_json.get("kosular") or []:
        rk = _as_int(k.get("KOD"))
        if rk is None:
            continue
        grp, kaz = {}, set()
        for a in k.get("atlar") or []:
            if str(a.get("KOSMAZ", "")).lower() in ("true", "1"):
                continue
            no = _as_int(a.get("NO"))
            if no is None:
                continue
            son = _as_int(a.get("SONUC"))
            if son == 1:
                kaz.add(no)
            e = str(a.get("EKURI") or "").strip()
            if e and e.lower() not in ("false", "0", "none", "nan"):
                grp.setdefault(e, set()).add(no)
        ek_grp = [v for v in grp.values() if len(v) >= 2]
        kaz_gen = set(kaz)
        for gr in ek_grp:
            if kaz_gen & gr:
                kaz_gen |= gr
        if kaz_gen:
            kaz_map[rk] = kaz_gen
        ek_map[rk] = ek_grp

        # 6'LI GANYAN temettusu (tek kaynaktan oku -> cift saymayi onle)
        src = (k.get("emiParasalNeticeler_tr") or k.get("BAHISLER_TR") or "")
        if "6" in src:
            for seq_s, para_s in PAT_ALT_TEM.findall(src):
                tl = vir_float(para_s)
                if tl is not None and tl > 0:
                    sira += 1
                    sq = int(seq_s) if seq_s else sira
                    if sq not in tem_map:
                        tem_map[sq] = (tl, 0.0)
            m_dev = PAT_DEVIR.search(src)
            if m_dev:
                dtl = vir_float(m_dev.group(1))
                if dtl is not None and dtl > 0:
                    sira += 1
                    if sira not in tem_map:
                        tem_map[sira] = (0.0, dtl)
    return kaz_map, ek_map, tem_map


def kisisel_notlar_oku():
    if not NOTLAR_YOL.exists():
        NOTLAR_YOL.write_text("tarih,at_ad,not,etki\n", encoding="utf-8")
    try:
        return pd.read_csv(NOTLAR_YOL, encoding="utf-8")
    except Exception:
        return pd.DataFrame(columns=["tarih", "at_ad", "not", "etki"])


def arsiv_oku():
    if not ARSIV_YOL.exists():
        raise FileNotFoundError(f"v2 arsiv bulunamadi: {ARSIV_YOL}. Once: python veri_altili.py --kur")
    return pd.read_pickle(ARSIV_YOL, compression="gzip")


def arsiv_yaz(df):
    for c in ARSIV_SUTUNLAR:
        if c not in df.columns:
            df[c] = np.nan
    out = df[ARSIV_SUTUNLAR].drop_duplicates(["race_kod", "at_kod"], keep="last").reset_index(drop=True)
    tmp = ARSIV_YOL.with_suffix(".tmp.gz")
    out.to_pickle(tmp, compression="gzip")
    os.replace(tmp, ARSIV_YOL)
    return out


def arsiv_kur_v1den():
    """Tek seferlik kurulum: v1 katilim.csv + faz0_ham_cache.pkl -> ~30 MB v2_arsiv.pkl.gz"""
    v1_kat = V2_KOK.parent / "veri" / "katilim.csv"
    ham_cache = V2_VERI / "faz0_ham_cache.pkl"
    if not v1_kat.exists():
        raise FileNotFoundError(f"v1 katilim.csv bulunamadi: {v1_kat}")

    print("v1 katilim.csv okunuyor...")
    d = pd.read_csv(v1_kat, low_memory=False)
    if ham_cache.exists():
        print("faz0_ham_cache.pkl icinden GECCIKIS_BOY, ANNEBABA, SON800 ekleniyor...")
        with open(ham_cache, "rb") as f:
            ham = pickle.load(f)
        d = d.merge(ham["at_df"], on=["race_kod", "at_kod"], how="left")
        s8 = ham["kosu_df"].set_index("race_kod")["son800_sn"].to_dict()
        d["son800_sn"] = d["race_kod"].map(s8)
    else:
        d["gec_bu"] = 0.0
        d["annebaba"] = None
        d["son800_sn"] = np.nan

    out = arsiv_yaz(d)
    mb = ARSIV_YOL.stat().st_size / (1024 * 1024)
    print(f"v2_arsiv.pkl.gz yazildi: {len(out):,} satir, {out['race_kod'].nunique():,} kosu, {mb:.2f} MB")
    return out


def gunluk_guncelle(en_cok_gun=10, zorla_gun=None):
    """Arsivdeki son gunden dune kadar TJK sonuclarini ekler. zorla_gun verilirse eksik pistleri tamamlar."""
    d = arsiv_oku()
    dt_s = pd.to_datetime(d["tarih"], format="%d/%m/%Y", errors="coerce")
    son_gun = dt_s.max().date()
    dun = tr_bugun() - timedelta(days=1)
    if zorla_gun is None and son_gun >= dun:
        return d, 0

    mevcut = set(zip(d["sehir"].astype(str), d["tarih"].astype(str)))
    if zorla_gun is not None:
        bas = dun - timedelta(days=zorla_gun)
    else:
        bas = max(son_gun + timedelta(days=1), dun - timedelta(days=en_cok_gun))
    yeni_parcalar = []
    cur = bas
    while cur <= dun:
        ymd = cur.strftime("%Y%m%d")
        dmy = cur.strftime("%d/%m/%Y")
        pistler = yerli_pistler(ymd, kaynak="sonuclar")
        for pist, _ in pistler:
            if pist in EXCL:
                continue
            if (pist, dmy) in mevcut:
                continue
            so = sonuc_cek(pist, ymd)
            if not so or so.get("_hata"):
                continue
            sdf = sonuc_duzlestir(so, pist)
            if sdf.empty:
                continue
            po = program_cek(pist, ymd)
            if po and not po.get("_hata"):
                pdf = program_duzlestir(po, pist, ymd)
                if not pdf.empty and "agf1" in pdf.columns:
                    ag_map = pdf.dropna(subset=["agf1"]).set_index(["race_kod", "no"])["agf1"].to_dict()
                    sdf["agf1"] = [ag_map.get((r, n), g) for r, n, g in zip(sdf["race_kod"], sdf["no"], sdf["agf1"])]
            yeni_parcalar.append(sdf)
        cur += timedelta(days=1)

    if yeni_parcalar:
        yeni = pd.concat(yeni_parcalar, ignore_index=True)
        birlesik = pd.concat([d, yeni], ignore_index=True)
        out = arsiv_yaz(birlesik)
        return out, int(yeni["race_kod"].nunique())
    return d, 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kur", action="store_true", help="v1 verisinden v2_arsiv.pkl.gz olustur")
    ap.add_argument("--guncelle", action="store_true", help="TJK feed'den son gunleri ekle")
    args = ap.parse_args()
    if args.kur:
        arsiv_kur_v1den()
    elif args.guncelle:
        _, n = gunluk_guncelle()
        print(f"Guncelleme tamam: {n} yeni kosu eklendi.")
    else:
        d = arsiv_oku()
        print(f"v2_arsiv: {len(d):,} satir, {d['race_kod'].nunique():,} kosu")
