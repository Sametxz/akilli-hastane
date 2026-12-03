from src.veri_yapilari import BulanikSonuc
from src.modul5_bulanik.uyelik_fonksiyonlari import (
    ucgen_uyelik,
    yamuk_uyelik,
    kume_uyeligi,
    hasta_girislerini_bulaniklastir,
    ACILIYET_KUMELERI,
    ACILIYET_ARALIGI,
)

# 3 giris degiskeni (ates, nabiz, agri) icin 3x3x3 = 27 kural kombinasyonu
# Format: (ates, nabiz, agri, sonuc_aciliyet)
KURAL_TABANI = [
    # Ates: Normal
    ("Normal", "Normal", "Hafif", "Dusuk"),
    ("Normal", "Normal", "Orta", "Dusuk"),
    ("Normal", "Normal", "Siddetli", "Orta"),
    ("Normal", "Dusuk", "Hafif", "Dusuk"),
    ("Normal", "Dusuk", "Orta", "Orta"),
    ("Normal", "Dusuk", "Siddetli", "Yuksek"),
    ("Normal", "Tasikardi", "Hafif", "Orta"),
    ("Normal", "Tasikardi", "Orta", "Yuksek"),
    ("Normal", "Tasikardi", "Siddetli", "Yuksek"),
    # Ates: Hafif_Ates
    ("Hafif_Ates", "Normal", "Hafif", "Dusuk"),
    ("Hafif_Ates", "Normal", "Orta", "Orta"),
    ("Hafif_Ates", "Normal", "Siddetli", "Yuksek"),
    ("Hafif_Ates", "Dusuk", "Hafif", "Orta"),
    ("Hafif_Ates", "Dusuk", "Orta", "Yuksek"),
    ("Hafif_Ates", "Dusuk", "Siddetli", "Yuksek"),
    ("Hafif_Ates", "Tasikardi", "Hafif", "Yuksek"),
    ("Hafif_Ates", "Tasikardi", "Orta", "Yuksek"),
    ("Hafif_Ates", "Tasikardi", "Siddetli", "Kritik"),
    # Ates: Yuksek_Ates
    ("Yuksek_Ates", "Normal", "Hafif", "Orta"),
    ("Yuksek_Ates", "Normal", "Orta", "Yuksek"),
    ("Yuksek_Ates", "Normal", "Siddetli", "Yuksek"),
    ("Yuksek_Ates", "Dusuk", "Hafif", "Yuksek"),
    ("Yuksek_Ates", "Dusuk", "Orta", "Yuksek"),
    ("Yuksek_Ates", "Dusuk", "Siddetli", "Kritik"),
    ("Yuksek_Ates", "Tasikardi", "Hafif", "Yuksek"),
    ("Yuksek_Ates", "Tasikardi", "Orta", "Kritik"),
    ("Yuksek_Ates", "Tasikardi", "Siddetli", "Kritik"),
]

def kurallari_islet(giris_uyelikleri):
    # Mamdani min-max yontemiyle kurallari degerlendirir
    ates_mu = giris_uyelikleri["ates"]
    nabiz_mu = giris_uyelikleri["nabiz"]
    agri_mu = giris_uyelikleri["agri"]

    cikis_gucleri = {etiket: 0.0 for etiket in ACILIYET_KUMELERI}
    ateslenen_kurallar = []

    for ates_et, nabiz_et, agri_et, sonuc_et in KURAL_TABANI:
        # VE baglaci icin en dusuk uyelik derecesini (min) aliyoruz
        alfa = min(ates_mu[ates_et], nabiz_mu[nabiz_et], agri_mu[agri_et])
        if alfa > 0:
            ateslenen_kurallar.append(
                f"EGER ates={ates_et} VE nabiz={nabiz_et} VE agri={agri_et} ISE aciliyet={sonuc_et} (alfa={alfa:.2f})"
            )
        # Ayni cikisa giden kurallarin en buyugunu (max) tutuyoruz
        if alfa > cikis_gucleri[sonuc_et]:
            cikis_gucleri[sonuc_et] = alfa

    return cikis_gucleri, ateslenen_kurallar


def birlesik_uyelik(y, cikis_gucleri):
    # Cikis kumelerini alfa seviyesinde kesip (clipping) ust zarfini birlestirir
    en_yuksek = 0.0
    for etiket, tanim in ACILIYET_KUMELERI.items():
        kesik_deger = min(cikis_gucleri[etiket], kume_uyeligi(y, tanim))
        if kesik_deger > en_yuksek:
            en_yuksek = kesik_deger
    return en_yuksek

    def centroid_hesapla(cikis_gucleri, adim=0.5):
    # Agirlik merkezi (Centroid) yontemi ile kesin skora donusturme
    alt, ust = ACILIYET_ARALIGI
    pay = 0.0
    payda = 0.0
    y = alt
    while y <= ust:
        mu = birlesik_uyelik(y, cikis_gucleri)
        pay += y * mu
        payda += mu
        y += adim

    if payda == 0:
        return 0.0
    return pay / payda


def risk_etiketi_bul(skor):
    # Hesaplanan skorun en yuksek uyelige sahip oldugu risk etiketini dondurur
    secilen_etiket = "Dusuk"
    max_uyelik = -1.0
    for etiket, tanim in ACILIYET_KUMELERI.items():
        uyelik = kume_uyeligi(skor, tanim)
        if uyelik > max_uyelik:
            max_uyelik = uyelik
            secilen_etiket = etiket
    return secilen_etiket


def bulanik_triyaj_hesapla(ates, nabiz, agri_seviyesi):
    giris_uyelikleri = hasta_girislerini_bulaniklastir(ates, nabiz, agri_seviyesi)
    cikis_gucleri, ateslenen_kurallar = kurallari_islet(giris_uyelikleri)
    skor = round(centroid_hesapla(cikis_gucleri), 2)

    uyelik_degerleri = {
        "ates": giris_uyelikleri["ates"],
        "nabiz": giris_uyelikleri["nabiz"],
        "agri": giris_uyelikleri["agri"],
        "cikis_gucleri": {k: round(v, 4) for k, v in cikis_gucleri.items()},
        "ateslenen_kurallar": ateslenen_kurallar,
    }

    return BulanikSonuc(
        aciliyet_skoru=skor,
        risk_seviyesi=risk_etiketi_bul(skor),
        uyelik_degerleri=uyelik_degerleri,
    )