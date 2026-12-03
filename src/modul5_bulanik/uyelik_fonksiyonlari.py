# Modul 5 - 1. Kisim: Uyelik Fonksiyonlari ve Bulaniklastirma (Fuzzification)
# Sorumlu: Rol 9 - Yıldıray Ali Kara - B231210048
#
# Bu dosyada:
#   1) Ucgen ve yamuk uyelik fonksiyonlarinin matematiksel formulleri
#   2) Giris (ates, nabiz, agri) ve cikis (aciliyet) degiskenlerinin bulanik kumeleri
#   3) Kesin (crisp) bir degeri uyelik derecelerine ceviren bulaniklastir() fonksiyonu
# 

# ==============================================================================
# 1. BOLUM: UCGEN UYELIK FONKSIYONU
#
#            1 |        /\
#              |       /  \
#              |      /    \
#            0 |_____/      \______
#                    a   b   c
#
#   mu(x) = 0                 , x <= a  veya  x >= c
#   mu(x) = (x - a) / (b - a) , a < x <= b   (yukselen kenar)
#   mu(x) = (c - x) / (c - b) , b < x < c    (dusen kenar)
#   Tepe noktasi b'de mu = 1 olur. [ mu(x) = 1 ]
# ==============================================================================
def ucgen_uyelik(x, a, b, c):
    if x <= a or x >= c:
        # Tepe noktasi kenara denk geliyorsa (a == b veya b == c) x == b'de 1 olmali
        if x == b:
            return 1.0
        return 0.0
    if x <= b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)
# ==============================================================================
# 2. BOLUM: YAMUK UYELIK FONKSIYONU
#
#            1 |        ______
#              |       /      \
#            0 |______/        \______
#                    a  b    c  d
#
#   mu(x) = 0                 , x < a  veya  x > d
#   mu(x) = (x - a) / (b - a) , a <= x < b   (yukselen kenar)
#   mu(x) = 1                 , b <= x <= c  (duz tepe)
#   mu(x) = (d - x) / (d - c) , c < x <= d   (dusen kenar)
#
#   Not: a == b yazilirsa sol omuz (soldan hep 1), c == d yazilirsa sag omuz olur.
#   Ornek: Yuksek ates icin (38.5, 39.5, 42, 42) -> 39.5 ve ustu hep 1.
# ==============================================================================
def yamuk_uyelik(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a)
    return (d - x) / (d - c)
