"""
altili_canli.py — CANLI ALTILI kupon uretimi + takibi (K53). GERCEK BAHIS DEGIL (K48; +EV yok,
K52 backtest OOS -%32). Amac: izleme/ogrenme — kuponu ilk kosu baslamadan kur, kosular ilerledikce
ayak sonuclarini + nihai Altili isabetini isle, basari oranini ACIK dille/gorselle goster.

AYRI dosya/sayfa: veri/altili_kupon.csv + raporlar/altili.html. defter/paper'a DOKUNMAZ.

Kupon mantigi (K52 backtest'iyle AYNI cekirdek: altili_backtest.kupon_kur):
  banker (Bot2 guveni >= esik -> tek at) + spread (kumulatif kapsam) + butce tavani.
  Hangi config'lerin kuruldugu TEK KAYNAKTAN okunur: asagidaki KONFIG sozlugu ve onun
  "aktif" bayragi (aktif_konfig()/emekli_konfig()). Bu docstring sayi vermez -- K78'de
  ogrenildi: elle yazilan liste bayatliyor. Sayfa girisi de KONFIG'den uretilir.
  EMEKLI config (aktif=False): yeni kupon KURULMAZ, gecmis sicil raporda AYNEN kalir.
Pencere: program BAHISLER_TR'de "N. 6'LI GANYAN bu kosudan baslar" -> o kosudan 6 ardisik kosu.
  Gunde 1-2 Altili olabilir (K46 kesfi); hepsi ayri islenir.
Odeme yapisi (K52): 5/4/3'lu AYRI bahisler, teselli DEGIL -> yalniz 6/6 "tam isabet" kazanc sayilir;
  yine de 5/4/3 sondan-ayak isabetini BILGI olarak gosteririz (ogrenme; para degeri yok).

Kullanim:
    python altili_canli.py --pist ISTANBUL [--tarih YYYY-MM-DD]   # kupon hazirla + HTML
    python altili_canli.py --sonucla                              # bekleyen ayaklari sonucla + HTML
    python altili_canli.py --html                                 # sadece HTML'i tazele + ac
"""
import argparse
import os
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "kod"))
from gunluk import hesapla, getjson, BASE, EXCL  # noqa: E402
from altili_backtest import (kupon_kur, kupon_kur_acgozlu,  # noqa: E402
                             kupon_kur_ayrisma, ayrisma_skoru,
                             kupon_kur_kalibre, UZAK_ESIK_DK, LAM_UZAK,
                             kupon_kur_esit)
from duzlestir import vir_float  # noqa: E402
import rapor_ortak as ro  # noqa: E402

KUPON = KOK / "veri" / "altili_kupon.csv"
HTMLA = KOK / "raporlar" / "altili.html"
# K97: kupon KURULURKEN kullanilan olasilik vektoru. Defter'deki model_rank posta-5dk'nin
# siralamasidir; kupon ise ilk ayaktan ~30 dk once TEK seferde kurulur, yani son ayagin karari
# 2-3 saat onceden verilir. Iki siralama farklidir ve karari yargilarken dogrusu BUDUR.
# 09.08 Istanbul 2. Altili: kosu 8'in kazanani sayfada "sistem 10.", kupon aninda 2. sirdaydi.
KUPON_ANI = KOK / "veri" / "altili_kupon_ani.csv"
# K105: dk_grup = bu anlik goruntu HANGI kupon-kurma anina ait (30 / 15). Iki zaman dilimi
# paralel kuruldugu icin anahtara girmek ZORUNDA -- yoksa 15 dk gecisi 30 dk'nin fotografini
# ezer ve K97'nin tum "karar anindaki vektor" kaydi bozulur.
KOL_ANI = ["kayit_ts", "tarih", "pist", "seq", "dk_grup", "ayak", "kosu_no", "race_kod",
           "saat", "dk_kala", "no", "at_ad", "bot1", "bot2", "kamu", "oran", "kaynak"]
# config -> ayarlar. Alanlar:
#   kapsam  : kumulatif kapsam esigi (SADECE dagitim="kapsam" kullanir)
#   kombo   : butce tavani (kombinasyon)
#   dagitim : "kapsam"  = K52 mantigi (kapsam esigi + butce asilinca en kalabalik ayaktan buda)
#             "acgozlu" = K65 isabet-maksimize (log-uzayinda sirt cantasi; kapsam alani KULLANILMAZ)
#             "ayrisma" = K68 acgozlu'nun ayrisma-agirlikli hali
#   puan    : secim hangi olasilikla yapilir -- "bot2" (harman) veya "bot1" (oran-kor)
#   aile    : rapor/Telegram gruplamasi
#   aktif   : K100 -- False ise YENI kupon KURULMAZ ama gecmis sicil AYNEN durur.
#             Config'i sozlukten SILMEK yasak: silinirse raporda o config'in sutunu ve
#             TOPLAM DURUM'daki bedeli/odulu sessizce kaybolur, isleyen bakiye bozulur
#             (kumulatif blok kuponlari CSV'den okur, toplam blok KONFIG'den gezer ->
#             ikisi ayrisir). Emeklilik = bayrak, silme DEGIL.
#
# GECMIS (hepsi kagit; hicbiri "iyilestirme" degil, GOZLEM akisi):
#   K52/K57 : dar/orta/genis  -- asil kupon ailemiz, kapsam mantigi
#   K62     : genis900 yuksek kapsam (0.95) ki derin (5./6. sira) kazananlara ulassin
#   K65     : acgozlu900 -- genis900 ile AYNI butce = kontrollu A/B, tek fark dagitim
#   K67     : bot1_900 -- Bot2 pratikte kamunun kendisi (favori ortakligi %89,9). Bot1 oran-kor,
#             kalabaliktan ayri; buyuk temettu bolgesine eriyor (bot2 225 isabette 50bin ustu
#             SIFIR, bot1 123 isabette 100bin ustu UC kez) ama isabeti dusuk (%29,1 vs %35,7).
#             8 hucreden TEK sinyal veren ve izlenebilir siklikta tutan hucre: acgozlu@900.
#   K68     : ayrisma900 -- "genisligi bot1 ile kamunun ayristigi ayaga ver". Backtest'te
#             onceden yazilan UC OLCUT DE DUSTU (bulgu yok); kullanici karariyla yine de
#             GOZLEM olarak eklendi ("aklimizda soru kalmasin", 2026-07-31).
#             w=1.0 SABIT ve TARANMADI: backtest'te en iyi cikan w'yi secmek overfit olurdu
#             (K33/K52 hindsight yasagi) -> tarafsiz deger.
#   K100 (2026-08-10): kalabalik budandi. dar/genis/genis900/ayrisma900 EMEKLI edildi --
#             216 sonuclanmis ayakta benzersiz katkilari 0/0/2/2 idi ve hicbiri acik bir
#             soruya cevap vermiyordu. ayrisma900 ayrica acgozlu900'un ikizi (canlida
#             ayaklarin %78'inde BIREBIR ayni kupon; backtest McNemar p=0,80).
#             acgozlu900 KALDI cunku acgozlu_v2'nin kontrol grubudur (BEKLEYENLER #9).
#   K100    : bot1_1800 -- kullanici istegi. Backtest'te 900'un getirisi TEK olaya asili
#             (ROI -18,3 ama en buyuk kupon cikinca -53,2); 1800'de -29,2/-46,6 yani
#             GORUNEN ROI kotulesiyor, SANSTAN ARINDIRILMIS ROI iyilesiyor. Amac "buyuk
#             odulleri yakalamak" DEGIL (olculdu: yuksek odullu 5/6'larin donusumu %10,
#             dusuk odullulerin %17 -- butce buyukleri KURTARMIYOR), bot1'i piyangoluktan
#             cikarmak. Olcum degeri dusuk (25 Eyl'e ~35 kupon), GOZLEM akisi olarak eklendi.
#   dk      : K105 -- kupon ILK ayaga kac dk kala kurulur (30 varsayilan). Ayni gun iki
#             farkli anda kupon kurulabilir; her dk grubu KENDI gecisinde kurulur ve
#             birbirinin satirlarina DOKUNMAZ.
#   K105    : orta_15 -- `orta` ile TEK farki kurulma ani (30 -> 15 dk). BEKLEYENLER #4'un
#             canli kolu. Simulasyon (altili_zaman_test) 18 Altilida orta icin +5 ayak
#             gosterdi ama p=0,42 (anlamsiz) ve simulasyonun kendi varsayimlari var
#             (oran_log anlik goruntusu + bot2'nin geri hesaplanmasi). Bu config o
#             varsayimlari ORTADAN KALDIRIR: gercek kupon, gercek kayit.
#             bot1 config'lerine 15 dk ikizi ACILMADI: bot1 orana bakmaz, zamanla
#             DEGISMEZ -> simulasyonda da farki tam olarak +0 cikti (ic kontrol).
#   K105-b  : acgozlu900_15 -- zamanlamanin etkisi kupon GENISLIGINE gore degisebilir.
#             `orta` 96 kombo (dar): bir sira kaymasi secimi hemen bozar. acgozlu900
#             900 kombo (genis): cok daha toleransli. Simulasyon isareti de duz degil --
#             dar +0, orta +5, genis +3, genis900 +4, acgozlu +3. Tek config ile "gec
#             kurmak iyi mi" sorusu yalnizca DAR kupon icin cevaplanir.
#             acgozlu_v2'ye ikiz ACILMADI: v2 zaten en yeni deney (24 kupon), uzerine
#             ikinci degisken bindirmek TEK DEGISKEN ilkesini bozar. v2'nin kontrolu
#             30 dk'lik acgozlu900 olarak KALIR (BEKLEYENLER #9 bozulmaz).
AYRISMA_W = 1.0
KONFIG = {
    "dar":        {"kapsam": 0.75, "kombo": 24,  "dagitim": "kapsam",  "puan": "bot2", "aile": "kamu",    "aktif": False, "dk": 30},
    # K161 (9 Eyl 2026): orta / orta_15 / bot1_1800 EMEKLI. Gerekceler KARARLAR K161'de;
    # ozet: orta'nin kagit kari tek olaydan (23.07 ANKARA-2), orta_15 K153'te olculdu ve
    # fark anlamsiz cikti (p=0,576), bot1_1800 K118'de zaten emeklilik onerilmisti.
    # Satirlar SILINMEZ (K100 kurali) -- sicilleri raporlar/altili_emekli.html'de durur.
    "orta":       {"kapsam": 0.75, "kombo": 96,  "dagitim": "kapsam",  "puan": "bot2", "aile": "kamu",    "aktif": False, "dk": 30},
    "orta_15":    {"kapsam": 0.75, "kombo": 96,  "dagitim": "kapsam",  "puan": "bot2", "aile": "zaman",   "aktif": False, "dk": 15},
    "genis":      {"kapsam": 0.75, "kombo": 288, "dagitim": "kapsam",  "puan": "bot2", "aile": "kamu",    "aktif": False, "dk": 30},
    "genis900":   {"kapsam": 0.95, "kombo": 900, "dagitim": "kapsam",  "puan": "bot2", "aile": "kamu",    "aktif": False, "dk": 30},
    "acgozlu900": {"kapsam": 0.95, "kombo": 900, "dagitim": "acgozlu", "puan": "bot2", "aile": "kamu",    "aktif": True,  "dk": 30},
    "acgozlu900_15": {"kapsam": 0.95, "kombo": 900, "dagitim": "acgozlu", "puan": "bot2", "aile": "zaman", "aktif": True, "dk": 15},
    "bot1_900":   {"kapsam": 0.95, "kombo": 900, "dagitim": "acgozlu", "puan": "bot1", "aile": "temel",   "aktif": True,  "dk": 30},
    "bot1_1800":  {"kapsam": 0.95, "kombo": 1800, "dagitim": "acgozlu", "puan": "bot1", "aile": "temel",  "aktif": False, "dk": 30},
    "ayrisma900": {"kapsam": 0.95, "kombo": 900, "dagitim": "ayrisma", "puan": "bot2", "aile": "ayrisma", "aktif": False, "dk": 30},
    # K92: uzak ayagin olasiligi OLCULMUS lambda ile duzlestirilir (bkz. kupon_kur_kalibre).
    # acgozlu900 ile TEK farki budur -> aradaki her fark uzak-ayak duzeltmesine atfedilebilir.
    "acgozlu_v2": {"kapsam": 0.95, "kombo": 900, "dagitim": "kalibre", "puan": "bot2", "aile": "kalibre", "aktif": True,  "dk": 30},
    # K159-devam: SABIT-3 kolu (9 Eyl 2026). Her ayakta AYNI sayida (k=3) at -> 729 kombo,
    # sabit bedel (kapsam/acgozlu/kalibre YOK). Canli sicilde (432 kupon) degisken genislige
    # gore ustundu; arsiv testi tersini soyledi ama K130 sizintisiyle kirliydi -- bu kol o
    # sizintiyi tasimayan TEMIZ bir olcum icin acildi. bot1@15dk YOK: bot1 oran-kor oldugu
    # icin 30dk'dan 15dk'ya top-3'u %97,1 ayni kaliyor (bot2'de %61,6) -> ayri kol acmanin
    # anlami yoktu (olculdu, K159). K161: ayri sayfa (altili_sabit3.html) KALDIRILDI --
    # uc tur emekli olunca ana sayfada 4+3=7 sutun kaldi, ayirmanin gerekcesi kalmadi.
    # K171 (12 Ara 2026): uc sabit-3 turu EMEKLI. BEKLEYENLER #27 on-kayitli olcutu uc ciftte
    # de DUSTU (K169): 6/6 esleniginden yuksek degil, esli ROI farki GA sifirin ustunde degil.
    # Satirlar SILINMEZ (K100 kurali) -- sicilleri raporlar/altili_emekli.html'de durur.
    "bot1_sabit3":    {"kombo": 729, "dagitim": "esit", "k": 3, "puan": "bot1", "aile": "temel", "aktif": False, "dk": 30},
    "bot2_sabit3":    {"kombo": 729, "dagitim": "esit", "k": 3, "puan": "bot2", "aile": "kamu",   "aktif": False, "dk": 30},
    "bot2_sabit3_15": {"kombo": 729, "dagitim": "esit", "k": 3, "puan": "bot2", "aile": "zaman",  "aktif": False, "dk": 15},
}


def dk_gruplari():
    """K105: aktif config'lerin kullandigi kupon-kurma anlari (buyukten kucuge)."""
    return sorted({a.get("dk", 30) for a in aktif_konfig().values()}, reverse=True)


def grup_konfig(dk):
    return {c: a for c, a in aktif_konfig().items() if a.get("dk", 30) == dk}


def aktif_konfig():
    """K100: YENI kupon kurulacak config'ler. Emekliler KONFIG'de kalir (gecmis sicil icin)."""
    return {c: a for c, a in KONFIG.items() if a.get("aktif", True)}


def emekli_konfig():
    return [c for c, a in KONFIG.items() if not a.get("aktif", True)]
AILE_AD = {"kamu":    "KAMU BOTU (bot2 — piyasayı dinler)",
           "zaman":   "ZAMANLAMA KOLU (30 dk'lık ikiziyle AYNI kural, 15 dk kala kurulur)",
           "temel":   "TEMEL BOT (bot1 — orana hiç bakmaz)",
           "ayrisma": "AYRIŞMA (bot2 seçer, genişlik ayrışmaya gider)",
           "kalibre": "MESAFE KALİBRELİ (bot2, uzak ayak λ=%.2f ile düzeltilir)" % LAM_UZAK}
BANKER_ESIK = 0.70                     # tek-at banker esigi (tum config ortak)
KOL = ["kayit_ts", "tarih", "pist", "seq", "ilk_saat", "config", "ayak",
       "kosu_no", "race_kod", "saat", "secim", "banker", "nat",
       "kazanan", "tuttu", "sonuclandi"]


def _oku():
    if KUPON.exists():
        return pd.read_csv(KUPON, low_memory=False)
    return pd.DataFrame(columns=KOL)


def _yaz(df):
    """K163: ATOMIK yazim (once .tmp, sonra os.replace).

    NEDEN: sonuclama artik gun sonunu beklemeden her geciste calisabiliyor -> bu dosyaya
    yazma sikligi gunde 1'den gun icinde ~kosu basina 1'e cikti. `altili_kupon.csv`
    TELAFISI OLMAYAN veridir (K150: kupon ANINDAKI secim; arsivden yeniden uretilemez).
    Dogrudan to_csv sirasinda surec olurse dosya YARIM kalirdi. os.replace ayni disk
    biriminde atomiktir -> okuyan taraf ya eski ya yeni tam dosyayi gorur, yarimini asla.
    K136/K137/K139'da kullanilan standardin bu dosyaya uygulanmasidir."""
    tmp = KUPON.with_name(KUPON.name + ".tmp")
    df.to_csv(tmp, index=False, encoding="utf-8", columns=KOL)
    os.replace(tmp, KUPON)


def _kupon_ani_yaz(satirlar):
    """K97: kupon anindaki olasilik tablosunu upsert eder.
    K105: anahtar (tarih,pist,seq,DK_GRUP) — dk_grup olmadan 15 dk gecisi 30 dk'nin
    fotografini ezerdi. Eski satirlarda sutun yoksa 30 sayilir (geriye uyum).
    Kupon yeniden kurulursa anlik goruntu de yenilenir ki ikisi hep AYNI ani anlatsin.
    Geri kurulmus (kaynak='geri_kurulan') satirlar da ayni anahtarla ezilir: canli kayit
    her zaman geri kurulana ustundur."""
    if not satirlar:
        return 0
    yeni = pd.DataFrame(satirlar)
    if KUPON_ANI.exists():
        old = pd.read_csv(KUPON_ANI, low_memory=False)
        if "dk_grup" not in old.columns:
            old["dk_grup"] = 30
        old["dk_grup"] = pd.to_numeric(old["dk_grup"], errors="coerce").fillna(30)
        anahtar = set(zip(yeni["tarih"], yeni["pist"], yeni["seq"].astype(int),
                          yeni["dk_grup"].astype(float)))
        tut = [(t, p, int(s), float(dg)) not in anahtar for t, p, s, dg in
               zip(old["tarih"], old["pist"],
                   pd.to_numeric(old["seq"], errors="coerce").fillna(-1), old["dk_grup"])]
        yeni = pd.concat([old[pd.Series(tut, index=old.index)], yeni], ignore_index=True)
    KUPON_ANI.parent.mkdir(parents=True, exist_ok=True)
    yeni.reindex(columns=KOL_ANI).to_csv(KUPON_ANI, index=False, encoding="utf-8")
    return len(satirlar)


# ----------------------------- pencere tespiti -----------------------------
def altili_pencereleri(o):
    """Program JSON'dan Altili pencereleri: [(seq, [6 kosu-dict], ilk_saat)].
    Altili baslangici = BAHISLER_TR'de "6'LI GANYAN" GECEN kosu (bu ifade YALNIZ baslangic
    kosusunda gecer -- 24 Tem cok-Altili ve 25 Tem tek-Altili gunlerinde dogrulandi).
    Iki format: (a) "N. 6'LI GANYAN bu kosudan baslar" -> seq=N (cok-Altili gunu);
    (b) sadece "6'LI GANYAN" listelenir, "baslar" baska bahse bagli (tek-Altili gunu) -> seq sirayla.
    K63: eskiden yalniz (a) yakalaniyordu -> (b) formatindaki gunlerde HIC kupon kurulmuyordu (sessiz kayip)."""
    kos = sorted(o.get("kosular", []),
                 key=lambda k: int(k.get("RACENO") or k.get("NO") or 0))
    pat_ord = re.compile(r"(\d+)\.\s*6'LI GANYAN", re.IGNORECASE)   # acik sira no'su (varsa)
    out, sira = [], 0
    for i, k in enumerate(kos):
        b = k.get("BAHISLER_TR") or ""
        if "6'LI GANYAN" not in b.upper():
            continue
        pencere = kos[i:i + 6]
        if len(pencere) < 6:                 # eksik pencere (program kesik) -> atla
            continue
        sira += 1
        m = pat_ord.search(b)
        seq = int(m.group(1)) if m else sira
        out.append((seq, pencere, str(k.get("SAAT", "")).strip()))
    return out


def _as_int(x):
    try:
        return int(str(x).strip())
    except (ValueError, TypeError):
        return None


# ----------------------------- EKURI (K162) -----------------------------
def _ekuri_gruplari(g):
    """K162: bir ayagin at tablosundan EKURI (bagli at) gruplari -> [{no, no}, ...].

    g, kupon_hazirla'nin ayak tablosudur: YALNIZ kosan ve puanlanmis atlari icerir. Kaynak
    bilerek budur -- cekilen at zaten g'de yoktur, yani "ikilinin biri cekildi, baglilik kalmadi"
    durumu kendiliginden dogru cozulur. Tek kosani kalan grup DONMEZ (baglilik iki ata gerek duyar.)
    `ekuri` sutunu program feed'inden gelir (gunluk.py: a.get("EKURI")); yeni veri cekilmez."""
    if "ekuri" not in g.columns:
        return []
    grp = {}
    for _, r in g.iterrows():
        e = str(r.get("ekuri"))
        if e in ("1", "2", "3", "4", "5", "6"):
            no = _as_int(r.get("no"))
            if no is not None:
                grp.setdefault(e, set()).add(no)
    return [v for v in grp.values() if len(v) >= 2]


def _ekuri_topla(sec, puanlar, gruplar):
    """K162: bir ayakta ayni EKURI grubundan >=2 at secildiyse fazlaligi at, yerine sonraki ati al.

    NEDEN: ekuri TEK bahis birimidir -- ikisini birden yazmak ikinci slotu BOSA harcar. Canli
    sicilde bu 382 ayakta / 323 kuponda olmus. Genis config'lerde ~4 atlik ayakta 1 slot israfi;
    SABIT-3'te o ayak fiilen 2 ata duser (%33 genislik kaybi).

    KURAL: gruptan config'in KENDI puan vektorune gore en yuksek olan kalir (bot1 config'leri
    bot1 puaniyla, bot2 config'leri bot2 ile -- `puanlar` zaten dagiticiya verilen vektordur).
    Bosalan slota, o ayagin bir sonraki en yuksek puanli, henuz secilmemis ve zaten temsil edilen
    bir ekuri grubuna AIT OLMAYAN ati gelir. Ayak genisligi (dolayisiyla kombinasyon ve bedel)
    boylece korunur; sabit-3 yine tam 729 kalir.
    Yerine konacak uygun at kalmadiysa ayak bir at daralir -- bu dogrudur, ortada gercekten o
    kadar AYRI sonuc vardir. Ekuri grubu olmayan ayaklarda fonksiyon secimi AYNEN dondurur."""
    if not gruplar or not any(gruplar):
        return sec
    yeni = []
    for ai, secili in enumerate(sec):
        s = set(secili)
        gr_ai = gruplar[ai] if ai < len(gruplar) else []
        if gr_ai:
            puan = {no: p for no, p in puanlar[ai]}
            sirali = [no for no, _ in sorted(puanlar[ai], key=lambda x: -x[1])]
            for grup in gr_ai:
                while len(s & grup) >= 2:
                    s.discard(min(s & grup, key=lambda n: puan.get(n, 0.0)))
                    for aday in sirali:                     # bosalan slotu doldur
                        if aday in s:
                            continue
                        if any(aday in gr and (s & gr) for gr in gr_ai):
                            continue                        # temsil edilen gruba ikinci at olmaz
                        s.add(aday)
                        break
        yeni.append(s)
    return yeni


# ----------------------------- kupon hazirla -----------------------------
def kupon_hazirla(pist, ymd, tarih, sadece_seq=None, sadece_cfg=None, dk_grup=30):
    """Pistin canli kartini puanla (Ingiliz+Arap), Altili pencereleri icin dar+orta kupon kur,
    deftere upsert. sadece_seq verilirse yalniz o Altili penceresini kurar (takip: her Altili
    kendi ilk kosusundan ~30dk once). Doner: kurulan (pencere x config) sayisi."""
    o = getjson(f"{BASE}/program/{ymd}/full/{pist}.json")
    if o.get("_hata"):
        print(f"{pist} {tarih}: program yok ({o['_hata']})")
        return 0
    pencereler = altili_pencereleri(o)
    if sadece_seq is not None:
        pencereler = [p for p in pencereler if p[0] == sadece_seq]
    if not pencereler:
        print(f"{pist} {tarih}: Altili penceresi bulunamadi (program bahis bilgisi yok/kesik).")
        return 0

    raw, tg, _ = hesapla(pist, ymd)          # tg = puanli satirlar (Ingiliz+Arap); bot2 dolu
    if tg is None or len(tg) == 0:
        print(f"{pist} {tarih}: hicbir kosu puanlanamadi (kapsam disi).")
        return 0
    tg = tg.copy()
    tg["kosu_no_i"] = pd.to_numeric(tg["kosu_no"], errors="coerce")

    yeni_satirlar, ani_satirlar = [], []
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    for seq, pencere, ilk_saat in pencereler:
        # her ayagin (no, bot2) VE (no, bot1) listesi + ayrisma skoru
        # -- Bot2'si olmayan ayak varsa pencere ATLANIR (eskisi gibi)
        ayak_atlari, ayak_bot1, ayak_ayr, ayak_meta, eksik = [], [], [], [], False
        ayak_ekuri = []                       # K162: her ayagin EKURI gruplari (bosa yazmayi onler)
        ayak_tablo = []                       # K97: ayagin kupon anindaki TAM tablosu
        for k in pencere:
            kno = _as_int(k.get("RACENO") or k.get("NO"))
            g = tg[tg["kosu_no_i"] == kno]
            g = g[pd.to_numeric(g["bot2"], errors="coerce").notna()]
            if len(g) < 4:                    # <4 atli / puansiz ayak -> Altili kurulamaz
                eksik = True
                break
            atlar = [(int(r["no"]), float(r["bot2"])) for _, r in g.iterrows()]
            ayak_atlari.append(atlar)
            ayak_tablo.append(g)
            ayak_ekuri.append(_ekuri_gruplari(g))   # K162: g yalniz kosan+puanli atlari icerir
            # K67/K68: bot1 ve kamu ayni satirlarda; biri eksikse o config sessizce atlanir
            b1 = pd.to_numeric(g["bot1"], errors="coerce")
            km = pd.to_numeric(g["kamu"], errors="coerce")
            ayak_bot1.append([(int(r["no"]), float(v)) for (_, r), v in zip(g.iterrows(), b1)
                              if pd.notna(v) and v > 0])
            ayak_ayr.append(ayrisma_skoru(b1.fillna(0.0).values, km.fillna(0.0).values)
                            if km.notna().any() and b1.notna().any() else 0.0)
            ayak_meta.append({"kosu_no": kno, "race_kod": _as_int(k.get("KOD")),
                              "saat": str(k.get("SAAT", "")).strip()})
        # K92: her ayagin KUPON ANINDAKI posta-uzakligi (dk). Kalibreli dagitici bunu kullanir.
        # Saat cozulemezse None -> o ayak "yakin" sayilir (muhafazakar: duzeltme uygulanmaz).
        _simdi = datetime.now()
        ayak_dk = []
        for _meta in ayak_meta:
            try:
                _post = datetime.strptime(f"{tarih} {_meta['saat']}", "%Y-%m-%d %H:%M")
                ayak_dk.append((_post - _simdi).total_seconds() / 60.0)
            except ValueError:
                ayak_dk.append(None)
        if eksik:
            print(f"  {seq}. Altili (kosu {pencere[0].get('RACENO')}): bir ayak kapsam disi -> atlandi")
            continue

        # K97: karar anindaki vektoru AYNEN kaydet (geri kurulmasin, varsayim girmesin).
        # Yardimci kayit -> hatasi kupon kurmayi engellemez (asagidaki yazma da korumali).
        try:
            for ai, gtab in enumerate(ayak_tablo):
                for _, r in gtab.iterrows():
                    ani_satirlar.append({
                        "kayit_ts": ts, "tarih": tarih, "pist": pist, "seq": seq,
                        "dk_grup": dk_grup, "ayak": ai + 1,
                        "kosu_no": ayak_meta[ai]["kosu_no"], "race_kod": ayak_meta[ai]["race_kod"],
                        "saat": ayak_meta[ai]["saat"],
                        "dk_kala": (round(ayak_dk[ai], 1) if ayak_dk[ai] is not None else np.nan),
                        "no": _as_int(r.get("no")), "at_ad": r.get("at_ad"),
                        "bot1": r.get("bot1"), "bot2": r.get("bot2"), "kamu": r.get("kamu"),
                        "oran": r.get("ganyan_muhtemel"), "kaynak": "canli",
                    })
        except Exception as e:                                   # noqa: BLE001
            print(f"  UYARI: {seq}. Altili kupon ani vektoru toplanamadi "
                  f"({type(e).__name__}: {e}) -- kupon kurma etkilenmedi.")

        # K100: emekliler kupon KURMAZ. K105: yalniz bu gecise ait config'ler kurulur --
        # 15 dk gecisi 30 dk'nin satirlarina DOKUNMAMALI (deney kirlenmesin).
        # K110 (C1): sadece_cfg verildiginde de EMEKLI config'e kupon KURULMAZ.
        # Eskiden bu dal KONFIG'den seciyordu (aktif_konfig()'den degil) -> emekli bir
        # config adi sadece_cfg'ye girse kupon kurulurdu. Bugunku tek cagiran grup_konfig()
        # zaten filtreliyor, yani pratik risk yoktu; ama "emekli kupon kurmaz" garantisi
        # cagirana degil FONKSIYONUN KENDISINE ait olmali (K100'un kurali).
        _aktif = aktif_konfig()
        if sadece_cfg is None:
            _hedef = _aktif
        else:
            _hedef = {c: a for c, a in _aktif.items() if c in sadece_cfg}
            _emekli_istendi = [c for c in sadece_cfg if c not in _aktif]
            if _emekli_istendi:
                print(f"  UYARI: emekli config istendi, kurulmadi: {_emekli_istendi}")
        for cfg, ay in _hedef.items():
            maxk, dagitim = ay["kombo"], ay["dagitim"]
            puanlar = ayak_bot1 if ay["puan"] == "bot1" else ayak_atlari
            if any(len(p) < 1 for p in puanlar):   # bot1 yoksa O CONFIG atlanir (digerleri kurulur)
                print(f"  {seq}. Altili / {cfg}: {ay['puan']} puani eksik -> bu config atlandi")
                continue
            if dagitim == "acgozlu":               # K65: kapsam esigi/budama yok
                sec = kupon_kur_acgozlu(puanlar, maxk)
            elif dagitim == "ayrisma":             # K68: acgozlu + ayrisma agirligi
                sec = kupon_kur_ayrisma(puanlar, ayak_ayr, maxk, AYRISMA_W)
            elif dagitim == "kalibre":             # K92: uzak ayak lambda ile duzlestirilir
                sec = kupon_kur_kalibre(puanlar, ayak_dk, maxk)
            elif dagitim == "esit":                # K159-devam: her ayakta sabit k at
                sec = kupon_kur_esit(puanlar, ay.get("k", 3))
            else:
                sec = kupon_kur(puanlar, ay["kapsam"], maxk, BANKER_ESIK)
            # K162: EKURI toplama -- ayni bagli gruptan iki at yazmak ikinci slotu bosa harcar.
            # TUM dagiticilardan SONRA, tek noktada uygulanir (her config ayni kurala tabi;
            # sabit-3 ile eslenigi acgozlu900 arasindaki kiyas simetrik kalir, BEKLEYENLER #27).
            sec = _ekuri_topla(sec, puanlar, ayak_ekuri)
            if any(len(s) == 0 for s in sec):      # dagitici bos donduyse yazma (bozuk satir olmasin)
                print(f"  {seq}. Altili / {cfg}: secim uretilemedi -> atlandi")
                continue
            for ai in range(6):
                atlar_sirali = sorted(puanlar[ai], key=lambda x: -x[1])
                secili = sec[ai]
                banker = 1 if len(secili) == 1 and atlar_sirali[0][1] >= BANKER_ESIK else 0
                yeni_satirlar.append({
                    "kayit_ts": ts, "tarih": tarih, "pist": pist, "seq": seq,
                    "ilk_saat": ilk_saat, "config": cfg, "ayak": ai + 1,
                    "kosu_no": ayak_meta[ai]["kosu_no"], "race_kod": ayak_meta[ai]["race_kod"],
                    "saat": ayak_meta[ai]["saat"],
                    "secim": ",".join(str(n) for n in sorted(secili)),
                    "banker": banker, "nat": len(secili),
                    "kazanan": np.nan, "tuttu": np.nan, "sonuclandi": np.nan,
                })

    # K97: anlik goruntu YARDIMCI kayittir; hatasi ASLA kupon kurmayi engellememeli.
    # (Kupon kurulmazsa o Altili deneyden duser -- kayip_raporu.py'nin "KURULMAYAN ALTILI"
    #  kalemi, en pahali hasar. Yeni bir dosyaya yazmak icin bu riski almayiz.)
    try:
        _kupon_ani_yaz(ani_satirlar)
    except Exception as e:                                       # noqa: BLE001
        print(f"  UYARI: kupon ani kaydi yazilamadi ({type(e).__name__}: {e}) "
              f"-- kupon kurma etkilenmedi, geri kurma betigi bosluğu doldurur.")
    if not yeni_satirlar:
        return 0
    yeni = pd.DataFrame(yeni_satirlar)
    old = _oku()
    if len(old):
        # upsert: ayni (tarih,pist,seq,config) COZULMEMIS satirlarini degistir, cozulmusleri koru
        anahtar = set(zip(yeni["tarih"], yeni["pist"], yeni["seq"], yeni["config"]))
        coz = old["sonuclandi"].notna()
        ayni = [(t, p, s, c) in anahtar for t, p, s, c in
                zip(old["tarih"], old["pist"], old["seq"], old["config"])]
        old = old[coz | ~pd.Series(ayni, index=old.index)]
        out = pd.concat([old, yeni], ignore_index=True)
    else:
        out = yeni
    _yaz(out)
    n = yeni.groupby(["seq", "config"]).ngroups
    print(f"{pist} {tarih}: {n} kupon kuruldu ({len(pencereler)} Altili x "
          f"{yeni['config'].nunique()} config, {dk_grup} dk grubu"
          + (f"; emekli: {', '.join(emekli_konfig())}" if emekli_konfig() else "") + ").")
    return n


# ----------------------------- Telegram bildirimi (K60) -----------------------------
def _at_ad_map(o):
    """program JSON -> {race_kod: {at_no: at_ad}} (kupon atlarini isimle yazmak icin)."""
    m = {}
    for k in o.get("kosular", []):
        m[_as_int(k.get("KOD"))] = {_as_int(a.get("NO")): a.get("AD") for a in k.get("atlar", [])}
    return m


def _tg_log(msg):
    """K139: telegram hatalari print'e degil TAKIP LOGUNA gitsin.
    Zamanlanmis gorev pythonw ile kosuyor -> print HICBIR YERE gitmiyordu, hatalar goRUNMEZ
    kaliyordu ("bildirim gelmedi" sorusu geriye donuk cevaplanamiyordu). Kendisi ASLA patlamaz."""
    try:
        import telegram_at
        telegram_at._log(msg)
    except Exception:                                        # noqa: BLE001
        pass


def bildir_kupon(pist, tarih, seq, o, sadece_cfg=None, dk_grup=30):
    """Kurulan (pist,seq) Altili kuponunu Telegram'dan NUMARA + ISIMLE bildir.
    K105: sadece_cfg verilirse YALNIZ o gecise ait config'ler bildirilir (iki zamanli
    kurulumda mesaj karismasin; 30 dk mesaji 15 dk kuponunu icermez, tersi de).
    telegram_at config'i yoksa sessizce gecer (bot kurulmadan da guvenli). try-korumali cagirilir."""
    import telegram_at
    df = _oku()
    g = df[(df["tarih"] == tarih) & (df["pist"] == pist)
           & (pd.to_numeric(df["seq"], errors="coerce") == seq)]
    if sadece_cfg is not None:
        g = g[g["config"].isin(sadece_cfg)]
    if g.empty:
        return
    admap = _at_ad_map(o)
    tarih_tr = pd.Timestamp(str(tarih)).strftime("%d.%m.%Y")
    ilk_saat = str(g["ilk_saat"].iloc[0])
    sat = ["🎫 <b>ALTILI KUPONU KURULDU</b>",
           f"📍 {pist} — {tarih_tr}, {int(seq)}. Altılı",
           f"🕐 İlk koşu {ilk_saat} ({dk_grup} dk kala)", ""]
    toplam_bedel = 0.0
    son_aile = None
    for cfg, ay in KONFIG.items():                     # KONFIG sirasi = aile sirasi
        gc = g[g["config"] == cfg].sort_values("ayak")
        if gc.empty:
            continue
        if ay["aile"] != son_aile:                     # K69: aile basligi
            sat.append(f"━━━ <b>{AILE_AD[ay['aile']]}</b> ━━━")
            son_aile = ay["aile"]
        kombo = int(np.prod([int(x) for x in gc["nat"]]))
        bedel = kombo * ro.birim_fiyat(pist)
        toplam_bedel += bedel
        sat.append(f"▸ <b>{cfg.upper()}</b> — {kombo} kombo / {ro.para(bedel)}")
        for _, r in gc.iterrows():
            adm = admap.get(_as_int(r["race_kod"]), {})
            secim = [int(x) for x in str(r["secim"]).split(",") if x != ""]
            atlar = ", ".join(f"{no} {adm.get(no, '?')}" for no in secim)
            bank = " (banker)" if int(r["banker"]) == 1 else ""
            sat.append(f"   {int(r['ayak'])}. ayak (koşu {int(r['kosu_no'])}): {atlar}{bank}")
        sat.append("")
    sat.append(f"💰 Toplam kâğıt bedel: {ro.para(toplam_bedel)}")
    sat.append("Detay/takip: raporlar/altili.html")
    for parca in _telegram_bol("\n".join(sat)):
        telegram_at.gonder(parca)


TG_SINIR = 3900                                        # Telegram 4096; guvenlik payi


def _telegram_bol(mesaj):
    """K69: 7 config ile mesaj Telegram sinirini asabilir. Asarsa SATIR sinirindan boler
    (HTML etiketleri satir icinde kapaniyor -> bolme guvenli). Asmiyorsa tek parca."""
    if len(mesaj) <= TG_SINIR:
        return [mesaj]
    parcalar, cur = [], []
    n = 0
    for satir in mesaj.split("\n"):
        if n + len(satir) + 1 > TG_SINIR and cur:
            parcalar.append("\n".join(cur))
            cur, n = [], 0
        cur.append(satir)
        n += len(satir) + 1
    if cur:
        parcalar.append("\n".join(cur))
    return [f"{p}\n<i>({i+1}/{len(parcalar)})</i>" for i, p in enumerate(parcalar)]


def bildir_sonuc(tarih, pist, seq):
    """Tamamlanan (pist,seq) Altili SONUCUNU Telegram'dan bildir (K61): kazananlar (numara+isim) +
    her config'in isabeti/bedeli/odulu/neti + RESMI temettu. Config yoksa sessizce gecer."""
    import telegram_at
    df = _oku()
    g_all = df[(df["tarih"] == tarih) & (df["pist"] == pist)
               & (pd.to_numeric(df["seq"], errors="coerce") == seq)]
    if g_all.empty or g_all["sonuclandi"].isna().any():
        return
    tarih_tr = pd.Timestamp(str(tarih)).strftime("%d.%m.%Y")
    sat = ["🏁 <b>ALTILI SONUÇLANDI</b>",
           f"📍 {pist} — {tarih_tr}, {int(seq)}. Altılı", ""]
    # K100: referans config SABIT olamaz -- eskiden next(iter(KONFIG))="dar" idi, dar emekli
    # olunca yeni Altililarda o satir bos donup "Kazananlar" satiri sessizce kaybolurdu.
    # Artik o Altili'da GERCEKTEN kupon kurulmus ilk config'ten okunur.
    _ref_cfg = next((c for c in KONFIG if (g_all["config"] == c).any()), None)
    if _ref_cfg is None:
        return
    ref = g_all[g_all["config"] == _ref_cfg].sort_values("ayak")
    kaz_par = []
    for _, r in ref.iterrows():
        kz = ro.kazanan_bilgi(_as_int(r["race_kod"]))
        if kz and kz.get("no") is not None:
            kaz_par.append(f"{int(r['ayak'])}.#{kz['no']} {str(kz.get('ad') or '')[:20]}".rstrip())
        elif pd.notna(r["kazanan"]):
            kaz_par.append(f"{int(r['ayak'])}.#{int(r['kazanan'])}")
    if kaz_par:
        sat += ["🏇 Kazananlar: " + ", ".join(kaz_par), ""]
    son_aile = None
    t_bedel = t_odul = 0.0
    for cfg, ay in KONFIG.items():
        gc = g_all[g_all["config"] == cfg].sort_values("ayak")
        if gc.empty:
            continue
        if ay["aile"] != son_aile:
            sat.append(f"━━━ <b>{AILE_AD[ay['aile']]}</b> ━━━")
            son_aile = ay["aile"]
        oz = _kupon_ozet(gc, tarih, pist, seq, cfg)
        t_bedel += oz["bedel"]; t_odul += oz["odul"]
        kad = oz["kademe"]
        durum = "✅ 6/6 TUTTU" if kad == 6 else (f"son {kad} ayak (bilgi)" if kad else "tutmadı")
        sat.append(f"▸ <b>{cfg.upper()}</b>: {durum} — bedel {ro.para(oz['bedel'])}, "
                   f"ödül {ro.para(oz['odul'])}, net {ro.para(oz['net'], isaret=True)}")
    sat.append(f"\n<b>Bu Altılı toplamı</b> — bedel {ro.para(t_bedel)}, ödül {ro.para(t_odul)}, "
               f"net {ro.para(t_odul - t_bedel, isaret=True)}")
    res = ro.altili_odeme(tarih, pist, int(seq), cek=False)
    if res.get("temettu"):
        sat.append(f"\n💰 Resmi temettü (1 birim): {ro.para(res['temettu'])}")
    elif res.get("devir"):
        sat.append(f"\n↪️ Kimse bilemedi — {ro.para(res['devir'])} devretti")
    sat.append("\nDetay: raporlar/altili.html")
    for parca in _telegram_bol("\n".join(sat)):
        telegram_at.gonder(parca)


# ----------------------------- takip tetigi (zaman-bazli) -----------------------------
def kupon_zamani_kur(pistler, ymd, tarih, dk_kala=None):
    """takip.py her turda cagirir. K105: artik HER DK GRUBU icin ayri kontrol yapilir.
    Bir Altili penceresi icin, o grubun config'lerinden HENUZ kupon yoksa VE ilk kosuya
    <=grup_dk kaldiysa VE ilk kosu baslamadiysa -> YALNIZ o grubun config'leri kurulur.

    ONEMLI (deney guvenligi): eskiden 'kurulmus mu' kontrolu (tarih,pist,seq) duzeyindeydi;
    30 dk gecisi kupon kurunca pencere 'bitti' sayiliyordu. Iki zamanli kurulumda bu,
    15 dk grubunun HIC kurulmamasina yol acardi. Artik kontrol (tarih,pist,seq,CONFIG)
    duzeyinde ve kupon_hazirla'ya sadece_cfg gecilir -> gruplar birbirinin satirina DOKUNMAZ.

    Idempotent. Doner: kurulan kupon sayisi. Hata firlatmaz (takip guvenligi).
    dk_kala verilirse (elle cagri) yalnizca o grup kurulur."""
    kurulan = 0
    df = _oku()
    now = datetime.now()
    gruplar = [dk_kala] if dk_kala is not None else dk_gruplari()
    for pist in pistler:
        try:
            o = getjson(f"{BASE}/program/{ymd}/full/{pist}.json")
            if o.get("_hata"):
                continue
            for seq, pencere, ilk_saat in altili_pencereleri(o):
                try:
                    ilk_post = datetime.strptime(f"{tarih} {ilk_saat}", "%Y-%m-%d %H:%M")
                except ValueError:
                    continue
                for gdk in gruplar:
                    cfgler = list(grup_konfig(gdk))
                    if not cfgler:
                        continue
                    if len(df):
                        var = df[(df["tarih"] == tarih) & (df["pist"] == pist)
                                 & (df["seq"] == seq)]["config"].unique()
                        if all(c in var for c in cfgler):
                            continue               # bu grup zaten kurulmus
                    if not (ilk_post - timedelta(minutes=gdk) <= now < ilk_post):
                        continue
                    n = kupon_hazirla(pist, ymd, tarih, sadece_seq=seq,
                                      sadece_cfg=cfgler, dk_grup=gdk)
                    kurulan += n
                    df = _oku()
                    if n:                          # K60: yeni kupon -> Telegram bildirimi
                        try:
                            bildir_kupon(pist, tarih, seq, o, sadece_cfg=cfgler, dk_grup=gdk)
                        except Exception as e:
                            _tg_log(f"altili telegram BILDIRIM HATASI: {type(e).__name__}: {e}")
        except Exception as e:
            print(f"  altili kupon hatasi ({pist}): {type(e).__name__} - takip devam ediyor")
    if kurulan:
        html_yaz()
    return kurulan


# ----------------------------- sonucla -----------------------------
def kazananlar_kumesi(o):
    """K64: Sonuc JSON'dan race_kod -> {kazanan NO'lari}. BASABAS (dead heat) -> birden cok NO
    (ayni kosuda >1 at SONUC=1). Bir ayak, bu kumeden HERHANGI biri secimimizde varsa tutar.

    K162: EKURI (bagli at) kazanan kumesine KATILIR. TJK'da ayni sahibin bagli atlari TEK bahis
    birimidir: biri kazandiysa grubun her numarasi o ayagi tutturur. Uc bagimsiz kanit (2026
    verisi): (a) sonuc feed'indeki 1.015 ekuri grubunun 1.014'unde kosan atlarin ganyani BIREBIR
    ayni; (b) coklu bahisler ikili yaziliyor -- "2. CIFTE(3/1,12)", "6. CIFTE(7/2,5)",
    "1. 3'LU GANYAN(2/3/3,5)"; (c) dogrulanan ornekler 226469 (#6-#9, 2,30), 226681 (#5-#3,
    3,15), 227034 (#5-#2, 2,45).
    Grup YALNIZ KOSAN atlardan kurulur (KOSMAZ False): ikilinin biri cekildiyse ortada baglilik
    kalmaz, genisletme yapilmaz. Kosup dereceye giremeyen at (SONUC bos) gruba DAHILDIR --
    bahis birimi kosuya cikmasiyla olusur (226681'de #6 boyleydi, ganyani #14 ile ayniydi).
    Geriye donuk etkisi yoktur: sonucla_altili() yalniz sonuclandi'si bos satirlara dokunur."""
    kaz = {}
    for k in o.get("kosular", []):
        rk = _as_int(k.get("KOD"))
        atlar = k.get("atlar", [])
        grp, oran = {}, {}
        for a in atlar:
            e = a.get("EKURI")
            if e not in (False, "False", None) and not a.get("KOSMAZ"):
                no = _as_int(a.get("NO"))
                if no is not None:
                    grp.setdefault(str(e), set()).add(no)
                    oran.setdefault(str(e), set()).add(str(a.get("GANYAN") or "").strip())
        # K162-EK: iki kapi birden. (1) grupta >=2 KOSAN at kalmali (biri cekildiyse baglilik
        # yok). (2) PIYASA da onlari tek birim fiyatlamis olmali: bagli atlarin ganyani AYNI
        # olur (2026'da 1.014/1.015 grup boyle). Oran ayrisiyorsa veya bossa "ekuri bozuldu"
        # sayilir ve genisletme YAPILMAZ. Bu kapi bilerek MUHAFAZAKAR: sasarsa kendi sicilimizi
        # sisirmek yerine eksik gosterir. Arsivde etkisi 187 genisletmenin 1'i (o da bos oran
        # alani, gercek kopma degil) -- yani bedavaya alinan bir emniyet.
        grp = {e: v for e, v in grp.items()
               if len(v) >= 2 and len(oran.get(e, set())) == 1 and "" not in oran.get(e, set())}
        for a in atlar:
            s = pd.to_numeric(a.get("SONUC"), errors="coerce")
            if pd.notna(s) and int(s) == 1:
                no = _as_int(a.get("NO"))
                if no is not None:
                    kaz.setdefault(rk, set()).add(no)
                    for v in grp.values():
                        if no in v:
                            kaz[rk] |= v
    return kaz


def yeniden_sonucla():
    """K64: TUM sonuclanmis ayaklarin tuttu'sunu feed'den YENIDEN hesapla (basabas geriye duzeltme).
    Feed'i (tarih,pist) basina bir kez ceker. Doner: degisen satir sayisi."""
    df = _oku()
    if df.empty:
        print("altili defteri bos."); return 0
    son = df[df["sonuclandi"].notna()]
    degisen = 0
    for (tarih, pist), grp in son.groupby(["tarih", "pist"]):
        ymd = datetime.strptime(str(tarih), "%Y-%m-%d").strftime("%Y%m%d")
        o = getjson(f"{BASE}/sonuclar/{ymd}/full/{pist}.json")
        if o.get("_hata"):
            print(f"  {tarih} {pist}: feed yok, atlandi"); continue
        kaz = kazananlar_kumesi(o)
        for i in grp.index:
            rk = _as_int(df.at[i, "race_kod"])
            if not kaz.get(rk):
                continue
            secilenler = {int(x) for x in str(df.at[i, "secim"]).split(",") if x != ""}
            tut = secilenler & kaz[rk]
            yeni = int(bool(tut))
            eski = int(pd.to_numeric(df.at[i, "tuttu"], errors="coerce") or 0)
            if eski != yeni:
                print(f"  DUZELTME {tarih} {pist} {df.at[i,'config']} ayak{int(df.at[i,'ayak'])}: "
                      f"tuttu {eski} -> {yeni} (kazananlar {sorted(kaz[rk])})")
                degisen += 1
            df.at[i, "tuttu"] = yeni
            df.at[i, "kazanan"] = min(tut) if tut else min(kaz[rk])
    if degisen:
        _yaz(df)
        html_yaz(df)
    print(f"yeniden sonucla: {degisen} satir duzeltildi (basabas).")
    return degisen


def sonuclanabilir_var(gecikme_dk=15, pencere_saat=12):
    """K163: GUN SONUNU beklemeden sonuclama yapmaya deger mi? (ucuz on-kontrol, YAN ETKISIZ)

    True doner ancak: postasi `gecikme_dk` dakika once gecmis AMA `pencere_saat` saatten
    daha yeni, henuz sonuclanmamis bir ayak varsa. Yalnizca CSV okur; ag istegi yok, yazma yok.

    NEDEN UST SINIR (pencere_saat) VAR: feed'den hicbir zaman gelmeyen takili ayaklar
    (K54'un 21 Tem feed arizasi, K155'in kacan kosulari) aksi halde SONSUZA DEK
    "sonuclanabilir" gorunur ve her geciste 28 saniyelik html_yaz'i bosa calistirirdi.
    Onlar GUN SONU cagrisinda zaten deneniyor; bu on-kontrol yalnizca "az once bitmis kosu"
    icindir. Ayni yaris gunu icinde her sey bu pencerenin icindedir.

    Saat cozulemezse True doner (muhafazakar: sonuclama denesin, karar feed'e kalsin)."""
    df = _oku()
    if df.empty:
        return False
    acik = df[df["sonuclandi"].isna()]
    if acik.empty:
        return False
    simdi = datetime.now()
    for _, r in acik.iterrows():
        try:
            post = datetime.strptime(f"{r['tarih']} {r['saat']}", "%Y-%m-%d %H:%M")
        except (ValueError, TypeError):
            return True
        gecen = (simdi - post).total_seconds() / 60.0
        if gecikme_dk <= gecen <= pencere_saat * 60:
            return True
    return False


def bildirim_gecisi(df=None, gun=3):
    """K165: RESMI odemeyi onbellege al ve temettusu ILK KEZ ogrenilen Altili'yi Telegram'dan
    bildir. Doner: gonderilen bildirim sayisi.

    NEDEN AYRI FONKSIYON: temettu, son ayak sonuclandiktan SONRA yayinlanir. O ana gelindiginde
    artik "acik ayak" kalmamis olabilir -> `sonucla_altili` bastaki `acik.empty` kapisindan
    erken doner ve bildirim HIC tetiklenmezdi. Bu yuzden bildirim, sonuclamadan bagimsiz olarak
    her geciste ayrica cagrilir (takip.py). UCUZDUR: html_yaz CALISTIRMAZ, onbellegi bir kez
    okur, yalnizca onbellekte OLMAYAN gruplar icin ag istegi yapar.

    NEDEN BOYLE BIR TETIK: eskiden tetik "bu geciste 6 ayagi da tamamlandi" idi. K163
    sonuclamayi gun sonundan gun ICINE cekince bildirim, TJK Altili temettusunu yayinlamadan
    once gider oldu -> 12 Eyl IZMIR 1. Altili'da `bot1_sabit3` "6/6 TUTTU" yazdi ama
    "odul 0,00 TL" dedi; gercek temettu 1.617,56 TL idi ve ~yarim saat sonra dustu.
    Kupon defteri kendini duzeltir (sayfa temettuyu canli okur) ama GONDERILMIS mesaj duzelmez.

    YENI TETIK "temettu/devir ILK KEZ ogrenildi" ve onbellegin KENDISI bildirim isaretidir --
    ayri durum dosyasi gerekmez, K49 durumsuzluk ilkesi korunur:
      zaten onbellekte -> daha once ogrenilmisti, bildirimi yapilmistir -> GEC
      onbellekte yok   -> cek; geldiyse ILK KEZ ogrendik                -> BILDIR
                          gelmediyse TJK henuz yayinlamadi              -> sonraki gecis dener
    Dogrulandi: 168 tam sonuclanmis grubun 168'inin temettusu zaten onbellekteydi -> degisiklik
    hicbir ESKI Altili'yi yeniden bildirmedi.

    `gun`: yalniz son `gun` gunun Altili'larina bakilir. Temettusu HIC yayinlanmayan bir grup
    aksi halde sonsuza dek her geciste ag istegi uretirdi."""
    if df is None:
        df = _oku()
    if df.empty:
        return 0
    sinir = (date.today() - timedelta(days=gun)).isoformat()
    # onbellegi BIR KEZ oku (altili_odeme her cagrida dosyayi yeniden okuyor; 168 grup x
    # dosya okumasi bosuna olurdu)
    bilinen = set()
    try:
        c = ro._temettu_oku()
        for _, r in c.iterrows():
            t = pd.to_numeric(pd.Series([r.get("temettu")]), errors="coerce").iloc[0]
            d = pd.to_numeric(pd.Series([r.get("devir")]), errors="coerce").iloc[0]
            s = pd.to_numeric(pd.Series([r.get("seq")]), errors="coerce").iloc[0]
            if (pd.notna(t) or pd.notna(d)) and pd.notna(s):
                bilinen.add((str(r.get("tarih")), str(r.get("pist")), int(s)))
    except Exception as e:                                       # noqa: BLE001
        print(f"  (temettu onbellegi okunamadi: {type(e).__name__}: {e})")
        return 0

    gonderilen = 0
    for (t_, p_, s_), g in df.groupby(["tarih", "pist", "seq"]):
        if str(t_) < sinir or not g["sonuclandi"].notna().all():
            continue
        if (str(t_), str(p_), int(s_)) in bilinen:
            continue                                             # biliniyordu -> bildirilmistir
        try:
            yeni = ro.altili_odeme(t_, p_, int(s_), cek=True)
            if yeni["temettu"] is None and yeni["devir"] is None:
                continue                                         # TJK henuz yayinlamadi
        except Exception as e:                                   # noqa: BLE001
            print(f"  (temettu atlandi {t_} {p_} {s_}: {type(e).__name__})")
            continue
        try:
            bildir_sonuc(t_, p_, int(s_))
            gonderilen += 1
        except Exception as e:                                   # noqa: BLE001
            _tg_log(f"altili SONUC telegram hatasi: {type(e).__name__}: {e}")
    return gonderilen


def sonucla_altili():
    df = _oku()
    if df.empty:
        print("altili defteri bos.")
        return 0
    acik = df[df["sonuclandi"].isna()]
    if acik.empty:
        print("sonuclanmamis ayak yok.")
        return 0
    df["sonuclandi"] = df["sonuclandi"].astype("object")
    bugun = date.today().isoformat()
    dolan = 0
    for (tarih, pist), grp in acik.groupby(["tarih", "pist"]):
        ymd = datetime.strptime(str(tarih), "%Y-%m-%d").strftime("%Y%m%d")
        o = getjson(f"{BASE}/sonuclar/{ymd}/full/{pist}.json")
        if o.get("_hata"):
            continue
        kaz = kazananlar_kumesi(o)            # K64: race_kod -> {kazanan no'lari} (basabas -> >1)
        idx = df.index[(df["tarih"] == tarih) & (df["pist"] == pist) & df["sonuclandi"].isna()]
        for i in idx:
            rk = _as_int(df.at[i, "race_kod"])
            if kaz.get(rk):
                secilenler = {int(x) for x in str(df.at[i, "secim"]).split(",") if x != ""}
                tut = secilenler & kaz[rk]                # BASABAS: herhangi bir kazanan yeter
                # kazanan sutunu tek int (uyum): tuttuysak tuttugumuz kazanan, yoksa ilk kazanan
                df.at[i, "kazanan"] = min(tut) if tut else min(kaz[rk])
                df.at[i, "tuttu"] = int(bool(tut))
                df.at[i, "sonuclandi"] = bugun
                dolan += 1
    # K163: hicbir satir degismediyse YAZMA. dolan==0 <-> tek bir hucre bile degismedi
    # (yukaridaki dongu ancak kaz.get(rk) doluyken yaziyor ve ayni anda dolan'i artiriyor).
    # Sonuclama artik gun icinde de calistigi icin, feed'i henuz yayinlanmamis kosu yuzunden
    # bos gecen turlarda 1 MB'lik telafisi olmayan dosyayi bosuna yeniden yazmak istemiyoruz.
    if dolan:
        _yaz(df)
    bildirim_gecisi(df)                    # K165: temettu + Telegram (ayri fonksiyon, bkz. asagi)
    html_yaz(df)
    print(f"altili: {dolan} ayak sonuclandi (acik {int(df['sonuclandi'].isna().sum())}).")
    return dolan


# ----------------------------- isabet hesabi -----------------------------
def _isabet_kademe(tuttu_listesi):
    """tuttu_listesi = ayak 1..6 icin 0/1/None. Sondan kesik en uzun ardisik tutan (6/5/4/3);
    hicbiri degilse 0. None (bekleyen) varsa None (henuz belli degil)."""
    if any(t is None for t in tuttu_listesi):
        return None
    t = [bool(x) for x in tuttu_listesi]
    for n in (6, 5, 4, 3):
        if all(t[6 - n:]):
            return n
    return 0


# ----------------------------- HTML (K55: zengin format) -----------------------------
def _kupon_ozet(g, tarih, pist, seq, cfg):
    """Bir (pencere x config) kuponunun ozeti: kombo, bedel, isabet, odul, net."""
    g = g.sort_values("ayak")
    tut = [int(t) if pd.notna(t) else None for t in g["tuttu"]]
    kombo = int(np.prod([int(x) for x in g["nat"]]))
    bedel = kombo * ro.birim_fiyat(pist)
    kademe = _isabet_kademe(tut)
    # RESMI odeme — kupon tutsun tutmasin (kullanici: "tutmayan kuponlarin da resmi odul
    # bilgisi olmali"): o Altili gercekte ne odedi / devretti mi.
    res = ro.altili_odeme(tarih, pist, int(seq), cek=False)
    odul = 0.0
    if kademe == 6:                      # SADECE 6/6 kazanir (K52: 5/4/3 ayri bahis, teselli degil)
        odul = float(res["temettu"]) if res["temettu"] else 0.0
    return {"g": g, "tut": tut, "kombo": kombo, "bedel": bedel,
            "kademe": kademe, "odul": odul, "net": odul - bedel,
            "resmi": res, "bitti": all(t is not None for t in tut)}


def _gosterim_sirasi():
    """K119: RAPOR sirasi (KONFIG'in kendi sirasi DEGISMEZ -- kupon kurma ve referans config
    ona bagli). Aktifler once; ACGOZLU_V2, ACGOZLU900_15'in hemen ardinda; EMEKLILER en sonda."""
    akt = [c for c in KONFIG if KONFIG[c].get("aktif", True)]
    if "acgozlu_v2" in akt and "acgozlu900_15" in akt:
        akt.remove("acgozlu_v2")
        akt.insert(akt.index("acgozlu900_15") + 1, "acgozlu_v2")
    return akt + [c for c in KONFIG if not KONFIG[c].get("aktif", True)]


def _resmi_satir(kupolar):
    """O Altili'nin RESMI odemesi + hangi kupon TURLERIMIZ tutturdu (kacirilan odul).

    K78 DUZELTME: eskiden tek kupon alirdi ve cagri `kk[cfgler[0]]` idi -> her zaman KONFIG'in
    ilki (DAR). Baslik satiri ise Altili'nin TAMAMINI ozetliyor. Sonuc: 29.07 ISTANBUL 1.Altili'da
    ACGOZLU900 6/6 tuttugu (net +10.536,93 TL) halde baslikta "biz tutturamadik" yaziyordu.
    Artik TUM turlere bakilir; tutan varsa adiyla yazilir."""
    kupolar = list(kupolar)
    r = (kupolar[0].get("resmi") or {}) if kupolar else {}
    tutan = [k["cfg"] for k in kupolar if k["kademe"] == 6]
    if r.get("temettu"):
        t = ro.para(r["temettu"])
        if tutan:
            ad = ", ".join(c.upper() for c in tutan)
            return (f"<b>resmi temettu (1 birim): {t}</b> &mdash; "
                    f"<span class=poz><b>tutturan kuponumuz: {ad}</b></span> "
                    f"<span class=mini>({len(tutan)}/{len(kupolar)} tur)</span>")
        return (f"resmi temettu (1 birim): <b>{t}</b> "
                f"<span class=mini>&mdash; bu Altili'yi bilenlerin aldigi; "
                f"{len(kupolar)} <b>aktif</b> kupon turumuzun hicbiri tutturamadi "
                f"<a href='altili_emekli.html'>(emekli turler ayri sayfada)</a></span>")
    if r.get("devir"):
        return (f"<b>KIMSE BILEMEDI</b> &mdash; {ro.para(r['devir'])} "
                f"<span class=mini>sonraki cekilise devretti (bu Altili'da odeme yapilmadi)</span>")
    if not all(k["bitti"] for k in kupolar):
        return "<span class=mini>resmi temettu: kosular bitince belli olacak</span>"
    return "<span class=mini>resmi temettu: bilinmiyor (feed'den alinamadi)</span>"


def _sira_etiketleri(sirali, secset, kzno):
    """[(sira, no)] -> HTML. Bizim sectigimiz KALIN, kazanan YESIL kutu + tik."""
    parcalar = []
    for sira, no in sirali:
        et = f"{ro.sira_str(sira)}<b>#{no}</b>" if no in secset else f"{ro.sira_str(sira)}#{no}"
        if kzno is not None and no == kzno:
            et = (f"<span style='background:#d9f7d9;padding:0 4px;border-radius:3px'>"
                  f"{et}&nbsp;&#10003;</span>")
        parcalar.append(et)
    return " &nbsp; ".join(parcalar)


def _kupon_ani_satiri(tarih, pist, seq, ayak, kosu_no, secset, kzno, dk_grup, bot1_ad):
    """K161: TEK dk grubunun kupon-ani cetveli. Eskiden yalniz 30 dk basiliyordu; 15 dk'lik
    kollar (acgozlu900_15, bot2_sabit3_15) kendi fotografiyla secim yaptigi halde sayfada o
    fotograf hic gorunmuyordu -- 'bu kupon neden bunu aldi' sorusu yanlis cetvelle cevaplaniyordu.
    (Bu davranis altili_sabit3.html'de vardi; sayfalar birlesince buraya tasindi.)"""
    a = ro.kupon_ani_atlari(tarih, pist, seq, ayak, dk_grup=dk_grup)
    et = f"KUPON ANI {int(dk_grup)}dk"
    if len(a) == 0:
        return [f"<span class=mini><b>kosu {kosu_no}</b> &middot; <b>{et}</b> siralamasi: "
                f"<b>kayit yok</b> &mdash; 10 Agu oncesi kuponlar icin "
                f"<code>kupon_ani_geri_kur.py</code> ile geri kurulur; oran gunlugu (K76) "
                f"veya o gunun katsayilari eksikse geri kurulaMAZ, UYDURULMAZ</span>"]
    r0 = a.iloc[0]
    dk = pd.to_numeric(r0.get("dk_kala"), errors="coerce")
    ek = ("" if str(r0.get("kaynak")) == "canli"
          else " <b title='oran gunlugu + bot1 + o gunun katsayilari ile geri kuruldu'>"
               "[geri kurulan]</b>")
    sirali = [(int(r["sis_sira"]), int(r["no"])) for _, r in a.iterrows()]
    H = [f"<span class=mini><b>kosu {kosu_no}</b> &middot; <b>{et}</b> siralamasi "
         f"({str(r0.get('kayit_ts'))[11:16]}, "
         f"{('%.0f' % dk) if pd.notna(dk) else '?'} dk kala){ek}: </span>"
         + _sira_etiketleri(sirali, secset, kzno)]
    # K99: BOT1 CETVELI ayri satir. bot1 tabanli config'ler secimini BU vektorle yapar;
    # ustteki harman satiriyla karsilastirilamaz. Ayrisma buradan okunur.
    if bot1_ad and "bot1_sira" in a.columns and pd.notna(a["bot1_sira"]).any():
        b = a.dropna(subset=["bot1_sira"]).sort_values("bot1_sira")
        b_sirali = [(int(r["bot1_sira"]), int(r["no"])) for _, r in b.iterrows()]
        H.append(f"<span class=mini><b>kosu {kosu_no}</b> &middot; <b>BOT1 CETVELI</b> "
                 f"(orana bakmaz &mdash; <i>{bot1_ad}</i> secimini bununla yapar): </span>"
                 + _sira_etiketleri(b_sirali, secset, kzno))
    return H


def _siralama_html(tarih, pist, seq, ayak, kosu_no, rk, secimler, kzno, dk_bot1=None):
    """K97: ayni ayagin IKI siralamasi, AYRI satirlarda ve acikca etiketli:
      1) KUPON ANI -- kupon kurulurken elimizdeki vektor (altili_kupon_ani.csv).
         KARARI yargilarken dogru cetvel budur; son ayak icin karar 2-3 saat onceden verilir.
      2) YARIS ANI -- posta-5dk, defter'deki model_rank (K58'in eski davranisi).
         SONUCU okurken dogru cetvel budur.
    Ikisini karistirmak yaniltir: 09.08 Istanbul 2. Altili'da kosu 8'in kazanani yaris aninda
    sistemin 10. ati, kupon aninda 2. atiydi; kosu 6'nin kazanani yaris aninda 2., kupon
    aninda 6.'ydi. Her iki satirin basina KOSU NO yazilir -- satir kime ait, hic suphe kalmasin.
    K81 mirasi: kayit yoksa hangi dalin yandigi acikca yazilir, sessiz bosluk birakilmaz.
    K161: kupon-ani satiri artik dk grubu BASINA basilir (dk_bot1 = {dk: bot1_config_adi|None});
    verilmezse eski davranis (yalniz 30 dk, bot1_900 etiketi) korunur."""
    secset = {int(x) for x in secimler}
    H = []

    # --- 1) KUPON ANI (her kupon-kurma ani icin ayri satir) --------------------------
    for dkg, b1ad in sorted((dk_bot1 or {30: "bot1_900"}).items(), reverse=True):
        H += _kupon_ani_satiri(tarih, pist, seq, ayak, kosu_no, secset, kzno, dkg, b1ad)

    # --- 2) YARIS ANI ---------------------------------------------------------------
    if not rk:
        H.append("<span class=mini><b>kosu %s</b> &middot; YARIS ANI siralamasi: bu ayagin "
                 "<b>race_kod'u yok</b> (kupon kaydinda bos)</span>" % kosu_no)
    else:
        g = ro.kosu_atlari(rk)
        if g is None or len(g) == 0:
            H.append(f"<span class=mini><b>kosu {kosu_no}</b> &middot; YARIS ANI siralamasi: "
                     f"<b>defter'de {rk} kaydi bulunamadi</b> &mdash; gun sonu 'sonucla' "
                     f"gecisinden once bakildiysa normaldir, sayfayi 22:30'dan sonra tazele</span>")
        else:
            g = g.copy()
            g["mr"] = pd.to_numeric(g["model_rank"], errors="coerce")
            g = g.sort_values("mr", na_position="last")
            sirali = [(r["mr"], int(r["no"])) for _, r in g.iterrows() if pd.notna(r.get("no"))]
            H.append(f"<span class=mini><b>kosu {kosu_no}</b> &middot; <b>YARIS ANI</b> "
                     f"siralamasi (postaya 5 dk kala): </span>"
                     + _sira_etiketleri(sirali, secset, kzno))

    return ("<div style='line-height:1.9'>" + "<br>".join(H) + "</div>")


def _kumulatif_blok(kupolar):
    """K69: GUNE gore kar/zarar + ISLEYEN BAKIYE (kullanici: 'tum kar zarar tablosunu gormem
    onemli'). Sadece SONUCLANMIS kuponlar sayilir; acik kuponlar bakiyeyi kirletmez."""
    bitmis = [k for k in kupolar if k["bitti"]]
    if not bitmis:
        return []
    gun = {}
    for k in bitmis:
        g = gun.setdefault(str(k["tarih"]), {"bedel": 0.0, "odul": 0.0, "kupon": 0, "tam": 0})
        g["bedel"] += k["bedel"]; g["odul"] += k["odul"]
        g["kupon"] += 1; g["tam"] += (k["kademe"] == 6)
    H = ["<h3>Gun gun kar/zarar ve isleyen bakiye</h3><div class=kart>",
         "<div style='overflow-x:auto'><table><tr><th class=l>tarih</th><th>kupon</th>"
         "<th>6/6</th><th>bedel</th><th>odul</th><th>gun neti</th>"
         "<th>ISLEYEN BAKIYE</th></tr>"]
    kum = 0.0
    for t in sorted(gun):
        g = gun[t]
        net = g["odul"] - g["bedel"]
        kum += net
        tr = pd.Timestamp(t).strftime("%d.%m.%Y")
        H.append(f"<tr><td class=l>{tr}</td><td>{g['kupon']}</td>"
                 f"<td>{g['tam'] or '&mdash;'}</td><td>{ro.para(g['bedel'])}</td>"
                 f"<td>{ro.para(g['odul'])}</td>"
                 f"<td class='{'poz' if net >= 0 else 'neg'}'>{ro.para(net, isaret=True)}</td>"
                 f"<td class='{'poz' if kum >= 0 else 'neg'}'><b>{ro.para(kum, isaret=True)}</b>"
                 f"</td></tr>")
    H.append("</table></div></div>")
    return H


def _ganyan_ozet():
    """paper_kupon.csv (ganyan kagit testi) toplami -- SALT-OKUNUR. Yoksa None."""
    p = KOK / "veri" / "paper_kupon.csv"
    if not p.exists():
        return None
    try:
        b = pd.read_csv(p, low_memory=False)
        s = b[b["durum"].isin(["kazandi", "kaybetti"])]     # iptal = iade
        if s.empty:
            return None
        bedel = float(pd.to_numeric(s["miktar"], errors="coerce").sum())
        odul = float(pd.to_numeric(s["getiri"], errors="coerce").sum())
        return {"kupon": len(s), "bedel": bedel, "odul": odul, "net": odul - bedel}
    except Exception:
        return None


def _birlesik_blok(kupolar):
    """K69: ALTILI + GANYAN tek tabloda -- 'tum kar zarar tablosu' tek bakista."""
    bitmis = [k for k in kupolar if k["bitti"]]
    a_bedel = sum(k["bedel"] for k in bitmis)
    a_odul = sum(k["odul"] for k in bitmis)
    gy = _ganyan_ozet()
    H = ["<div class=toplam><b>TUM KAGIT SICILI (Altili + ganyan birlikte)</b><br>",
         "<table style='margin-top:6px'><tr><th class=l>bahis</th><th>kupon</th>"
         "<th>bedel</th><th>odul</th><th>net</th><th>ROI</th></tr>"]

    def satir(ad, n, bedel, odul):
        net = odul - bedel
        cls = "poz" if net >= 0 else "neg"
        roi = f"%{100*net/bedel:+.1f}" if bedel else "-"
        return (f"<tr><td class=l><b>{ad}</b></td><td>{n}</td><td>{ro.para(bedel)}</td>"
                f"<td>{ro.para(odul)}</td><td class={cls}><b>{ro.para(net, isaret=True)}</b></td>"
                f"<td class={cls}>{roi}</td></tr>")

    H.append(satir("ALTILI", len(bitmis), a_bedel, a_odul))
    t_bedel, t_odul = a_bedel, a_odul
    if gy:
        H.append(satir("GANYAN (paper)", gy["kupon"], gy["bedel"], gy["odul"]))
        t_bedel += gy["bedel"]; t_odul += gy["odul"]
    else:
        H.append("<tr><td class=l>GANYAN (paper)</td><td colspan=5 class=l>"
                 "<span class=mini>paper_kupon.csv okunamadi</span></td></tr>")
    H.append("</table>")
    tnet = t_odul - t_bedel
    cls = "poz" if tnet >= 0 else "neg"
    H.append("<hr style='border:none;border-top:1px solid #ddd;margin:8px 0'>"
             f"<b>GENEL TOPLAM (her sey)</b> &nbsp; bedel {ro.para(t_bedel)} &nbsp; "
             f"odul {ro.para(t_odul)} &nbsp; net "
             f"<span class='{cls} buyuk'>{ro.para(tnet, isaret=True)}</span>"
             + (f" &nbsp;<span class=k>(ROI %{100*tnet/t_bedel:+.1f})</span>" if t_bedel else ""))
    H.append("<div class=mini style='margin-top:6px'>Kagit (paper) sicilidir &mdash; "
             "gercek para yatirilmiyor. Altili tarafi -EV gozlem akislari icerir (K62/K65/K67/K68).</div>")
    H.append("</div>")
    return H


def _tarayicida_ac(p):
    """K161: sayfa CHROME'da acilsin (kullanici istegi). Chrome bulunamazsa varsayilan
    tarayiciya duser; her iki dal da try ile korunur -- tarayici acilmamasi rapor uretimini
    ASLA bozmaz (dosya zaten diske yazilmis olur)."""
    import os
    import webbrowser
    for kok in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"),
                os.environ.get("LOCALAPPDATA")):
        if not kok:
            continue
        exe = Path(kok) / "Google" / "Chrome" / "Application" / "chrome.exe"
        if exe.exists():
            try:
                webbrowser.get(f'"{exe}" %s').open(p.as_uri())
                return
            except Exception:                        # noqa: BLE001 -- varsayilana dus
                break
    try:
        webbrowser.open(p.as_uri())
    except Exception:                                # noqa: BLE001
        pass


def html_yaz(df=None, ac=False):
    """K55: secimlerimiz + SISTEM SIRASI, kazanan at + sistem/kamu sirasi + ganyan orani,
    kupon bedeli + odul, altta TOPLAM. Zenginlestirme defter.csv'den (salt-okunur);
    altili_kupon.csv DEGISMEZ (sistemin mevcut hali bozulmaz)."""
    if df is None:
        df = _oku()
    for c in ["seq", "ayak", "kosu_no", "race_kod", "banker", "nat", "kazanan", "tuttu"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    # K119: ust bilgi blogu KALDIRILDI (kullanici istegi 24 Agu). Icerdigi bilgilerin tamami
    # KARARLAR.md'de duruyor (K48/K53 kagit, K52 backtest, K78 tur listesi, K97 iki cetvel);
    # sayfada her gun tekrar okunmasi gereken bir sey degildi ve tabloyu asagi itiyordu.
    H = ["<meta charset='utf-8'><title>Altili Takip</title>", ro.ORTAK_CSS,
         "<h2>ALTILI GANYAN &mdash; kupon takibi</h2>",
         # K161: AKTIF turlerin tamami (sabit-3 dahil) BU sayfada; emekli turler burada
         # sutun tutmuyor (tablo okunamaz hale geliyordu), sicilleri altili_emekli.html'de.
         f"<div class=mini style='margin:-8px 0 14px'>guncelleme "
         f"{datetime.now():%d.%m.%Y %H:%M} &nbsp;&middot;&nbsp; "
         f"<a href='altili_emekli.html'>Emekli turler (arsiv)</a></div>"]

    if df.empty:
        H.append("<p>Henuz kupon yok.</p>")
        HTMLA.parent.mkdir(parents=True, exist_ok=True)
        HTMLA.write_text("\n".join(H), encoding="utf-8")
        return HTMLA

    kupolar = []
    for (tarih, pist, seq, cfg), g in df.groupby(["tarih", "pist", "seq", "config"]):
        kupolar.append({"tarih": tarih, "pist": pist, "seq": int(seq), "cfg": cfg,
                        **_kupon_ozet(g, tarih, pist, seq, cfg)})

    # K119: GOSTERIM SIRASI (kullanici istegi) -- aktifler once, ACGOZLU_V2 ACGOZLU900_15'in
    # hemen ardinda; EMEKLILER en sonda. KONFIG'in kendi sirasi DEGISMEZ (kupon kurma sirasi,
    # referans config secimi ve gecmis sicil ona bagli) -- bu yalnizca RAPOR sirasidir.
    # K161: EMEKLILER bu sayfada ARTIK SUTUN TUTMAZ (her emekli tur bir sutun daha demekti,
    # tablo okunamaz hale geliyordu). Sicilleri SILINMEDI: raporlar/altili_emekli.html'de
    # tam detayiyla duruyor ve asagidaki GENEL TOPLAM onlari da iceriyor (K100 kurali:
    # config silinmez, emekli edilir -- kayit surekliligi bozulmaz).
    SIRA = [c for c in _gosterim_sirasi() if KONFIG[c].get("aktif", True)]
    EMEKLI_SIRA = [c for c in _gosterim_sirasi() if not KONFIG[c].get("aktif", True)]

    def toplam_blok(baslik):
        H2 = ["<div class=toplam>", f"<b>{baslik}</b><br>"]
        gen_bedel = gen_odul = 0.0
        for cfg in SIRA:
            kk = [k for k in kupolar if k["cfg"] == cfg and k["bitti"]]
            bedel = sum(k["bedel"] for k in kk)
            odul = sum(k["odul"] for k in kk)
            gen_bedel += bedel
            gen_odul += odul
            net = odul - bedel
            tam = sum(1 for k in kk if k["kademe"] == 6)
            cls = "poz" if net >= 0 else "neg"
            # K100: emekli config'ler burada KALIR (sicil ve genel toplam bozulmasin), etiketlenir
            em = "" if KONFIG[cfg].get("aktif", True) else \
                 " <span class=mini style='color:#92400e'>[EMEKLI]</span>"
            # K119: "tek bilet" DIKKAT uyarisi kaldirildi (kullanici istegi): yanindaki
            # "(N kupon, M tam isabet)" sayaci ayni bilgiyi zaten veriyor -- M kucukse net TL
            # zaten tek-iki olaydan gelmis demektir. Uyarinin gerekcesi (K106) KARARLAR'da durur.
            H2.append(f"<div style='margin:6px 0'><b>{cfg.upper()}</b>{em} "
                      f"<span class=k>({len(kk)} kupon, {tam} tam isabet)</span> &nbsp; "
                      f"bedel <b>{ro.para(bedel)}</b> &nbsp; odul <b>{ro.para(odul)}</b> &nbsp; "
                      f"net <span class='{cls}'><b>{ro.para(net, isaret=True)}</b></span></div>")
        # K161: emekliler TEK SATIRDA ozetlenir, detay ayri sayfada. Genel toplama DAHIL --
        # sicil kisalmaz, yalnizca sutunlari kalkar.
        if EMEKLI_SIRA:
            ek = [k for k in kupolar if k["cfg"] in EMEKLI_SIRA and k["bitti"]]
            e_bedel = sum(k["bedel"] for k in ek)
            e_odul = sum(k["odul"] for k in ek)
            gen_bedel += e_bedel
            gen_odul += e_odul
            e_net = e_odul - e_bedel
            e_tam = sum(1 for k in ek if k["kademe"] == 6)
            cls = "poz" if e_net >= 0 else "neg"
            H2.append(f"<div style='margin:6px 0'><b>EMEKLILER</b> "
                      f"<span class=mini style='color:#92400e'>[{len(EMEKLI_SIRA)} tur: "
                      f"{', '.join(c.upper() for c in EMEKLI_SIRA)}]</span> "
                      f"<span class=k>({len(ek)} kupon, {e_tam} tam isabet)</span> &nbsp; "
                      f"bedel <b>{ro.para(e_bedel)}</b> &nbsp; odul <b>{ro.para(e_odul)}</b> &nbsp; "
                      f"net <span class='{cls}'><b>{ro.para(e_net, isaret=True)}</b></span> &nbsp; "
                      f"<a href='altili_emekli.html'>ayri sayfada</a></div>")
        gnet = gen_odul - gen_bedel
        cls = "poz" if gnet >= 0 else "neg"
        H2.append("<hr style='border:none;border-top:1px solid #ddd;margin:8px 0'>"
                  f"<b>GENEL TOPLAM</b> &nbsp; bedel {ro.para(gen_bedel)} &nbsp; "
                  f"odul {ro.para(gen_odul)} &nbsp; net "
                  f"<span class='{cls} buyuk'>{ro.para(gnet, isaret=True)}</span>")
        # K119: "PORTFOY TAVSIYESI DEGILDIR" notu kaldirildi (kullanici istegi). Gerekce
        # K106'da duruyor; sayfada her gun tekrarlanmasi gerekmiyor.
        H2.append("</div>")
        return H2

    H += toplam_blok("TOPLAM DURUM")

    # K119: gun-gun kar/zarar + isleyen bakiye SAYFANIN EN ALTINA tasindi (kullanici istegi);
    # kuponlarin ustunu tikiyordu. _birlesik_blok yerinde kaldi (ozet nitelikte).
    H += _birlesik_blok(kupolar)

    # ---- K69: her Altili TEK tablo, kupon turleri YAN YANA ----
    gruplar = sorted({(k["tarih"], k["pist"], k["seq"]) for k in kupolar}, reverse=True)
    H.append("<h3>Kuponlar (yeni tarih ustte) &mdash; kupon turleri yan yana</h3>")
    for tarih, pist, seq in gruplar:
        kk = {k["cfg"]: k for k in kupolar if (k["tarih"], k["pist"], k["seq"]) == (tarih, pist, seq)}
        cfgler = [c for c in SIRA if c in kk]      # K119: rapor sirasi
        if not cfgler:
            continue
        ref = kk[cfgler[0]]["g"].sort_values("ayak")
        tarih_tr = pd.Timestamp(str(tarih)).strftime("%d.%m.%Y")
        t_bedel = sum(kk[c]["bedel"] for c in cfgler)
        t_odul = sum(kk[c]["odul"] for c in cfgler)
        tn = t_odul - t_bedel
        H.append("<div class=kart>")
        H.append(f"<div class=baslik>{tarih_tr} &nbsp;|&nbsp; <b>{pist}</b> &nbsp;|&nbsp; "
                 f"{seq}. ALTILI<br><span class=k>{len(cfgler)} kupon turu &nbsp;&middot;&nbsp; "
                 f"toplam bedel <b>{ro.para(t_bedel)}</b> &nbsp;&rarr;&nbsp; odul "
                 f"<b>{ro.para(t_odul)}</b> &nbsp;&rarr;&nbsp; net "
                 f"<span class='{'poz' if tn >= 0 else 'neg'}'><b>{ro.para(tn, isaret=True)}</b>"
                 f"</span><br>{_resmi_satir([kk[c] for c in cfgler])}</span></div>")
        # K97: sistem sirasi artik IKI kolonlu okunur -> K=kupon ani, Y=yaris ani
        # K99: bot1 sutunlarinda ayrica B = bot1'in KENDI sirasi (secimi yapan cetvel)
        H.append("<div class=k style='margin:6px 0 10px'>Hucre etiketleri: "
                 "<b>K</b> = kupon anindaki harman sirasi &nbsp;&middot;&nbsp; "
                 "<b>Y</b> = yaris anindaki harman sirasi &nbsp;&middot;&nbsp; "
                 "<b>B</b> = <i>bot1'in kendi sirasi</i> (yalniz bot1 sutununda; "
                 "secimi yapan cetvel odur, K degil) &nbsp;&middot;&nbsp; "
                 "<b>P</b> = <i>kamu (piyasa) sirasi</i>, kupon aninda "
                 "<span style='color:#6d28d9'><b>mor</b></span> = sistem kamudan 3+ sira ayri "
                 "&nbsp;&middot;&nbsp; <span style='color:#b45309'><b>turuncu</b></span> = "
                 "kupon ani ile yaris ani 3+ sira kaymis</div>")
        H.append("<div style='overflow-x:auto'><table>")
        H.append("<tr><th>ayak</th><th class=l>KAZANAN AT</th>"
                 "<th>kazananin sirasi<br><span class=mini>kupon ani &rarr; yaris ani"
                 "</span></th>"
                 "<th>ganyan<br>orani</th>"
                 + "".join(
                     f"<th class=l>{c.upper()}"
                     + ("" if KONFIG[c].get("aktif", True)
                        else "<br><span class=mini style='color:#92400e'>EMEKLI</span>")
                     + f"<br><span class=mini>{KONFIG[c]['aile']}</span></th>"
                     for c in cfgler) + "</tr>")
        for _, r in ref.iterrows():
            ai = int(r["ayak"])
            rk = int(r["race_kod"]) if pd.notna(r["race_kod"]) else None
            kz = ro.kazanan_bilgi(rk) if rk else None
            if kz:
                kz_html = f"<b>{kz['no']}</b> {str(kz['ad'])[:20]}"
                kz_oran = ro.oran_str(kz["oran"])
                kzno = _as_int(kz["no"])
                y_sira = ro.sira_str(kz["sis"])
                y_kamu = ro.sira_str(kz["kamu"])      # K119: kamu da iki anli gosterilir
            elif pd.notna(r["kazanan"]):
                # K97: defter kaydi VAR ama gun sonu 'sonucla' gecisi henuz yapilmadi
                # (defter.sonucla gunde bir kez, son postadan 40 dk sonra calisir - takip.py).
                # Eski metin "defter kaydi yok" diyordu; yaniltiyordu.
                kz_html = (f"<b>{int(r['kazanan'])}</b> "
                           f"<span class=mini>(sistem sirasi gun sonu islenecek)</span>")
                kz_oran = "-"
                kzno = int(r["kazanan"])
                y_sira = y_kamu = "-"
            else:
                kz_html, kz_oran, kzno = "<span class=bek>bekleniyor</span>", "-", None
                y_sira = y_kamu = "-"
            # K119: SIMETRIK GOSTERIM. Eskiden sistem iki anli (K->Y) ama kamu TEK sayiydi
            # ("kamu 3.") ve hangi ana ait oldugu yazmiyordu -> kullanici 24 Agu'da tam bunu
            # sordu. Artik ikisi de "kupon ani -> yaris ani".
            #   sistem K = kupon_ani_bilgi.sis   · Y = kazanan_bilgi.sis   (defter, posta-5dk)
            #   kamu   K = kupon_ani_bilgi.kamu  · Y = kazanan_bilgi.kamu  (defter kamu_sira)
            if kzno is not None:
                _ka = ro.kupon_ani_bilgi(tarih, pist, seq, ai, kzno)
                k_sira, p_sira = ro.sira_str(_ka["sis"]), ro.sira_str(_ka["kamu"])
                kz_sk = (f"<span class=mini>sistem</span> <b>{k_sira}</b> &rarr; {y_sira}<br>"
                         f"<span class=mini>kamu</span> &nbsp;&nbsp;<b>{p_sira}</b> &rarr; {y_kamu}")
            else:
                kz_sk = "-"
            H.append(f"<tr><td><b>{ai}</b><br><span class=mini>kosu {int(r['kosu_no'])}</span></td>"
                     f"<td class=l>{kz_html}</td><td>{kz_sk}</td><td>{kz_oran}</td>")
            tum_sec = set()
            for c in cfgler:
                gc = kk[c]["g"]
                sr = gc[gc["ayak"] == ai]
                if sr.empty:
                    H.append("<td class=l><span class=mini>-</span></td>")
                    continue
                sr = sr.iloc[0]
                secimler = [int(x) for x in str(sr["secim"]).split(",") if x != ""]
                tum_sec |= set(secimler)
                # K99: config KENDI cetveliyle secim yapar. bot1 tabanli config'lerde
                # yalniz K (harman) gostermek YANILTIYORDU: bot1 sutununda "K1 K2 K3 K4 K8"
                # gorunup 5. atlanmis gibi duruyor, oysa bot1 KENDI ilk 5'ini kesintisiz
                # almis (o "K8" bot1'in 3. atidir). Bot1 config'lerinde B<sira> once yazilir.
                # (2026-08-09 vakasi: IZMIR 5. ayak, kazanan ROSILDA harman 5. / bot1 6. ->
                #  bot1 kesimin bir altinda kaldigi icin almadi; hata degil ayrisma.)
                bot1_cfg = KONFIG.get(c, {}).get("puan") == "bot1"
                hucre = []
                for no in secimler:
                    # K97: K = kupon anindaki sistem sirasi (KARAR bu vektorle verildi)
                    #      Y = yaris anindaki sistem sirasi (defter, posta-5dk)
                    # K103: P = KAMU (piyasa) sirasi, kupon aninda. K97'de bu sutun
                    # YANLISLIKLA DUSMUSTU: eskiden hucre "sis/kamu" basiyordu, K97 kamu'yu
                    # kaldirip yerine kupon-ani sistemini koydu (eklemek yerine DEGISTIRDI).
                    # Kamu sirasi bu projenin merkezinde: sistemin kalabalikla ayni mi ayri mi
                    # dustugu ondan okunur (K67 bot1'in tum gerekcesi, K68 ayrisma, K98-h tavan).
                    bi = ro.at_bilgi(rk, no) if rk else {}
                    # K105: her config KENDI kurulma anindaki fotografla etiketlenir
                    ka = ro.kupon_ani_bilgi(tarih, pist, seq, ai, no,
                                            dk_grup=KONFIG.get(c, {}).get("dk", 30))
                    ks, ys = ro.sira_str(ka.get("sis")), ro.sira_str(bi.get("sis"))
                    ps = ro.sira_str(ka.get("kamu"))
                    # sistem kamudan 3+ sira AYRI ise isaretle: ayrisma orada
                    ayri = (pd.notna(ka.get("sis")) and pd.notna(ka.get("kamu"))
                            and abs(float(ka["sis"]) - float(ka["kamu"])) >= 3)
                    pstl = " style='color:#6d28d9;font-weight:bold'" if ayri else ""
                    # ikisi 3+ sira ayrildiysa dikkat cek: o ayakta piyasa ciddi kaymis
                    kayar = (pd.notna(ka.get("sis")) and pd.notna(bi.get("sis"))
                             and abs(float(ka["sis"]) - float(bi["sis"])) >= 3)
                    stl = " style='color:#b45309;font-weight:bold'" if kayar else ""
                    et = (f"<b style='color:#137333'>{no}</b>" if no == kzno else f"{no}")
                    if bot1_cfg:
                        bs = ro.sira_str(ka.get("bot1_sira"))
                        # B = SECIMI YAPAN cetvel; K/Y karsilastirma icin
                        hucre.append(f"{et} <span class=mini><b>B{bs}</b></span>"
                                     f" <span class=mini{stl}>K{ks} Y{ys}</span>"
                                     f" <span class=mini{pstl}>P{ps}</span>")
                    else:
                        hucre.append(f"{et} <span class=mini{stl}>K{ks} Y{ys}</span>"
                                     f" <span class=mini{pstl}>P{ps}</span>")
                bk = " <span class=mini>[banker]</span>" if int(sr["banker"]) == 1 else ""
                tuttu = kzno is not None and kzno in secimler
                stil = " style='background:#e8f7ec'" if tuttu else ""
                H.append(f"<td class=l{stil}>" + "<br>".join(hucre) + bk + "</td>")
            H.append("</tr>")
            # o kosunun TUM siralamasi (K58) -- tum turler icin ORTAK.
            # K97: artik IKI satir (kupon ani / yaris ani) ve her ikisi de KOSU NO ile baslar;
            # bu satirin ustteki ayaga mi alttakine mi ait oldugu belirsizligi boylece biter.
            # K161: bu Altili'da hangi kupon-kurma anlari varsa (30 ve/veya 15 dk) her biri
            # icin ayri satir; BOT1 CETVELI yalniz o anda bot1 config'i olan grupta basilir.
            dk_bot1 = {}
            for c in cfgler:
                d = KONFIG[c].get("dk", 30)
                dk_bot1.setdefault(d, None)
                if KONFIG[c].get("puan") == "bot1" and not dk_bot1[d]:
                    dk_bot1[d] = c
            H.append(f"<tr><td></td><td colspan={3+len(cfgler)} class=l "
                     "style='background:#f7f9fc;border-top:none'>"
                     f"{_siralama_html(tarih, pist, seq, ai, int(r['kosu_no']), rk, tum_sec, kzno, dk_bot1)}"
                     "</td></tr>")

        def ozet_satir(baslik, fn):
            return (f"<tr><td colspan=4 class=l><b>{baslik}</b></td>"
                    + "".join(f"<td class=l>{fn(kk[c])}</td>" for c in cfgler) + "</tr>")
        H.append(ozet_satir("kombinasyon", lambda k: f"{k['kombo']}"))
        H.append(ozet_satir("kagit bedel", lambda k: ro.para(k["bedel"])))
        H.append(ozet_satir("durum", lambda k: (
            "<span class='rozet rb'>devam</span>" if not k["bitti"] else
            "<span class='rozet r6'>6/6 TUTTU</span>" if k["kademe"] == 6 else
            f"<span class='rozet r{k['kademe']}'>son {k['kademe']} ayak</span>" if k["kademe"] else
            "<span class='rozet r0'>isabetsiz</span>")))
        H.append(ozet_satir("odul", lambda k: ro.para(k["odul"]) if k["odul"] else "&mdash;"))
        H.append(ozet_satir("net", lambda k:
                            f"<span class='{'poz' if k['net'] >= 0 else 'neg'}'>"
                            f"<b>{ro.para(k['net'], isaret=True)}</b></span>"))
        H.append("</table></div></div>")

    H += toplam_blok("TOPLAM DURUM (liste sonu)")
    H += _kumulatif_blok(kupolar)          # K119: gun-gun kar/zarar EN ALT

    HTMLA.parent.mkdir(parents=True, exist_ok=True)
    HTMLA.write_text("\n".join(H), encoding="utf-8")
    if ac:
        _tarayicida_ac(HTMLA)
    return HTMLA


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pist")
    ap.add_argument("--tarih", default=date.today().isoformat())
    ap.add_argument("--sonucla", action="store_true")
    ap.add_argument("--duzelt", action="store_true", help="K64: basabas geriye duzeltme (yeniden sonucla)")
    ap.add_argument("--html", action="store_true")
    args = ap.parse_args()

    if args.duzelt:
        yeniden_sonucla()
    elif args.sonucla:
        sonucla_altili()
    elif args.html:
        p = html_yaz(ac=True)
        print(f"HTML: {p}")
    elif args.pist:
        ymd = datetime.strptime(args.tarih, "%Y-%m-%d").strftime("%Y%m%d")
        n = kupon_hazirla(args.pist.strip().upper(), ymd, args.tarih)
        if n:
            html_yaz()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
