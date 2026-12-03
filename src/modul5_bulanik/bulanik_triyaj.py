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