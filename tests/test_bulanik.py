# Modul 5 (Bulanik Triyaj) testleri - Rol 9
# Calıştırmak için: python tests/test_bulanik.py

import os
import sys

PROJE_YOLU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJE_YOLU not in sys.path:
    sys.path.insert(0, PROJE_YOLU)

from src.modul5_bulanik.uyelik_fonksiyonlari import (
    ucgen_uyelik,
    yamuk_uyelik,
    bulaniklastir,
    ATES_KUMELERI,
    ATES_ARALIGI,
)
from src.modul5_bulanik.bulanik_triyaj import bulanik_triyaj_hesapla


# ---------------- Yıldıray Ali Kara - B231210048 - testleri: uyelik fonksiyonlari ----------------
def test_ucgen():
    assert ucgen_uyelik(5, 3, 5, 7) == 1.0      # tepe
    assert ucgen_uyelik(4, 3, 5, 7) == 0.5      # yukselen kenar
    assert ucgen_uyelik(6, 3, 5, 7) == 0.5      # dusen kenar
    assert ucgen_uyelik(2, 3, 5, 7) == 0.0      # disarida
    assert ucgen_uyelik(8, 3, 5, 7) == 0.0


def test_yamuk():
    assert yamuk_uyelik(5, 2, 4, 6, 8) == 1.0   # duz tepe
    assert yamuk_uyelik(3, 2, 4, 6, 8) == 0.5
    assert yamuk_uyelik(7, 2, 4, 6, 8) == 0.5
    assert yamuk_uyelik(1, 2, 4, 6, 8) == 0.0
    assert yamuk_uyelik(0, 0, 0, 2, 4) == 1.0   # sol omuz


def test_bulaniklastirma():
    mu = bulaniklastir(37.2, ATES_KUMELERI, ATES_ARALIGI)
    assert abs(mu["Normal"] - 0.6) < 1e-6
    assert abs(mu["Hafif_Ates"] - 0.2) < 1e-6
    assert mu["Yuksek_Ates"] == 0.0
    # Evren disi deger sinira cekilmeli
    assert bulaniklastir(44, ATES_KUMELERI, ATES_ARALIGI)["Yuksek_Ates"] == 1.0

# Modul 5 (Bulanik Triyaj) testleri - Rol 9
# Calıştırmak için: python tests/test_bulanik.py

import os
import sys

PROJE_YOLU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJE_YOLU not in sys.path:
    sys.path.insert(0, PROJE_YOLU)

from src.modul5_bulanik.uyelik_fonksiyonlari import (
    ucgen_uyelik,
    yamuk_uyelik,
    bulaniklastir,
    ATES_KUMELERI,
    ATES_ARALIGI,
)
from src.modul5_bulanik.bulanik_triyaj import bulanik_triyaj_hesapla


# ---------------- Yıldıray Ali Kara - B231210048 - testleri: uyelik fonksiyonlari ----------------
def test_ucgen():
    assert ucgen_uyelik(5, 3, 5, 7) == 1.0      # tepe
    assert ucgen_uyelik(4, 3, 5, 7) == 0.5      # yukselen kenar
    assert ucgen_uyelik(6, 3, 5, 7) == 0.5      # dusen kenar
    assert ucgen_uyelik(2, 3, 5, 7) == 0.0      # disarida
    assert ucgen_uyelik(8, 3, 5, 7) == 0.0


def test_yamuk():
    assert yamuk_uyelik(5, 2, 4, 6, 8) == 1.0   # duz tepe
    assert yamuk_uyelik(3, 2, 4, 6, 8) == 0.5
    assert yamuk_uyelik(7, 2, 4, 6, 8) == 0.5
    assert yamuk_uyelik(1, 2, 4, 6, 8) == 0.0
    assert yamuk_uyelik(0, 0, 0, 2, 4) == 1.0   # sol omuz


def test_bulaniklastirma():
    mu = bulaniklastir(37.2, ATES_KUMELERI, ATES_ARALIGI)
    assert abs(mu["Normal"] - 0.6) < 1e-6
    assert abs(mu["Hafif_Ates"] - 0.2) < 1e-6
    assert mu["Yuksek_Ates"] == 0.0
    # Evren disi deger sinira cekilmeli
    assert bulaniklastir(44, ATES_KUMELERI, ATES_ARALIGI)["Yuksek_Ates"] == 1.0


# ---------------- Sonay Sude Savci - testleri: Mamdani ve Centroid ----------------
def test_saglikli_hasta_dusuk():
    sonuc = bulanik_triyaj_hesapla(36.6, 72, 1)
    assert sonuc.aciliyet_skoru < 35, sonuc.aciliyet_skoru
    assert sonuc.risk_seviyesi == "Dusuk"


def test_agir_hasta_kritik():
    sonuc = bulanik_triyaj_hesapla(40.0, 140, 9)
    assert sonuc.aciliyet_skoru > 80, sonuc.aciliyet_skoru
    assert sonuc.risk_seviyesi == "Kritik"


def test_agri_artinca_skor_artar():
    hafif = bulanik_triyaj_hesapla(38.2, 110, 1).aciliyet_skoru
    siddetli = bulanik_triyaj_hesapla(38.2, 110, 9).aciliyet_skoru
    assert siddetli > hafif, (hafif, siddetli)


if __name__ == "__main__":
    test_ucgen()
    test_yamuk()
    test_bulaniklastirma()
    test_saglikli_hasta_dusuk()
    test_agir_hasta_kritik()
    test_agri_artinca_skor_artar()
    print("Basarili: Tum bulanik mantik testleri gecti.")