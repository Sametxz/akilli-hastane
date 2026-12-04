from src.modul2_arama.graf import hastane_grafini_olustur
from src.modul2_arama.bilgisiz_arama import bfs_ara, dfs_ara, ucs_ara

graf = hastane_grafini_olustur()

for algoritma in (bfs_ara, dfs_ara, ucs_ara):
    sonuc = algoritma(graf, "Acil_Giris", "Ameliyathane")
    print(sonuc.algoritma_adi, sonuc.yol, "maliyet:", sonuc.toplam_maliyet, "genisletilen:", sonuc.genisletilen_dugum)