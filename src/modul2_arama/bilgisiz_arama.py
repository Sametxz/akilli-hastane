# Modul 2: Bilgisiz Arama Algoritmalari (BFS, DFS, UCS)
# Sorumlu: Rol 3 (Bilgisiz Arama Algoritmalari Sorumlusu)

import time
import heapq
from collections import deque

from src.veri_yapilari import AramaSonucu


def yolu_olustur(nereden, hedef):
    # Hedeften baslayip "nereden geldik" kayitlarini takip ederek basa kadar gideriz,
    # sonra listeyi ters ceviririz.
    yol = []
    dugum = hedef
    while dugum is not None:
        yol.append(dugum)
        dugum = nereden[dugum]
    yol.reverse()
    return yol


def bfs_ara(graf, baslangic, hedef):
    # BFS: OPEN listesi kuyruk (FIFO), once giren once cikar.
    baslangic_zamani = time.perf_counter()

    open_listesi = deque([baslangic])
    closed_listesi = set()
    nereden = {baslangic: None}      # her dugume hangi dugumden geldik
    maliyetler = {baslangic: 0}      # baslangictan o dugume toplam maliyet
    genisletilen = 0

    while open_listesi:
        su_an = open_listesi.popleft()   # kuyrugun basindan al
        closed_listesi.add(su_an)
        genisletilen += 1

        if su_an == hedef:
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            return AramaSonucu(
                algoritma_adi="BFS",
                yol=yolu_olustur(nereden, hedef),
                toplam_maliyet=maliyetler[hedef],
                genisletilen_dugum=genisletilen,
                sure_ms=sure_ms,
                open_listesi_son=list(open_listesi),
                closed_listesi_son=list(closed_listesi),
            )

        for komsu, maliyet in graf.komsular[su_an]:
            # Daha once hic gorulmediyse OPEN'in sonuna ekle
            if komsu not in nereden:
                nereden[komsu] = su_an
                maliyetler[komsu] = maliyetler[su_an] + maliyet
                open_listesi.append(komsu)

    # Hedefe ulasilamadi
    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma_adi="BFS",
        yol=[],
        toplam_maliyet=0,
        genisletilen_dugum=genisletilen,
        sure_ms=sure_ms,
        open_listesi_son=[],
        closed_listesi_son=list(closed_listesi),
    )


def dfs_ara(graf, baslangic, hedef):
    # DFS: OPEN listesi yigin (LIFO), en son giren ilk cikar.
    baslangic_zamani = time.perf_counter()

    open_listesi = [baslangic]
    closed_listesi = set()
    nereden = {baslangic: None}
    maliyetler = {baslangic: 0}
    genisletilen = 0

    while open_listesi:
        su_an = open_listesi.pop()       # yiginin sonundan al

        # Ayni dugum yigina birden fazla kez girmis olabilir, zaten islendiyse atla
        if su_an in closed_listesi:
            continue

        closed_listesi.add(su_an)
        genisletilen += 1

        if su_an == hedef:
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            temiz_open = []
            for d in open_listesi:
                if d not in closed_listesi and d not in temiz_open:
                    temiz_open.append(d)
            return AramaSonucu(
                algoritma_adi="DFS",
                yol=yolu_olustur(nereden, hedef),
                toplam_maliyet=maliyetler[hedef],
                genisletilen_dugum=genisletilen,
                sure_ms=sure_ms,
                open_listesi_son=temiz_open,
                closed_listesi_son=list(closed_listesi),
            )

        for komsu, maliyet in graf.komsular[su_an]:
            if komsu not in closed_listesi:
                nereden[komsu] = su_an
                maliyetler[komsu] = maliyetler[su_an] + maliyet
                open_listesi.append(komsu)

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma_adi="DFS",
        yol=[],
        toplam_maliyet=0,
        genisletilen_dugum=genisletilen,
        sure_ms=sure_ms,
        open_listesi_son=[],
        closed_listesi_son=list(closed_listesi),
    )


def ucs_ara(graf, baslangic, hedef):
    # UCS: OPEN listesi oncelik kuyrugu, en dusuk toplam maliyetli dugum once cikar.
    baslangic_zamani = time.perf_counter()

    sayac = 0   # iki dugumun maliyeti esitse sirayi bozmamak icin kullanilir
    open_listesi = [(0, sayac, baslangic)]   # (toplam maliyet, sayac, dugum)
    closed_listesi = set()
    nereden = {baslangic: None}
    maliyetler = {baslangic: 0}
    genisletilen = 0

    while open_listesi:
        _, _, su_an = heapq.heappop(open_listesi)   # en ucuz dugumu al

        if su_an in closed_listesi:
            continue

        closed_listesi.add(su_an)
        genisletilen += 1

        # UCS'de hedef kuyruga girerken degil, kuyruktan cikarken test edilir.
        # Boylece bulunan yolun en ucuz olmasi garanti olur.
        if su_an == hedef:
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            temiz_open = []
            for _, _, dugum in open_listesi:
                if dugum not in closed_listesi and dugum not in temiz_open:
                    temiz_open.append(dugum)
            return AramaSonucu(
                algoritma_adi="UCS",
                yol=yolu_olustur(nereden, hedef),
                toplam_maliyet=maliyetler[hedef],
                genisletilen_dugum=genisletilen,
                sure_ms=sure_ms,
                open_listesi_son=temiz_open,
                closed_listesi_son=list(closed_listesi),
            )

        for komsu, maliyet in graf.komsular[su_an]:
            if komsu in closed_listesi:
                continue
            yeni_maliyet = maliyetler[su_an] + maliyet
            # Komsuya daha once ulasilmadiysa veya yeni yol daha ucuzsa guncelle
            if komsu not in maliyetler or yeni_maliyet < maliyetler[komsu]:
                maliyetler[komsu] = yeni_maliyet
                nereden[komsu] = su_an
                sayac += 1
                heapq.heappush(open_listesi, (yeni_maliyet, sayac, komsu))

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma_adi="UCS",
        yol=[],
        toplam_maliyet=0,
        genisletilen_dugum=genisletilen,
        sure_ms=sure_ms,
        open_listesi_son=[],
        closed_listesi_son=list(closed_listesi),
    )