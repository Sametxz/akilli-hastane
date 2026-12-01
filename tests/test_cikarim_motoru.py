# Cikarim motoru testleri (Rol 8)

import os
import sys

PROJE_YOLU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJE_YOLU not in sys.path:
    sys.path.insert(0, PROJE_YOLU)

from src.veri_yapilari import Hasta, BulanikSonuc
from src.modul4_kural_tabanli.bilgi_tabani import kurallari_getir
from src.modul4_kural_tabanli.cikarim_motoru import (
    calisma_bellegi_olustur,
    kosul_saglandi_mi,
    kosulu_var_mi,
    kural_saglandi_mi,
    kurali_normallestir,
)


def hasta_olustur(yas=62, nabiz=118, tansiyon_buyuk=150, gogus_agrisi=True, konum="Acil_Giris"):
    return Hasta(
        ad="Test Hasta",
        yas=yas,
        ates=38.6,
        nabiz=nabiz,
        tansiyon_buyuk=tansiyon_buyuk,
        tansiyon_kucuk=95,
        agri_seviyesi=8,
        gogus_agrisi=gogus_agrisi,
        bulundugu_konum=konum,
    )


def bulanik_olustur(skor=75.0, risk="Yuksek"):
    return BulanikSonuc(aciliyet_skoru=skor, risk_seviyesi=risk)


def kardiyak_risk_var_mi(hasta, bulanik):
    return hasta.yas > 50 and hasta.gogus_agrisi


def kritik_gogus_agrisi_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Kritik" and hasta.gogus_agrisi


def sok_suphesi_var_mi(hasta, bulanik):
    return hasta.tansiyon_buyuk < 90 and hasta.nabiz > 100


def ritim_bozuklugu_suphesi_var_mi(hasta, bulanik):
    return hasta.nabiz > 130 and hasta.gogus_agrisi


def fonksiyonlu_kurallar():
    return [
        {
            "id": "K1",
            "oncelik": 100,
            "aciklama": "Yas > 50 ve gogus agrisi varsa yuksek kardiyak risk",
            "on_tani": "Akut Koroner Sendrom Suphesi",
            "hedef_birim": "Kardiyoloji",
            "kosul": kardiyak_risk_var_mi,
        },
        {
            "id": "K2",
            "oncelik": 150,
            "aciklama": "Risk seviyesi Kritik ve gogus agrisi varsa enfarktus suphesi",
            "on_tani": "Akut Miyokard Enfarktusu Suphesi",
            "hedef_birim": "Yogun_Bakim",
            "kosul": kritik_gogus_agrisi_mi,
        },
        {
            "id": "K3",
            "oncelik": 200,
            "aciklama": "Sistolik tansiyon 90'dan dusuk ve nabiz 100'den yuksekse sok suphesi",
            "on_tani": "Sok Suphesi",
            "hedef_birim": "Yogun_Bakim",
            "kosul": sok_suphesi_var_mi,
        },
        {
            "id": "K6",
            "oncelik": 130,
            "aciklama": "Nabiz 130'dan yuksek ve gogus agrisi varsa ritim bozuklugu suphesi",
            "on_tani": "Kalp Ritim Bozuklugu Suphesi",
            "hedef_birim": "Kardiyoloji",
            "kosul": ritim_bozuklugu_suphesi_var_mi,
        },
    ]


def saglaniyor_mu(kural, hasta, bulanik):
    bellek = calisma_bellegi_olustur(hasta, bulanik)
    return kural_saglandi_mi(kurali_normallestir(kural), bellek, hasta, bulanik)


def test_bellekte_hasta_ve_bulanik_alanlari_var():
    hasta = hasta_olustur()
    bellek = calisma_bellegi_olustur(hasta, bulanik_olustur())
    for alan in vars(hasta):
        assert bellek[alan] == getattr(hasta, alan)
    assert bellek["aciliyet_skoru"] == 75.0
    assert bellek["risk_seviyesi"] == "Yuksek"
    assert "hedef_birim" not in bellek


def test_operatorler():
    bellek = {"yas": 50}
    beklenenler = [
        ("==", False, True, False),
        ("!=", True, False, True),
        (">", True, False, False),
        (">=", True, True, False),
        ("<", False, False, True),
        ("<=", False, True, True),
    ]
    for islem, kucukle, esitle, buyukle in beklenenler:
        assert kosul_saglandi_mi(bellek, ("yas", islem, 49)) == kucukle, islem
        assert kosul_saglandi_mi(bellek, ("yas", islem, 50)) == esitle, islem
        assert kosul_saglandi_mi(bellek, ("yas", islem, 51)) == buyukle, islem


def test_bilinmeyen_operator_yanlis_sayilir():
    assert not kosul_saglandi_mi({"yas": 50}, ("yas", "=", 50))


def test_bellekte_olmayan_olgu_yanlis_sayilir():
    assert not kosul_saglandi_mi({}, ("kardiyak_risk", "==", "yuksek"))
    assert not kosul_saglandi_mi({}, ("kardiyak_risk", "!=", "yuksek"))


def test_fonksiyon_kosullu_kurallar():
    k1, k2, k3, k6 = fonksiyonlu_kurallar()
    assert saglaniyor_mu(k1, hasta_olustur(yas=51), bulanik_olustur())
    assert not saglaniyor_mu(k1, hasta_olustur(yas=50), bulanik_olustur())
    assert saglaniyor_mu(k2, hasta_olustur(), bulanik_olustur(risk="Kritik"))
    assert not saglaniyor_mu(k2, hasta_olustur(), bulanik_olustur(risk="Yuksek"))
    assert saglaniyor_mu(k3, hasta_olustur(tansiyon_buyuk=80), bulanik_olustur())
    assert not saglaniyor_mu(k3, hasta_olustur(tansiyon_buyuk=90), bulanik_olustur())
    assert saglaniyor_mu(k6, hasta_olustur(nabiz=131), bulanik_olustur())
    assert not saglaniyor_mu(k6, hasta_olustur(nabiz=130), bulanik_olustur())


def test_tuple_kosullar_ve_ile_baglanir():
    kural = {"id": "T1", "kosullar": [("yas", ">", 50), ("gogus_agrisi", "==", True)]}
    assert saglaniyor_mu(kural, hasta_olustur(), bulanik_olustur())
    assert not saglaniyor_mu(kural, hasta_olustur(yas=40), bulanik_olustur())
    assert not saglaniyor_mu(kural, hasta_olustur(gogus_agrisi=False), bulanik_olustur())


def test_fonksiyon_ve_tuple_kosul_birlikte_saglanmali():
    kural = {
        "id": "T1",
        "kosul": kardiyak_risk_var_mi,
        "kosullar": [("aciliyet_skoru", ">=", 70)],
    }
    assert saglaniyor_mu(kural, hasta_olustur(), bulanik_olustur(skor=70))
    assert not saglaniyor_mu(kural, hasta_olustur(), bulanik_olustur(skor=69))
    assert not saglaniyor_mu(kural, hasta_olustur(yas=40), bulanik_olustur(skor=70))


def test_kosulsuz_kural_saglanmaz():
    kosulsuz = {"id": "K1", "oncelik": 100, "on_tani": "X", "hedef_birim": "Kardiyoloji"}
    bos_kosullu = {"id": "K2", "kosullar": [], "sonuclar": {"hedef_birim": "Kardiyoloji"}}
    for kural in [kosulsuz, bos_kosullu]:
        assert not kosulu_var_mi(kurali_normallestir(kural))
        assert not saglaniyor_mu(kural, hasta_olustur(), bulanik_olustur())


def test_ust_seviye_alanlar_sonuclara_eklenir():
    kural = {"id": "K1", "on_tani": "X", "hedef_birim": "Kardiyoloji", "sonuclar": {"risk": "var"}}
    beklenen = {"risk": "var", "on_tani": "X", "hedef_birim": "Kardiyoloji"}
    assert kurali_normallestir(kural)["sonuclar"] == beklenen


def test_sonuclar_ust_seviyeden_once_gelir():
    kural = {"id": "K1", "hedef_birim": "Kardiyoloji", "sonuclar": {"hedef_birim": "Yogun_Bakim"}}
    assert kurali_normallestir(kural)["sonuclar"] == {"hedef_birim": "Yogun_Bakim"}


def test_normallestirme_asil_kurali_degistirmez():
    kural = {"id": "K1", "on_tani": "X", "sonuclar": {"risk": "var"}}
    kurali_normallestir(kural)
    assert kural == {"id": "K1", "on_tani": "X", "sonuclar": {"risk": "var"}}


def test_gercek_bilgi_tabani_cokmeden_degerlendirilir():
    for kural in kurallari_getir():
        assert saglaniyor_mu(kural, hasta_olustur(), bulanik_olustur()) in [True, False]


if __name__ == "__main__":
    sayac = 0
    for ad, test in list(globals().items()):
        if ad.startswith("test_"):
            test()
            sayac += 1
    print(f"Basarili: {sayac} cikarim motoru testi gecti.")
