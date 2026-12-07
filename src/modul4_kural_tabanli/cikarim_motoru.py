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


def olgulari_yaz(olgular):
    parcalar = []
    for olgu, deger in olgular.items():
        parcalar.append(f"{olgu}={deger}")
    return ", ".join(parcalar)


def girdi_satiri(bellek):
    return (
        f"Girdi olgulari: yas={bellek['yas']}, ates={bellek['ates']}, nabiz={bellek['nabiz']}, "
        f"tansiyon={bellek['tansiyon_buyuk']}/{bellek['tansiyon_kucuk']}, "
        f"agri={bellek['agri_seviyesi']}, gogus_agrisi={bellek['gogus_agrisi']}, "
        f"aciliyet_skoru={bellek['aciliyet_skoru']}, risk_seviyesi={bellek['risk_seviyesi']}"
    )


def kosul_metni(kosul, bellek):
    olgu, islem, deger = kosul
    if islem == "==":
        return f"{olgu}={bellek[olgu]}"
    return f"{olgu}={bellek[olgu]} {islem} {deger}"


def adim_satiri(kayit, bellek):
    kural = kayit["kural"]
    satir = f"Adim {kayit['tur']}: {kural['id']} atesledi (oncelik {kural['oncelik']})."
    if kural["aciklama"]:
        satir += f" Kural: {kural['aciklama']}."
    if len(kural["kosullar"]) > 0:
        metinler = []
        for kosul in kural["kosullar"]:
            metinler.append(kosul_metni(kosul, bellek))
        satir += " Cunku " + " VE ".join(metinler) + "."
    if kayit["yeni_olgular"]:
        return satir + " Yeni olgu: " + olgulari_yaz(kayit["yeni_olgular"])
    return satir + " Yeni olgu yok."


def secim_nedeni(strateji, esitlik_var):
    if strateji == "sira":
        return "listede daha sonra"
    neden = "daha dusuk oncelikli"
    if strateji == "ozgulluk":
        neden = "daha az kosullu"
    if esitlik_var:
        neden += " veya esit (esitlikte listede ilk gelen secilir)"
    return neden


def catisma_satiri(sira, iz, strateji):
    kayit = iz[sira]
    secilen = kayit["kural"]
    digerleri = []
    celisenler = []
    esitlik_var = False
    # kumedeki diger kurallar sonraki turlarda ateslenir
    for sonraki in iz[sira + 1:]:
        kural = sonraki["kural"]
        if kural not in kayit["catisma_kumesi"]:
            continue
        digerleri.append(f"{kural['id']} ({kural['oncelik']})")
        if kural_kriteri(kural, strateji) == kural_kriteri(secilen, strateji):
            esitlik_var = True
        if "hedef_birim" in kayit["yeni_olgular"] and "hedef_birim" in sonraki["celiskiler"]:
            celisenler.append(kural["id"])
    satir = f"Catisma (tur {kayit['tur']}): {secilen['id']} ({secilen['oncelik']}) secildi; "
    satir += " ve ".join(digerleri) + " de tetiklendi ama " + secim_nedeni(strateji, esitlik_var)
    if celisenler:
        satir += ", hedef_birim degistirilmedi -> CELISKI kaydi: " + ", ".join(celisenler)
    return satir


def celiski_satirlari(kayit, bellek):
    satirlar = []
    for olgu, deger in kayit["celiskiler"].items():
        satirlar.append(
            f"CELISKI: {kayit['kural']['id']} kurali {olgu}={deger} yazmak istedi, "
            f"mevcut deger korundu ({olgu}={bellek[olgu]})"
        )
    return satirlar


def olguyu_ureten_kayit(olgu, iz):
    for kayit in iz:
        if olgu in kayit["yeni_olgular"]:
            return kayit
    return None


def nasil_zinciri(olgu, bellek, iz, girinti=1):
    bosluk = "  " * girinti
    kayit = olguyu_ureten_kayit(olgu, iz)
    if kayit is None:
        return [f"{bosluk}{olgu}={bellek[olgu]} (girdi olgusu)"]
    kural = kayit["kural"]
    satirlar = [f"{bosluk}{olgu}={bellek[olgu]} <- {kural['id']}: {kural['aciklama']}"]
    if kural["kosul"] is not None:
        satirlar.append(f"{bosluk}  {kural['id']} kosulu girdi olgulariyla saglandi")
    # her kosulun dayandigi olguya kadar geriye in
    for kosul in kural["kosullar"]:
        satirlar.extend(nasil_zinciri(kosul[0], bellek, iz, girinti + 1))
    return satirlar


def neden_ozeti(bellek, iz, hasta):
    if "hedef_birim" in bellek:
        return ["NEDEN? Hedef birim: " + bellek["hedef_birim"]] + nasil_zinciri("hedef_birim", bellek, iz)
    if len(iz) == 0:
        neden = "hicbir kuralin kosulu saglanmadi"
    else:
        neden = "ateslenen kurallar hedef_birim uretmedi"
    return [f"NEDEN? {neden}; hasta bulundugu konumda kaldi ({hasta.bulundugu_konum})"]


def aciklama_olustur(kurallar, bellek, iz, hasta, strateji):
    adimlar = [girdi_satiri(bellek)]
    for sira in range(len(iz)):
        if len(iz[sira]["catisma_kumesi"]) > 1:
            adimlar.append(catisma_satiri(sira, iz, strateji))
        adimlar.append(adim_satiri(iz[sira], bellek))
    for kural in kurallar:
        if not kosulu_var_mi(kural):
            adimlar.append(f"UYARI: {kural['id']} kuralinin kosulu yok, atlandi")
    for kayit in iz:
        adimlar.extend(celiski_satirlari(kayit, bellek))
    adimlar.extend(neden_ozeti(bellek, iz, hasta))
    return adimlar


def ileri_zincirleme_calistir(hasta, bulanik_sonuc, kurallar, strateji="oncelik"):
    """Hasta olgularindan baslayip kurallari atesleyerek on tani ve hedef birimi bulur."""
    bellek = calisma_bellegi_olustur(hasta, bulanik_sonuc)
    normal_kurallar = [kurali_normallestir(kural) for kural in kurallar]
    iz = zincirleme_dongusu(normal_kurallar, bellek, hasta, bulanik_sonuc, strateji)

    adimlar = aciklama_olustur(normal_kurallar, bellek, iz, hasta, strateji)
    tetiklenenler = []
    for kayit in iz:
        tetiklenenler.append(kayit["kural"]["id"])

    # hedef bulunamazsa hasta bulundugu yerde kalir (her zaman graf dugumu)
    return CikarimSonucu(
        on_tani=bellek.get("on_tani", "Kesin on tani konulamadi"),
        hedef_birim=bellek.get("hedef_birim", hasta.bulundugu_konum),
        tetiklenen_kurallar=tetiklenenler,
        aciklama_adimlari=adimlar,
    )


def kurali_kanitla(kural, bellek, hasta, bulanik_sonuc, kurallar, ziyaret_edilen, adimlar, girinti):
    bosluk = "  " * girinti
    adimlar.append(f"{bosluk}{kural['id']} deneniyor: {kural['aciklama']}")
    if kural["kosul"] is not None:
        if not kural["kosul"](hasta, bulanik_sonuc):
            adimlar.append(f"{bosluk}  {kural['id']} kosulu girdi olgulariyla saglanmadi")
            return "yanlis"
        adimlar.append(f"{bosluk}  {kural['id']} kosulu girdi olgulariyla saglandi")
    sonuc = "dogru"
    for alt_hedef in kural["kosullar"]:
        durum = hedefi_kanitla(
            alt_hedef, bellek, hasta, bulanik_sonuc, kurallar,
            ziyaret_edilen, adimlar, girinti + 1, kural["id"],
        )
        if durum == "yanlis":
            return "yanlis"
        if durum == "bilinmiyor":
            sonuc = "bilinmiyor"
    return sonuc


def hedefi_kanitla(hedef, bellek, hasta, bulanik_sonuc, kurallar, ziyaret_edilen, adimlar, girinti, isteyen):
    olgu, islem, deger = hedef
    bosluk = "  " * girinti
    if isteyen is None:
        satir = f"{bosluk}HEDEF {olgu} {islem} {deger}"
    else:
        satir = f"{bosluk}ALT HEDEF {olgu} {islem} {deger} ({isteyen} icin gerekli)"
    if olgu in bellek:
        saglandi = kosul_saglandi_mi(bellek, hedef)
        durum = "dogru" if saglandi else "yanlis"
        adimlar.append(f"{satir}: {durum} (girdi olgusu {olgu}={bellek[olgu]})")
        return durum
    # ayni hedef zaten kanitlanmaya calisiliyorsa dongu var
    if hedef in ziyaret_edilen:
        adimlar.append(f"{satir}: bilinmiyor (dongu)")
        return "bilinmiyor"

    adimlar.append(satir)
    sonuc = None
    for kural in kurallar:
        if olgu not in kural["sonuclar"] or not kosulu_var_mi(kural):
            continue
        if not kosul_saglandi_mi(kural["sonuclar"], hedef):
            continue
        yeni_ziyaret = set(ziyaret_edilen)
        yeni_ziyaret.add(hedef)
        durum = kurali_kanitla(
            kural, bellek, hasta, bulanik_sonuc, kurallar,
            yeni_ziyaret, adimlar, girinti + 1,
        )
        if durum == "dogru":
            adimlar.append(f"{bosluk}{olgu} kanitlandi ({kural['id']})")
            return "dogru"
        # bir kural bilinmiyorsa hedef icin yanlis denemez
        if sonuc != "bilinmiyor":
            sonuc = durum
    if sonuc is None:
        adimlar.append(f"{bosluk}  {olgu} bilinmiyor (girdi degil, ureten kural yok)")
        return "bilinmiyor"
    return sonuc


def geri_zincirleme_calistir(hedef_olgu, hedef_deger, hasta, bulanik_sonuc, kurallar):
    """Hedeften geriye giderek kanit arar, girintili kanit adimlarini dondurur."""
    bellek = calisma_bellegi_olustur(hasta, bulanik_sonuc)
    normal_kurallar = [kurali_normallestir(kural) for kural in kurallar]
    adimlar = []
    durum = hedefi_kanitla(
        (hedef_olgu, "==", hedef_deger), bellek, hasta, bulanik_sonuc,
        normal_kurallar, set(), adimlar, 0, None,
    )
    sonuclar = {"dogru": "kanitlandi", "yanlis": "kanitlanamadi", "bilinmiyor": "bilinmiyor"}
    adimlar.append(f"SONUC: {hedef_olgu}={hedef_deger} {sonuclar[durum]}")
    # kanitlanan hedef, cakisma cozumunde baska kurala yenilmis olabilir
    zincirleme_dongusu(normal_kurallar, bellek, hasta, bulanik_sonuc, "oncelik")
    if durum == "dogru" and hedef_olgu not in bellek:
        adimlar.append(f"NOT: ileri zincirleme cakisma nedeniyle {hedef_olgu} olgusunu uretmedi")
    elif durum == "dogru" and bellek[hedef_olgu] != hedef_deger:
        adimlar.append(f"NOT: ileri zincirleme cakismada {hedef_olgu}={bellek[hedef_olgu]} secti")
    return adimlar
