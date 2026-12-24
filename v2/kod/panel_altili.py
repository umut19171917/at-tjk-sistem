# -*- coding: utf-8 -*-
"""
panel_altili.py — v2 Modül 5: Çok Sade PC HTML Ekranı + Mini Web Sunucusu + Sade Telegram.
Harici CDN YOK; yalnız kendi içi CSS ve yalın tablo/kartlar.
Kullanim:
  python panel_altili.py --html
  python panel_altili.py --serve --port 8765 [--sifre PAROLA]
"""
import argparse
import base64
import html
import http.server
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import veri_altili as va  # noqa: E402

RAPOR_DIR = va.V2_KOK / "raporlar"
RAPOR_DIR.mkdir(parents=True, exist_ok=True)
PANEL_YOL = RAPOR_DIR / "panel.html"
KUPON_YOL = va.V2_VERI / "altili_kupon.csv"
ANI_YOL = va.V2_VERI / "altili_karar_ani.csv"
TEM_YOL = va.V2_VERI / "altili_temettu.csv"
TG_CFG_V2 = va.V2_VERI / "telegram_config.json"
TG_CFG_V1 = va.V2_KOK.parent / "kod" / "telegram_config.json"

AKTIF_KOLLAR = ("rasyonel_900", "rasyonel_1800_taban", "zengin_900")
EMEKLI_KOLLAR = ("rasyonel_1800",)
KOL_SIRASI = AKTIF_KOLLAR + EMEKLI_KOLLAR
KOL_ADLARI = {
    "rasyonel_900": "Rasyonel 900 (~1.125 TL)",
    "rasyonel_1800_taban": "Rasyonel 1800 Taban-900 (~2.250 TL)",
    "zengin_900": "ZenginBot1 900 - Saf Form (~1.125 TL)",
    "rasyonel_1800": "Rasyonel 1800 (Emekli)",
}
SINIF_ETIKET = {"A": "Sınıf A · Karışık", "B": "Sınıf B · Dengeli", "C": "Sınıf C · Favori"}


def _tg_cfg():
    for p in (TG_CFG_V2, TG_CFG_V1):
        if p.exists():
            try:
                c = json.loads(p.read_text(encoding="utf-8"))
                if c.get("token") and c.get("chat_id"):
                    return c
            except Exception:
                continue
    return None


def telegram_gonder(mesaj):
    c = _tg_cfg()
    if not c:
        return False
    try:
        data = urllib.parse.urlencode({
            "chat_id": c["chat_id"],
            "text": mesaj,
            "disable_web_page_preview": "true",
        }).encode("utf-8")
        req = urllib.request.Request(f"https://api.telegram.org/bot{c['token']}/sendMessage", data=data)
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception:
        return False


def telegram_kurulum_gonder(tarih, pist, seq, sinif, kuponlar):
    etiket_s = SINIF_ETIKET.get(sinif, f"Sinif {sinif}")
    sat = [f"ALTILI KURULDU | {tarih} {pist} {seq}. Altili [{etiket_s}]", ""]
    for kp in kuponlar:
        diz = " / ".join(",".join(str(x) for x in s) for s in kp["secimler"])
        etiket = f"{kp['kol']} (P{kp['parca']})" if kp["parca"] > 1 else kp["kol"]
        sat.append(f"- {etiket}: {diz} ({kp['bedel_tl']:,.0f} TL)")
    return telegram_gonder("\n".join(sat))


def _ani_indeksle():
    """altili_karar_ani.csv'den (agf_map, sinif_map) uretir."""
    if not ANI_YOL.exists():
        return {}, {}
    try:
        df = pd.read_csv(ANI_YOL, low_memory=False)
    except Exception:
        return {}, {}
    if df.empty:
        return {}, {}
    agf_map = {}
    sinif_map = {}
    for (trh, pst, seq, ay), g in df.groupby(["tarih", "pist", "seq", "ayak"], sort=False):
        s_agf = pd.to_numeric(g["agf_p"], errors="coerce")
        ranks = s_agf.rank(ascending=False, method="min")
        for idx, r in g.iterrows():
            no_v = pd.to_numeric(r.get("no"), errors="coerce")
            av = s_agf.loc[idx]
            rv = ranks.loc[idx]
            if pd.notna(no_v) and pd.notna(av) and pd.notna(rv):
                agf_map[(str(trh), str(pst), int(seq), int(ay), int(no_v))] = (int(rv), float(av) * 100.0)
    for (trh, pst, seq), g in df.groupby(["tarih", "pist", "seq"], sort=False):
        max_ps = [float(pd.to_numeric(ga["p_v2"], errors="coerce").max()) for _, ga in g.groupby("ayak")]
        if len(max_ps) == 6 and all(np.isfinite(x) for x in max_ps):
            p_fav = float(np.prod(max_ps))
            if p_fav < 0.00075:
                sinif_map[(str(trh), str(pst), int(seq))] = "A"
            elif p_fav >= 0.00135:
                sinif_map[(str(trh), str(pst), int(seq))] = "C"
            else:
                sinif_map[(str(trh), str(pst), int(seq))] = "B"
    return agf_map, sinif_map


def _ozet_hesapla(kup_df, tem_df):
    if kup_df.empty:
        return [], []
    tem_map = {}
    if not tem_df.empty:
        for _, r in tem_df.iterrows():
            tem_map[(str(r["tarih"]), str(r["pist"]), int(r["seq"]))] = float(pd.to_numeric(r["temettu"], errors="coerce") or 0.0)

    kup_df = kup_df.copy()
    kup_df["tuttu_n"] = pd.to_numeric(kup_df["tuttu"], errors="coerce")
    kup_df["bedel_n"] = pd.to_numeric(kup_df["bedel_tl"], errors="coerce").fillna(0.0)

    # Her (tarih, pist, seq, kol) -> bir olay (parcaliysa herhangi bir parca 6/6 tutarsa odul alinir)
    olaylar = []
    for (trh, pst, seq, kol), g in kup_df.groupby(["tarih", "pist", "seq", "kol"], sort=False):
        parcalar = []
        tam = True
        bedel = 0.0
        max_tut = 0
        tutan_parca = 0
        for pno, gp in g.groupby("parca"):
            bedel += float(gp["bedel_n"].iloc[0])
            if gp["tuttu_n"].isna().any():
                tam = False
            else:
                t = int(gp["tuttu_n"].sum())
                if t > max_tut:
                    max_tut = t
                if t == 6:
                    tutan_parca += 1
            parcalar.append((int(pno), gp.sort_values("ayak")))
        tem_tl = tem_map.get((str(trh), str(pst), int(seq)), 0.0)
        odul = (tem_tl * tutan_parca) if tam else 0.0
        olaylar.append({
            "tarih": str(trh), "pist": str(pst), "seq": int(seq),
            "sinif": str(g["sinif"].iloc[0]), "kol": str(kol),
            "tam": tam, "max_tut": max_tut, "bedel": bedel, "odul": odul,
            "tem_tl": tem_tl, "parcalar": parcalar,
        })

    # Kol bazli genel toplam (aktif kollar hep gorunur; emekli kol yalniz gecmis kaydi varsa)
    toplamlar = []
    for kol in KOL_SIRASI:
        sub = [x for x in olaylar if x["kol"] == kol and x["tam"]]
        n = len(sub)
        if kol in EMEKLI_KOLLAR and n == 0:
            continue
        n6 = sum(1 for x in sub if x["max_tut"] == 6)
        n5 = sum(1 for x in sub if x["max_tut"] == 5)
        bed = sum(x["bedel"] for x in sub)
        od = sum(x["odul"] for x in sub)
        net = od - bed
        roi = (od / bed - 1.0) * 100.0 if bed > 0 else 0.0
        toplamlar.append({
            "kol": kol, "ad": KOL_ADLARI.get(kol, kol), "emekli": kol in EMEKLI_KOLLAR,
            "n": n, "n6": n6, "n5": n5, "bedel": bed, "odul": od, "net": net, "roi": roi,
        })
    return toplamlar, olaylar


def telegram_sonuc_gonder(tarih, pist, seq, tem_tl, kup_df, tem_df):
    toplamlar, olaylar = _ozet_hesapla(kup_df, tem_df)
    sat = [f"ALTILI BITTI | {tarih} {pist} {seq}. Altili | Temettu: {tem_tl:,.0f} TL", ""]
    for kol in AKTIF_KOLLAR:
        ev = [x for x in olaylar if x["tarih"] == tarih and x["pist"] == pist and x["seq"] == seq and x["kol"] == kol]
        if not ev:
            continue
        e = ev[0]
        sat.append(f"- {kol}: {e['max_tut']}/6 | Bedel {e['bedel']:,.0f} -> Odul {e['odul']:,.0f} TL")
    sat.append("")
    sat.append("GENEL TOPLAM:")
    for t in toplamlar:
        if t.get("emekli"):
            continue
        sat.append(f"- {t['kol']}: {t['net']:+,.0f} TL ({t['roi']:+.1f}%) [{t['n']} altili, {t['n6']}x 6/6]")
    return telegram_gonder("\n".join(sat))


def html_yaz():
    kup_df = pd.read_csv(KUPON_YOL, low_memory=False, dtype={"kazanan": str, "sonuclandi": str, "secim": str}) if KUPON_YOL.exists() else pd.DataFrame()
    tem_df = pd.read_csv(TEM_YOL, low_memory=False) if TEM_YOL.exists() else pd.DataFrame()
    toplamlar, olaylar = _ozet_hesapla(kup_df, tem_df)
    agf_map, sinif_map = _ani_indeksle()

    ts = va.tr_simdi().strftime("%d.%m.%Y %H:%M")

    # Genel toplam satirlari
    ozet_rows = []
    for t in toplamlar:
        cls = "pos" if t["net"] > 0 else ("neg" if t["net"] < 0 else "")
        tr_cls = " class='muted'" if t.get("emekli") else ""
        ozet_rows.append(
            f"<tr{tr_cls}><td><strong>{html.escape(t['ad'])}</strong></td>"
            f"<td class='num'>{t['n']}</td><td class='num'>{t['n6']}</td><td class='num'>{t['n5']}</td>"
            f"<td class='num'>{t['bedel']:,.1f} TL</td><td class='num'>{t['odul']:,.1f} TL</td>"
            f"<td class='num {cls}'><strong>{t['net']:+,.1f} TL ({t['roi']:+.1f}%)</strong></td></tr>"
        )
    if not ozet_rows:
        ozet_rows.append("<tr><td colspan='7' class='muted'>Henüz tamamlanmış v2 kuponu yok.</td></tr>")

    # Bulten kartlari (tarih, pist, seq bazinda yeniden eskiye)
    bulten_map = {}
    for ev in olaylar:
        bulten_map.setdefault((ev["tarih"], ev["pist"], ev["seq"]), []).append(ev)

    kartlar_html = []
    for (trh, pst, seq) in sorted(bulten_map.keys(), reverse=True):
        ev_list = bulten_map[(trh, pst, seq)]
        sinif = sinif_map.get((trh, pst, seq), ev_list[0]["sinif"])
        sinif_lbl = SINIF_ETIKET.get(sinif, f"Sınıf {sinif}")
        tem_tl = ev_list[0]["tem_tl"]
        tem_txt = f"Temettü: <strong>{tem_tl:,.2f} TL</strong>" if tem_tl > 0 else "Temettü: bekleniyor"

        kol_satirlari = []
        for kol in KOL_SIRASI:
            match = [x for x in ev_list if x["kol"] == kol]
            if not match:
                continue
            ev = match[0]
            dur_txt = f"<b>{ev['max_tut']}/6</b>" if ev["tam"] else "açık"
            if ev["tam"] and ev["max_tut"] == 6:
                dur_txt = f"<span class='pos'><b>6/6 (+{ev['odul']:,.0f} TL)</b></span>"
            kol_etiket = f"{kol} (Emekli)" if kol in EMEKLI_KOLLAR else kol

            for pno, gp in ev["parcalar"]:
                p_lbl = f" (P{pno})" if len(ev["parcalar"]) > 1 else ""
                hucreler = []
                for _, r in gp.iterrows():
                    sec = html.escape(str(r["secim"]))
                    tut = pd.to_numeric(r["tuttu"], errors="coerce")
                    k_val = str(r["kazanan"]).strip() if pd.notna(r["kazanan"]) else ""
                    if k_val.endswith(".0"):
                        k_val = k_val[:-2]
                    kaz = html.escape(k_val if k_val and k_val != "nan" else "…")
                    agf_ek = ""
                    if k_val and k_val not in ("nan", "IPTAL"):
                        ayak_i = int(pd.to_numeric(r["ayak"], errors="coerce") or 0)
                        k_nos = []
                        for part in k_val.split(","):
                            try:
                                k_nos.append(int(float(part.strip())))
                            except ValueError:
                                pass
                        adaylar = [agf_map[(trh, pst, seq, ayak_i, kn)] for kn in k_nos if (trh, pst, seq, ayak_i, kn) in agf_map]
                        if adaylar:
                            agf_sira, agf_pct = max(adaylar, key=lambda x: x[1])
                            agf_ek = f" · AGF {agf_sira}. (%{agf_pct:.1f})"
                    if pd.isna(tut):
                        c = "wait"
                    elif int(tut) == 1:
                        c = "hit"
                    else:
                        c = "miss"
                    hucreler.append(f"<td class='{c}'><div class='sec'>{sec}</div><div class='kaz'>K: {kaz}{agf_ek}</div></td>")
                kol_satirlari.append(
                    f"<tr><td class='kname'>{html.escape(kol_etiket)}{p_lbl}<div class='muted'>{ev['bedel']:,.0f} TL · {dur_txt}</div></td>"
                    + "".join(hucreler) + "</tr>"
                )

        kartlar_html.append(
            f"<div class='card'><div class='card-h'><span><b>{html.escape(trh)}</b> · {html.escape(pst)} {seq}. Altılı "
            f"<span class='badge badge-{html.escape(sinif)}'>{html.escape(sinif_lbl)}</span></span>"
            f"<span>{tem_txt}</span></div>"
            f"<table class='leg-tbl'><thead><tr><th>Kol</th><th>1. Ayak</th><th>2. Ayak</th><th>3. Ayak</th><th>4. Ayak</th><th>5. Ayak</th><th>6. Ayak</th></tr></thead>"
            f"<tbody>{''.join(kol_satirlari)}</tbody></table></div>"
        )

    if not kartlar_html:
        kartlar_html.append("<div class='card muted'>Henüz kurulmuş canlı Altılı kuponu bulunmuyor.</div>")

    doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta http-equiv="refresh" content="300" />
<title>TJK Altılı v2 — Canlı Takip</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background: #0f1115; color: #e6e8ec; margin: 0; padding: 20px; font-size: 14px; }}
  .wrap {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ font-size: 20px; margin: 0 0 4px 0; }}
  .sub {{ color: #9aa0aa; font-size: 12px; margin-bottom: 18px; }}
  .card {{ background: #171a21; border: 1px solid #282c37; border-radius: 10px; padding: 14px 16px; margin-bottom: 16px; overflow-x: auto; }}
  .card-h {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1px solid #282c37; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 7px 8px; border-bottom: 1px solid #232732; text-align: left; }}
  th {{ color: #9aa0aa; font-weight: 600; font-size: 12px; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .pos {{ color: #34d399; }}
  .neg {{ color: #f87171; }}
  .muted {{ color: #8c93a0; font-size: 12px; }}
  .badge {{ padding: 2px 7px; border-radius: 4px; font-size: 12px; font-weight: 700; margin-left: 6px; }}
  .badge-A {{ background: #3b1d24; color: #fca5a5; }}
  .badge-B {{ background: #1e293b; color: #93c5fd; }}
  .badge-C {{ background: #262932; color: #cbd5e1; }}
  .leg-tbl td.kname {{ width: 190px; }}
  .leg-tbl td.hit {{ background: #122b22; color: #6ee7b7; border-radius: 4px; }}
  .leg-tbl td.miss {{ background: #2b161a; color: #fca5a5; border-radius: 4px; }}
  .leg-tbl td.wait {{ background: #1c2029; color: #cbd5e1; border-radius: 4px; }}
  .sec {{ font-weight: 600; }}
  .kaz {{ font-size: 11px; opacity: 0.8; margin-top: 2px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>TJK Altılı v2 — Sade Takip Paneli</h1>
  <div class="sub">Son güncelleme: {ts} · 5 dk'da bir otomatik yenilenir</div>
  <div class="card">
    <div class="card-h"><strong>Genel Toplam (Tam Sonuçlanmış Altılılar)</strong></div>
    <table>
      <thead><tr><th>Kol</th><th class='num'>Altılı</th><th class='num'>6/6</th><th class='num'>5/6</th><th class='num'>Toplam Maliyet</th><th class='num'>Toplam Ödül</th><th class='num'>Net Kâr/Zarar (ROI)</th></tr></thead>
      <tbody>{''.join(ozet_rows)}</tbody>
    </table>
  </div>
  {''.join(kartlar_html)}
</div>
</body>
</html>"""
    tmp = PANEL_YOL.with_suffix(".tmp")
    tmp.write_text(doc, encoding="utf-8")
    os.replace(tmp, PANEL_YOL)
    return PANEL_YOL


class _PanelHandler(http.server.BaseHTTPRequestHandler):
    def __init__(self, *args, auth_b64=None, **kwargs):
        self.auth_b64 = auth_b64
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.auth_b64:
            hdr = self.headers.get("Authorization", "")
            if hdr != f"Basic {self.auth_b64}":
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="TJK v2 Panel"')
                self.end_headers()
                return
        if not PANEL_YOL.exists():
            html_yaz()
        data = PANEL_YOL.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return


def sunucu_baslat(host="127.0.0.1", port=8765, sifre=None):
    auth_b64 = base64.b64encode(f"at:{sifre}".encode("utf-8")).decode("ascii") if sifre else None
    handler = partial(_PanelHandler, auth_b64=auth_b64)
    srv = http.server.ThreadingHTTPServer((host, port), handler)
    print(f"v2 Panel yayinda: http://{host}:{port}/ (kapatmak icin Ctrl+C)")
    srv.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", action="store_true", help="panel.html olustur")
    ap.add_argument("--serve", action="store_true", help="Mini web sunucusunu baslat")
    ap.add_argument("--host", default="127.0.0.1", help="Dinlenecek IP (varsayilan: 127.0.0.1)")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--sifre", default=None, help="Opsiyonel tarayici parolasi (kullanici: at)")
    args = ap.parse_args()
    if args.serve:
        sunucu_baslat(host=args.host, port=args.port, sifre=args.sifre)
    else:
        p = html_yaz()
        print(f"Yazildi: {p}")
