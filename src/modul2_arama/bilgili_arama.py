import math
import time
from src.veri_yapilari import AramaSonucu


# ==============================================================================
# 1. BOLUM: SEZGISEL MESAFE HESABI - h(n)
# Amac: Bulundugumuz odadan hedef birime kus ucusu veya koridor mantigiyla
# tahmini ne kadar yol kaldigini hesaplamak.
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
# 2. BOLUM: GREEDY BEST-FIRST SEARCH (ACGOZLU EN IYI ONCELIKLI ARAMA)
# Amac: Sadece hedefe tahmini yakinliga h(n) bakarak hizlica hedefe ulasmak.
# Not: Yoldaki gercek maliyeti umursamadigi icin en ucuz yolu garanti etmez.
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
