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
