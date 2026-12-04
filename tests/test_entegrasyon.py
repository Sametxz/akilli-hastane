import unittest

from src.veri_yapilari import Hasta, KaynakDurumu
from src.sistem_koordinatoru import SistemKoordinatoru


class TestEntegrasyon(unittest.TestCase):
    def setUp(self):
        self.koordinator = SistemKoordinatoru()

    def test_tam_akisi_calistir(self):
        hasta = Hasta(
            ad="Test Hasta",
            yas=55,
            ates=38.5,
            nabiz=110,
            tansiyon_buyuk=145,
            tansiyon_kucuk=90,
            agri_seviyesi=7,
            gogus_agrisi=True,
            bulundugu_konum="Acil_Giris",
        )
        kaynak = KaynakDurumu(bos_yogun_bakim=1, bos_ameliyathane=1, hazir_cerrahi_ekip=1)

        sonuc = self.koordinator.acil_vaka_isle(hasta, kaynak)

        self.assertIn("bulanik_sonuc", sonuc)
        self.assertIn("cikarim_sonucu", sonuc)
        self.assertIn("kaynak_karari", sonuc)
        self.assertIn("arama_sonuclari", sonuc)
        self.assertEqual(len(sonuc["arama_sonuclari"]), 5)

    def test_farkli_senaryolar(self):
        senaryolar = [
            (
                Hasta("Hasta A", 22, 36.8, 72, 120, 80, 1, False, "Acil_Giris"),
                KaynakDurumu(2, 2, 2),
            ),
            (
                Hasta("Hasta B", 70, 39.0, 125, 160, 100, 9, True, "Acil_Giris"),
                KaynakDurumu(0, 1, 1),
            ),
        ]
        for hasta, kaynak in senaryolar:
            sonuc = self.koordinator.acil_vaka_isle(hasta, kaynak)
            self.assertIsNotNone(sonuc["bulanik_sonuc"].aciliyet_skoru)
            self.assertIsNotNone(sonuc["kaynak_karari"].secilen_aksiyon)


if __name__ == "__main__":
    unittest.main()
