# -*- coding: utf-8 -*-
"""
kupon_altili.py — v2 Modül 3: K162 Eküri Tekilleştirme + A/B/C Derece + 4 Kol.
Kollar:
  - rasyonel_900        : 900 kombo (~1.125 TL)
  - rasyonel_1800       : 1.800 kombo (~2.250 TL) bagimsiz acgozlu
  - rasyonel_1800_taban : 900'un atlarini taban alip 1.800 komboya tamamlayan kapsayici kol
  - zengin_900          : Kamudan sifir sizintili saf ZenginBot1 900 kombo (~1.125 TL)
"""
import numpy as np

A_ESIK = 2   # Sinif A icin gereken sahte-favori ayak sayisi (devir varsa zaten A)
KOL_SIRASI = ("rasyonel_900", "rasyonel_1800", "rasyonel_1800_taban", "zengin_900")


def ekuri_gruplari_df(g):
    """Ayak DataFrame'inden ekuri gruplarini ([{no, no}, ...]) cikarir."""
    if "ekuri" not in g.columns:
        return []
    grp = {}
    for _, r in g.iterrows():
        e = str(r.get("ekuri") or "").strip()
        if e and e.lower() not in ("false", "0", "none", "nan"):
            try:
                no = int(r["no"])
                grp.setdefault(e, set()).add(no)
            except (ValueError, TypeError):
                continue
    return [v for v in grp.values() if len(v) >= 2]


def _ekuri_temizle_ayak(ayak_kayitlari, ek_grp, puan_idx=1):
    """
    ayak_kayitlari: [(no, p_v2, agf_p, zengin_bot1), ...]
    Ayni ekuriden yalniz en yuksek secili puana (1=p_v2, 3=zengin_bot1) sahip olan kalir.
    """
    if not ek_grp:
        return ayak_kayitlari
    p_map = {x[0]: x[puan_idx] for x in ayak_kayitlari}
    cikar = set()
    for gr in ek_grp:
        mevcut = [n for n in gr if n in p_map]
        if len(mevcut) >= 2:
            tut = max(mevcut, key=lambda n: p_map[n])
            for n in mevcut:
                if n != tut:
                    cikar.add(n)
    return [x for x in ayak_kayitlari if x[0] not in cikar]


def acgozlu_dagit(puan_listeleri, max_kombo, baslangic_k=None):
    """
    puan_listeleri: 6 ayak icin [(no, puan), ...]
    Log-uzayinda sirt cantasi dagitimi (isabet-maksimize).
    baslangic_k verilirse o ayak sayilarindan baslayip max_kombo'ya kadar buyutur.
    """
    sir = [sorted(lst, key=lambda x: -x[1]) for lst in puan_listeleri]
    if baslangic_k is None:
        k = [1] * 6
    else:
        k = [min(max(1, int(baslangic_k[i])), max(1, len(sir[i]))) for i in range(6)]
    while True:
        cur = 1
        for x in k:
            cur *= x
        best_i, best_r = None, -1.0
        for i in range(6):
            if k[i] >= len(sir[i]):
                continue
            if (cur // k[i]) * (k[i] + 1) > max_kombo:
                continue
            p_next = max(sir[i][k[i]][1], 1e-12)
            P_i = max(sum(x[1] for x in sir[i][:k[i]]), 1e-12)
            gain = np.log(1.0 + p_next / P_i)
            cost = np.log((k[i] + 1) / k[i])
            r = gain / cost
            if r > best_r:
                best_r, best_i = r, i
        if best_i is None:
            break
        k[best_i] += 1
    return [sorted([no for no, _ in sir[i][:k[i]]]) for i in range(6)]


def bulten_derecelendir(ayak_listeleri, devir_tl=0.0):
    """
    ayak_listeleri: 6 ayak icin ekurisi temizlenmis [(no, p_v2, agf_p, zengin_bot1), ...]
    Doner: (sinif: 'A'|'B'|'C', sahte_fav_ayaklar: [(ayak_idx, fav_no, fark), ...])
    """
    sahte_fav = []
    saglam_fav = 0
    for i, ad in enumerate(ayak_listeleri):
        if not ad:
            continue
        by_agf = max(ad, key=lambda x: x[2])
        fav_no, fav_p, fav_agf, fav_zb = by_agf
        fark = fav_agf - fav_zb
        if fav_agf >= 0.30 and fark >= 0.10:
            sahte_fav.append((i, fav_no, fark))
        elif fav_agf >= 0.35 and fav_p >= 0.32:
            saglam_fav += 1

    sahte_fav.sort(key=lambda x: -x[2])
    if devir_tl > 0 or len(sahte_fav) >= A_ESIK:
        sinif = "A"
    elif len(sahte_fav) == 0 and saglam_fav >= 2:
        sinif = "C"
    else:
        sinif = "B"
    return sinif, sahte_fav


def kuponlari_kur(ayak_ham_listeleri, ekuri_listeleri, birim_tl, devir_tl=0.0):
    """
    ayak_ham_listeleri: 6 ayak icin [(no, p_v2, agf_p, zengin_bot1), ...]
    Doner: (sinif, sahte_fav, kuponlar)
      kuponlar: list of dict(kol, parca, secimler=[list_of_no x 6], kombo, bedel_tl)
    """
    temiz = [_ekuri_temizle_ayak(ad, ekuri_listeleri[i]) for i, ad in enumerate(ayak_ham_listeleri)]
    sinif, sahte_fav = bulten_derecelendir(temiz, devir_tl=devir_tl)
    puan_v2 = [[(n, p) for n, p, _, _ in ad] for ad in temiz]

    cikti = []

    # 1) rasyonel_900: 900 kombo (~1.125 TL)
    sec_9 = acgozlu_dagit(puan_v2, 900)
    kom_9 = int(np.prod([len(s) for s in sec_9]))
    cikti.append({
        "kol": "rasyonel_900", "parca": 1, "secimler": sec_9,
        "kombo": kom_9, "bedel_tl": round(kom_9 * birim_tl, 2),
    })

    # 2) rasyonel_1800: 1.800 kombo (~2.250 TL)
    sec_18 = acgozlu_dagit(puan_v2, 1800)
    kom_18 = int(np.prod([len(s) for s in sec_18]))
    cikti.append({
        "kol": "rasyonel_1800", "parca": 1, "secimler": sec_18,
        "kombo": kom_18, "bedel_tl": round(kom_18 * birim_tl, 2),
    })

    # 3) rasyonel_1800_taban: 900'un atlarini taban alip 1.800 komboya tamamlar (1800_taban >= 900)
    sec_18t = acgozlu_dagit(puan_v2, 1800, baslangic_k=[len(s) for s in sec_9])
    kom_18t = int(np.prod([len(s) for s in sec_18t]))
    cikti.append({
        "kol": "rasyonel_1800_taban", "parca": 1, "secimler": sec_18t,
        "kombo": kom_18t, "bedel_tl": round(kom_18t * birim_tl, 2),
    })

    # 4) zengin_900: Kamudan sifir sizintili saf ZenginBot1 900 kombo (~1.125 TL)
    temiz_zb = [_ekuri_temizle_ayak(ad, ekuri_listeleri[i], puan_idx=3) for i, ad in enumerate(ayak_ham_listeleri)]
    puan_zb = [[(x[0], x[3]) for x in ad] for ad in temiz_zb]
    sec_zb9 = acgozlu_dagit(puan_zb, 900)
    kom_zb9 = int(np.prod([len(s) for s in sec_zb9]))
    cikti.append({
        "kol": "zengin_900", "parca": 1, "secimler": sec_zb9,
        "kombo": kom_zb9, "bedel_tl": round(kom_zb9 * birim_tl, 2),
    })

    return sinif, sahte_fav, cikti
