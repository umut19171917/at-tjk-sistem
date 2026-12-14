# -*- coding: utf-8 -*-
"""kolb_cdn_test.py — K180 sonrasi tani: komiser PDF sunucusu (medya-cdn.tjk.org) ve www.tjk.org ana
sayfasi betige cevap veriyor mu? 3 istek, aralarda 3 sn; kendini gizlemez (ayni durust User-Agent).
Dosya kaydetmez; sonucu ekrana yazar (bat dosyasi veri/kolb/tani.txt'ye yonlendirir)."""
import time
import urllib.error
import urllib.request
from datetime import datetime

HEADERS = {"User-Agent": "Mozilla/5.0 (kolb_topla.py veri arsivleme; kisisel arastirma)",
           "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
           "Accept-Language": "tr-TR,tr;q=0.9"}
ADRESLER = ["https://medya-cdn.tjk.org/raporftp/YarisBilgileri/2026/202612144.pdf",
            "https://medya-cdn.tjk.org/raporftp/YarisBilgileri/2026/202612131.pdf",
            "https://www.tjk.org/"]

for i, u in enumerate(ADRESLER):
    if i:
        time.sleep(3)
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=HEADERS), timeout=60) as r:
            veri = r.read()
            sonuc = f"HTTP {r.status} · {len(veri):,} bayt · PDF mi: {veri[:4] == b'%PDF'}"
    except urllib.error.HTTPError as e:
        sonuc = f"HTTP {e.code}"
    except Exception as e:                        # noqa: BLE001
        sonuc = f"{type(e).__name__}: {e}"
    print(f"{datetime.now():%H:%M:%S}  {time.time() - t0:5.1f} sn  {sonuc}  {u}", flush=True)
