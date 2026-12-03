"""Sunum katmanı - Takip ve Şeffaflık sayfası (Hafta 11).

Sekmeler:
  1) Teslim Onayı   : yoldaki dağıtımlar (Teslim Onayı Ver) ve teslim edilenler (sonuç, sağlam/hasarlı/kayıp).
                      Yalnızca Yönetici ve Kurum (dağıtım yetkisi); Depo rolünde bu sekme yok.
  2) Bağış İzi      : bağış listesi ya da takip kodu (BG-00012) -> her kalem hangi dağıtımla hangi
                      noktaya gitti, teslim sonucu, ne kadarı depoda (FIFO tahmini).
  3) Şeffaflık Özeti: malzeme bazında bağışla giren, dağıtıma çıkan, sağlam teslim edilen, hasarlı/kayıp,
                      depoda kalan, açık talep ve ulaşma oranı.
Depo görevlisi yalnızca kendi deposunun bağışlarını görür (kural backend'de).
"""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from backend.models import Kullanici, Rol
from backend.services.takip_servisi import TakipServisi, takip_kodu

from frontend.ortak import ServisCagirici, bilgi, sayi_yaz, tablo, tarih_yaz
from frontend.teslim_penceresi import TeslimPenceresi

SONUC_RENGI = {"Tam": "#2e7d32", "Eksik": "#ef6c00", "Hasarlı": "#c62828"}


class TakipSayfasi(tk.Frame):
    def __init__(self, ust: tk.Widget, servis: TakipServisi, token: str, kullanici: Kullanici,
                 oturum_bitti: Callable[[str], None], durum_yaz: Callable[[str], None]) -> None:
        super().__init__(ust, bg="white")
        self._servis, self._token, self._kullanici = servis, token, kullanici
        self._oturum_bitti, self._durum_yaz = oturum_bitti, durum_yaz
        self._cagir = ServisCagirici(self, token, oturum_bitti)
        self.teslim_yetkisi = kullanici.rol is not Rol.DEPO

        tk.Label(self, text="Takip ve Şeffaflık", bg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(18, 4))
        self.defter = ttk.Notebook(self)
        self.defter.pack(fill=tk.BOTH, expand=True, padx=24, pady=(4, 12))
        if self.teslim_yetkisi:
            self._teslim_sekmesi()
        self._iz_sekmesi()
        self._ozet_sekmesi()
        self.defter.bind("<<NotebookTabChanged>>", lambda _: self.yenile())
        self.yenile()

    # ---------------------------------------------------------- teslim onayı
    def _teslim_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Teslim Onayı")
        bilgi(s, "Yoldaki dağıtım ancak teslim onayıyla \"Teslim edildi\" olur: kim teslim aldı, kalem kalem "
                 "sağlam/hasarlı miktar. Eksik teslim edilen miktar talebe geri döner ve yeniden eşleştirilebilir.")
        self.t_yolda = tablo(s, (("no", "No", 40, "center"), ("depo", "Depo", 170), ("nokta", "İhtiyaç noktası", 170),
                                 ("kalemler", "Kalemler", 240), ("cikis", "Yola çıkış", 100, "center")), yukseklik=4)
        self.t_yolda.bind("<Double-1>", lambda _: self.teslim_penceresi())
        ttk.Button(s, text="Teslim Onayı Ver", command=self.teslim_penceresi).pack(anchor="w", pady=(6, 8))
        tk.Label(s, text="Teslim edilenler", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.t_teslim = tablo(s, (("no", "No", 40, "center"), ("nokta", "İhtiyaç noktası", 160),
                                  ("alan", "Teslim alan", 150), ("tarih", "Teslim", 100, "center"),
                                  ("sonuc", "Sonuç", 65, "center"), ("saglam", "Sağlam", 60, "e"),
                                  ("hasarli", "Hasarlı", 55, "e"), ("kayip", "Kayıp", 50, "e"),
                                  ("aciklama", "Açıklama", 120)), yukseklik=5)
        for sonuc, renk in SONUC_RENGI.items():
            self.t_teslim.tag_configure(sonuc, foreground=renk)

    def _teslimleri_doldur(self) -> None:
        self.t_yolda.delete(*self.t_yolda.get_children())
        for b in self._cagir(self._servis.teslim_bekleyenler) or []:
            self.t_yolda.insert("", tk.END, iid=str(b.dagitim_id), values=(
                b.dagitim_id, b.depo, b.nokta, ", ".join(f"{k.malzeme} {sayi_yaz(k.gonderilen)} {k.birim}"
                                                         for k in b.kalemler), tarih_yaz(b.yola_cikis, kisa=True)))
        self.t_teslim.delete(*self.t_teslim.get_children())
        for t in self._cagir(self._servis.teslim_edilenler) or []:
            self.t_teslim.insert("", tk.END, tags=(t.sonuc,), values=(
                t.dagitim_id, t.nokta, t.teslim_alan, tarih_yaz(t.teslim_tarihi, kisa=True), t.sonuc,
                sayi_yaz(t.teslim_edilen), sayi_yaz(t.hasarli), sayi_yaz(t.kayip), t.aciklama or "-"))

    def teslim_penceresi(self, dagitim_id: int = None) -> None:
        if dagitim_id is None:
            secim = self.t_yolda.selection()
            if not secim:
                messagebox.showinfo("Dağıtım seçin", "Önce yoldaki bir dağıtımı seçin.", parent=self)
                return
            dagitim_id = int(secim[0])

        def bitti(ozet) -> None:
            self._durum_yaz(f"Teslim onaylandı: Dağıtım #{ozet.dagitim_id} · {ozet.sonuc}")
            self.yenile()

        return TeslimPenceresi(self, self._servis, self._token, dagitim_id, self._oturum_bitti, bitti)

    # -------------------------------------------------------------- bağış izi
    def _iz_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Bağış İzi")
        arama = tk.Frame(s, bg="white")
        arama.pack(fill=tk.X)
        tk.Label(arama, text="Takip kodu", bg="white").pack(side=tk.LEFT)
        self.e_kod = ttk.Entry(arama, width=14)
        self.e_kod.pack(side=tk.LEFT, padx=6)
        self.e_kod.bind("<Return>", lambda _: self.izi_goster(self.e_kod.get()))
        ttk.Button(arama, text="İzle", command=lambda: self.izi_goster(self.e_kod.get())).pack(side=tk.LEFT)
        tk.Label(arama, text="  ya da listeden bir bağış seçin", bg="white", fg="#607d8b").pack(side=tk.LEFT)
        govde = tk.Frame(s, bg="white")
        govde.pack(fill=tk.BOTH, expand=True, pady=(6, 0))
        sol = tk.Frame(govde, bg="white", width=300)
        sol.pack(side=tk.LEFT, fill=tk.Y)
        self.t_bagis = tablo(sol, (("kod", "Kod", 72), ("tarih", "Tarih", 78, "center"), ("bagisci", "Bağışçı", 100)),
                             yukseklik=12)
        self.t_bagis.bind("<<TreeviewSelect>>", lambda _: self._secili_izi_goster())
        sag = tk.Frame(govde, bg="white", padx=10)
        sag.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.l_iz_baslik = tk.Label(sag, bg="white", font=("Segoe UI", 10, "bold"), anchor="w", justify=tk.LEFT,
                                    wraplength=460)
        self.l_iz_baslik.pack(fill=tk.X)
        cerceve = tk.Frame(sag, bg="white")
        cerceve.pack(fill=tk.BOTH, expand=True)
        self.t_iz = ttk.Treeview(cerceve, columns=("miktar", "nereye", "durum"), height=11)
        self.t_iz.heading("#0", text="Malzeme / hedef")
        self.t_iz.column("#0", width=140)
        for anahtar, baslik, gen in (("miktar", "Miktar", 75), ("nereye", "Nereye", 100), ("durum", "Durum", 150)):
            self.t_iz.heading(anahtar, text=baslik)
            self.t_iz.column(anahtar, width=gen)
        self.t_iz.tag_configure("kalem", font=("Segoe UI", 9, "bold"))
        for sonuc, renk in SONUC_RENGI.items():
            self.t_iz.tag_configure(sonuc, foreground=renk)
        self.t_iz.pack(fill=tk.BOTH, expand=True)
        self.l_iz_not = tk.Label(sag, bg="white", fg="#607d8b", font=("Segoe UI", 8), wraplength=440, justify=tk.LEFT)
        self.l_iz_not.pack(anchor="w")

    def _bagislari_doldur(self) -> None:
        self.t_bagis.delete(*self.t_bagis.get_children())
        for b in self._cagir(self._servis.bagislar) or []:
            self.t_bagis.insert("", tk.END, iid=str(b["id"]), values=(takip_kodu(b["id"]), tarih_yaz(b["tarih"], saat=False),
                                                                        b["bagisci"]))

    def _secili_izi_goster(self) -> None:
        secim = self.t_bagis.selection()
        if secim:
            self.izi_goster(int(secim[0]))

    def izi_goster(self, bagis) -> None:
        iz = self._cagir(self._servis.bagis_izi, bagis, baslik="Bağış izlenemedi")
        if iz is None:
            return
        self.l_iz_baslik.configure(text=f"{iz.kod} · {iz.bagisci} → {iz.depo} · {tarih_yaz(iz.tarih)}")
        self.t_iz.delete(*self.t_iz.get_children())
        for k in iz.kalemler:
            # v1.0.2: giriş hareketi olmayan eski bağışta "sağlam ulaşan: 0" yanıltıcıydı (hiç gitmemiş gibi)
            ozet = f"sağlam ulaşan: {sayi_yaz(k.teslim_noktasina_ulasan)}" if k.dagilim else "iz yok (eski kayıt)"
            ust = self.t_iz.insert("", tk.END, text=k.malzeme, open=True, tags=("kalem",),
                                   values=(f"{sayi_yaz(k.miktar)} {k.birim}", "", ozet))
            for s in k.dagilim:
                if s.tur == "dagitim":
                    # Teslim onayı varsa sonucu (Tam/Eksik/Hasarlı) dağıtım durumundan daha bilgilendirici
                    hedef, durum = f"{s.nokta}", (s.teslim_sonucu if s.teslim_sonucu else s.durum)
                    if s.saglam is not None and abs(s.saglam - s.miktar) > 1e-9:     # H13-3: eksik/hasarlı
                        durum += f" · sağlam {sayi_yaz(s.saglam)}"
                elif s.tur == "depoda":
                    hedef, durum = "depoda", "bekliyor"
                else:
                    hedef, durum = "diğer çıkış", s.aciklama
                self.t_iz.insert(ust, tk.END, text=s.aciklama if s.tur == "dagitim" else "",
                                 tags=(s.teslim_sonucu,) if s.teslim_sonucu else (),
                                 values=(f"{sayi_yaz(s.miktar)} {k.birim}", hedef, durum))
        # v1.0.2: iz çıkarılamıyorsa nedeni turuncu yazıyla (önceden tablo sessizce boş kalıyordu)
        uyari = getattr(iz, "uyari", "")
        self.l_iz_not.configure(text=uyari or iz.not_, fg="#e65100" if uyari else "#607d8b",
                                font=("Segoe UI", 9 if uyari else 8))
        iid = str(iz.bagis_id)                    # kutuya yazılan kod listede de seçili görünsün
        if self.t_bagis.exists(iid) and self.t_bagis.selection() != (iid,):
            self.t_bagis.selection_set(iid)       # seçim olayı aynı izi bir kez daha çizer; döngü olmaz
            self.t_bagis.see(iid)
        self._durum_yaz(f"Bağış izi: {iz.kod}" + (" · izlenemiyor (eski kayıt)" if uyari else ""))

    # ---------------------------------------------------------- şeffaflık özeti
    def _ozet_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Şeffaflık Özeti")
        bilgi(s, "Bağışla giren malzemenin ne kadarı dağıtıma çıktı, ne kadarı sağlam teslim edildi, ne kadarı "
                 "hasarlı/kayıp, ne kadarı depoda. Ulaşma oranı = sağlam teslim / dağıtıma çıkan.")
        self.t_ozet = tablo(s, (("malzeme", "Malzeme", 160), ("giren", "Bağış", 70, "e"), ("cikan", "Dağıtıma çıkan", 95, "e"),
                                ("teslim", "Sağlam teslim", 90, "e"), ("kayip", "Hasarlı/kayıp", 85, "e"),
                                ("depoda", "Depoda", 70, "e"), ("acik", "Açık talep", 75, "e"), ("oran", "Ulaşma", 65, "e")),
                            yukseklik=12)

    def _ozeti_doldur(self) -> None:
        self.t_ozet.delete(*self.t_ozet.get_children())
        for r in self._cagir(self._servis.seffaflik_ozeti) or []:
            self.t_ozet.insert("", tk.END, values=(
                r.malzeme, sayi_yaz(r.bagis_giren), sayi_yaz(r.dagitima_cikan), sayi_yaz(r.teslim_edilen),
                sayi_yaz(r.hasarli_kayip), sayi_yaz(r.depoda), sayi_yaz(r.acik_talep),
                "-" if r.ulasma_orani is None else f"%{sayi_yaz(r.ulasma_orani)}"))

    # ------------------------------------------------------------------ yenile
    def yenile(self) -> None:
        ad = self.defter.tab(self.defter.select(), "text")
        if ad == "Teslim Onayı":
            self._teslimleri_doldur()
        elif ad == "Bağış İzi":
            if not self.t_bagis.get_children():
                self._bagislari_doldur()
        else:
            self._ozeti_doldur()
