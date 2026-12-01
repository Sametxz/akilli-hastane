# Modul 4: Ileri/Geri Zincirleme Cikarim Motoru ve Aciklama Mekanizmasi
# Sorumlu: Rol 8 (Cikarim Motoru & Aciklama Modulu Sorumlusu)

from src.veri_yapilari import CikarimSonucu


def calisma_bellegi_olustur(hasta, bulanik_sonuc):
    return {
        "ad": hasta.ad,
        "yas": hasta.yas,
        "ates": hasta.ates,
        "nabiz": hasta.nabiz,
        "tansiyon_buyuk": hasta.tansiyon_buyuk,
        "tansiyon_kucuk": hasta.tansiyon_kucuk,
        "agri_seviyesi": hasta.agri_seviyesi,
        "gogus_agrisi": hasta.gogus_agrisi,
        "bulundugu_konum": hasta.bulundugu_konum,
        "aciliyet_skoru": bulanik_sonuc.aciliyet_skoru,
        "risk_seviyesi": bulanik_sonuc.risk_seviyesi,
    }


def kurali_normallestir(kural):
    sonuclar = dict(kural.get("sonuclar", {}))
    # ust seviyedeki on_tani ve hedef_birim de sonuc sayilir
    for olgu in ["on_tani", "hedef_birim"]:
        if olgu in kural and olgu not in sonuclar:
            sonuclar[olgu] = kural[olgu]
    return {
        "id": kural["id"],
        "oncelik": kural.get("oncelik", 0),
        "aciklama": kural.get("aciklama", ""),
        "kosul": kural.get("kosul"),
        "kosullar": kural.get("kosullar", []),
        "sonuclar": sonuclar,
    }


def kosulu_var_mi(kural):
    return kural["kosul"] is not None or len(kural["kosullar"]) > 0


def kosul_saglandi_mi(bellek, kosul):
    olgu, islem, deger = kosul
    # bellekte olmayan olgu icin kosul yanlis sayilir
    if olgu not in bellek:
        return False
    if islem == "==":
        return bellek[olgu] == deger
    elif islem == "!=":
        return bellek[olgu] != deger
    elif islem == ">":
        return bellek[olgu] > deger
    elif islem == ">=":
        return bellek[olgu] >= deger
    elif islem == "<":
        return bellek[olgu] < deger
    elif islem == "<=":
        return bellek[olgu] <= deger
    return False


def kural_saglandi_mi(kural, bellek, hasta, bulanik_sonuc):
    if not kosulu_var_mi(kural):
        return False
    # fonksiyon kosul hastaya, tuple kosullar calisma bellegine bakar
    if kural["kosul"] is not None and not kural["kosul"](hasta, bulanik_sonuc):
        return False
    for kosul in kural["kosullar"]:
        if not kosul_saglandi_mi(bellek, kosul):
            return False
    return True


def ileri_zincirleme_calistir(hasta, bulanik_sonuc, kurallar):
    # TODO (Rol 8): Hasta olgularini (facts) kullanarak Modus Ponens mantigiyla
    # ileriye dogru zincirleme (Forward Chaining) calistir.
    # Ayni anda birden fazla kural tetiklenirse Rol 7'nin oncelik stratejisine gore sec.
    # Ayrica "Bu karar neden verildi?" sorusuna adim adim aciklama_adimlari uret.
    return CikarimSonucu(
        on_tani="Taslak On Tani",
        hedef_birim="Kardiyoloji",
        tetiklenen_kurallar=["K1"],
        aciklama_adimlari=[
            "Taslak aciklama: Gercek kural zinciri Rol 8 tarafindan eklenecek."
        ],
    )
