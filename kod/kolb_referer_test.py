# -*- coding: utf-8 -*-
"""kolb_referer_test.py — K180 tani: galop sorgusu, istege "bu sorgu su sayfadan" (Referer) bilgisi
eklenince betige cevap veriyor mu? TEK istek; User-Agent ayni ve durust. Dosya kaydetmez."""
import re
import time
import urllib.error
import urllib.request
from datetime import datetime

U = ("https://www.tjk.org/TR/YarisSever/Query/Data/IdmanIstatistikleri?"
     "QueryParameter_IDMANTARIH=11.12.2026&Era=past&Sort=Id+Desc")
H = {"User-Agent": "Mozilla/5.0 (kolb_topla.py veri arsivleme; kisisel arastirma)",
     "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
     "Accept-Language": "tr-TR,tr;q=0.9",
     "Referer": "https://www.tjk.org/TR/YarisSever/Query/Page/IdmanIstatistikleri"}
t0 = time.time()
try:
    with urllib.request.urlopen(urllib.request.Request(U, headers=H), timeout=60) as r:
        h = r.read().decode("utf-8", "ignore")
        m = re.search(r"Toplam\s*([0-9.]+)\s*sonu", re.sub(r"<[^>]+>", " ", h))
        sonuc = (f"HTTP {r.status} · {len(h):,} karakter · site Toplam={m.group(1) if m else '-'} · "
                 f"ATADI hucresi={h.count('sorgu-IdmanIstatistikleri-ATADI')}")
except urllib.error.HTTPError as e:
    sonuc = f"HTTP {e.code}"
except Exception as e:                            # noqa: BLE001
    sonuc = f"{type(e).__name__}: {e}"
print(f"{datetime.now():%H:%M:%S}  {time.time() - t0:5.1f} sn  {sonuc}", flush=True)
