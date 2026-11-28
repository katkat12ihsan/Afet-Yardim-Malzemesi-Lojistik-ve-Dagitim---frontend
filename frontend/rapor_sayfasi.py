"""Sunum katmanı - Şeffaflık Raporu: dağıtım istatistikleri, grafikler, israf, CSV (Hafta 12).

Sekmeler:
  1) Özet           : kartlar (ortalama karşılanma, tam karşılanan talep, teslim süresi, tam teslim oranı,
                      SKT riski) + iki grafik (talep durumu; malzeme bazında karşılanma %).
  2) Malzeme / Nokta: aynı verinin tablosu (grafiğin tablo görünümü) ve CSV.
  3) İsraf          : son kullanma tarihi yaklaşan/geçmiş partiler (depoda kalan), atıl stok, hasarlı/kayıp; CSV.
Metrik hesapları RaporServisi'nde; bu sayfa yalnızca gösterir.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Optional

from backend.models import Kullanici
from backend.services.rapor_servisi import RaporServisi

from frontend.grafik import DURUM_RENGI, Cubuk, yatay_cubuk_grafik
from frontend.ortak import ServisCagirici, bilgi, sayi_yaz, tablo, tarih_yaz


def oran_yaz(deger: Optional[float]) -> str:
    return "-" if deger is None else f"%{sayi_yaz(deger)}"


class RaporSayfasi(tk.Frame):
    def __init__(self, ust: tk.Widget, servis: RaporServisi, token: str, kullanici: Kullanici,
                 oturum_bitti: Callable[[str], None], durum_yaz: Callable[[str], None]) -> None:
        super().__init__(ust, bg="white")
        self._servis, self._durum_yaz = servis, durum_yaz
        self._cagir = ServisCagirici(self, token, oturum_bitti)
        ust_satir = tk.Frame(self, bg="white")
        ust_satir.pack(fill=tk.X, padx=24, pady=(14, 0))
        tk.Label(ust_satir, text="Şeffaflık Raporu", bg="white", font=("Segoe UI", 18, "bold")).pack(side=tk.LEFT)
        ttk.Button(ust_satir, text="Yenile", command=self.yenile).pack(side=tk.RIGHT)
        self.defter = ttk.Notebook(self)
        self.defter.pack(fill=tk.BOTH, expand=True, padx=24, pady=(6, 10))
        self.s_ozet = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(self.s_ozet, text="Özet")
        self._dokum_sekmesi()
        self._israf_sekmesi()
        self.yenile()

    # ------------------------------------------------------------------ özet
    def _ozet_doldur(self) -> None:
        for c in self.s_ozet.winfo_children():
            c.destroy()
        o = self._cagir(self._servis.ozet)
        if o is None:
            return
        kartlar = tk.Frame(self.s_ozet, bg="white")
        kartlar.pack(fill=tk.X)
        self.kartlar = {}
        for anahtar, deger, ad in (
                ("ortalama", oran_yaz(o.ortalama_karsilanma), "ortalama karşılanma\n(talep bazında, ulaşan)"),
                ("tam", f"{o.tam_karsilanan} / {o.talep_sayisi}", "tam karşılanan talep"),
                ("sure", "-" if o.teslim_suresi_ort_saat is None else f"{sayi_yaz(o.teslim_suresi_ort_saat)} sa",
                 f"ortalama teslim süresi\n(medyan {sayi_yaz(o.teslim_suresi_medyan_saat)} sa)"),
                ("tam_teslim", oran_yaz(o.tam_teslim_orani), f"tam teslim oranı\n({o.teslim_sayisi} teslim)"),
                ("skt", str(o.skt_riskli_kalem), "SKT riskli parti\n(depoda, ≤ 60 gün)")):
            kart = tk.Frame(kartlar, bg="#f5f7f8", highlightthickness=1, highlightbackground="#cfd8dc", padx=8, pady=4)
            kart.pack(side=tk.LEFT, padx=(0, 8), fill=tk.Y)
            tk.Label(kart, text=deger, bg="#f5f7f8", fg="#0b0b0b", font=("Segoe UI", 15, "bold")).pack(anchor="w")
            tk.Label(kart, text=ad, bg="#f5f7f8", fg="#52514e", font=("Segoe UI", 8), justify=tk.LEFT).pack(anchor="w")
            self.kartlar[anahtar] = deger
        grafikler = tk.Frame(self.s_ozet, bg="white")
        grafikler.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        n = max(o.talep_sayisi, 1)
        durum = [Cubuk("Tam karşılandı", o.tam_karsilanan, f"{o.tam_karsilanan} talep",
                       "Sağlam teslim edilen ≥ talep miktarı", DURUM_RENGI["iyi"]),
                 Cubuk("Kısmen", o.kismen, f"{o.kismen} talep", "Bir kısmı teslim edildi", DURUM_RENGI["uyari"]),
                 Cubuk("Henüz ulaşmadı", o.hic_ulasmayan, f"{o.hic_ulasmayan} talep",
                       f"Teslim yok; {o.yolda_planli_talep} talebin malzemesi yolda/planlı", DURUM_RENGI["ciddi"])]
        self.g_durum = yatay_cubuk_grafik(grafikler, f"Talep durumu ({o.talep_sayisi} aktif talep)", durum, n,
                                          genislik=330, etiket_gen=105)
        self.g_durum.pack(side=tk.LEFT, anchor="n", padx=(0, 16))
        malzemeler = self._cagir(self._servis.malzeme_bazinda) or []
        cubuklar = [Cubuk(s.malzeme[:16], s.karsilanma,
                          f"{oran_yaz(s.karsilanma)} · {sayi_yaz(s.teslim_edilen)}/{sayi_yaz(s.talep)}",
                          f"{s.malzeme}: talep {sayi_yaz(s.talep)} {s.birim}, teslim {sayi_yaz(s.teslim_edilen)}, "
                          f"yolda/planlı {sayi_yaz(s.yolda_planli)}, kalan {sayi_yaz(s.kalan)}")
                    for s in malzemeler]
        self.g_malzeme = yatay_cubuk_grafik(grafikler, "Malzeme bazında karşılanma (sağlam teslim / talep)",
                                            cubuklar, 100, genislik=420, satir=22, etiket_gen=110, birim_metni="%")
        self.g_malzeme.pack(side=tk.LEFT, anchor="n")
        bilgi(self.s_ozet, "Genel oran talep bazında ortalamadır (adet, koli, paket aynı toplamda birleştirilemez); "
                           "malzeme oranı aynı birimdeki toplamlardan. Yolda/planlı miktar karşılanmış sayılmaz. "
                           "Çubuğun üzerine gelince ayrıntı; aynı veri \"Malzeme / Nokta\" sekmesinde tablo olarak.")

    # ------------------------------------------------------------- dökümler
    def _dokum_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Malzeme / Nokta")
        ust = tk.Frame(s, bg="white")
        ust.pack(fill=tk.X)
        tk.Label(ust, text="Malzeme bazında", bg="white", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        ttk.Button(ust, text="CSV olarak kaydet", command=lambda: self.csv_kaydet("malzeme")).pack(side=tk.RIGHT)
        self.t_malzeme = tablo(s, (("malzeme", "Malzeme", 170), ("birim", "Birim", 55), ("talep", "Talep", 70, "e"),
                                   ("teslim", "Sağlam teslim", 90, "e"), ("yolda", "Yolda/planlı", 85, "e"),
                                   ("kalan", "Kalan", 70, "e"), ("oran", "Karşılanma", 80, "e")), yukseklik=7)
        ust = tk.Frame(s, bg="white")
        ust.pack(fill=tk.X, pady=(8, 0))
        tk.Label(ust, text="İhtiyaç noktası bazında", bg="white", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        ttk.Button(ust, text="CSV olarak kaydet", command=lambda: self.csv_kaydet("nokta")).pack(side=tk.RIGHT)
        self.t_nokta = tablo(s, (("nokta", "İhtiyaç noktası", 190), ("oncelik", "Öncelik", 60, "center"),
                                 ("talep", "Talep", 55, "e"), ("tam", "Tam karşılanan", 95, "e"),
                                 ("oran", "Ortalama karşılanma", 120, "e"), ("son", "Son teslim", 110, "center")),
                             yukseklik=5)

    def _dokum_doldur(self) -> None:
        self.t_malzeme.delete(*self.t_malzeme.get_children())
        for r in self._cagir(self._servis.malzeme_bazinda) or []:
            self.t_malzeme.insert("", tk.END, values=(r.malzeme, r.birim, sayi_yaz(r.talep), sayi_yaz(r.teslim_edilen),
                                                      sayi_yaz(r.yolda_planli), sayi_yaz(r.kalan), oran_yaz(r.karsilanma)))
        self.t_nokta.delete(*self.t_nokta.get_children())
        ad = {1: "Düşük", 2: "Orta", 3: "Yüksek", 4: "Kritik"}
        for r in self._cagir(self._servis.nokta_bazinda) or []:
            self.t_nokta.insert("", tk.END, values=(r.nokta, ad.get(r.oncelik, r.oncelik), r.talep_sayisi, r.tam_karsilanan,
                                                    oran_yaz(r.ortalama_karsilanma), tarih_yaz(r.son_teslim, kisa=True)))

    # ----------------------------------------------------------------- israf
    def _israf_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="İsraf")
        bilgi(s, "Son kullanma tarihi 60 gün içinde olan ya da geçmiş partilerin DEPODA KALAN kısmı (FIFO; tamamı "
                 "dağıtılmış parti risk değildir). Aynı malzemenin açık talebi varsa önce bu parti gönderilmeli.")
        ust = tk.Frame(s, bg="white")
        ust.pack(fill=tk.X)
        tk.Label(ust, text="Son kullanma riski", bg="white", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        ttk.Button(ust, text="CSV olarak kaydet", command=lambda: self.csv_kaydet("skt")).pack(side=tk.RIGHT)
        self.t_skt = tablo(s, (("kod", "Parti", 75), ("malzeme", "Malzeme", 130), ("depo", "Depo", 150),
                               ("skt", "SKT", 80, "center"), ("gun", "Kalan gün", 70, "e"), ("depoda", "Depoda", 70, "e"),
                               ("acik", "Açık talep", 70, "e"), ("durum", "Durum", 95)), yukseklik=4)
        self.t_skt.tag_configure("Süresi geçmiş", foreground="#d03b3b")
        alt = tk.Frame(s, bg="white")
        alt.pack(fill=tk.BOTH, expand=True, pady=(8, 0))
        sol, sag = tk.Frame(alt, bg="white"), tk.Frame(alt, bg="white", padx=12)
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(sol, text="Atıl stok (açık talebi olmayan)", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.t_atil = tablo(sol, (("malzeme", "Malzeme", 170), ("stok", "Uygun stok", 100, "e")), yukseklik=6)
        tk.Label(sag, text="Hasarlı / kayıp teslim", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.t_kayip = tablo(sag, (("malzeme", "Malzeme", 170), ("kayip", "Hasarlı/kayıp", 100, "e")), yukseklik=6)

    def _israf_doldur(self) -> None:
        self.t_skt.delete(*self.t_skt.get_children())
        for r in self._cagir(self._servis.skt_riski) or []:
            self.t_skt.insert("", tk.END, tags=(r.durum,), values=(r.kod, r.malzeme, r.depo, tarih_yaz(r.skt, saat=False),
                                                                   r.kalan_gun, f"{sayi_yaz(r.depoda)} {r.birim}",
                                                                   sayi_yaz(r.acik_talep), r.durum))
        if not self.t_skt.get_children():
            self.t_skt.insert("", tk.END, values=("-", "Risk yok", "", "", "", "", "", ""))
        self.t_atil.delete(*self.t_atil.get_children())
        for r in self._cagir(self._servis.atil_stok) or []:
            self.t_atil.insert("", tk.END, values=(r.malzeme, f"{sayi_yaz(r.uygun_stok)} {r.birim}"))
        self.t_kayip.delete(*self.t_kayip.get_children())
        for r in self._cagir(self._servis.kayip_hasar) or []:
            self.t_kayip.insert("", tk.END, values=(r.malzeme, f"{sayi_yaz(r.hasarli_kayip)} {r.birim}"))

    # ------------------------------------------------------------------ CSV
    def csv_kaydet(self, tur: str, yol: Optional[str] = None) -> Optional[int]:
        if yol is None:
            yol = filedialog.asksaveasfilename(parent=self, defaultextension=".csv", initialfile=f"rapor-{tur}.csv",
                                               filetypes=[("CSV (Excel)", "*.csv")])
            if not yol:
                return None
        n = self._cagir(self._servis.csv_disari_aktar, tur, yol, baslik="Dışa aktarılamadı")
        if n is not None:
            self._durum_yaz(f"CSV kaydedildi: {yol} ({n} satır)")
        return n

    def yenile(self) -> None:
        self._ozet_doldur()
        self._dokum_doldur()
        self._israf_doldur()
        self._durum_yaz("Şeffaflık Raporu güncellendi")
