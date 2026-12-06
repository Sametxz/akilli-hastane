import inspect
import tkinter as tk
from tkinter import ttk, messagebox

from src.veri_yapilari import Hasta, KaynakDurumu
from src.sistem_koordinatoru import SistemKoordinatoru


SENARYOLAR = {
    "Senaryo 1: Kritik Gogus Agrisi (Varsayilan)": {
        "hasta": Hasta(
            ad="Ahmet Yilmaz",
            yas=62,
            ates=38.6,
            nabiz=118,
            tansiyon_buyuk=150,
            tansiyon_kucuk=95,
            agri_seviyesi=8,
            gogus_agrisi=True,
            bulundugu_konum="Acil_Giris",
        ),
        "kaynak": KaynakDurumu(bos_yogun_bakim=1, bos_ameliyathane=1, hazir_cerrahi_ekip=1),
        "derinlik": 3,
    },
    "Senaryo 2: Yuksek Ates & Tasikardi": {
        "hasta": Hasta(
            ad="Ayse Kaya",
            yas=34,
            ates=39.2,
            nabiz=102,
            tansiyon_buyuk=125,
            tansiyon_kucuk=80,
            agri_seviyesi=5,
            gogus_agrisi=False,
            bulundugu_konum="Acil_Giris",
        ),
        "kaynak": KaynakDurumu(bos_yogun_bakim=2, bos_ameliyathane=1, hazir_cerrahi_ekip=2),
        "derinlik": 3,
    },
    "Senaryo 3: Dusuk Risk & Sinirli Kaynak": {
        "hasta": Hasta(
            ad="Mehmet Demir",
            yas=25,
            ates=37.0,
            nabiz=76,
            tansiyon_buyuk=118,
            tansiyon_kucuk=75,
            agri_seviyesi=2,
            gogus_agrisi=False,
            bulundugu_konum="Acil_Giris",
        ),
        "kaynak": KaynakDurumu(bos_yogun_bakim=0, bos_ameliyathane=0, hazir_cerrahi_ekip=1),
        "derinlik": 3,
    },
}


class AkilliHastaneGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Akilli Hastane - GUI & Test Paneli (Rol 10)")
        self.root.geometry("1120x780")
        self.koordinator = SistemKoordinatoru()
        self.son_arama_sonuclari = []
        self._arayuz_olustur()
        self._senaryo_yukle(list(SENARYOLAR.keys())[0])
        self.calistir()

    def _vaka_isle_guvenli(self, hasta, kaynak, derinlik=3, sezgisel="manhattan"):
        sig = inspect.signature(self.koordinator.acil_vaka_isle)
        kwargs = {}
        if "sezgisel" in sig.parameters:
            kwargs["sezgisel"] = sezgisel
        return self.koordinator.acil_vaka_isle(hasta, kaynak, derinlik, **kwargs)

    def _arayuz_olustur(self):
        ust = ttk.LabelFrame(self.root, text="Test Senaryosu & Kontrol", padding=8)
        ust.pack(fill=tk.X, padx=10, pady=6)

        ttk.Label(ust, text="Senaryo:").pack(side=tk.LEFT, padx=(0, 6))
        self.senaryo_var = tk.StringVar()
        combo = ttk.Combobox(
            ust,
            textvariable=self.senaryo_var,
            values=list(SENARYOLAR.keys()),
            state="readonly",
            width=40,
        )
        combo.pack(side=tk.LEFT, padx=(0, 8))
        combo.bind("<<ComboboxSelected>>", self._senaryo_secildi)

        ttk.Label(ust, text="Sezgisel:").pack(side=tk.LEFT, padx=(4, 4))
        self.sezgisel_var = tk.StringVar(value="manhattan")
        sezgisel_combo = ttk.Combobox(
            ust,
            textvariable=self.sezgisel_var,
            values=["manhattan", "sld"],
            state="readonly",
            width=11,
        )
        sezgisel_combo.pack(side=tk.LEFT, padx=(0, 8))
        sezgisel_combo.bind("<<ComboboxSelected>>", lambda _e: self.calistir())

        ttk.Button(ust, text="Calistir", command=self.calistir).pack(side=tk.LEFT, padx=4)
        ttk.Button(ust, text="Tum Senaryolari Test Et", command=self.tum_senaryolari_test_et).pack(side=tk.LEFT, padx=4)
        ttk.Button(ust, text="PEAS & Ortam", command=self.peas_penceresi_ac).pack(side=tk.LEFT, padx=4)

        hasta_frame = ttk.LabelFrame(self.root, text="Hasta Bilgileri", padding=8)
        hasta_frame.pack(fill=tk.X, padx=10, pady=4)

        self.fields = {}
        alanlar = [
            ("ad", "Ad Soyad:", 16),
            ("yas", "Yas:", 6),
            ("ates", "Ates:", 7),
            ("nabiz", "Nabiz:", 7),
            ("tansiyon_buyuk", "Tansiyon Buyuk:", 7),
            ("tansiyon_kucuk", "Tansiyon Kucuk:", 7),
            ("agri_seviyesi", "Agri (0-10):", 6),
            ("bulundugu_konum", "Konum:", 14),
        ]
        for idx, (key, etiket, genislik) in enumerate(alanlar):
            row = idx // 4
            col = (idx % 4) * 2
            ttk.Label(hasta_frame, text=etiket).grid(row=row, column=col, sticky=tk.W, padx=(6, 3), pady=2)
            var = tk.StringVar()
            if key == "bulundugu_konum":
                dugumler = sorted(self.koordinator.graf.komsular.keys())
                ttk.Combobox(
                    hasta_frame,
                    textvariable=var,
                    values=dugumler,
                    state="readonly",
                    width=genislik,
                ).grid(row=row, column=col + 1, sticky=tk.W, padx=(0, 10), pady=2)
            else:
                ttk.Entry(hasta_frame, textvariable=var, width=genislik).grid(row=row, column=col + 1, sticky=tk.W, padx=(0, 10), pady=2)
            self.fields[key] = var

        self.gogus_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(hasta_frame, text="Gogus Agrisi", variable=self.gogus_var).grid(row=2, column=0, sticky=tk.W, padx=6, pady=4)

        ttk.Label(hasta_frame, text="Bos YB:").grid(row=2, column=2, sticky=tk.E, padx=3)
        self.yb_var = tk.StringVar(value="1")
        ttk.Entry(hasta_frame, textvariable=self.yb_var, width=5).grid(row=2, column=3, sticky=tk.W)

        ttk.Label(hasta_frame, text="Bos Ameliyat:").grid(row=2, column=4, sticky=tk.E, padx=3)
        self.am_var = tk.StringVar(value="1")
        ttk.Entry(hasta_frame, textvariable=self.am_var, width=5).grid(row=2, column=5, sticky=tk.W)

        ttk.Label(hasta_frame, text="Cerrah Ekip:").grid(row=2, column=6, sticky=tk.E, padx=3)
        self.ek_var = tk.StringVar(value="1")
        ttk.Entry(hasta_frame, textvariable=self.ek_var, width=5).grid(row=2, column=7, sticky=tk.W)

        ozet_frame = ttk.LabelFrame(self.root, text="Triyaj, Kural Cikarimi & Kaynak Karari", padding=8)
        ozet_frame.pack(fill=tk.X, padx=10, pady=4)

        ozet_scroll = ttk.Scrollbar(ozet_frame, orient=tk.VERTICAL)
        self.ozet_text = tk.Text(
            ozet_frame,
            height=10,
            wrap=tk.WORD,
            font=("Consolas", 10),
            yscrollcommand=ozet_scroll.set,
        )
        ozet_scroll.config(command=self.ozet_text.yview)
        ozet_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.ozet_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tablo_frame = ttk.LabelFrame(
            self.root,
            text="Arama Algoritmalari Karsilastirmasi (OPEN/CLOSED detayi icin satira tiklayin)",
            padding=8,
        )
        tablo_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        kolonlar = ("algoritma", "yol", "maliyet", "dugum", "open_closed", "sure")
        self.tree = ttk.Treeview(tablo_frame, columns=kolonlar, show="headings", height=6)
        self.tree.heading("algoritma", text="Algoritma")
        self.tree.heading("yol", text="Yol")
        self.tree.heading("maliyet", text="Maliyet")
        self.tree.heading("dugum", text="Genisletilen")
        self.tree.heading("open_closed", text="OPEN / CLOSED")
        self.tree.heading("sure", text="Sure (ms)")

        self.tree.column("algoritma", width=130, stretch=False)
        self.tree.column("yol", width=620, stretch=False)
        self.tree.column("maliyet", width=70, anchor=tk.E, stretch=False)
        self.tree.column("dugum", width=90, anchor=tk.E, stretch=False)
        self.tree.column("open_closed", width=105, anchor=tk.CENTER, stretch=False)
        self.tree.column("sure", width=80, anchor=tk.E, stretch=False)

        x_scroll = ttk.Scrollbar(tablo_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(xscrollcommand=x_scroll.set)
        self.tree.pack(fill=tk.BOTH, expand=True)
        x_scroll.pack(fill=tk.X)
        self.tree.bind("<<TreeviewSelect>>", self._arama_detayi_goster)

        log_frame = ttk.LabelFrame(self.root, text="Test & Senaryo Logu", padding=6)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(2, 8))

        log_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL)
        self.log_text = tk.Text(
            log_frame,
            height=6,
            wrap=tk.WORD,
            font=("Consolas", 10),
            yscrollcommand=log_scroll.set,
        )
        log_scroll.config(command=self.log_text.yview)
        log_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _senaryo_secildi(self, _event=None):
        self._senaryo_yukle(self.senaryo_var.get())
        self.calistir()

    def _senaryo_yukle(self, ad):
        if ad not in SENARYOLAR:
            return
        self.senaryo_var.set(ad)
        veri = SENARYOLAR[ad]
        h = veri["hasta"]
        k = veri["kaynak"]

        self.fields["ad"].set(h.ad)
        self.fields["yas"].set(str(h.yas))
        self.fields["ates"].set(str(h.ates))
        self.fields["nabiz"].set(str(h.nabiz))
        self.fields["tansiyon_buyuk"].set(str(h.tansiyon_buyuk))
        self.fields["tansiyon_kucuk"].set(str(h.tansiyon_kucuk))
        self.fields["agri_seviyesi"].set(str(h.agri_seviyesi))
        self.fields["bulundugu_konum"].set(h.bulundugu_konum)
        self.gogus_var.set(bool(h.gogus_agrisi))

        self.yb_var.set(str(k.bos_yogun_bakim))
        self.am_var.set(str(k.bos_ameliyathane))
        self.ek_var.set(str(k.hazir_cerrahi_ekip))

    def _formdan_veri_al(self):
        try:
            yas = int(self.fields["yas"].get())
            ates = float(self.fields["ates"].get())
            nabiz = int(self.fields["nabiz"].get())
            tansiyon_buyuk = int(self.fields["tansiyon_buyuk"].get())
            tansiyon_kucuk = int(self.fields["tansiyon_kucuk"].get())
            agri_seviyesi = float(self.fields["agri_seviyesi"].get())
            bos_yb = int(self.yb_var.get())
            bos_am = int(self.am_var.get())
            hazir_ekip = int(self.ek_var.get())
        except ValueError:
            raise ValueError("Sayisal alanlara gecerli sayilar girilmelidir.")

        if yas < 0 or yas > 130:
            raise ValueError("Yas 0 ile 130 arasinda olmalidir.")
        if ates < 30.0 or ates > 45.0:
            raise ValueError("Ates 30.0 ile 45.0 arasinda olmalidir.")
        if nabiz < 20 or nabiz > 250:
            raise ValueError("Nabiz 20 ile 250 arasinda olmalidir.")
        if tansiyon_buyuk <= tansiyon_kucuk or tansiyon_kucuk <= 0:
            raise ValueError("Buyuk tansiyon kucuk tansiyondan buyuk ve pozitif olmalidir.")
        if agri_seviyesi < 0 or agri_seviyesi > 10:
            raise ValueError("Agri seviyesi 0 ile 10 arasinda olmalidir.")
        if bos_yb < 0 or bos_am < 0 or hazir_ekip < 0:
            raise ValueError("Kaynak sayilari negatif olamaz.")

        konum = self.fields["bulundugu_konum"].get().strip() or "Acil_Giris"
        if konum not in self.koordinator.graf.komsular:
            raise ValueError(f"Gecersiz konum: {konum}")

        hasta = Hasta(
            ad=self.fields["ad"].get().strip() or "Anonim",
            yas=yas,
            ates=ates,
            nabiz=nabiz,
            tansiyon_buyuk=tansiyon_buyuk,
            tansiyon_kucuk=tansiyon_kucuk,
            agri_seviyesi=agri_seviyesi,
            gogus_agrisi=self.gogus_var.get(),
            bulundugu_konum=konum,
        )
        kaynak = KaynakDurumu(
            bos_yogun_bakim=bos_yb,
            bos_ameliyathane=bos_am,
            hazir_cerrahi_ekip=hazir_ekip,
        )
        return hasta, kaynak

    def calistir(self):
        try:
            hasta, kaynak = self._formdan_veri_al()
            sezgisel = self.sezgisel_var.get()
            sonuc = self._vaka_isle_guvenli(hasta, kaynak, sezgisel=sezgisel)
            self._sonuclari_goster(sonuc)
            self._log(
                f"[OK] {hasta.ad} ({sezgisel}) -> Risk: {sonuc['bulanik_sonuc'].risk_seviyesi}, "
                f"Birim: {sonuc['cikarim_sonucu'].hedef_birim}"
            )
        except Exception as exc:
            self._log(f"[HATA] {exc}")
            messagebox.showerror("Girdi veya Calistirma Hatasi", str(exc))

    def tum_senaryolari_test_et(self):
        sezgisel = self.sezgisel_var.get()
        self._log(f"=== Tum Senaryolar Baslatildi (Sezgisel: {sezgisel}) ===")
        for ad, veri in SENARYOLAR.items():
            try:
                sonuc = self._vaka_isle_guvenli(
                    veri["hasta"], veri["kaynak"], veri["derinlik"], sezgisel=sezgisel
                )
                self._log(
                    f"[BASARILI] {ad} | Skor: {sonuc['bulanik_sonuc'].aciliyet_skoru:.1f} | "
                    f"Birim: {sonuc['cikarim_sonucu'].hedef_birim} | "
                    f"Aksiyon: {sonuc['kaynak_karari'].secilen_aksiyon}"
                )
            except Exception as exc:
                self._log(f"[HATA] {ad} -> {exc}")
        self._senaryo_yukle(list(SENARYOLAR.keys())[0])
        self.calistir()

    def peas_penceresi_ac(self):
        pencere = tk.Toplevel(self.root)
        pencere.title("Modul 1: PEAS Analizi ve Ortam Karakterizasyonu")
        pencere.geometry("820x560")

        scroll = ttk.Scrollbar(pencere, orient=tk.VERTICAL)
        metin = tk.Text(pencere, wrap=tk.WORD, font=("Consolas", 10), yscrollcommand=scroll.set)
        scroll.config(command=metin.yview)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        metin.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        satirlar = ["=== PEAS ANALIZI ==="]
        for ajan, bilesenler in self.koordinator.peas.items():
            satirlar.append(f"\n[{ajan}]")
            for baslik, aciklama in bilesenler.items():
                satirlar.append(f"  - {baslik}: {aciklama}")

        satirlar.append("\n=== ORTAM KARAKTERIZASYONU ===")
        for ozellik, aciklama in self.koordinator.ortam.items():
            satirlar.append(f"  - {ozellik}: {aciklama}")

        metin.insert(tk.END, "\n".join(satirlar))
        metin.config(state=tk.DISABLED)

    def _arama_detayi_goster(self, _event=None):
        secim = self.tree.selection()
        if not secim:
            return
        indeks = self.tree.index(secim[0])
        if indeks < len(self.son_arama_sonuclari):
            arama = self.son_arama_sonuclari[indeks]
            yol_str = " -> ".join(arama.yol) if arama.yol else "-"
            self._log(
                f"[{arama.algoritma_adi}] Yol: {yol_str}\n"
                f"  OPEN ({len(arama.open_listesi_son)}): {arama.open_listesi_son}\n"
                f"  CLOSED ({len(arama.closed_listesi_son)}): {arama.closed_listesi_son}"
            )

    def _sonuclari_goster(self, sonuc):
        b = sonuc["bulanik_sonuc"]
        c = sonuc["cikarim_sonucu"]
        k = sonuc["kaynak_karari"]
        self.son_arama_sonuclari = sonuc["arama_sonuclari"]

        kurallar = ", ".join(c.tetiklenen_kurallar) if c.tetiklenen_kurallar else "-"
        if c.aciklama_adimlari:
            adimlar = "\n  - " + "\n  - ".join(c.aciklama_adimlari)
        else:
            adimlar = " -"

        ozet = (
            f"Bulanik Triyaj : Skor={b.aciliyet_skoru:.2f} | Risk={b.risk_seviyesi}\n"
            f"Kural Cikarimi : On Tani={c.on_tani} | Hedef Birim={c.hedef_birim} | Kurallar=[{kurallar}]\n"
            f"Kaynak Karari  : Aksiyon={k.secilen_aksiyon} | Skor={k.en_iyi_skor} | "
            f"Minimax={k.minimax_dugum_sayisi} | Alfa-Beta={k.alfabeta_dugum_sayisi} | "
            f"Tasarruf=%{k.tasarruf_yuzdesi:.1f}\n"
            f"Aciklama Adimlari:{adimlar}"
        )
        self.ozet_text.delete("1.0", tk.END)
        self.ozet_text.insert(tk.END, ozet)

        for satir in self.tree.get_children():
            self.tree.delete(satir)

        for arama in self.son_arama_sonuclari:
            yol_str = " -> ".join(arama.yol) if arama.yol else "-"
            open_closed = f"{len(arama.open_listesi_son)} / {len(arama.closed_listesi_son)}"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    arama.algoritma_adi,
                    yol_str,
                    f"{arama.toplam_maliyet:.1f}",
                    arama.genisletilen_dugum,
                    open_closed,
                    f"{arama.sure_ms:.3f}",
                ),
            )

    def _log(self, mesaj):
        self.log_text.insert(tk.END, mesaj + "\n")
        self.log_text.see(tk.END)


def arayuzu_baslat():
    root = tk.Tk()
    AkilliHastaneGUI(root)
    root.mainloop()


if __name__ == "__main__":
    arayuzu_baslat()
