"""Sunum katmanı - Bildirimler penceresi ve üst banttaki bildirim düğmesi (Hafta 12).

Ana pencere bildirim sayısını düzenli aralıkla (BILDIRIM_ARALIK_MS) yeniden hesaplatır: zamanlama.
Pencerede seviye her zaman YAZIYLA (Kritik / Uyarı / Bilgi) ve işaretle gösterilir; renk tek başına anlam
taşımaz. "Git" ilgili sayfayı açar; "Okundu" yalnızca bu kullanıcı için işaretler.
"""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from backend.services.bildirim_servisi import BildirimServisi
from backend.services.hatalar import IsKuraliHatasi, OturumGecersiz
from frontend.ortak import klavye

BILDIRIM_ARALIK_MS = 60_000
SEVIYE_ISARETI = {"kritik": "▲ Kritik", "uyari": "● Uyarı", "bilgi": "○ Bilgi"}
SEVIYE_RENGI = {"kritik": "#d03b3b", "uyari": "#b07a00", "bilgi": "#52514e"}


class BildirimPenceresi(tk.Toplevel):
    def __init__(self, ust: tk.Widget, servis: BildirimServisi, token: str, oturum_bitti: Callable[[str], None],
                 sayfa_ac: Callable[[str], None], degisti: Callable[[], None]) -> None:
        super().__init__(ust)
        self._servis, self._token = servis, token
        self._oturum_bitti, self._sayfa_ac, self._degisti = oturum_bitti, sayfa_ac, degisti
        self.title("Bildirimler")
        self.transient(ust.winfo_toplevel())
        self.configure(bg="white", padx=14, pady=12)
        self.geometry(f"820x400+{ust.winfo_rootx() + 110}+{ust.winfo_rooty() + 60}")
        klavye(self)                                   # Esc kapatır
        tk.Label(self, text="Bildirimler", bg="white", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(self, bg="white", fg="#52514e", font=("Segoe UI", 8), justify=tk.LEFT,
                 text="Güncel veriden hesaplanır; durum düzelince bildirim kendiliğinden kalkar. Okunmamışlar önce."
                 ).pack(anchor="w")
        cerceve = tk.Frame(self, bg="white")
        cerceve.pack(fill=tk.BOTH, expand=True, pady=(6, 6))
        self.tablo = ttk.Treeview(cerceve, columns=("seviye", "baslik", "mesaj"), show="headings", height=10)
        for anahtar, baslik, gen in (("seviye", "Seviye", 80), ("baslik", "Bildirim", 220), ("mesaj", "Ayrıntı", 420)):
            self.tablo.heading(anahtar, text=baslik)
            self.tablo.column(anahtar, width=gen, anchor="w")
        for seviye, renk in SEVIYE_RENGI.items():
            self.tablo.tag_configure(seviye, foreground=renk)
        self.tablo.tag_configure("okundu", foreground="#9e9e9e")
        kaydirma = ttk.Scrollbar(cerceve, orient=tk.VERTICAL, command=self.tablo.yview)
        self.tablo.configure(yscrollcommand=kaydirma.set)
        self.tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydirma.pack(side=tk.RIGHT, fill=tk.Y)
        self.tablo.bind("<Double-1>", lambda _: self.git())
        self.tablo.bind("<<TreeviewSelect>>", lambda _: self._ayrinti_goster())
        self.l_ayrinti = tk.Label(self, bg="white", fg="#0b0b0b", font=("Segoe UI", 9), justify=tk.LEFT,
                                  wraplength=780, anchor="w")
        self.l_ayrinti.pack(fill=tk.X, pady=(0, 6))
        alt = tk.Frame(self, bg="white")
        alt.pack(fill=tk.X)
        ttk.Button(alt, text="İlgili Sayfaya Git", command=self.git).pack(side=tk.LEFT)
        ttk.Button(alt, text="Okundu İşaretle", command=self.okundu).pack(side=tk.LEFT, padx=6)
        ttk.Button(alt, text="Tümünü Okundu Yap", command=lambda: self.okundu(hepsi=True)).pack(side=tk.LEFT)
        ttk.Button(alt, text="Kapat", command=self.destroy).pack(side=tk.RIGHT)
        self._bildirimler = {}
        self.doldur()

    def _cagir(self, islev, *arg):
        try:
            return islev(self._token, *arg)
        except OturumGecersiz as hata:
            self.destroy()
            self._oturum_bitti(str(hata))
        except IsKuraliHatasi:
            return None
        return None

    def doldur(self) -> None:
        self.tablo.delete(*self.tablo.get_children())
        self._bildirimler = {}
        for b in self._cagir(self._servis.bildirimler) or []:
            iid = self.tablo.insert("", tk.END, tags=("okundu",) if b.okundu else (b.seviye,), values=(
                SEVIYE_ISARETI[b.seviye] + ("" if not b.okundu else " (okundu)"), b.baslik, b.mesaj))
            self._bildirimler[iid] = b
        if not self._bildirimler:
            self.tablo.insert("", tk.END, values=("", "Bildirim yok", "Her şey yolunda görünüyor."))

    def _ayrinti_goster(self) -> None:
        secim = [i for i in self.tablo.selection() if i in self._bildirimler]
        b = self._bildirimler[secim[0]] if secim else None
        self.l_ayrinti.configure(text=f"{b.baslik}: {b.mesaj}" if b else "")

    def okundu(self, hepsi: bool = False) -> None:
        secilen = list(self._bildirimler) if hepsi else [i for i in self.tablo.selection() if i in self._bildirimler]
        if self._cagir(self._servis.okundu_isaretle, [self._bildirimler[i].anahtar for i in secilen]) is not None:
            self.doldur()
            self._degisti()

    def git(self) -> None:
        secim = [i for i in self.tablo.selection() if i in self._bildirimler]
        if secim:
            sayfa = self._bildirimler[secim[0]].sayfa
            self.destroy()
            self._sayfa_ac(sayfa)
