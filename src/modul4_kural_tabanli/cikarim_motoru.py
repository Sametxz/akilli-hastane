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


def kural_kriteri(kural, strateji):
    if strateji == "oncelik":
        return kural["oncelik"]
    elif strateji == "ozgulluk":
        # fonksiyonun ici gorulemedigi icin tek kosul sayilir
        fonksiyon_sayisi = 1 if kural["kosul"] is not None else 0
        return len(kural["kosullar"]) + fonksiyon_sayisi
    elif strateji == "sira":
        return 0
    raise ValueError("Bilinmeyen strateji: " + str(strateji))


def catisma_kumesi_bul(kurallar, atesleyenler, bellek, hasta, bulanik_sonuc):
    # kosulu saglanan ve henuz ateslenmemis kurallar
    kume = []
    for kural in kurallar:
        # ayni kural ikinci kez atesleme
        if kural in atesleyenler:
            continue
        if kural_saglandi_mi(kural, bellek, hasta, bulanik_sonuc):
            kume.append(kural)
    return kume


def kural_sec(catisma_kumesi, strateji):
    secilen = catisma_kumesi[0]
    for kural in catisma_kumesi:
        # esitlikte listede once gelen kalir
        if kural_kriteri(kural, strateji) > kural_kriteri(secilen, strateji):
            secilen = kural
    return secilen


def kurali_atesle(kural, bellek):
    yeni_olgular = {}
    celiskiler = {}
    for olgu, deger in kural["sonuclar"].items():
        if olgu not in bellek:
            bellek[olgu] = deger
            yeni_olgular[olgu] = deger
        # celiskide ilk yazilan deger korunur
        elif bellek[olgu] != deger:
            celiskiler[olgu] = deger
    return yeni_olgular, celiskiler


def zincirleme_dongusu(kurallar, bellek, hasta, bulanik_sonuc, strateji):
    iz = []
    atesleyenler = []
    # her turda bir kural ateslenir, tur sayisi kural sayisini gecemez
    for tur in range(1, len(kurallar) + 2):
        kume = catisma_kumesi_bul(kurallar, atesleyenler, bellek, hasta, bulanik_sonuc)
        # ateslenecek kural kalmadiysa dur
        if len(kume) == 0:
            break
        secilen = kural_sec(kume, strateji)
        yeni_olgular, celiskiler = kurali_atesle(secilen, bellek)
        atesleyenler.append(secilen)
        iz.append({
            "tur": tur,
            "catisma_kumesi": kume,
            "kural": secilen,
            "yeni_olgular": yeni_olgular,
            "celiskiler": celiskiler,
        })
    return iz


def ileri_zincirleme_calistir(hasta, bulanik_sonuc, kurallar, strateji="oncelik"):
    """Hasta olgularindan baslayip kurallari atesleyerek on tani ve hedef birimi bulur."""
    bellek = calisma_bellegi_olustur(hasta, bulanik_sonuc)
    normal_kurallar = [kurali_normallestir(kural) for kural in kurallar]
    iz = zincirleme_dongusu(normal_kurallar, bellek, hasta, bulanik_sonuc, strateji)

    tetiklenenler = []
    adimlar = []
    for kayit in iz:
        tetiklenenler.append(kayit["kural"]["id"])
        adimlar.append(f"Adim {kayit['tur']}: {kayit['kural']['id']} atesledi.")

    # hedef bulunamazsa hasta bulundugu yerde kalir (her zaman graf dugumu)
    return CikarimSonucu(
        on_tani=bellek.get("on_tani", "Kesin on tani konulamadi"),
        hedef_birim=bellek.get("hedef_birim", hasta.bulundugu_konum),
        tetiklenen_kurallar=tetiklenenler,
        aciklama_adimlari=adimlar,
    )
