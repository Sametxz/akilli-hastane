# Modul 3: Rekabetci Arama, Oyun Agaci ve Minimax
# Sorumlu: Rol 5 (Rekabetci Arama & Minimax Sorumlusu)

from src.veri_yapilari import KaynakKarari


class OyunDugumu:
    """Kaynak paylasim oyun agacindaki her bir karar dugumunu temsil eder."""

    def __init__(self, durum, oyuncu, aksiyon=None, derinlik=0):
        self.durum = durum
        self.oyuncu = oyuncu          # "MAX" (Acil Vaka Triyaj) veya "MIN" (Planli Operasyon)
        self.aksiyon = aksiyon        # Bu dugume ulasmak icin secilen aksiyon
        self.derinlik = derinlik      # Kok dugumden itibaren derinlik (kok = 0)
        self.cocuklar = []
        self.deger = None             # Minimax / Alfa-Beta hesabi sonrasi skor


def gecerli_aksiyonlari_getir(durum, oyuncu):
    """Mevcut kaynak durumuna gore siradaki oyuncunun yapabilecegi aksiyonlari dondurur."""
    yb = durum["bos_yogun_bakim"]
    am = durum["bos_ameliyathane"]
    ekip = durum["hazir_cerrahi_ekip"]
    aksiyonlar = []

    if oyuncu == "MAX":
        # Acil Vaka Triyaj Masasi aksiyonlari
        if yb >= 1 and am >= 1 and ekip >= 1:
            aksiyonlar.append("Acil vakaya tam kaynak tahsis et (YB + Ameliyathane + Ekip)")
        if am >= 1 and ekip >= 1:
            aksiyonlar.append("Acil vakaya ameliyathane ve ekip tahsis et")
        if yb >= 1:
            aksiyonlar.append("Acil vakaya yogun bakim tahsis et")
        aksiyonlar.append("Acil vakayi gozlemde beklet")
    else:
        # Planli Operasyon Yonetimi aksiyonlari
        if am >= 1 and ekip >= 1:
            aksiyonlar.append("Planli ameliyat baslat (Ameliyathane + Ekip)")
        if yb >= 1:
            aksiyonlar.append("Planli hasta icin yogun bakim ayir")
        aksiyonlar.append("Planli operasyonu ertele")

    return aksiyonlar


def aksiyon_uygula(durum, oyuncu, aksiyon):
    """Secilen aksiyonu mevcut duruma uygular ve yeni bir durum sozlugu olusturur."""
    yeni = dict(durum)
    aciliyet = yeni["acil_vaka_skoru"]

    if oyuncu == "MAX":
        if aksiyon == "Acil vakaya tam kaynak tahsis et (YB + Ameliyathane + Ekip)":
            yeni["bos_yogun_bakim"] -= 1
            yeni["bos_ameliyathane"] -= 1
            yeni["hazir_cerrahi_ekip"] -= 1
            # Yuksek aciliyette tam mudahale en yuksek klinik faydayi saglar
            yeni["acil_fayda"] += aciliyet * 1.15
            yeni["planli_kayip"] += 38.0

        elif aksiyon == "Acil vakaya ameliyathane ve ekip tahsis et":
            yeni["bos_ameliyathane"] -= 1
            yeni["hazir_cerrahi_ekip"] -= 1
            yeni["acil_fayda"] += aciliyet * 0.85
            yeni["planli_kayip"] += 24.0

        elif aksiyon == "Acil vakaya yogun bakim tahsis et":
            yeni["bos_yogun_bakim"] -= 1
            yeni["acil_fayda"] += aciliyet * 0.65
            yeni["planli_kayip"] += 15.0

        else:  # Acil vakayi gozlemde beklet
            # Aciliyet yuksekse bekletmek ciddi risk (ceza) dogurur
            yeni["acil_fayda"] -= aciliyet * 0.55
            yeni["planli_kayip"] += 0.0

    else:
        if aksiyon == "Planli ameliyat baslat (Ameliyathane + Ekip)":
            yeni["bos_ameliyathane"] -= 1
            yeni["hazir_cerrahi_ekip"] -= 1
            # Planli operasyonun yapilmasi MIN acisindan kazanctir (sifir toplamli yapida MAX skorunu dusurur)
            yeni["planli_kazanc"] += 28.0

        elif aksiyon == "Planli hasta icin yogun bakim ayir":
            yeni["bos_yogun_bakim"] -= 1
            yeni["planli_kazanc"] += 16.0

        else:  # Planli operasyonu ertele
            yeni["planli_kazanc"] -= 10.0

    return yeni


def statik_degerlendir_varsayilan(durum, derinlik):
    """
    Sifir toplamli oyun agacinin yaprak dugumleri icin derinlige bagli
    statik degerlendirme fonksiyonu.
    Pozitif skorlar Acil Vaka Triyaj Masasi (MAX), negatif skorlar
    Planli Operasyon Yonetimi (MIN) lehinedir.
    """
    # Acil mudahale faydasindan planli operasyon kaybi ve MIN kazanci cikarilir
    net_skor = (
        durum["acil_fayda"]
        - durum["planli_kayip"]
        - durum["planli_kazanc"]
    )

    # Kalan kaynak rezervi acil durum esnekligi saglar
    kalan_rezerv = (
        durum["bos_yogun_bakim"] * 6.0
        + durum["bos_ameliyathane"] * 8.0
        + durum["hazir_cerrahi_ekip"] * 7.0
    )

    # Derinlik arttikca gecikme etkisi eklenir (erken cozum daha degerlidir)
    derinlik_etkisi = derinlik * 1.5

    return round(net_skor + kalan_rezerv - derinlik_etkisi, 2)


def _agaci_genislet(dugum, maks_derinlik):
    """Oyun agacini ozyinelemeli olarak maks_derinlik sinirina kadar kurar."""
    if dugum.derinlik >= maks_derinlik:
        return

    aksiyonlar = gecerli_aksiyonlari_getir(dugum.durum, dugum.oyuncu)
    sonraki_oyuncu = "MIN" if dugum.oyuncu == "MAX" else "MAX"

    for aksiyon in aksiyonlar:
        yeni_durum = aksiyon_uygula(dugum.durum, dugum.oyuncu, aksiyon)
        cocuk = OyunDugumu(
            durum=yeni_durum,
            oyuncu=sonraki_oyuncu,
            aksiyon=aksiyon,
            derinlik=dugum.derinlik + 1,
        )
        dugum.cocuklar.append(cocuk)
        _agaci_genislet(cocuk, maks_derinlik)


def oyun_agaci_olustur(kaynak_durumu, acil_vaka_skoru, derinlik=3):
    """
    Acil Vaka Triyaj Masasi (MAX) ile Planli Operasyon Yonetimi (MIN)
    arasindaki sifir toplamli kaynak paylasim oyun agacini olusturur.
    Rol 6 (Alfa-Beta budama) ayni kok dugum ve agac yapisini kullanabilir.
    """
    baslangic_durumu = {
        "bos_yogun_bakim": max(0, int(kaynak_durumu.bos_yogun_bakim)),
        "bos_ameliyathane": max(0, int(kaynak_durumu.bos_ameliyathane)),
        "hazir_cerrahi_ekip": max(0, int(kaynak_durumu.hazir_cerrahi_ekip)),
        "acil_vaka_skoru": float(acil_vaka_skoru),
        "acil_fayda": 0.0,
        "planli_kayip": 0.0,
        "planli_kazanc": 0.0,
    }

    kok = OyunDugumu(durum=baslangic_durumu, oyuncu="MAX", aksiyon=None, derinlik=0)
    _agaci_genislet(kok, max(1, int(derinlik)))
    return kok


def minimax(dugum, sayac, degerlendir_fn=None):
    """
    Klasik Minimax algoritmasi (sifirdan implementasyon).
    Her ziyaret edilen dugumde sayaci artirir ve dugumun optimal skorunu dondurur.
    """
    sayac["dugum"] += 1

    if degerlendir_fn is None:
        degerlendir_fn = statik_degerlendir_varsayilan

    # Yaprak dugum kontrolu
    if not dugum.cocuklar:
        dugum.deger = degerlendir_fn(dugum.durum, dugum.derinlik)
        return dugum.deger

    if dugum.oyuncu == "MAX":
        en_iyi_skor = float("-inf")
        for cocuk in dugum.cocuklar:
            skor = minimax(cocuk, sayac, degerlendir_fn)
            if skor > en_iyi_skor:
                en_iyi_skor = skor
        dugum.deger = en_iyi_skor
        return en_iyi_skor
    else:
        en_iyi_skor = float("inf")
        for cocuk in dugum.cocuklar:
            skor = minimax(cocuk, sayac, degerlendir_fn)
            if skor < en_iyi_skor:
                en_iyi_skor = skor
        dugum.deger = en_iyi_skor
        return en_iyi_skor


def minimax_karar_ver(kaynak_durumu, acil_vaka_skoru, derinlik=3, degerlendir_fn=None):
    """
    Oyun agacini olusturur, Minimax algoritmasini calistirir ve
    Acil Vaka Triyaj Masasi (MAX) icin en uygun aksiyonu KaynakKarari olarak dondurur.
    """
    kok = oyun_agaci_olustur(kaynak_durumu, acil_vaka_skoru, derinlik)
    sayac = {"dugum": 1}  # Kok dugum ziyaret edildi

    en_iyi_skor = float("-inf")
    en_iyi_aksiyon = "Acil vakayi gozlemde beklet"

    for cocuk in kok.cocuklar:
        skor = minimax(cocuk, sayac, degerlendir_fn)
        if skor > en_iyi_skor:
            en_iyi_skor = skor
            en_iyi_aksiyon = cocuk.aksiyon

    kok.deger = en_iyi_skor

    return KaynakKarari(
        secilen_aksiyon=en_iyi_aksiyon,
        en_iyi_skor=round(en_iyi_skor, 2),
        minimax_dugum_sayisi=sayac["dugum"],
        alfabeta_dugum_sayisi=0,
    )
