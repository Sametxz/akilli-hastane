# Modül 3: Alfa-Beta Budama, Statik Degerlendirme ve Performans Analizi
# Sorumlu: Rol 6 (Alfa-Beta Budama & Analiz Sorumlusu)

from math import inf

from src.modul3_minimax.oyun_agaci import oyun_agaci_olustur
from src.veri_yapilari import KaynakKarari


def statik_degerlendir(durum, derinlik):
  """Agacin derinlik sinirina veya yaprak dugume gelindiginde durum skoru uretir."""
  if not isinstance(durum, dict):
    return 0.0

  yogun_bakim = durum.get("yogun_bakim", durum.get("yb", 0))
  ameliyathane = durum.get("ameliyathane", durum.get("am", 0))
  ambulans = durum.get("ambulans", durum.get("amb", 0))

  # Pozitif skor MAX (acil vaka onceligi), negatif skor kaynak kisiti/koruma lehine
  kaynak_puani = (yogun_bakim * 10.0) + (ameliyathane * 6.0) + (ambulans * 4.0)
  derinlik_etkisi = derinlik * 0.5
  return float(kaynak_puani - derinlik_etkisi)


def _alfa_beta_gezin(dugum, alpha, beta, sayac):
  """Oyun agacinda Alfa-Beta budama ile en iyi degeri bulur ve gezilen dugumu sayar."""
  sayac["gezilen"] += 1

  # Yaprak veya derinlik siniri (cocuk yoksa)
  cocuklar = getattr(dugum, "cocuklar", None) or []
  if len(cocuklar) == 0:
    durum = getattr(dugum, "durum", {})
    derinlik = getattr(dugum, "derinlik", 0)
    skor = statik_degerlendir(durum, derinlik)
    if hasattr(dugum, "deger"):
      dugum.deger = skor
    return skor

  oyuncu = getattr(dugum, "oyuncu", "MAX")

  if oyuncu == "MAX":
    en_iyi = -inf
    for cocuk in cocuklar:
      deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
      if deger > en_iyi:
        en_iyi = deger
      if en_iyi > alpha:
        alpha = en_iyi
      if beta <= alpha:
        break
    if hasattr(dugum, "deger"):
      dugum.deger = en_iyi
    return en_iyi
  else:
    en_iyi = inf
    for cocuk in cocuklar:
      deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
      if deger < en_iyi:
        en_iyi = deger
      if en_iyi < beta:
        beta = en_iyi
      if beta <= alpha:
        break
    if hasattr(dugum, "deger"):
      dugum.deger = en_iyi
    return en_iyi


def alfabeta_karar_ver(
    kaynak_durumu, acil_vaka_skoru, derinlik=3, minimax_dugum_sayisi=0
):
  """Rol 5'in kurdugu oyun agaci uzerinde Alfa-Beta budama calistirip KaynakKarari dondurur."""
  kok = oyun_agaci_olustur(kaynak_durumu, acil_vaka_skoru, derinlik=derinlik)
  sayac = {"gezilen": 0}

  cocuklar = getattr(kok, "cocuklar", None) or []
  if len(cocuklar) == 0:
    skor = statik_degerlendir(
        getattr(kok, "durum", kaynak_durumu), getattr(kok, "derinlik", 0)
    )
    return KaynakKarari(
        secilen_aksiyon="Acil vakaya yogun bakim tahsis et",
        en_iyi_skor=skor,
        minimax_dugum_sayisi=minimax_dugum_sayisi,
        alfabeta_dugum_sayisi=1,
    )

  alpha = -inf
  beta = inf
  en_iyi_skor = -inf
  secilen_aksiyon = getattr(cocuklar[0], "aksiyon", None) or str(cocuklar[0])

  for cocuk in cocuklar:
    deger = _alfa_beta_gezin(cocuk, alpha, beta, sayac)
    if deger > en_iyi_skor:
      en_iyi_skor = deger
      secilen_aksiyon = getattr(cocuk, "aksiyon", None) or str(cocuk)
    if en_iyi_skor > alpha:
      alpha = en_iyi_skor

  sayac["gezilen"] += 1  # Kok dugum de sayilsin

  return KaynakKarari(
      secilen_aksiyon=secilen_aksiyon,
      en_iyi_skor=en_iyi_skor,
      minimax_dugum_sayisi=minimax_dugum_sayisi,
      alfabeta_dugum_sayisi=sayac["gezilen"],
  )
