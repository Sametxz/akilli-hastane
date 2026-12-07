# Modul 4: Tibbi Bilgi Tabani, IF-THEN Kurallari ve Cakisma Oncelikleri
# Sorumlu: Rol 7 (Mantiksal Bilgi Tabani Muhendisi)
# ---------------------------------------------------------------
# Kural yapisi (Rol 8 icin not):
# Her kural bir sozluk: id, oncelik, aciklama, on_tani,
# hedef_birim, kosul.
# "kosul" bir fonksiyondur: kural["kosul"](hasta, bulanik)
# seklinde cagrilir ve True/False dondurur.
# "oncelik": yuksek sayi = yuksek oncelik.
# ---------------------------------------------------------------

def kardiyak_risk_var_mi(hasta, bulanik):
    return hasta.yas > 50 and hasta.gogus_agrisi

def kritik_gogus_agrisi_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Kritik" and hasta.gogus_agrisi

def sok_suphesi_var_mi(hasta, bulanik):
    return hasta.tansiyon_buyuk < 90 and hasta.nabiz > 100

def yasli_atesli_mi(hasta, bulanik):
    return hasta.ates >= 38 and hasta.yas >= 65

def tansiyon_krizi_var_mi(hasta, bulanik):
    return hasta.tansiyon_buyuk >= 180 or hasta.tansiyon_kucuk >= 120

def ritim_bozuklugu_suphesi_var_mi(hasta, bulanik):
    return hasta.nabiz > 130 and hasta.gogus_agrisi

def orta_risk_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Orta"

def genel_kritik_risk_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Kritik"

def yuksek_risk_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Yuksek"

def dusuk_risk_mi(hasta, bulanik):
    return bulanik.risk_seviyesi == "Dusuk"

def kurallari_getir():
    # Oncelik degerleri: yuksek sayi = yuksek oncelik (cakisma cozumu icin).
    # hedef_birim degerleri Rol 2'nin graf.py dugum isimleriyle ayni olmali.
    kurallar = [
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
            "aciklama": "Risk seviyesi Kritik ve gogus agrisi varsa akut miyokard enfarktusu suphesi",
            "on_tani": "Akut Miyokard Enfarktusu Suphesi",
            "hedef_birim": "Koroner_Yogun_Bakim",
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
            "id": "K4",
            "oncelik": 80,
            "aciklama": "Ates 38 ve uzeri, yas 65 ve uzeri ise yasli hastada ates enfeksiyon suphesi",
            "on_tani": "Yasli Hastada Atesli Enfeksiyon Suphesi",
            "hedef_birim": "Acil_Musahede",
            "kosul": yasli_atesli_mi,
        },
        {
            "id": "K5",
            "oncelik": 120,
            "aciklama": "Sistolik 180 ve uzeri veya diyastolik 120 ve uzeri ise hipertansif kriz suphesi",
            "on_tani": "Hipertansif Kriz Suphesi",
            "hedef_birim": "Acil_Musahede",
            "kosul": tansiyon_krizi_var_mi,
        },
        {
            "id": "K6",
            "oncelik": 130,
            "aciklama": "Nabiz 130'dan yuksek ve gogus agrisi varsa ritim bozuklugu suphesi",
            "on_tani": "Kalp Ritim Bozuklugu Suphesi",
            "hedef_birim": "Kardiyoloji",
            "kosul": ritim_bozuklugu_suphesi_var_mi,
        },
        {
            "id": "K7",
            "oncelik": 50,
            "aciklama": "Risk seviyesi Orta ise gozlem gerekir",
            "on_tani": "Gozlem Gerektiren Hasta",
            "hedef_birim": "Acil_Musahede",
            "kosul": orta_risk_mi,
        },
        {
            "id": "K8",
            "oncelik": 90,
            "aciklama": "Risk seviyesi Kritik ise acil resusitasyon mudahalesi gerekir",
            "on_tani": "Kritik Genel Durum",
            "hedef_birim": "Resusitasyon",
            "kosul": genel_kritik_risk_mi,
        },
        {
            "id": "K9",
            "oncelik": 70,
            "aciklama": "Risk seviyesi Yuksek ise yakin acil musahede gerekir",
            "on_tani": "Yuksek Riskli Acil Vaka",
            "hedef_birim": "Acil_Musahede",
            "kosul": yuksek_risk_mi,
        },
        {
            "id": "K10",
            "oncelik": 30,
            "aciklama": "Risk seviyesi Dusuk ise rutin triyaj kontrolu yapilir",
            "on_tani": "Dusuk Riskli Vaka",
            "hedef_birim": "Triyaj",
            "kosul": dusuk_risk_mi,
        },
    ]
    return kurallar


def tetiklenen_kurallari_bul(hasta, bulanik):
    """Kosulu saglanan tum kurallarin listesini dondurur."""
    tetiklenenler = []
    for kural in kurallari_getir():
        if kural["kosul"](hasta, bulanik):
            tetiklenenler.append(kural)
    return tetiklenenler


def en_oncelikli_kurali_sec(tetiklenenler):
    """Tetiklenen kurallar arasindan en yuksek oncelikli olani dondurur.
    Liste bos ise None dondurur. Esitlikte listede ilk gelen kalir."""
    if len(tetiklenenler) == 0:
        return None
    en_iyi = tetiklenenler[0]
    for kural in tetiklenenler:
        if kural["oncelik"] > en_iyi["oncelik"]:
            en_iyi = kural
    return en_iyi
