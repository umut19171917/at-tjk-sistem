# -*- coding: utf-8 -*-
"""
kolb_topla.py — BEKLEYENLER #33 (Kol B): TJK komiser raporları (PDF) ve idman istatistikleri
TOPLAYICISI. Canlı sisteme dokunmaz: yalnız `veri/kolb/` altına yazar; TJK Takip'in günlüğünü
(`veri/takip_log.txt`) YALNIZ OKUR. Windows'ta, projenin .venv'iyle çalışır (tjk.org'a yalnız bu
bilgisayardan erişilebiliyor).

TOPLAMA KURALLARI (#33 ön-kaydı; kural 1 K179 ile değişti):
  1. PENCERE: o günün takip_log'unda "gun bitti -> sonucla" satırı yazıldıktan SONRA başlar (satır
     yoksa 22:30'dan sonra), ertesi sabah 10:15'te durur (canlı sistemin 10:30 güncellemesinden önce).
  2. HIZ: iki istek arasında sabit BEKLE saniye.
  3. HATA: üst üste HATA_ESIK hata -> kendini durdurur, Telegram'a uyarır, o pencerede tekrar denemez.
     HTTP 403/429/503 ile duruş "ENGEL" sayılır; ENGEL_KAPAT engelde kol KAPANIR, betik bir daha
     toplamaz. Bağlantı/zaman aşımı hatası da durdurur ama engel sayılmaz.
  4. BİR KEZ: indirilmiş dosya (PDF ya da idman sayfası) tekrar indirilmez.
  5. SIRA: önce komiser (liste sayfaları -> PDF'ler), sonra idman (gün gün, yeniden eskiye).
  6. KİLİT: aynı anda tek kopya çalışır.

KULLANIM (proje kökünden):
  .venv\\Scripts\\python.exe kod\\kolb_topla.py            # görev: pencere açıksa toplar, değilse çıkar
  .venv\\Scripts\\python.exe kod\\kolb_topla.py --sinama   # 1 liste + 1 idman sayfası çeker, ayrıştırır, YAZMAZ
  .venv\\Scripts\\python.exe kod\\kolb_topla.py --durum    # ne kadarı toplandı
"""
import argparse
import csv
import http.cookiejar
import traceback
import gzip
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from datetime import time as saat
from html.parser import HTMLParser
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))

SITE = "https://www.tjk.org"
IDMAN_ILK = "/TR/YarisSever/Query/Data/IdmanIstatistikleri"
IDMAN_SAYFA = "/TR/YarisSever/Query/DataRows/IdmanIstatistikleri"
KOMISER_ILK = "/TR/YarisSever/Query/Data/KomiserRaporlari"
KOMISER_SAYFA = "/TR/YarisSever/Query/DataRows/KomiserRaporlari"
IDMAN_SIRA = "Id Desc"            # olculdu: tekil ve hizli; "IDMANTARIH Desc" ~10 sn/sayfa
KOMISER_SIRA = "Tarih DESC"       # sayfalayici formundaki varsayilan (olculdu)
HEADERS = {"User-Agent": "Mozilla/5.0 (kolb_topla.py veri arsivleme; kisisel arastirma)",
           "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
           "Accept-Language": "tr-TR,tr;q=0.9"}

BEKLE = 3.0
HATA_ESIK = 3
ENGEL_KAPAT = 3
ENGEL_KODLARI = {403, 429, 503}
SABAH_DUR = saat(10, 15)
GECE_YEDEK = saat(22, 30)
ILK_GUN = date(2021, 1, 1)         # arsivin basi; idman kaydi Mart 2022'de var, Mart 2021'de yok (B1)

CIKTI = KOK / "veri" / "kolb"
KOMISER_DIR = CIKTI / "komiser"
IDMAN_DIR = CIKTI / "idman"
LISTE = CIKTI / "komiser_liste.csv"
DURUM = CIKTI / "durum.json"
KILIT = CIKTI / "kolb.kilit"
LOG = CIKTI / "kolb_log.txt"
TAKIP_LOG = KOK / "veri" / "takip_log.txt"


class Durdur(Exception):
    pass


def logla(msg):
    CIKTI.mkdir(parents=True, exist_ok=True)
    satir = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(satir, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(satir + "\n")


def uyar(msg):
    logla("UYARI: " + msg)
    try:
        from telegram_at import gonder          # canli sistemin kendi bildirim araci (hata firlatmaz)
        gonder("Kol B toplayici: " + msg)
    except Exception:                             # noqa: BLE001
        pass


def durum_oku():
    try:
        return json.loads(DURUM.read_text(encoding="utf-8"))
    except Exception:                             # noqa: BLE001
        return {"engel": 0, "kapali": False}


def durum_yaz(d):
    CIKTI.mkdir(parents=True, exist_ok=True)
    tmp = DURUM.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, DURUM)


# ------------------------------------ PENCERE --------------------------------------------
def gun_bitti(simdi):
    """TJK Takip, simdi'nin gununde ve simdi'den once 'gun bitti -> sonucla' yazdi mi? (yalniz okur)"""
    if not TAKIP_LOG.exists():
        return False
    with open(TAKIP_LOG, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 200_000))
        kuyruk = f.read().decode("utf-8", errors="ignore")
    on = simdi.strftime("%Y-%m-%d")
    for s in kuyruk.splitlines():
        if s.startswith(on) and "gun bitti" in s:
            try:
                if datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") <= simdi:
                    return True
            except ValueError:
                continue
    return False


def pencere_acik(simdi=None):
    simdi = simdi or datetime.now()
    if simdi.time() < SABAH_DUR:
        return True
    return simdi.time() >= GECE_YEDEK or gun_bitti(simdi)


# ------------------------------------- HTTP ----------------------------------------------
def pencere_id(simdi=None):
    """Bir gece penceresinin kimligi: sabah 10:15'ten onceyse onceki gun."""
    simdi = simdi or datetime.now()
    g = simdi.date() - timedelta(days=1) if simdi.time() < SABAH_DUR else simdi.date()
    return g.isoformat()


class Istemci:
    def __init__(self, yaz=True):
        self.ust_uste = 0
        self.son = 0.0
        self.istek = 0
        self.yaz = yaz
        self.acici = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def getir(self, url, ajax=False, son_sayfa_404=False):
        """(200|404, bytes). Kural 1 (pencere), 2 (bekleme) ve 3 (hata) burada uygulanir.
        Hata olursa ayni adres geri cekilerek (30 sn, 60 sn) yeniden denenir; ust uste HATA_ESIK
        hatada Durdur. Cagirana yalniz basarili (200) ya da izinli 404 doner."""
        while True:
            kod, veri = self._bir_istek(url, ajax)
            if kod == 200 or (kod == 404 and son_sayfa_404):
                self.ust_uste = 0
                return kod, veri
            self._hata(kod, url)
            time.sleep(BEKLE * 10 * self.ust_uste)

    def _bir_istek(self, url, ajax):
        if not pencere_acik():
            raise Durdur("pencere kapandi")
        bos = BEKLE - (time.time() - self.son)
        if bos > 0:
            time.sleep(bos)
        h = dict(HEADERS)
        if ajax:
            h["X-Requested-With"] = "XMLHttpRequest"
        kod, veri = None, None
        try:
            with self.acici.open(urllib.request.Request(url, headers=h), timeout=90) as r:
                kod, veri = r.status, r.read()
        except urllib.error.HTTPError as e:
            kod = e.code
        except Exception as e:                    # noqa: BLE001
            kod = f"{type(e).__name__}"
        self.son = time.time()
        self.istek += 1
        return kod, veri

    def _hata(self, kod, url):
        self.ust_uste += 1
        logla(f"hata {kod} ({self.ust_uste}/{HATA_ESIK}) {url}")
        if self.ust_uste >= HATA_ESIK:
            engel = kod in ENGEL_KODLARI
            if self.yaz:
                d = durum_oku()
                if engel:
                    d["engel"] = d.get("engel", 0) + 1
                    d.setdefault("engel_tarihleri", []).append(f"{datetime.now():%Y-%m-%d %H:%M} HTTP {kod}")
                    if d["engel"] >= ENGEL_KAPAT:
                        d["kapali"] = True
                durum_yaz(d)
                d["hata_durus_penceresi"] = pencere_id()
                durum_yaz(d)
                uyar(f"{HATA_ESIK} hata ust uste (son: {kod}); {'ENGEL ' + str(d['engel']) + '/' + str(ENGEL_KAPAT) if engel else 'baglanti hatasi'}. Durdu; bu pencerede tekrar denemeyecek.")
            raise Durdur(f"ust uste hata, son {kod}")


# ------------------------------------ AYRISTIRMA -----------------------------------------
class TabloOku(HTMLParser):
    """td sinifi 'sorgu-<Sorgu>-<ALAN>' olan satirlari {ALAN: metin} sozlugune cevirir;
    satirdaki bagantilar '_linkler'e yazilir."""

    def __init__(self, sorgu):
        super().__init__(convert_charrefs=True)
        self.on = f"sorgu-{sorgu}-"
        self.satirlar, self.satir, self.alan, self.metin = [], None, None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self.satir = {"_linkler": []}
        elif tag == "td" and self.satir is not None:
            s = [c for c in (a.get("class") or "").split() if c.startswith(self.on)]
            self.alan = s[0][len(self.on):] if s else None
            self.metin = []
        elif tag == "a" and self.satir is not None and a.get("href"):
            self.satir["_linkler"].append(a["href"])

    def handle_endtag(self, tag):
        if tag == "td" and self.satir is not None and self.alan:
            self.satir[self.alan] = " ".join("".join(self.metin).split())
            self.alan = None
        elif tag == "tr" and self.satir is not None:
            if len(self.satir) > 1:
                self.satirlar.append(self.satir)
            self.satir = None

    def handle_data(self, data):
        if self.alan:
            self.metin.append(data)


def ayristir(html, sorgu):
    p = TabloOku(sorgu)
    p.feed(html)
    return p.satirlar


def idman_satirlari(html):
    out = []
    for s in ayristir(html, "IdmanIstatistikleri"):
        if "ATADI" not in s:
            continue
        kid = None
        for l in s["_linkler"]:
            q = urllib.parse.parse_qs(urllib.parse.urlparse(l).query)
            if "QueryParameter_Id" in q:
                kid = q["QueryParameter_Id"][0]
        s = {k: v for k, v in s.items() if k != "_linkler"}
        s["KAYIT_ID"] = kid
        out.append(s)
    return out


def komiser_satirlari(html):
    out = []
    for s in ayristir(html, "KomiserRaporlari"):
        pdf = [l for l in s["_linkler"] if l.lower().endswith(".pdf")]
        if not pdf:
            continue
        s = {k: v for k, v in s.items() if k != "_linkler"}
        s["PDF"] = urllib.parse.urljoin(SITE, pdf[0])
        out.append(s)
    return out


# ------------------------------------- KOMISER -------------------------------------------
def komiser_liste(ist):
    """Tum liste sayfalarini cek -> komiser_liste.csv (PDF adresleri). Liste bir kez cekilir."""
    if LISTE.exists():
        with open(LISTE, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    q = urllib.parse.urlencode({"QueryParameter_SehirId": "-1", "QueryParameter_Tarih": "",
                                "Era": "past", "Sort": ""})
    kod, veri = ist.getir(f"{SITE}{KOMISER_ILK}?{q}")
    html = veri.decode("utf-8", "ignore")
    m = re.search(r"Toplam\s*([0-9.]+)", re.sub(r"<[^>]+>", " ", html))
    toplam = m.group(1) if m else "?"
    satirlar = komiser_satirlari(html)
    p = 1
    while True:
        q = urllib.parse.urlencode({"PageNumber": str(p), "Sort": KOMISER_SIRA})
        kod, veri = ist.getir(f"{SITE}{KOMISER_SAYFA}?{q}", ajax=True, son_sayfa_404=True)
        if kod == 404:
            break
        yeni = komiser_satirlari(veri.decode("utf-8", "ignore"))
        if not yeni:
            break
        satirlar.extend(yeni)
        p += 1
    tekil = len({s["PDF"] for s in satirlar})
    beklenen = int(toplam.replace(".", "")) if toplam.replace(".", "").isdigit() else None
    if not tekil or (beklenen and tekil < 0.95 * beklenen):
        uyar(f"komiser listesi tutarsiz (site {toplam}, tekil {tekil}). Liste yazilmadi; durdu.")
        raise Durdur("komiser listesi tutarsiz")
    alanlar = sorted({k for s in satirlar for k in s})
    CIKTI.mkdir(parents=True, exist_ok=True)
    tmp = LISTE.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(satirlar)
    os.replace(tmp, LISTE)
    logla(f"komiser listesi: {len(satirlar)} satir, {len({s['PDF'] for s in satirlar})} tekil PDF, "
          f"{p} liste sayfasi (sitede toplam {toplam})")
    return satirlar


def pdf_yolu(url):
    ad = url.rsplit("/", 1)[-1]
    m = re.match(r"(\d{4})", ad)
    return KOMISER_DIR / (m.group(1) if m else "diger") / ad


def pdf_tarihi(url):
    m = re.match(r"(\d{8})", url.rsplit("/", 1)[-1])
    try:
        return datetime.strptime(m.group(1), "%Y%m%d").date() if m else None
    except ValueError:
        return None


def komiser_topla(ist):
    liste = komiser_liste(ist)
    hedef = sorted({s["PDF"] for s in liste if (pdf_tarihi(s["PDF"]) or ILK_GUN) >= ILK_GUN},
                   key=lambda u: pdf_tarihi(u) or ILK_GUN, reverse=True)
    eksik = [u for u in hedef if not pdf_yolu(u).exists()]
    logla(f"komiser: hedef {len(hedef)} PDF, eksik {len(eksik)}")
    for u in eksik:
        kod, veri = ist.getir(u, son_sayfa_404=True)
        if kod == 404:
            logla(f"komiser PDF yok (404): {u}")
            continue
        if not veri.startswith(b"%PDF"):
            logla(f"komiser: PDF degil, kaydedilmedi: {u}")
            continue
        yol = pdf_yolu(u)
        yol.parent.mkdir(parents=True, exist_ok=True)
        tmp = yol.with_suffix(".tmp")
        tmp.write_bytes(veri)
        os.replace(tmp, yol)


# -------------------------------------- IDMAN --------------------------------------------
def gun_dosyasi(g):
    return IDMAN_DIR / f"{g:%Y}" / f"{g:%Y%m%d}.csv"


def idman_gunu(ist, g):
    """Bir gunun tum idman sayfalari; sayfalar ham .html.gz olarak bir kez saklanir, gun bitince CSV."""
    ham = IDMAN_DIR / "ham" / f"{g:%Y%m%d}"
    tarih = f"{g:%d.%m.%Y}"
    satirlar, p, toplam, hucre_var = [], 0, None, False
    while True:
        dosya = ham / f"p{p:03d}.html.gz"
        if dosya.exists():
            html = gzip.decompress(dosya.read_bytes()).decode("utf-8", "ignore")
        else:
            if p == 0:
                q = urllib.parse.urlencode({"QueryParameter_IDMANTARIH": tarih, "Era": "past",
                                            "Sort": IDMAN_SIRA})
                kod, veri = ist.getir(f"{SITE}{IDMAN_ILK}?{q}")
            else:
                q = urllib.parse.urlencode({"QueryParameter_IDMANTARIH": tarih, "PageNumber": str(p),
                                            "Sort": IDMAN_SIRA})
                kod, veri = ist.getir(f"{SITE}{IDMAN_SAYFA}?{q}", ajax=True, son_sayfa_404=True)
                if kod == 404:
                    break
            ham.mkdir(parents=True, exist_ok=True)
            tmp = dosya.with_suffix(".tmp")
            tmp.write_bytes(gzip.compress(veri))
            os.replace(tmp, dosya)
            html = veri.decode("utf-8", "ignore")
        if p == 0:
            m = re.search(r"Toplam\s*([0-9.]+)\s*sonu", re.sub(r"<[^>]+>", " ", html))
            toplam = int(m.group(1).replace(".", "")) if m else None
        hucre_var |= "sorgu-IdmanIstatistikleri-ATADI" in html
        yeni = idman_satirlari(html)
        satirlar.extend(yeni)
        if len(yeni) < 50:
            break
        p += 1
    # SESSIZ BOZULMAYA KARSI: sitenin "Toplam N" sayisi ile ayristirilan satir sayisi tutmali
    tutarli = (len(satirlar) == toplam) if toplam is not None else (not satirlar and not hucre_var)
    if not tutarli:
        uyar(f"idman {g}: ayristirma tutarsiz (site {toplam}, okunan {len(satirlar)}). Durdu; gun yazilmadi.")
        raise Durdur("ayristirma tutarsiz")
    alanlar = sorted({k for s in satirlar for k in s}) or ["KAYIT_ID"]
    cik = gun_dosyasi(g)
    cik.parent.mkdir(parents=True, exist_ok=True)
    tmp = cik.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(satirlar)
    os.replace(tmp, cik)
    return len(satirlar)


def idman_topla(ist):
    son = date.today() - timedelta(days=1)          # yalniz tamamlanmis gunler
    g, n = son, 0
    while g >= ILK_GUN:
        if not gun_dosyasi(g).exists():
            k = idman_gunu(ist, g)
            n += 1
            if n % 20 == 0 or k:
                logla(f"idman {g}: {k} kayit")
        g -= timedelta(days=1)


# -------------------------------------- KILIT --------------------------------------------
def kilit_al():
    CIKTI.mkdir(parents=True, exist_ok=True)
    if KILIT.exists() and time.time() - KILIT.stat().st_mtime < 13 * 3600:
        return False
    KILIT.write_text(f"{os.getpid()} {datetime.now():%Y-%m-%d %H:%M:%S}", encoding="utf-8")
    return True


def kilit_birak():
    try:
        KILIT.unlink()
    except FileNotFoundError:
        pass


# --------------------------------------- ANA ---------------------------------------------
def sinama():
    """Pencereye uyar; 1 komiser liste sayfasi + dunun 1 idman sayfasi. Diske YAZMAZ."""
    print("SINAMA — dosya yazilmaz. Pencere acik mi:", pencere_acik())
    ist = Istemci(yaz=False)
    q = urllib.parse.urlencode({"QueryParameter_SehirId": "-1", "QueryParameter_Tarih": "",
                                "Era": "past", "Sort": ""})
    kod, veri = ist.getir(f"{SITE}{KOMISER_ILK}?{q}")
    k = komiser_satirlari(veri.decode("utf-8", "ignore"))
    print(f"komiser liste: HTTP {kod}, {len(k)} satir, alanlar {sorted(k[0]) if k else '-'}")
    for s in k[:3]:
        print("   ", s)
    g = date.today() - timedelta(days=1)
    q = urllib.parse.urlencode({"QueryParameter_IDMANTARIH": f"{g:%d.%m.%Y}", "Era": "past",
                                "Sort": IDMAN_SIRA})
    kod, veri = ist.getir(f"{SITE}{IDMAN_ILK}?{q}")
    s = idman_satirlari(veri.decode("utf-8", "ignore"))
    print(f"idman {g}: HTTP {kod}, {len(s)} satir, alanlar {sorted(s[0]) if s else '-'}")
    for r in s[:3]:
        print("   ", r)
    dolu = {a: sum(1 for r in s if r.get(a)) for a in (sorted(s[0]) if s else [])}
    print("    dolu alan sayilari:", dolu)
    print(f"istek: {ist.istek}")


def durum_goster():
    d = durum_oku()
    pdf = sum(1 for _ in KOMISER_DIR.rglob("*.pdf")) if KOMISER_DIR.exists() else 0
    gun = sum(1 for _ in IDMAN_DIR.rglob("*.csv")) if IDMAN_DIR.exists() else 0
    hedef_gun = (date.today() - timedelta(days=1) - ILK_GUN).days + 1
    print(f"komiser PDF: {pdf} · idman gunu: {gun}/{hedef_gun} · engel: {d.get('engel', 0)}/{ENGEL_KAPAT}"
          f" · kol {'KAPALI' if d.get('kapali') else ('ASKIDA' if d.get('askida') else 'acik')}"
          f" · pencere {'ACIK' if pencere_acik() else 'kapali'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sinama", action="store_true")
    ap.add_argument("--durum", action="store_true")
    a = ap.parse_args()
    if a.sinama:
        return sinama()
    if a.durum:
        return durum_goster()
    d = durum_oku()
    if d.get("kapali"):
        print("Kol B KAPALI (toplama 3 kez engellendi; #33 DURDURMA). Toplanmaz.")
        return
    if d.get("askida"):
        print(f"Kol B ASKIDA: {d['askida']}. Toplanmaz.")   # kullanici karari bekleniyor
        return
    if not pencere_acik():
        return
    if d.get("hata_durus_penceresi") == pencere_id():
        return                                    # kural 3: ayni pencerede tekrar denemez
    if not kilit_al():
        return
    ist = Istemci()
    try:
        logla("basladi")
        komiser_topla(ist)
        idman_topla(ist)
        logla(f"TAMAM: toplama bitti ({ist.istek} istek)")
        d = durum_oku()
        if not d.get("tamam_bildirildi"):
            d["tamam_bildirildi"] = True
            durum_yaz(d)
            uyar("toplama BITTI.")
    except Durdur as e:
        logla(f"durdu: {e} ({ist.istek} istek)")
    except Exception:                             # noqa: BLE001  (pythonw sessiz -> log'a yaz)
        logla("BEKLENMEYEN HATA:\n" + traceback.format_exc())
        d = durum_oku()
        d["hata_durus_penceresi"] = pencere_id()
        durum_yaz(d)
        uyar("beklenmeyen hata; bu pencerede tekrar denemeyecek (ayrinti kolb_log.txt).")
    finally:
        kilit_birak()


if __name__ == "__main__":
    main()
