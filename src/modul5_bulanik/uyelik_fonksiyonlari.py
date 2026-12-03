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


# ==============================================================================
# 3. BOLUM: BULANIK DEGISKEN TANIMLARI
# Her kume: "etiket": ("ucgen", a, b, c) veya ("yamuk", a, b, c, d)
# Komsu kumeler bilerek ust uste bindirildi (ornek 37.0-37.5 arasi hem Normal
# hem Hafif_Ates). Bulanik mantigin keskin sinir yerine kademeli gecisi budur.
# ==============================================================================

# Vucut sicakligi (Celsius), evren kumesi: 35 - 42
ATES_KUMELERI = {
    "Normal":      ("yamuk", 35.0, 35.0, 37.0, 37.5),
    "Hafif_Ates":  ("ucgen", 37.0, 38.0, 39.0),
    "Yuksek_Ates": ("yamuk", 38.5, 39.5, 42.0, 42.0),
}
ATES_ARALIGI = (35.0, 42.0)

# Nabiz (atim/dakika), evren kumesi: 30 - 200
NABIZ_KUMELERI = {
    "Dusuk":     ("yamuk", 30.0, 30.0, 50.0, 60.0),
    "Normal":    ("ucgen", 55.0, 75.0, 100.0),
    "Tasikardi": ("yamuk", 90.0, 110.0, 200.0, 200.0),
}
NABIZ_ARALIGI = (30.0, 200.0)

# Agri seviyesi (0-10 skala)
AGRI_KUMELERI = {
    "Hafif":    ("yamuk", 0.0, 0.0, 2.0, 4.0),
    "Orta":     ("ucgen", 3.0, 5.0, 7.0),
    "Siddetli": ("yamuk", 6.0, 8.0, 10.0, 10.0),
}
AGRI_ARALIGI = (0.0, 10.0)

# CIKIS: Aciliyet katsayisi (0-100)
ACILIYET_KUMELERI = {
    "Dusuk":  ("yamuk", 0.0, 0.0, 20.0, 35.0),
    "Orta":   ("ucgen", 25.0, 45.0, 65.0),
    "Yuksek": ("ucgen", 55.0, 72.0, 88.0),
    "Kritik": ("yamuk", 80.0, 90.0, 100.0, 100.0),
}
ACILIYET_ARALIGI = (0.0, 100.0)


# ==============================================================================
# 4. BOLUM: YARDIMCI FONKSIYONLAR
# ==============================================================================

def kume_uyeligi(x, kume_tanimi):
    # Kume tanimindaki tipe gore dogru formulu cagirir.
    tip = kume_tanimi[0]
    parametreler = kume_tanimi[1:]
    if tip == "ucgen":
        return ucgen_uyelik(x, *parametreler)
    if tip == "yamuk":
        return yamuk_uyelik(x, *parametreler)
    raise ValueError("Bilinmeyen uyelik fonksiyonu tipi: " + str(tip))

def araliga_sinirla(x, aralik):
    # Olcum evren kumesinin disindaysa (ornek ates 43) en yakin sinira cekilir,
    # boylece 43 derece de "Yuksek_Ates" = 1 olarak degerlendirilir.
    alt, ust = aralik
    return max(alt, min(ust, x))


# ==============================================================================
# 5. BOLUM: BULANIKLASTIRMA 
# Kesin bir sayiyi alir, o degiskenin her kumesine ait uyelik derecesini dondurur.
# Ornek: bulaniklastir(37.2, ATES_KUMELERI, ATES_ARALIGI)
#        -> {"Normal": 0.6, "Hafif_Ates": 0.2, "Yuksek_Ates": 0.0}
# ==============================================================================

def bulaniklastir(x, kumeler, aralik):
    x = araliga_sinirla(float(x), aralik)
    sonuc = {}
    for etiket, tanim in kumeler.items():
        sonuc[etiket] = round(kume_uyeligi(x, tanim), 4)
    return sonuc

def hasta_girislerini_bulaniklastir(ates, nabiz, agri_seviyesi):
    # Uc giris degiskenini birden bulaniklastirir (Kisi B'nin kullandigi fonksiyon).
    return {
        "ates": bulaniklastir(ates, ATES_KUMELERI, ATES_ARALIGI),
        "nabiz": bulaniklastir(nabiz, NABIZ_KUMELERI, NABIZ_ARALIGI),
        "agri": bulaniklastir(agri_seviyesi, AGRI_KUMELERI, AGRI_ARALIGI),
    }