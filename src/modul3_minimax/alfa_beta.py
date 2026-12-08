# Modul 3: Alfa-Beta Budama, Statik Degerlendirme ve Performans Analizi
# Sorumlu: Rol 6 (Alfa-Beta Budama & Analiz Sorumlusu)

from math import inf

from src.modul3_minimax.oyun_agaci import oyun_agaci_olustur
from src.veri_yapilari import KaynakKarari


def statik_degerlendir(durum, derinlik):
    """Agacin derinlik sinirina veya yaprak dugume gelindiginde durum skoru uretir."""
    acil_fayda = durum.get("acil_fayda", 0.0)
    planli_kayip = durum.get("planli_kayip", 0.0)
    planli_kazanc = durum.get("planli_kazanc", 0.0)
    net_skor = acil_fayda - planli_kayip - planli_kazanc

    yogun_bakim = durum.get("bos_yogun_bakim", 0)
    ameliyathane = durum.get("bos_ameliyathane", 0)
    cerrahi_ekip = durum.get("hazir_cerrahi_ekip", 0)

    kalan_rezerv = (
        (yogun_bakim * 6.0) + (ameliyathane * 8.0) + (cerrahi_ekip * 7.0)
    )
    derinlik_etkisi = derinlik * 1.5
    return round(float(net_skor + kalan_rezerv - derinlik_etkisi), 2)


def _alfa_beta_gezin(dugum, alpha, beta, sayac):
    """Oyun agacinda Alfa-Beta budama ile en iyi degeri bulur ve gezilen dugumu sayar."""
    sayac["gezilen"] += 1

    if len(dugum.cocuklar) == 0:
        skor = statik_degerlendir(dugum.durum, dugum.derinlik)
        dugum.deger = skor
        return skor

    if dugum.oyuncu == "MAX":
        en_iyi = -inf
        for cocuk in dugum.cocuklar:
            deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
            if deger > en_iyi:
                en_iyi = deger
            if en_iyi > alpha:
                alpha = en_iyi
            if beta <= alpha:
                break
        dugum.deger = en_iyi
        return en_iyi
    else:
        en_iyi = inf
        for cocuk in dugum.cocuklar:
            deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
            if deger < en_iyi:
                en_iyi = deger
            if en_iyi < beta:
                beta = en_iyi
            if beta <= alpha:
                break
        dugum.deger = en_iyi
        return en_iyi


def alfabeta_karar_ver(
    kaynak_durumu, acil_vaka_skoru, derinlik=3, minimax_dugum_sayisi=0
):
    """Rol 5'in kurdugu oyun agaci uzerinde Alfa-Beta budama calistirip KaynakKarari dondurur."""
    kok = oyun_agaci_olustur(kaynak_durumu, acil_vaka_skoru, derinlik=derinlik)
    sayac = {"gezilen": 1}

    alpha = -inf
    beta = inf
    en_iyi_skor = -inf
    secilen_aksiyon = "Acil vakayi gozlemde beklet"

    for cocuk in kok.cocuklar:
        deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
        if deger > en_iyi_skor:
            en_iyi_skor = deger
            secilen_aksiyon = cocuk.aksiyon
        if en_iyi_skor > alpha:
            alpha = en_iyi_skor

    kok.deger = en_iyi_skor

    return KaynakKarari(
        secilen_aksiyon=secilen_aksiyon,
        en_iyi_skor=en_iyi_skor,
        minimax_dugum_sayisi=minimax_dugum_sayisi,
        alfabeta_dugum_sayisi=sayac["gezilen"],
    )
