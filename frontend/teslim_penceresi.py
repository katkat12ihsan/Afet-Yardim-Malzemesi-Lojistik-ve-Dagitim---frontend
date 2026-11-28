"""Sunum katmanı - Teslim Onayı penceresi (Hafta 11).

"Yolda" bir dağıtımı teslim alındı olarak kaydeder: teslim alan (görev/birim), teslim zamanı,
kalem kalem sağlam ve hasarlı miktar, eksik/hasarlı ise açıklama. Kurallar (T1-T6)
TakipServisi.teslim_onayla'dadır; pencere hatayı kapanmadan kırmızıyla gösterir.
Takip sayfasından ve Rota / Dağıtım Planı sayfasındaki "Teslim Edildi" düğmesinden açılır.
"""

import tkinter as tk
from datetime import datetime
from tkinter import ttk
from typing import Callable, Optional

from backend.services.hatalar import IsKuraliHatasi, OturumGecersiz
from backend.services.takip_servisi import TakipServisi

from frontend.ortak import sayi_yaz


class TeslimPenceresi(tk.Toplevel):
    def __init__(self, ust: tk.Widget, servis: TakipServisi, token: str, dagitim_id: int,
                 oturum_bitti: Callable[[str], None], tamamlandi: Callable[[object], None]) -> None:
        super().__init__(ust)
        self._servis, self._token, self._dagitim_id = servis, token, dagitim_id
        self._oturum_bitti, self._tamamlandi = oturum_bitti, tamamlandi
        self.title(f"Teslim Onayı — Dağıtım #{dagitim_id}")
        self.resizable(False, False)
        self.transient(ust.winfo_toplevel())
        self.configure(bg="white", padx=18, pady=14)
        self.girisler: dict[int, tuple[ttk.Entry, ttk.Entry]] = {}

        try:
            form = servis.teslim_formu(token, dagitim_id)
        except OturumGecersiz as hata:
            self.destroy()
            oturum_bitti(str(hata))
            return
        except IsKuraliHatasi as hata:
            tk.Label(self, text=str(hata), bg="white", fg="#c62828", wraplength=360).pack()
            ttk.Button(self, text="Kapat", command=self.destroy).pack(pady=(10, 0))
            return

        tk.Label(self, text=f"#{form.dagitim_id}  {form.depo} → {form.nokta}", bg="white",
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(self, bg="white", fg="#546e7a",
                 text=f"Araç: {form.arac_plaka or '-'} · yola çıkış: "
                      f"{(form.yola_cikis or '-').replace('T', ' ')[:16]}").pack(anchor="w", pady=(0, 8))

        ust_form = tk.Frame(self, bg="white")
        ust_form.pack(fill=tk.X)
        tk.Label(ust_form, text="Teslim alan (görev / birim)", bg="white").grid(row=0, column=0, sticky="w")
        self.e_alan = ttk.Entry(ust_form, width=32)
        self.e_alan.grid(row=1, column=0, sticky="w", padx=(0, 12))
        tk.Label(ust_form, text="Teslim zamanı (GG.AA.YYYY SS:DD)", bg="white").grid(row=0, column=1, sticky="w")
        self.e_tarih = ttk.Entry(ust_form, width=18)
        self.e_tarih.insert(0, datetime.now().strftime("%d.%m.%Y %H:%M"))
        self.e_tarih.grid(row=1, column=1, sticky="w")

        tablo = tk.Frame(self, bg="white")
        tablo.pack(fill=tk.X, pady=(10, 4))
        for sutun, baslik in enumerate(("Malzeme", "Gönderilen", "Sağlam teslim", "Hasarlı")):
            tk.Label(tablo, text=baslik, bg="#eceff1", font=("Segoe UI", 9, "bold"), padx=6
                     ).grid(row=0, column=sutun, sticky="ew")
        for satir, k in enumerate(form.kalemler, 1):
            tk.Label(tablo, text=k.malzeme, bg="white", anchor="w").grid(row=satir, column=0, sticky="w", padx=6)
            tk.Label(tablo, text=f"{sayi_yaz(k.gonderilen)} {k.birim}", bg="white").grid(row=satir, column=1, padx=6)
            saglam, hasarli = ttk.Entry(tablo, width=10), ttk.Entry(tablo, width=8)
            saglam.insert(0, sayi_yaz(k.gonderilen))
            hasarli.insert(0, "0")
            saglam.grid(row=satir, column=2, padx=6, pady=2)
            hasarli.grid(row=satir, column=3, padx=6, pady=2)
            self.girisler[k.dagitim_kalemi_id] = (saglam, hasarli)

        tk.Label(self, text="Açıklama (eksik ya da hasarlı ise zorunlu)", bg="white").pack(anchor="w", pady=(6, 0))
        self.e_aciklama = ttk.Entry(self, width=60)
        self.e_aciklama.pack(anchor="w", fill=tk.X)
        self.l_hata = tk.Label(self, bg="white", fg="#c62828", wraplength=420, justify=tk.LEFT)
        self.l_hata.pack(anchor="w", pady=(6, 0))
        alt = tk.Frame(self, bg="white")
        alt.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(alt, text="Teslimi Onayla", command=self.kaydet).pack(side=tk.RIGHT)
        ttk.Button(alt, text="Vazgeç", command=self.destroy).pack(side=tk.RIGHT, padx=8)
        self.bind("<Return>", lambda _: self.kaydet())
        self.e_alan.focus_set()
        self.grab_set()

    def _tarih(self) -> Optional[datetime]:
        metin = self.e_tarih.get().strip()
        for bicim in ("%d.%m.%Y %H:%M", "%d.%m.%Y"):
            try:
                return datetime.strptime(metin, bicim)
            except ValueError:
                pass
        raise ValueError("Teslim zamanı GG.AA.YYYY SS:DD biçiminde olmalı (ör. 28.11.2026 14:30).")

    def kaydet(self) -> None:
        try:
            tarih = self._tarih()
        except ValueError as hata:
            self.l_hata.configure(text=str(hata))
            return
        kalemler = {kid: (s.get(), h.get()) for kid, (s, h) in self.girisler.items()}
        try:
            ozet = self._servis.teslim_onayla(self._token, self._dagitim_id, self.e_alan.get(), kalemler,
                                              self.e_aciklama.get(), tarih)
        except OturumGecersiz as hata:
            self.destroy()
            self._oturum_bitti(str(hata))
            return
        except IsKuraliHatasi as hata:          # pencere açık kalır, kullanıcı düzeltir
            self.l_hata.configure(text=str(hata))
            return
        self.destroy()
        self._tamamlandi(ozet)
