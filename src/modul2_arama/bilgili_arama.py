import math
import time
from src.veri_yapilari import AramaSonucu


# ===============================================================================
# 1. BÖLÜM: SEZGİSEL MESAFE HESABI - h(n)
# Amaç: Bulunduğumuz odadan hedef birime kuş uçuşu veya koridor mantığıyla
# tahmini ne kadar yol kaldığını hesaplamak.
# ==============================================================================
def sezgisel_hesapla(graf, dugum, hedef, yontem="manhattan"):
    # Eger haritada (graf.koordinatlar) bu yerin koordinati yoksa program
    # hata verip durmasin diye direkt 0.0 donduruyorum.
    if dugum not in graf.koordinatlar or hedef not in graf.koordinatlar:
        return 0.0

    # Baslangic ve hedef noktanin haritadaki (x, y) konumlarini aliyorum
    x1, y1 = graf.koordinatlar[dugum]
    x2, y2 = graf.koordinatlar[hedef]

    # Manhattan yontemi: Yatay ve dikey adim farklarini topluyorum.
    # Hastane icinde capraz duvarlardan gecemeyecegimiz icin koridor mantigina uyar.
    if yontem == "manhattan":
        return float(abs(x1 - x2) + abs(y1 - y2))

    # Kus ucusu (SLD / Oklid) yontemi: Iki nokta arasindaki en kisa duz cizgi mesafesi.
    if yontem in ("sld", "oklid"):
        return float(math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2))

    # Farkli bir yontem ismi gonderilirse varsayilan olarak manhattan kullaniyorum.
    return float(abs(x1 - x2) + abs(y1 - y2))


# ==============================================================================
# 2. BOLUM: GREEDY BEST-FIRST SEARCH (AÇGÖZLÜ EN İYİ ÖNCELİKLİ ARAMA)
# Amac: Sadece hedefe tahmini yakınlığa h(n) bakarak hızlıca hedefe ulaşmak.
# Not: Yoldaki gerçek maliyeti umursamadığı için en ucuz yolu garanti etmez.
# ==============================================================================
def greedy_ara(graf, baslangic, hedef, yontem="manhattan"):
    # Algoritmanin ne kadar surede bittigini olcmek icin kronometreyi baslatiyorum
    baslangic_zamani = time.perf_counter()

    # open_listesi: Henuz incelemedigim, sirada bekleyen aday dugumler
    # closed_listesi: Daha once inceledigim, tekrar donmeyecegim dugumler
    open_listesi = [baslangic]
    closed_listesi = []

    # Hangi dugume nereden geldigimi tutuyorum ki hedefe varinca yolu geri cizebileyim
    onceki = {baslangic: None}
    genisletilen_dugum = 0
    hedefe_ulasildi = False

    while open_listesi:
        # Sirada bekleyenlerden hedefe tahmini uzakligi h(n) en kucuk olani seciyorum
        suanki = min(
            open_listesi,
            key=lambda d: sezgisel_hesapla(graf, d, hedef, yontem),
        )
        open_listesi.remove(suanki)

        # Daha once baktiysam atliyorum
        if suanki in closed_listesi:
            continue

        # Incelenenler listesine alip sayaci 1 artiriyorum
        closed_listesi.append(suanki)
        genisletilen_dugum += 1

        # Hedefe ulastiysam donguyu bitiriyorum
        if suanki == hedef:
            hedefe_ulasildi = True
            break

        # Su an bulundugum yerin komsularina bakiyorum
        for komsu, _ in graf.komsular.get(suanki, []):
            # Komsu ne incelenenlerde ne de bekleyenlerde varsa listeye ekliyorum
            if komsu not in closed_listesi and komsu not in open_listesi:
                onceki[komsu] = suanki
                open_listesi.append(komsu)

    # Hedefe ulastiysam 'onceki' sozlugunden hedeften baslangica gidip yolu cikariyorum
    yol = []
    if hedefe_ulasildi:
        adim = hedef
        while adim is not None:
            yol.append(adim)
            adim = onceki[adim]
        yol.reverse()

    # Greedy arama yaparken kenar maliyetlerine bakmamisti; simdi cikan yolun
    # gercek maliyetini kenar agirliklarini toplayarak hesapliyorum
    toplam_maliyet = 0.0
    for i in range(len(yol) - 1):
        u = yol[i]
        v = yol[i + 1]
        for komsu, maliyet in graf.komsular.get(u, []):
            if komsu == v:
                toplam_maliyet += maliyet
                break

    # Gecen sureyi milisaniye (ms) cinsinden hesapliyorum
    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000

    # Tum modullerin ortak kullandigi AramaSonucu formatinda cikti veriyorum
    return AramaSonucu(
        algoritma_adi="Greedy Best-First",
        yol=yol,
        toplam_maliyet=float(toplam_maliyet),
        genisletilen_dugum=genisletilen_dugum,
        sure_ms=sure_ms,
        open_listesi_son=open_listesi,
        closed_listesi_son=closed_listesi,
    )


# ==============================================================================
# 3. BOLUM: A* (A-STAR) ALGORİTMASI
# Amaç: Hem şimdiye kadar geldiğimiz gerçek maliyeti g(n) hem de hedefe kalan
# tahmini mesafeyi h(n) toplayıp f(n) = g(n) + h(n) ile en uygun yolu bulmak.
# ==============================================================================
def a_star_ara(graf, baslangic, hedef, yontem="manhattan"):
    baslangic_zamani = time.perf_counter()

    open_listesi = [baslangic]
    closed_listesi = []

    # g_maliyeti: Baslangictan o dugume kadar gercekte kac birim maliyetle geldik
    g_maliyeti = {baslangic: 0.0}
    onceki = {baslangic: None}
    genisletilen_dugum = 0
    hedefe_ulasildi = False

    while open_listesi:
        # A* farki burada: Sadece tahmine degil, g(n) + h(n) toplamina bakiyorum
        suanki = min(
            open_listesi,
            key=lambda d: g_maliyeti.get(d, float("inf"))
            + sezgisel_hesapla(graf, d, hedef, yontem),
        )
        open_listesi.remove(suanki)

        if suanki in closed_listesi:
            continue

        closed_listesi.append(suanki)
        genisletilen_dugum += 1

        if suanki == hedef:
            hedefe_ulasildi = True
            break

        # Komsulari gezerken kenar maliyetini de hesaba katiyorum
        for komsu, kenar_maliyeti in graf.komsular.get(suanki, []):
            if komsu in closed_listesi:
                continue

            # Su anki dugum uzerinden o komsuya gidersem yeni maliyet ne olur?
            yeni_g = g_maliyeti[suanki] + kenar_maliyeti

            # Eger bu komsuya ilk defa gidiyorsam veya daha ucuz bir yol bulduysam
            # maliyetini ve geldigim yeri guncelliyorum
            if yeni_g < g_maliyeti.get(komsu, float("inf")):
                g_maliyeti[komsu] = yeni_g
                onceki[komsu] = suanki
                if komsu not in open_listesi:
                    open_listesi.append(komsu)

    # Hedefe ulastiysam yolu tersten takip edip duzeltiyorum
    yol = []
    if hedefe_ulasildi:
        adim = hedef
        while adim is not None:
            yol.append(adim)
            adim = onceki[adim]
        yol.reverse()

    # Hedefe ulastiysam hesaplanan en iyi g maliyetini aliyorum
    toplam_maliyet = g_maliyeti[hedef] if hedefe_ulasildi else 0.0
    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000

    return AramaSonucu(
        algoritma_adi="A*",
        yol=yol,
        toplam_maliyet=float(toplam_maliyet),
        genisletilen_dugum=genisletilen_dugum,
        sure_ms=sure_ms,
        open_listesi_son=open_listesi,
        closed_listesi_son=closed_listesi,
    )
