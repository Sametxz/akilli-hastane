# Cikarim motoru testleri (Rol 8)

import os
import sys

PROJE_YOLU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJE_YOLU not in sys.path:
    sys.path.insert(0, PROJE_YOLU)

from src.veri_yapilari import Hasta, BulanikSonuc
from src.modul2_arama.graf import hastane_grafini_olustur
from src.modul4_kural_tabanli.bilgi_tabani import kurallari_getir
from src.modul4_kural_tabanli.cikarim_motoru import (
    calisma_bellegi_olustur,
    geri_zincirleme_calistir,
    ileri_zincirleme_calistir,
    kosul_saglandi_mi,
    kosulu_var_mi,
    kural_saglandi_mi,
    kurali_atesle,
    kurali_normallestir,
    zincirleme_dongusu,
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


def ders_kurallari():
    return [
        {"id": "K1", "kosullar": [("A", "==", True), ("B", "==", True)], "sonuclar": {"D": True}},
        {"id": "K2", "kosullar": [("B", "==", True)], "sonuclar": {"C": True}},
        {"id": "K3", "kosullar": [("C", "==", True), ("D", "==", True)], "sonuclar": {"E": True}},
    ]


def girdi_kurali(*olgular):
    return {
        "id": "G",
        "oncelik": 1000,
        "kosullar": [("yas", ">", 0)],
        "sonuclar": dict.fromkeys(olgular, True),
    }


def zincir_kurallari():
    return [
        {
            "id": "Z2",
            "oncelik": 90,
            "aciklama": "Kardiyak risk yuksek ve skor 70 ustuyse kardiyolojiye sevk",
            "kosullar": [("kardiyak_risk", "==", "yuksek"), ("aciliyet_skoru", ">=", 70)],
            "sonuclar": {"on_tani": "Akut Koroner Sendrom", "hedef_birim": "Kardiyoloji"},
        },
        {
            "id": "Z1",
            "oncelik": 80,
            "aciklama": "Yas > 50 ve gogus agrisi varsa kardiyak risk yuksek",
            "kosullar": [("yas", ">", 50), ("gogus_agrisi", "==", True)],
            "sonuclar": {"kardiyak_risk": "yuksek"},
        },
    ]


def sok_hastasi():
    return hasta_olustur(yas=70, nabiz=140, tansiyon_buyuk=80)


def calistir(kurallar, hasta=None, bulanik=None, strateji="oncelik"):
    if hasta is None:
        hasta = hasta_olustur()
    if bulanik is None:
        bulanik = bulanik_olustur()
    return ileri_zincirleme_calistir(hasta, bulanik, kurallar, strateji)


def test_ders_ornegi_a_b_den_d_c_e_uretir():
    kurallar = [girdi_kurali("A", "B")] + ders_kurallari()
    assert calistir(kurallar).tetiklenen_kurallar == ["G", "K1", "K2", "K3"]


def test_ders_ornegi_b_yoksa_hicbiri_ateslenmez():
    assert calistir([girdi_kurali("A")] + ders_kurallari()).tetiklenen_kurallar == ["G"]


def test_ders_ornegi_olgulari_ve_turlari():
    hasta, bulanik = hasta_olustur(), bulanik_olustur()
    kurallar = [kurali_normallestir(kural) for kural in ders_kurallari()]
    bellek = {"A": True, "B": True}
    iz = zincirleme_dongusu(kurallar, bellek, hasta, bulanik, "sira")
    assert [kayit["yeni_olgular"] for kayit in iz] == [{"D": True}, {"C": True}, {"E": True}]
    kumeler = []
    for kayit in iz:
        kumeler.append([kural["id"] for kural in kayit["catisma_kumesi"]])
    assert kumeler == [["K1", "K2"], ["K2"], ["K3"]]


def test_ara_olgu_hedef_birime_zincirlenir():
    sonuc = calistir(zincir_kurallari())
    assert sonuc.tetiklenen_kurallar == ["Z1", "Z2"]
    assert sonuc.on_tani == "Akut Koroner Sendrom"
    assert sonuc.hedef_birim == "Kardiyoloji"


def test_ara_olgu_yoksa_zincir_kurulmaz():
    assert calistir(zincir_kurallari(), hasta_olustur(yas=40)).tetiklenen_kurallar == []


def test_fonksiyonlu_kural_tuple_kuralini_tetikler():
    tuple_kural = {
        "id": "T1",
        "oncelik": 10,
        "kosullar": [("hedef_birim", "==", "Kardiyoloji")],
        "sonuclar": {"ekg": True},
    }
    sonuc = calistir([tuple_kural] + fonksiyonlu_kurallar())
    assert sonuc.tetiklenen_kurallar == ["K1", "T1"]


def test_yuksek_oncelikli_kural_kazanir():
    sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi(), bulanik_olustur(risk="Kritik"))
    assert sonuc.tetiklenen_kurallar == ["K3", "K2", "K6", "K1"]
    assert sonuc.on_tani == "Sok Suphesi"
    assert sonuc.hedef_birim == "Yogun_Bakim"


def test_esit_oncelikte_listede_ilk_gelen_kazanir():
    kurallar = []
    for kimlik, birim in [("A1", "Kardiyoloji"), ("A2", "Yogun_Bakim")]:
        kurallar.append({
            "id": kimlik,
            "oncelik": 50,
            "kosullar": [("yas", ">", 0)],
            "sonuclar": {"hedef_birim": birim},
        })
    for strateji in ["oncelik", "ozgulluk", "sira"]:
        assert calistir(kurallar, strateji=strateji).hedef_birim == "Kardiyoloji"
    kurallar.reverse()
    assert calistir(kurallar).hedef_birim == "Yogun_Bakim"


def test_uc_strateji_farkli_kural_secer():
    kurallar = [
        {"id": "S", "oncelik": 1, "kosullar": [("yas", ">", 50)], "hedef_birim": "Noroloji"},
        {
            "id": "Z",
            "oncelik": 2,
            "kosullar": [("yas", ">", 50), ("gogus_agrisi", "==", True)],
            "hedef_birim": "Kardiyoloji",
        },
        {"id": "O", "oncelik": 3, "kosullar": [("yas", ">", 50)], "hedef_birim": "Yogun_Bakim"},
    ]
    assert calistir(kurallar, strateji="sira").hedef_birim == "Noroloji"
    assert calistir(kurallar, strateji="ozgulluk").hedef_birim == "Kardiyoloji"
    assert calistir(kurallar, strateji="oncelik").hedef_birim == "Yogun_Bakim"
    assert calistir(kurallar).hedef_birim == "Yogun_Bakim"


def test_bilinmeyen_strateji_hata_verir():
    try:
        calistir(fonksiyonlu_kurallar(), strateji="rastgele")
    except ValueError:
        return
    assert False, "ValueError bekleniyordu"


def test_celiskide_ilk_deger_korunur():
    bellek = {"lamba": "dur"}
    kural = kurali_normallestir({"id": "L", "sonuclar": {"lamba": "gec", "not": "x"}})
    yeni_olgular, celiskiler = kurali_atesle(kural, bellek)
    assert bellek == {"lamba": "dur", "not": "x"}
    assert yeni_olgular == {"not": "x"}
    assert celiskiler == {"lamba": "gec"}


def test_ayni_deger_celiski_sayilmaz():
    bellek = {"hedef_birim": "Yogun_Bakim"}
    kural = kurali_normallestir({"id": "K", "hedef_birim": "Yogun_Bakim"})
    assert kurali_atesle(kural, bellek) == ({}, {})


def test_kural_hasta_olgusunu_degistiremez():
    kural = {"id": "Y", "kosullar": [("yas", ">", 50)], "sonuclar": {"yas": 10}}
    izleyen = {"id": "I", "kosullar": [("yas", "==", 10)], "sonuclar": {"x": True}}
    assert calistir([kural, izleyen]).tetiklenen_kurallar == ["Y"]


def test_dongulu_kurallarda_her_kural_bir_kez_ateslenir():
    kurallar = [
        girdi_kurali("X"),
        {"id": "D1", "kosullar": [("X", "==", True)], "sonuclar": {"Y": True}},
        {"id": "D2", "kosullar": [("Y", "==", True)], "sonuclar": {"X": True}},
    ]
    assert calistir(kurallar).tetiklenen_kurallar == ["G", "D1", "D2"]


def test_sonuc_yoksa_hasta_bulundugu_konumda_kalir():
    hasta = hasta_olustur(yas=25, nabiz=80, gogus_agrisi=False, konum="Triyaj")
    for kurallar in [fonksiyonlu_kurallar(), []]:
        sonuc = calistir(kurallar, hasta)
        assert sonuc.on_tani == "Kesin on tani konulamadi"
        assert sonuc.hedef_birim == "Triyaj"
        assert sonuc.tetiklenen_kurallar == []


def test_kosulsuz_kural_akisi_bozmaz():
    kosulsuz = {"id": "K0", "oncelik": 500, "on_tani": "X", "hedef_birim": "Noroloji"}
    sonuc = calistir([kosulsuz] + fonksiyonlu_kurallar())
    assert sonuc.tetiklenen_kurallar == ["K1"]
    assert sonuc.hedef_birim == "Kardiyoloji"


def test_gercek_bilgi_tabani_hedefi_grafta():
    graf = hastane_grafini_olustur()
    for hasta in [hasta_olustur(), sok_hastasi(), hasta_olustur(yas=25, gogus_agrisi=False)]:
        sonuc = calistir(kurallari_getir(), hasta)
        assert sonuc.hedef_birim in graf.komsular


def baslayanlar(sonuc, on_ek):
    return [satir for satir in sonuc.aciklama_adimlari if satir.startswith(on_ek)]


def test_aciklama_girdi_olgulariyla_baslar():
    beklenen = (
        "Girdi olgulari: yas=62, ates=38.6, nabiz=118, tansiyon=150/95, agri=8, "
        "gogus_agrisi=True, aciliyet_skoru=75.0, risk_seviyesi=Yuksek"
    )
    for kurallar in [fonksiyonlu_kurallar(), zincir_kurallari(), []]:
        assert calistir(kurallar).aciklama_adimlari[0] == beklenen


def test_adim_satirlari_tetiklenenlerle_ayni_sirada():
    sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi(), bulanik_olustur(risk="Kritik"))
    adimlar = baslayanlar(sonuc, "Adim ")
    assert len(adimlar) == len(sonuc.tetiklenen_kurallar)
    for sira, kimlik in enumerate(sonuc.tetiklenen_kurallar):
        assert adimlar[sira].startswith(f"Adim {sira + 1}: {kimlik} atesledi")


def test_fonksiyonlu_kuralin_adim_satiri():
    assert baslayanlar(calistir(fonksiyonlu_kurallar()), "Adim ") == [
        "Adim 1: K1 atesledi (oncelik 100). "
        "Kural: Yas > 50 ve gogus agrisi varsa yuksek kardiyak risk. "
        "Yeni olgu: on_tani=Akut Koroner Sendrom Suphesi, hedef_birim=Kardiyoloji"
    ]


def test_tuple_kuralin_adimi_kosul_degerlerini_yazar():
    adim = baslayanlar(calistir(zincir_kurallari()), "Adim 1")[0]
    assert "Cunku yas=62 > 50 VE gogus_agrisi=True." in adim
    assert adim.endswith("Yeni olgu: kardiyak_risk=yuksek")


def test_yeni_olgu_yazmayan_adim_belirtilir():
    sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi())
    assert baslayanlar(sonuc, "Adim 2")[0].endswith("Yeni olgu yok.")


def test_catisma_satiri_secilen_ve_kaybedenleri_yazar():
    satirlar = baslayanlar(calistir(fonksiyonlu_kurallar(), sok_hastasi()), "Catisma")
    assert satirlar[0] == (
        "Catisma (tur 1): K3 (200) secildi; K6 (130) ve K1 (100) de tetiklendi ama "
        "daha dusuk oncelikli, hedef_birim degistirilmedi -> CELISKI kaydi: K6, K1"
    )
    assert len(satirlar) == 2
    assert "CELISKI" not in satirlar[1]


def test_ayni_hedefi_oneren_kural_hedef_celiskisi_sayilmaz():
    sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi(), bulanik_olustur(risk="Kritik"))
    assert baslayanlar(sonuc, "Catisma")[0].endswith("CELISKI kaydi: K6, K1")
    assert not baslayanlar(sonuc, "CELISKI: K2 kurali hedef_birim")


def test_esit_oncelik_catisma_satirinda_belirtilir():
    kurallar = [
        {"id": "A1", "oncelik": 50, "kosullar": [("yas", ">", 0)], "sonuclar": {"x": 1}},
        {"id": "A2", "oncelik": 50, "kosullar": [("yas", ">", 0)], "sonuclar": {"y": 1}},
    ]
    satir = baslayanlar(calistir(kurallar), "Catisma")[0]
    assert "veya esit (esitlikte listede ilk gelen secilir)" in satir


def test_sonradan_tetiklenen_kural_onceki_catismada_yazilmaz():
    satir = baslayanlar(calistir([girdi_kurali("A", "B")] + ders_kurallari(), strateji="sira"), "Catisma")[0]
    assert satir == "Catisma (tur 2): K1 (0) secildi; K2 (0) de tetiklendi ama listede daha sonra"


def test_tek_kural_tetiklenirse_catisma_satiri_yok():
    assert baslayanlar(calistir(fonksiyonlu_kurallar()), "Catisma") == []


def test_catisma_nedeni_stratejiye_gore_degisir():
    for strateji, neden in [("ozgulluk", "daha az kosullu"), ("sira", "listede daha sonra")]:
        sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi(), strateji=strateji)
        assert neden in baslayanlar(sonuc, "Catisma")[0]


def test_celiski_satiri_korunan_degeri_yazar():
    sonuc = calistir(fonksiyonlu_kurallar(), sok_hastasi())
    beklenen = (
        "CELISKI: K1 kurali hedef_birim=Kardiyoloji yazmak istedi, "
        "mevcut deger korundu (hedef_birim=Yogun_Bakim)"
    )
    assert beklenen in sonuc.aciklama_adimlari


def test_kosulsuz_kural_icin_uyari_yazilir():
    kosulsuz = {"id": "K0", "oncelik": 500, "hedef_birim": "Noroloji"}
    sonuc = calistir([kosulsuz] + fonksiyonlu_kurallar())
    assert baslayanlar(sonuc, "UYARI") == ["UYARI: K0 kuralinin kosulu yok, atlandi"]
    assert baslayanlar(calistir(fonksiyonlu_kurallar()), "UYARI") == []


def test_neden_ozeti_girdi_olgularina_kadar_iner():
    adimlar = calistir(zincir_kurallari()).aciklama_adimlari
    bas = adimlar.index("NEDEN? Hedef birim: Kardiyoloji")
    assert adimlar[bas + 1:] == [
        "  hedef_birim=Kardiyoloji <- Z2: Kardiyak risk yuksek ve skor 70 ustuyse kardiyolojiye sevk",
        "    kardiyak_risk=yuksek <- Z1: Yas > 50 ve gogus agrisi varsa kardiyak risk yuksek",
        "      yas=62 (girdi olgusu)",
        "      gogus_agrisi=True (girdi olgusu)",
        "    aciliyet_skoru=75.0 (girdi olgusu)",
    ]


def test_neden_ozeti_kazanan_kurali_gosterir():
    adimlar = calistir(fonksiyonlu_kurallar(), sok_hastasi()).aciklama_adimlari
    bas = adimlar.index("NEDEN? Hedef birim: Yogun_Bakim")
    assert adimlar[bas + 1].startswith("  hedef_birim=Yogun_Bakim <- K3")
    assert adimlar[bas + 2:] == ["    K3 kosulu girdi olgulariyla saglandi"]


def test_sonuc_yoksa_nedeni_yazilir():
    hasta = hasta_olustur(konum="Triyaj")
    assert calistir([], hasta).aciklama_adimlari[-1] == (
        "NEDEN? hicbir kuralin kosulu saglanmadi; hasta bulundugu konumda kaldi (Triyaj)"
    )
    assert calistir([girdi_kurali("A")], hasta).aciklama_adimlari[-1] == (
        "NEDEN? ateslenen kurallar hedef_birim uretmedi; hasta bulundugu konumda kaldi (Triyaj)"
    )


def test_aciklama_duz_ascii_metin_listesi():
    for kurallar in [fonksiyonlu_kurallar(), zincir_kurallari(), kurallari_getir()]:
        for satir in calistir(kurallar, sok_hastasi()).aciklama_adimlari:
            assert isinstance(satir, str)
            assert satir.isascii()
            assert "\n" not in satir


def geri(olgu, deger, kurallar, hasta=None, bulanik=None):
    if hasta is None:
        hasta = hasta_olustur()
    if bulanik is None:
        bulanik = bulanik_olustur()
    return geri_zincirleme_calistir(olgu, deger, hasta, bulanik, kurallar)


def test_geri_ders_ornegi_e_hedefi():
    kurallar = [girdi_kurali("A", "B")] + ders_kurallari()
    adimlar = geri("E", True, kurallar)
    assert adimlar[0] == "HEDEF E == True"
    assert adimlar[-1] == "SONUC: E=True kanitlandi"
    hedefler = [satir.strip().split(" ==")[0] for satir in adimlar if "ALT HEDEF" in satir]
    assert [ad for ad in hedefler if not ad.startswith("ALT HEDEF yas")] == [
        "ALT HEDEF C", "ALT HEDEF B", "ALT HEDEF D", "ALT HEDEF A", "ALT HEDEF B",
    ]


def test_geri_zincir_girintili_kanit_verir():
    assert geri("hedef_birim", "Kardiyoloji", zincir_kurallari()) == [
        "HEDEF hedef_birim == Kardiyoloji",
        "  Z2 deneniyor: Kardiyak risk yuksek ve skor 70 ustuyse kardiyolojiye sevk",
        "    ALT HEDEF kardiyak_risk == yuksek (Z2 icin gerekli)",
        "      Z1 deneniyor: Yas > 50 ve gogus agrisi varsa kardiyak risk yuksek",
        "        ALT HEDEF yas > 50 (Z1 icin gerekli): dogru (girdi olgusu yas=62)",
        "        ALT HEDEF gogus_agrisi == True (Z1 icin gerekli): dogru (girdi olgusu gogus_agrisi=True)",
        "    kardiyak_risk kanitlandi (Z1)",
        "    ALT HEDEF aciliyet_skoru >= 70 (Z2 icin gerekli): dogru (girdi olgusu aciliyet_skoru=75.0)",
        "hedef_birim kanitlandi (Z2)",
        "SONUC: hedef_birim=Kardiyoloji kanitlandi",
    ]


def test_geri_bellekteki_olgu_dogrudan_cevaplanir():
    assert geri("yas", 62, [])[-1] == "SONUC: yas=62 kanitlandi"
    assert geri("yas", 40, [])[-1] == "SONUC: yas=40 kanitlanamadi"


def test_geri_bilinmeyen_olgu():
    assert geri("E", True, ders_kurallari())[-1] == "SONUC: E=True bilinmiyor"
    assert geri("olmayan", True, [])[-1] == "SONUC: olmayan=True bilinmiyor"


def test_geri_dongude_takilmaz():
    kurallar = [
        {"id": "D1", "kosullar": [("X", "==", True)], "sonuclar": {"Y": True}},
        {"id": "D2", "kosullar": [("Y", "==", True)], "sonuclar": {"X": True}},
    ]
    adimlar = geri("Y", True, kurallar)
    assert adimlar[-1] == "SONUC: Y=True bilinmiyor"
    assert any(satir.endswith("bilinmiyor (dongu)") for satir in adimlar)


def test_geri_dongu_disindaki_kurali_dener():
    kurallar = [
        {"id": "D1", "kosullar": [("X", "==", True)], "sonuclar": {"Y": True}},
        {"id": "D2", "kosullar": [("Y", "==", True)], "sonuclar": {"X": True}},
        girdi_kurali("X"),
    ]
    assert geri("Y", True, kurallar)[-1] == "SONUC: Y=True kanitlandi"


def test_geri_fonksiyonlu_kural():
    assert geri("hedef_birim", "Kardiyoloji", fonksiyonlu_kurallar())[-1].endswith(" kanitlandi")
    genc = hasta_olustur(yas=25)
    assert geri("hedef_birim", "Kardiyoloji", fonksiyonlu_kurallar(), genc)[-1].endswith("kanitlanamadi")


def test_geri_bir_kural_basarisizsa_digerini_dener():
    hasta = hasta_olustur(yas=40, nabiz=140)
    adimlar = geri("hedef_birim", "Kardiyoloji", fonksiyonlu_kurallar(), hasta)
    assert "hedef_birim kanitlandi (K6)" in adimlar


def test_geri_yanlis_ve_bilinmiyor_kurallari_sirasindan_bagimsiz():
    yanlis = {"id": "Y", "kosullar": [("yas", "<", 10)], "sonuclar": {"x": True}}
    bilinmeyen = {"id": "B", "kosullar": [("q", "==", 1)], "sonuclar": {"x": True}}
    for kurallar in [[yanlis, bilinmeyen], [bilinmeyen, yanlis]]:
        assert geri("x", True, kurallar)[-1] == "SONUC: x=True bilinmiyor"


def test_geri_ve_baglacinda_yanlis_bilinmiyordan_ustun():
    for kosullar in [[("yas", "<", 10), ("q", "==", 1)], [("q", "==", 1), ("yas", "<", 10)]]:
        kural = {"id": "K", "kosullar": kosullar, "sonuclar": {"x": True}}
        assert geri("x", True, [kural])[-1] == "SONUC: x=True kanitlanamadi"


def test_geri_kosulsuz_kuralla_kanitlamaz():
    kural = {"id": "K0", "hedef_birim": "Noroloji"}
    assert geri("hedef_birim", "Noroloji", [kural])[-1].endswith("bilinmiyor")


def test_geri_cakismada_kaybeden_hedef_icin_not_yazilir():
    adimlar = geri("hedef_birim", "Kardiyoloji", fonksiyonlu_kurallar(), sok_hastasi())
    assert adimlar[-2] == "SONUC: hedef_birim=Kardiyoloji kanitlandi"
    assert adimlar[-1] == "NOT: ileri zincirleme cakismada hedef_birim=Yogun_Bakim secti"


def test_geri_gercek_bilgi_tabaniyla_cokmez():
    adimlar = geri("hedef_birim", "Kardiyoloji", kurallari_getir())
    assert adimlar[-1].startswith(("SONUC", "NOT"))


def test_geri_baska_deger_ureten_kural_kanit_sayilmaz():
    adimlar = geri("hedef_birim", "Noroloji", fonksiyonlu_kurallar())
    assert adimlar[-1] == "SONUC: hedef_birim=Noroloji bilinmiyor"


def test_geri_kaybeden_ara_olguya_dayanan_kanit_cokmez():
    kurallar = [
        {"id": "A1", "oncelik": 2, "kosullar": [("yas", ">", 0)], "sonuclar": {"ara": 1}},
        {"id": "A2", "oncelik": 1, "kosullar": [("yas", ">", 0)], "sonuclar": {"ara": 2}},
        {"id": "H", "oncelik": 3, "kosullar": [("ara", "==", 2)], "sonuclar": {"x": True}},
    ]
    adimlar = geri("x", True, kurallar)
    assert adimlar[-2] == "SONUC: x=True kanitlandi"
    assert adimlar[-1] == "NOT: ileri zincirleme cakisma nedeniyle x olgusunu uretmedi"


if __name__ == "__main__":
    sayac = 0
    for ad, test in list(globals().items()):
        if ad.startswith("test_"):
            test()
            sayac += 1
    print(f"Basarili: {sayac} cikarim motoru testi gecti.")
