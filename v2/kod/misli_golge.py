# -*- coding: utf-8 -*-
"""
misli_golge.py — v2 Gölge Veri Toplayıcı: Misli Sabit İhtimalli Bahis Oranları (FOB) + Galop JSON.

Kupon puanlamasına (`p_v2`) HİÇ karışmaz; yalnızca ilerideki toplu analiz ve
model geliştirme için karar anı görüntüsünü `v2/veri/misli_golge.csv` dosyasına kaydeder.
Tüm ağ/ayrıştırma adımları hata-korumalıdır (fail-safe); Misli erişilemese bile
ana TJK takip akışını asla durdurmaz veya geciktirmez (timeout=4 sn).
"""
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

import veri_altili as va

GOLGE_YOL = va.V2_VERI / "misli_golge.csv"

FOB_LIST_URL = "https://apivx.misli.com/api/web/v1/tjk/race/fob/list"
FOB_DETAIL_URL = "https://apivx.misli.com/api/web/v1/tjk/race/fob/{fid}"
GALOP_URL = (
    "https://hapi.misli.com/hipodromxdatatransfer.asmx/"
    "MKosuGaloplarJSON?Tarih={tarih}&Sehir={sehir}&KosuNo={kosu_no}"
)
REQ_HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
}
TIMEOUT_SN = 4

MISLI_GALOP_SEHIR = {
    "ISTANBUL": "İstanbul",
    "IZMIR": "İzmir",
    "ANKARA": "Ankara",
    "BURSA": "Bursa",
    "KOCAELI": "Kocaeli",
    "ANTALYA": "Antalya",
    "ADANA": "Adana",
    "SANLIURFA": "Şanlıurfa",
    "DIYARBAKIR": "Diyarbakır",
    "ELAZIG": "Elazığ",
}

KOL_GOLGE = [
    "kayit_ts", "tarih", "pist", "seq", "ayak", "kosu_no", "race_kod",
    "dk_kala", "no", "at_kod", "at_ad",
    "fob_ganyan", "fob_limit", "fob_p", "fob_ilk2", "fob_ilk3", "fob_fav_haric",
    "galop_say_30g", "son_galop_tarih", "son_galop_gun",
    "son_galop_caba", "son_galop_pist", "son_galop_icdis", "son_galop_jokey",
    "son_g1200_raw", "son_g1000_raw", "son_g800_raw", "son_g600_raw", "son_g400_raw",
    "son_g1000_sn", "son_g800_sn", "son_g600_sn", "son_g400_sn",
]


def _get_json(url):
    try:
        req = urllib.request.Request(url, headers=REQ_HEADERS)
        with urllib.request.urlopen(req, timeout=TIMEOUT_SN) as r:
            if r.status != 200:
                return None
            return json.loads(r.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None


def _norm_sehir(pist):
    p = str(pist or "").strip().upper()
    return va.SEHIR_MAP.get(p, p)


def galop_sn(s, mesafe_m):
    """
    Misli galop suresini saniyeye cevirir.
      - '1.13.5' -> 73.5 sn
      - '1,13' (mesafe>=800 ve ilk parca 1 veya 2) -> 73.0 sn (1 dk 13 sn)
      - '56,7' / '28,6' -> 56.7 / 28.6 sn
    """
    if s is None:
        return np.nan
    t = str(s).strip()
    if not t or t.lower() in ("none", "nan", "null", "-"):
        return np.nan
    t = t.replace(",", ".")
    parca = t.split(".")
    try:
        if len(parca) == 3:
            return round(int(parca[0]) * 60.0 + float(f"{parca[1]}.{parca[2]}"), 2)
        if len(parca) == 2:
            if mesafe_m >= 800 and parca[0].isdigit() and int(parca[0]) in (1, 2):
                return round(int(parca[0]) * 60.0 + float(parca[1]), 2)
            return round(float(t), 2)
        return round(float(t), 2)
    except (ValueError, TypeError):
        return np.nan


def _parse_galop_tarih(s):
    if not s:
        return None
    t = str(s).strip()
    for fmt in ("%d/%m/%y", "%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(t, fmt).date()
        except ValueError:
            continue
    return None


def _fob_cek_pist(pist):
    """
    Verilen pist icin Misli FOB oranlarini ceker.
    Doner: {kosu_no: {at_no: {"fob_ganyan": ..., "fob_limit": ..., "fob_ilk2": ..., "fob_ilk3": ..., "fob_fav_haric": ...}}}
    """
    out = {}
    hedef = _norm_sehir(pist)
    try:
        liste = _get_json(FOB_LIST_URL)
        if not isinstance(liste, dict):
            return out
        fid = None
        for item in (liste.get("data") or []):
            hpd = item.get("hpd") or {}
            if _norm_sehir(hpd.get("ky")) == hedef:
                fid = item.get("i")
                break
        if fid is None:
            return out

        detay = _get_json(FOB_DETAIL_URL.format(fid=fid))
        if not isinstance(detay, dict):
            return out
        rns = ((detay.get("data") or {}).get("rn")) or []
        for rn in rns:
            kno = va._as_int(rn.get("no"))
            if kno is None:
                continue
            k_map = {}
            for bt in (rn.get("rfbdl") or []):
                gt = str(bt.get("gt") or "").strip().upper()
                if gt not in ("GANYAN", "ILK_IKI", "ILK_UC", "FAVORI_HARIC"):
                    continue
                for hf in (bt.get("hfbdl") or []):
                    nl = hf.get("nl") or []
                    if len(nl) != 1:
                        continue
                    ano = va._as_int(nl[0])
                    if ano is None:
                        continue
                    odd = va.vir_float(hf.get("odd"))
                    rec = k_map.setdefault(ano, {})
                    if gt == "GANYAN":
                        rec["fob_ganyan"] = odd
                        rec["fob_limit"] = va.vir_float(hf.get("la"))
                    elif gt == "ILK_IKI":
                        rec["fob_ilk2"] = odd
                    elif gt == "ILK_UC":
                        rec["fob_ilk3"] = odd
                    elif gt == "FAVORI_HARIC":
                        rec["fob_fav_haric"] = odd
            if k_map:
                out[kno] = k_map
    except Exception:
        return {}
    return out


def _galop_cek_kosu(tarih_iso, pist, kosu_no):
    """Bir kosunun Misli galop JSON listesini ceker (Turkce ad, bos donerse ASCII yedek)."""
    norm = _norm_sehir(pist)
    tr_ad = MISLI_GALOP_SEHIR.get(norm, norm)
    denenecek = [tr_ad]
    if norm != tr_ad:
        denenecek.append(norm)
    for sh in denenecek:
        try:
            url = GALOP_URL.format(
                tarih=urllib.parse.quote(str(tarih_iso)),
                sehir=urllib.parse.quote(str(sh)),
                kosu_no=int(kosu_no),
            )
            data = _get_json(url)
            if isinstance(data, list) and data:
                return data
        except Exception:
            continue
    return []


def _at_galop_ozet(gal_list, kosu_gunu, at_kod, no):
    """Bir at icin onceki idmanlari ozetler."""
    bos = {
        "galop_say_30g": 0,
        "son_galop_tarih": "",
        "son_galop_gun": np.nan,
        "son_galop_caba": "",
        "son_galop_pist": "",
        "son_galop_icdis": "",
        "son_galop_jokey": "",
        "son_g1200_raw": "",
        "son_g1000_raw": "",
        "son_g800_raw": "",
        "son_g600_raw": "",
        "son_g400_raw": "",
        "son_g1000_sn": np.nan,
        "son_g800_sn": np.nan,
        "son_g600_sn": np.nan,
        "son_g400_sn": np.nan,
    }
    if not gal_list:
        return bos

    secili = []
    if at_kod is not None:
        secili = [x for x in gal_list if va._as_int(x.get("AtId")) == at_kod]
    if not secili and no is not None:
        secili = [x for x in gal_list if va._as_int(x.get("FormaNo")) == no]
    if not secili:
        return bos

    gecerli = []
    for x in secili:
        dt = _parse_galop_tarih(x.get("Tarih"))
        if dt is not None and dt <= kosu_gunu:
            gecerli.append((dt, x))
    if not gecerli:
        return bos

    gecerli.sort(key=lambda pair: pair[0], reverse=True)
    son_dt, son = gecerli[0]
    gun_fark = (kosu_gunu - son_dt).days
    say_30g = sum(1 for dt, _ in gecerli if 0 <= (kosu_gunu - dt).days <= 30)

    def _raw(k):
        v = son.get(k)
        return "" if v is None else str(v).strip()

    g1200_r = _raw("Galop1200veUstu")
    g1000_r = _raw("Bin")
    g800_r = _raw("SekizYuz")
    g600_r = _raw("AltiYuz")
    g400_r = _raw("DortYuz")

    return {
        "galop_say_30g": say_30g,
        "son_galop_tarih": son_dt.isoformat(),
        "son_galop_gun": gun_fark,
        "son_galop_caba": _raw("CalismaCaba"),
        "son_galop_pist": _raw("PistDurum"),
        "son_galop_icdis": _raw("IcDis"),
        "son_galop_jokey": _raw("IdmanJokeyi"),
        "son_g1200_raw": g1200_r,
        "son_g1000_raw": g1000_r,
        "son_g800_raw": g800_r,
        "son_g600_raw": g600_r,
        "son_g400_raw": g400_r,
        "son_g1000_sn": galop_sn(g1000_r, 1000),
        "son_g800_sn": galop_sn(g800_r, 800),
        "son_g600_sn": galop_sn(g600_r, 600),
        "son_g400_sn": galop_sn(g400_r, 400),
    }


def _atomik_golge_yaz(yeni_satirlar):
    yeni_df = pd.DataFrame(yeni_satirlar, columns=KOL_GOLGE)
    if GOLGE_YOL.exists():
        try:
            eski = pd.read_csv(GOLGE_YOL, low_memory=False)
            for c in KOL_GOLGE:
                if c not in eski.columns:
                    eski[c] = np.nan
            tum = pd.concat([eski[KOL_GOLGE], yeni_df], ignore_index=True)
        except Exception:
            tum = yeni_df
    else:
        tum = yeni_df
    tum = tum.drop_duplicates(subset=["tarih", "pist", "seq", "ayak", "no"], keep="last").reset_index(drop=True)
    tmp = GOLGE_YOL.with_suffix(".tmp")
    tum.to_csv(tmp, index=False, encoding="utf-8", columns=KOL_GOLGE)
    os.replace(tmp, GOLGE_YOL)


def golge_topla_ve_yaz(kayit_ts, tarih, pist, seq, ayak_at_listesi, test_modu=False):
    """
    ayak_at_listesi: list of dict(ayak, kosu_no, race_kod, dk_kala, no, at_kod, at_ad)
    Doner: (toplam_satir, fob_eslesen_say, galop_eslesen_say)
    Asla exception firlatmaz.
    """
    if not ayak_at_listesi:
        return 0, 0, 0
    try:
        kosu_gunu = datetime.strptime(str(tarih), "%Y-%m-%d").date()
        fob_pist = _fob_cek_pist(pist)
        gal_cache = {}
        satirlar = []
        fob_ok_say = 0
        gal_ok_say = 0

        # Ayak bazinda devig olasiligi icin grupla
        by_ayak = {}
        for item in ayak_at_listesi:
            by_ayak.setdefault(int(item["ayak"]), []).append(item)

        for ay_no in sorted(by_ayak.keys()):
            atlar = by_ayak[ay_no]
            kno = va._as_int(atlar[0].get("kosu_no"))
            if kno is not None and kno not in gal_cache:
                gal_cache[kno] = _galop_cek_kosu(tarih, pist, kno)
            gal_list = gal_cache.get(kno, [])
            fob_kosu = fob_pist.get(kno, {}) if kno is not None else {}

            # Tum atlarda gecerli fob_ganyan > 1.0 varsa devig fob_p hesapla
            g_vals = []
            for it in atlar:
                ano = va._as_int(it.get("no"))
                fg = (fob_kosu.get(ano) or {}).get("fob_ganyan") if ano is not None else None
                g_vals.append(fg if (fg is not None and fg > 1.0) else np.nan)
            devig_ok = all(np.isfinite(x) for x in g_vals) and len(g_vals) > 0
            inv_sum = sum(1.0 / x for x in g_vals) if devig_ok else 0.0

            for idx, it in enumerate(atlar):
                ano = va._as_int(it.get("no"))
                akod = va._as_int(it.get("at_kod"))
                f_rec = fob_kosu.get(ano, {}) if ano is not None else {}
                fg = f_rec.get("fob_ganyan", np.nan)
                if fg is not None and not (isinstance(fg, float) and np.isnan(fg)):
                    fob_ok_say += 1
                fob_p = round((1.0 / g_vals[idx]) / inv_sum, 5) if (devig_ok and inv_sum > 0) else np.nan

                g_ozet = _at_galop_ozet(gal_list, kosu_gunu, akod, ano)
                if g_ozet["son_galop_tarih"]:
                    gal_ok_say += 1

                sat = {
                    "kayit_ts": kayit_ts,
                    "tarih": tarih,
                    "pist": pist,
                    "seq": int(seq),
                    "ayak": ay_no,
                    "kosu_no": kno,
                    "race_kod": va._as_int(it.get("race_kod")),
                    "dk_kala": round(float(it.get("dk_kala", np.nan)), 1) if pd.notna(it.get("dk_kala")) else np.nan,
                    "no": ano,
                    "at_kod": akod,
                    "at_ad": it.get("at_ad"),
                    "fob_ganyan": fg if fg is not None else np.nan,
                    "fob_limit": f_rec.get("fob_limit", np.nan),
                    "fob_p": fob_p,
                    "fob_ilk2": f_rec.get("fob_ilk2", np.nan),
                    "fob_ilk3": f_rec.get("fob_ilk3", np.nan),
                    "fob_fav_haric": f_rec.get("fob_fav_haric", np.nan),
                }
                sat.update(g_ozet)
                satirlar.append(sat)

        if not test_modu and satirlar:
            _atomik_golge_yaz(satirlar)
        return len(satirlar), fob_ok_say, gal_ok_say
    except Exception:
        return 0, 0, 0
