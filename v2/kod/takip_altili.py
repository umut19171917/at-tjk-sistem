# -*- coding: utf-8 -*-
"""
takip_altili.py — v2 Modül 4: Çapraz Platform (Debian Linux + Windows) 5–10 dk Takip + Sonuçlandırıcı.
Kullanim:
  python takip_altili.py --once                # normal tek gecis (cron / systemd)
  python takip_altili.py --test                # kuru kosum (CSV yazmaz, Telegram atmaz)
  python takip_altili.py --tarih 2026-12-16    # belirli gun icin kuru/canli test
"""
import argparse
import os
import sys
import traceback
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import veri_altili as va    # noqa: E402
import model_altili as ma   # noqa: E402
import kupon_altili as ka   # noqa: E402
import misli_golge as mg    # noqa: E402
import panel_altili as pa   # noqa: E402

KUPON_YOL = va.V2_VERI / "altili_kupon.csv"
ANI_YOL = va.V2_VERI / "altili_karar_ani.csv"
TEM_YOL = va.V2_VERI / "altili_temettu.csv"
GECIS_YOL = va.V2_VERI / "takip_gecis.txt"
LOG_YOL = va.V2_VERI / "takip_log.txt"
KILIT_YOL = va.V2_VERI / "takip.kilit"

KOL_KUPON = [
    "kayit_ts", "tarih", "pist", "seq", "ilk_saat", "sinif", "sahte_fav_say",
    "kol", "parca", "kombo", "bedel_tl", "ayak", "kosu_no", "race_kod", "saat",
    "secim", "kazanan", "tuttu", "sonuclandi",
]
KOL_ANI = [
    "kayit_ts", "tarih", "pist", "seq", "ayak", "kosu_no", "race_kod",
    "saat", "dk_kala", "no", "at_ad", "zengin_bot1", "p_v2", "agf_p", "kamu", "oran",
]
KOL_TEM = ["tarih", "pist", "seq", "temettu", "devir"]

_KILIT_FH = None


def logla(msg):
    satir = f"{va.tr_simdi():%Y-%m-%d %H:%M:%S}  {msg}"
    print(satir, flush=True)
    try:
        with open(LOG_YOL, "a", encoding="utf-8") as f:
            f.write(satir + "\n")
    except OSError:
        pass


def tek_instans():
    """Capraz platform dosya kilidi (Windows msvcrt / Linux fcntl)."""
    global _KILIT_FH
    _KILIT_FH = open(KILIT_YOL, "w")
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(_KILIT_FH.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(_KILIT_FH.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _atomik_csv(df, yol, kolonlar):
    tmp = yol.with_suffix(".tmp")
    df.to_csv(tmp, index=False, encoding="utf-8", columns=kolonlar)
    os.replace(tmp, yol)


def _oku_csv(yol, kolonlar):
    if yol.exists():
        df = pd.read_csv(yol, low_memory=False)
        for c in kolonlar:
            if c not in df.columns:
                df[c] = np.nan
        for c in ("kazanan", "sonuclandi", "secim"):
            if c in df.columns:
                df[c] = df[c].astype(object)
        return df
    return pd.DataFrame(columns=kolonlar)


def _marker_oku(tarih):
    if not GECIS_YOL.exists():
        return set()
    out = set()
    for ln in GECIS_YOL.read_text(encoding="utf-8", errors="ignore").splitlines():
        p = ln.split("\t", 1)
        if len(p) == 2 and p[0] == tarih:
            out.add(p[1])
    return out


def _marker_yaz(tarih, anahtar):
    with open(GECIS_YOL, "a", encoding="utf-8") as f:
        f.write(f"{tarih}\t{anahtar}\n")


def _sabah_bakim(tarih, done, test_modu):
    simdi = va.tr_simdi()
    if test_modu or "SABAH" in done or (simdi.hour, simdi.minute) < (9, 30):
        return
    try:
        arsiv_df, n = va.gunluk_guncelle()
        if n > 0:
            logla(f"sabah: arsiv guncellendi (+{n} kosu)")
        ma.onbellek_yukle(arsiv_df=arsiv_df, max_yas_gun=1)
        _marker_yaz(tarih, "SABAH")
    except Exception as e:
        logla(f"sabah bakim uyarisi: {type(e).__name__}: {e}")


def _kupon_kur_gecisi(pistler, ymd, tarih, dk_esik=20, test_modu=False):
    kup = _oku_csv(KUPON_YOL, KOL_KUPON)
    ani = _oku_csv(ANI_YOL, KOL_ANI)
    simdi = va.tr_simdi()

    arsiv_df = va.arsiv_oku()
    ob = ma.onbellek_yukle(arsiv_df=arsiv_df)

    yeni_k_satir, yeni_a_satir = [], []
    kurulan_mesajlar = []
    golge_isler = []

    for pist in pistler:
        po = va.program_cek(pist, ymd)
        if not po or po.get("_hata"):
            continue
        pencereler = va.altili_pencereleri(po)
        if not pencereler:
            continue

        raw_df = va.program_duzlestir(po, pist, ymd)
        if raw_df.empty:
            continue

        # Hangi Altili vadesinde?
        vadesi_gelen = []
        for seq, pencere, ilk_saat in pencereler:
            try:
                post_dt = datetime.strptime(f"{tarih} {ilk_saat}", "%Y-%m-%d %H:%M")
            except ValueError:
                continue
            dk_k = (post_dt - simdi).total_seconds() / 60.0
            if not test_modu:
                if dk_k > dk_esik or dk_k < -3:
                    continue
                if len(kup) and ((kup["tarih"] == tarih) & (kup["pist"] == pist) & (pd.to_numeric(kup["seq"], errors="coerce") == seq)).any():
                    continue
            vadesi_gelen.append((seq, pencere, ilk_saat, dk_k))

        if not vadesi_gelen:
            continue

        # seq_map ve dk_map olustur
        seq_map, dk_map = {}, {}
        for seq, pencere, _, _ in vadesi_gelen:
            for k in pencere:
                rk = va._as_int(k.get("KOD"))
                if rk is None:
                    continue
                seq_map[rk] = seq
                try:
                    pdt = datetime.strptime(f"{tarih} {k.get('SAAT', '')}", "%Y-%m-%d %H:%M")
                    dk_map[rk] = (pdt - simdi).total_seconds() / 60.0
                except ValueError:
                    dk_map[rk] = 90.0

        tg = ma.canli_puanla(raw_df, tarih, arsiv_df=arsiv_df, onbellek=ob, seq_map=seq_map, dk_map=dk_map)
        if tg.empty:
            continue
        tg["kosu_no_i"] = pd.to_numeric(tg["kosu_no"], errors="coerce")

        birim = va.birim_fiyat(pist)
        ts = simdi.strftime("%Y-%m-%d %H:%M")

        for seq, pencere, ilk_saat, _ in vadesi_gelen:
            ayak_ham, ek_list, ayak_meta, eksik = [], [], [], False
            golge_atlar = []
            for ai, k in enumerate(pencere):
                kno = va._as_int(k.get("RACENO") or k.get("NO"))
                rk = va._as_int(k.get("KOD"))
                g = tg[tg["kosu_no_i"] == kno].sort_values("no")
                g = g[pd.to_numeric(g["p_v2"], errors="coerce").notna()]
                if len(g) < 4:
                    eksik = True
                    break
                ek_grp = ka.ekuri_gruplari_df(g)
                ek_list.append(ek_grp)
                sat = []
                dk_k = dk_map.get(rk, 90.0)
                for _, r in g.iterrows():
                    p_val = float(r["p_v2"])
                    ag_val = float(r["agf_p"]) if pd.notna(r["agf_p"]) else p_val
                    zb_val = float(r["zengin_bot1"]) if pd.notna(r["zengin_bot1"]) else (1.0 / len(g))
                    sat.append((int(r["no"]), p_val, ag_val, zb_val))
                    yeni_a_satir.append({
                        "kayit_ts": ts, "tarih": tarih, "pist": pist, "seq": seq,
                        "ayak": ai + 1, "kosu_no": kno, "race_kod": rk,
                        "saat": str(k.get("SAAT", "")).strip(), "dk_kala": round(dk_k, 1),
                        "no": int(r["no"]), "at_ad": r.get("at_ad"),
                        "zengin_bot1": round(zb_val, 5), "p_v2": round(p_val, 5),
                        "agf_p": round(ag_val, 5),
                        "kamu": round(float(r["kamu"]), 5) if pd.notna(r["kamu"]) else np.nan,
                        "oran": r.get("ganyan_muhtemel"),
                    })
                    golge_atlar.append({
                        "ayak": ai + 1, "kosu_no": kno, "race_kod": rk,
                        "dk_kala": dk_k, "no": int(r["no"]),
                        "at_kod": va._as_int(r.get("at_kod")),
                        "at_ad": r.get("at_ad"),
                    })
                ayak_ham.append(sat)
                ayak_meta.append({"kosu_no": kno, "race_kod": rk, "saat": str(k.get("SAAT", "")).strip()})

            if eksik:
                logla(f"{pist} {seq}. Altili: bir ayak kapsam disi -> atlandi")
                continue

            sinif, sahte_fav, kuponlar = ka.kuponlari_kur(ayak_ham, ek_list, birim_tl=birim, devir_tl=0.0)
            sf_say = len(sahte_fav)
            for kp in kuponlar:
                for ai in range(6):
                    yeni_k_satir.append({
                        "kayit_ts": ts, "tarih": tarih, "pist": pist, "seq": seq,
                        "ilk_saat": ilk_saat, "sinif": sinif, "sahte_fav_say": sf_say,
                        "kol": kp["kol"], "parca": kp["parca"], "kombo": kp["kombo"],
                        "bedel_tl": kp["bedel_tl"], "ayak": ai + 1,
                        "kosu_no": ayak_meta[ai]["kosu_no"],
                        "race_kod": ayak_meta[ai]["race_kod"], "saat": ayak_meta[ai]["saat"],
                        "secim": ",".join(str(x) for x in kp["secimler"][ai]),
                        "kazanan": "", "tuttu": np.nan, "sonuclandi": "",
                    })
            kurulan_mesajlar.append((pist, seq, sinif, sf_say, kuponlar))
            golge_isler.append((ts, pist, seq, golge_atlar))

    if test_modu:
        print(f"\n=== KURU KOSUM SONUCU ({tarih}) ===")
        if not kurulan_mesajlar:
            print("Bugun izinli pistlerde Altili penceresi bulunamadi.")
        for idx, (pist, seq, sinif, sf_say, kuponlar) in enumerate(kurulan_mesajlar):
            print(f"\n{pist} {seq}. Altili [Sinif {sinif} · karisik_ayak={sf_say}]:")
            for kp in kuponlar:
                sat = " / ".join(",".join(str(x) for x in s) for s in kp["secimler"])
                print(f"  {kp['kol']} (P{kp['parca']}): {sat}  [{kp['kombo']} kombo · {kp['bedel_tl']:,.2f} TL]")
            ts_g, pst_g, seq_g, g_atlar = golge_isler[idx]
            n_sat, n_fob, n_gal = mg.golge_topla_ve_yaz(ts_g, tarih, pst_g, seq_g, g_atlar, test_modu=True)
            print(f"  [Misli Golge Test] {n_sat} satir, FOB={n_fob}, Galop={n_gal}")
        return len(kurulan_mesajlar)

    if yeni_k_satir:
        kup_yeni = pd.concat([kup, pd.DataFrame(yeni_k_satir)], ignore_index=True)
        _atomik_csv(kup_yeni, KUPON_YOL, KOL_KUPON)
    if yeni_a_satir:
        ani_yeni = pd.concat([ani, pd.DataFrame(yeni_a_satir)], ignore_index=True)
        _atomik_csv(ani_yeni, ANI_YOL, KOL_ANI)
    if yeni_k_satir:
        pa.html_yaz()
    for pist, seq, sinif, sf_say, kuponlar in kurulan_mesajlar:
        pa.telegram_kurulum_gonder(tarih, pist, seq, sinif, kuponlar)
        logla(f"altili kuruldu: {tarih} {pist} {seq}. Altili [Sinif {sinif}, karisik={sf_say}] ({len(kuponlar)} kupon)")
    # Misli golge kaydi (fail-safe; kupon/panel/telegram tamamlandiktan sonra)
    for ts_g, pst_g, seq_g, g_atlar in golge_isler:
        try:
            n_sat, n_fob, n_gal = mg.golge_topla_ve_yaz(ts_g, tarih, pst_g, seq_g, g_atlar, test_modu=False)
            logla(f"misli golge: {tarih} {pst_g} {seq_g}. Altili ({n_sat} at, fob={n_fob}, galop={n_gal})")
        except Exception as e:
            logla(f"misli golge uyarisi: {type(e).__name__}: {e}")
    return len(kurulan_mesajlar)


def sonuclandir_gecisi():
    kup = _oku_csv(KUPON_YOL, KOL_KUPON)
    if kup.empty:
        return 0
    kup["kazanan"] = kup["kazanan"].astype(object)
    kup["sonuclandi"] = kup["sonuclandi"].astype(object)
    tem = _oku_csv(TEM_YOL, KOL_TEM)
    simdi = va.tr_simdi()
    kup["tuttu"] = pd.to_numeric(kup["tuttu"], errors="coerce")
    degisen = 0
    yeni_tem = 0
    sonuc_onbellek = {}

    def _sonuc_al(tarih, pist):
        k = (tarih, pist)
        if k not in sonuc_onbellek:
            sonuc_onbellek[k] = va.sonuc_cek(pist, tarih.replace("-", ""))
        return sonuc_onbellek[k]

    # 1) Acik ayaklari sonuclandir
    acik = kup[kup["tuttu"].isna()]
    for (tarih, pist), grp in acik.groupby(["tarih", "pist"]):
        uygun = False
        for _, r in grp.iterrows():
            try:
                pdt = datetime.strptime(f"{tarih} {r['saat']}", "%Y-%m-%d %H:%M")
                if simdi >= pdt + timedelta(minutes=15):
                    uygun = True
                    break
            except ValueError:
                uygun = True
                break
        if not uygun:
            continue

        so = _sonuc_al(tarih, pist)
        if not so or so.get("_hata"):
            if (simdi.date() - datetime.strptime(tarih, "%Y-%m-%d").date()).days >= 7:
                idx = kup.index[(kup["tarih"] == tarih) & (kup["pist"] == pist) & kup["tuttu"].isna()]
                kup.loc[idx, "kazanan"] = "IPTAL"
                kup.loc[idx, "tuttu"] = 0
                kup.loc[idx, "sonuclandi"] = simdi.strftime("%Y-%m-%d")
                degisen += len(idx)
            continue

        kaz_map, _, alt_tem = va.sonuc_kazananlar_ve_temettu(so)
        idx = kup.index[(kup["tarih"] == tarih) & (kup["pist"] == pist) & kup["tuttu"].isna()]
        for i in idx:
            rk = va._as_int(kup.at[i, "race_kod"])
            if rk in kaz_map:
                kaz = kaz_map[rk]
                sec = {int(x) for x in str(kup.at[i, "secim"]).split(",") if x.strip().isdigit()}
                kup.at[i, "kazanan"] = ",".join(str(x) for x in sorted(kaz))
                kup.at[i, "tuttu"] = 1 if (sec & kaz) else 0
                kup.at[i, "sonuclandi"] = simdi.strftime("%Y-%m-%d")
                degisen += 1

        for sq, (ttl, dtl) in alt_tem.items():
            var_m = ((tem["tarih"] == tarih) & (tem["pist"] == pist) & (pd.to_numeric(tem["seq"], errors="coerce") == sq)).any()
            if not var_m and (ttl > 0 or dtl > 0):
                tem = pd.concat([tem, pd.DataFrame([{"tarih": tarih, "pist": pist, "seq": sq, "temettu": ttl, "devir": dtl}])], ignore_index=True)
                yeni_tem += 1

    if degisen:
        _atomik_csv(kup, KUPON_YOL, KOL_KUPON)
        logla(f"sonuclandir: {degisen} ayak islendi.")

    # 2) Tum ayaklari bitmis ama temettusu/ozeti henuz tamamlanmamis Altililar (K165)
    kup = _oku_csv(KUPON_YOL, KOL_KUPON)
    kup["tuttu"] = pd.to_numeric(kup["tuttu"], errors="coerce")
    for (tarih, pist, seq), grp in kup.groupby(["tarih", "pist", "seq"]):
        if grp["tuttu"].isna().any():
            continue
        seq_i = int(seq)
        mkey = f"OZET_{pist}_{seq_i}"
        if mkey in _marker_oku(tarih):
            continue
        if (simdi.date() - datetime.strptime(str(tarih), "%Y-%m-%d").date()).days >= 7:
            continue

        trow = tem[(tem["tarih"] == tarih) & (tem["pist"] == pist) & (pd.to_numeric(tem["seq"], errors="coerce") == seq_i)]
        if trow.empty:
            so = _sonuc_al(str(tarih), str(pist))
            if so and not so.get("_hata"):
                _, _, alt_tem = va.sonuc_kazananlar_ve_temettu(so)
                for sq, (ttl, dtl) in alt_tem.items():
                    var_m = ((tem["tarih"] == tarih) & (tem["pist"] == pist) & (pd.to_numeric(tem["seq"], errors="coerce") == sq)).any()
                    if not var_m and (ttl > 0 or dtl > 0):
                        tem = pd.concat([tem, pd.DataFrame([{"tarih": tarih, "pist": pist, "seq": sq, "temettu": ttl, "devir": dtl}])], ignore_index=True)
                        yeni_tem += 1
            trow = tem[(tem["tarih"] == tarih) & (tem["pist"] == pist) & (pd.to_numeric(tem["seq"], errors="coerce") == seq_i)]
            if trow.empty:
                continue

        tem_tl = float(pd.to_numeric(trow["temettu"], errors="coerce").iloc[0] or 0.0)
        pa.telegram_sonuc_gonder(tarih, pist, seq_i, tem_tl, kup, tem)
        _marker_yaz(tarih, mkey)

    if yeni_tem:
        _atomik_csv(tem, TEM_YOL, KOL_TEM)
    if degisen or yeni_tem:
        pa.html_yaz()
    return degisen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="Normal tek gecis (cron / systemd)")
    ap.add_argument("--test", action="store_true", help="Kuru kosum (CSV/Telegram yok)")
    ap.add_argument("--tarih", default=va.tr_bugun().isoformat(), help="YYYY-MM-DD")
    ap.add_argument("--dk", type=int, default=20, help="1. ayaga kac dk kala kurulsun")
    args = ap.parse_args()

    if not args.test and not tek_instans():
        return

    try:
        tarih = args.tarih
        ymd = tarih.replace("-", "")
        done = _marker_oku(tarih)
        _sabah_bakim(tarih, done, test_modu=args.test)

        pistler = [p for p, _ in va.yerli_pistler(ymd, kaynak="program") if p not in va.EXCL]
        if pistler:
            _kupon_kur_gecisi(pistler, ymd, tarih, dk_esik=args.dk, test_modu=args.test)
        if not args.test:
            sonuclandir_gecisi()
    except Exception:
        logla("GECIS HATA:\n" + traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
