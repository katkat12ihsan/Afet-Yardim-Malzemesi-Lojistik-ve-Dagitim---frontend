"""Sunum (arayüz) katmanı - ana pencere.

Hafta 3: sol menü + içerik alanından oluşan boş iskelet. Her modül,
geliştirileceği haftayı gösteren bir yer tutucu sayfa açar.
Hafta 4: ana panelde veritabanı özet kartları (OzetServisi üzerinden).
Hafta 5: giriş yapan kullanıcı ve rolü, çıkış, rol bazlı menü, Kullanıcılar sayfası.
Hafta 6: Envanter Yönetimi sayfası (frontend/envanter_sayfasi.py).
Rol düzenleme: Kullanıcılar sayfası ayrı dosyada (frontend/kullanicilar_sayfasi.py).
Hafta 7: Bağış Girişi (frontend/bagis_sayfasi.py) ve İhtiyaç Eşleştirme (frontend/ihtiyac_sayfasi.py).
Hafta 8: panelde modül durumu (Hazır/Kısmen/Planlandı); "Rota / Dağıtım Planı" Dağıtımlar sekmesini açar.
Hafta 9: "Rota / Dağıtım Planı" kendi sayfası (frontend/rota_sayfasi.py): harita/rota API.
Hafta 10: "Yapay Zekâ Önerisi" sayfası (frontend/oneri_sayfasi.py): dağıtım önceliği.
Hafta 11: "Takip" sayfası (frontend/takip_sayfasi.py): teslim onayı, bağış izi, şeffaflık özeti.
Hafta 12: "Şeffaflık Raporu" sayfası (frontend/rapor_sayfasi.py) ve üst bantta bildirimler (dakikada bir güncellenir).

Frontend veritabanını tanımaz; yalnızca backend servislerini kullanır.
Servis nesneleri ve oturum token'ı dışarıdan (main.py) verilir.

Yetki: Menüde yetkisiz modüller soluk gösterilir (kullanım kolaylığı), ama
asıl karar her sayfa açılışında backend'deki `modul_erisimi` ile verilir.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from backend import config
from backend.services import modul_servisi
from backend.services.hatalar import OturumGecersiz, YetkisizErisim
from backend.services.bagis_servisi import BagisServisi
from backend.services.envanter_servisi import EnvanterServisi
from backend.services.eslestirme_servisi import EslestirmeServisi
from backend.services.kimlik_servisi import KimlikServisi
from backend.services.oncelik_servisi import OncelikServisi
from backend.services.ozet_servisi import OzetServisi
from backend.services.rota_servisi import RotaServisi
from backend.services.takip_servisi import TakipServisi
from backend.services.rapor_servisi import RaporServisi
from backend.services.bildirim_servisi import BildirimServisi
from backend.services.yetki import erisebilir_mi
from frontend.bagis_sayfasi import BagisSayfasi
from frontend.envanter_sayfasi import EnvanterSayfasi
from frontend.ihtiyac_sayfasi import IhtiyacSayfasi
from frontend.kullanicilar_sayfasi import KullanicilarSayfasi
from frontend.oneri_sayfasi import OneriSayfasi
from frontend.rota_sayfasi import RotaSayfasi
from frontend.takip_sayfasi import TakipSayfasi
from frontend.rapor_sayfasi import RaporSayfasi
from frontend.bildirim_penceresi import BILDIRIM_ARALIK_MS, BildirimPenceresi

RENK_UST = "#b71c1c"
RENK_MENU = "#263238"
RENK_MENU_SECILI = "#37474f"
RENK_MENU_KILITLI = "#78909c"


KISA_AD = "Afet Yardım Lojistik"

class AnaPencere(tk.Tk):
    def __init__(self, kimlik: KimlikServisi, ozet_servisi: OzetServisi,
                 envanter_servisi: EnvanterServisi, token: str,
                 bagis_servisi: BagisServisi, eslestirme_servisi: EslestirmeServisi,
                 rota_servisi: RotaServisi, oncelik_servisi: OncelikServisi,
                 takip_servisi: TakipServisi, rapor_servisi: RaporServisi,
                 bildirim_servisi: BildirimServisi) -> None:
        super().__init__()
        self._kimlik = kimlik
        self._ozet_servisi = ozet_servisi
        self._envanter_servisi = envanter_servisi
        self._bagis_servisi = bagis_servisi
        self._eslestirme_servisi = eslestirme_servisi
        self._rota_servisi = rota_servisi
        self._oncelik_servisi = oncelik_servisi
        self._takip_servisi = takip_servisi
        self._rapor_servisi = rapor_servisi
        self._bildirim_servisi = bildirim_servisi
        self._bildirim_zamanlayici = None
        self._kapaniyor = False
        self._token = token
        self.cikis_yapildi = False           # main.py: True ise giriş ekranına döner
        self.kullanici = kimlik.oturum_dogrula(token)

        self.title(config.UYGULAMA_ADI)
        self.geometry("1120x700")            # Hafta 14: 1366x768 ekrana sığar; grafikler ve tablolar kesilmez
        self.minsize(860, 540)

        self._menu_butonlari: dict[str, tk.Button] = {}
        self._ust_bant_olustur()
        self._govde_olustur()
        self._durum_cubugu_olustur()
        self.sayfa_goster("panel")

    # ------------------------------------------------------------- yerleşim
    def _ust_bant_olustur(self) -> None:
        bant = tk.Frame(self, bg=RENK_UST, height=56)
        bant.pack(side=tk.TOP, fill=tk.X)
        # Hafta 14: bantta kısa ad (tam ad pencere başlığında); 1040 px'te kullanıcı adı ve rol kesilmesin
        tk.Label(bant, text=KISA_AD, bg=RENK_UST, fg="white",
                 font=("Segoe UI", 15, "bold")).pack(side=tk.LEFT, padx=16, pady=12)
        tk.Button(bant, text="Çıkış Yap", command=self._cikis, relief=tk.FLAT, bd=0,
                  bg="#8e0000", fg="white", activebackground="#5f0000", activeforeground="white",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=4).pack(side=tk.RIGHT, padx=16)
        self.b_bildirim = tk.Button(bant, text="Bildirimler", command=self.bildirimleri_ac, relief=tk.FLAT, bd=0,
                                    bg="#c62828", fg="white", activebackground="#8e0000", activeforeground="white",
                                    font=("Segoe UI", 9, "bold"), padx=10, pady=4)
        self.b_bildirim.pack(side=tk.RIGHT, padx=(0, 10))
        tk.Label(bant, text=f"{self.kullanici.ad_soyad}  ·  {self.kullanici.rol.value}",
                 bg=RENK_UST, fg="#ffcdd2", font=("Segoe UI", 10)).pack(side=tk.RIGHT, padx=(0, 10))
        self.bildirim_sayisini_guncelle()

    # ---------------------------------------------------------- bildirimler
    def bildirim_sayisini_guncelle(self) -> None:
        """Okunmamış bildirim sayısını düğmeye yazar ve kendini BILDIRIM_ARALIK_MS sonra yeniden planlar."""
        try:
            sayi = self._bildirim_servisi.okunmamis_sayisi(self._token)
        except OturumGecersiz as hata:
            self._oturum_bitti(str(hata))
            return
        except Exception:                      # bildirim hesabı ana pencereyi asla düşürmemeli
            sayi = None
        if sayi is not None and self.winfo_exists():
            self.b_bildirim.configure(text=f"Bildirimler ({sayi})" if sayi else "Bildirimler",
                                      bg="#ffb300" if sayi else "#c62828", fg="#0b0b0b" if sayi else "white")
        if self._bildirim_zamanlayici is not None:
            self.after_cancel(self._bildirim_zamanlayici)
        self._bildirim_zamanlayici = self.after(BILDIRIM_ARALIK_MS, self.bildirim_sayisini_guncelle)

    def bildirimleri_ac(self) -> BildirimPenceresi:
        return BildirimPenceresi(self, self._bildirim_servisi, self._token, self._oturum_bitti,
                                 self.sayfa_goster, self.bildirim_sayisini_guncelle)

    def destroy(self) -> None:
        if self._bildirim_zamanlayici is not None:
            try:
                self.after_cancel(self._bildirim_zamanlayici)
            except tk.TclError:
                pass
            self._bildirim_zamanlayici = None
        super().destroy()

    def _govde_olustur(self) -> None:
        govde = tk.Frame(self)
        govde.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        menu = tk.Frame(govde, bg=RENK_MENU, width=228)       # Hafta 14: "(kilitli)" kesilmesin
        menu.pack(side=tk.LEFT, fill=tk.Y)
        menu.pack_propagate(False)

        self._menu_ogesi_ekle(menu, "panel", "Ana Panel")
        for modul in modul_servisi.modulleri_getir():
            self._menu_ogesi_ekle(menu, modul.anahtar, modul.ad)

        self.icerik = tk.Frame(govde, bg="white")
        self.icerik.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def _menu_ogesi_ekle(self, menu: tk.Frame, anahtar: str, metin: str) -> None:
        yetkili = erisebilir_mi(self.kullanici, anahtar)
        buton = tk.Button(menu, text=metin if yetkili else f"{metin}  (kilitli)", anchor="w",
                          relief=tk.FLAT, bg=RENK_MENU, fg="white" if yetkili else RENK_MENU_KILITLI,
                          activebackground=RENK_MENU_SECILI, activeforeground="white",
                          font=("Segoe UI", 10), bd=0, padx=16, pady=10,
                          command=lambda: self.sayfa_goster(anahtar))
        buton.pack(fill=tk.X)
        self._menu_butonlari[anahtar] = buton

    def _durum_cubugu_olustur(self) -> None:
        self.durum = ttk.Label(self, anchor="w", padding=(10, 4))
        self.durum.pack(side=tk.BOTTOM, fill=tk.X)

    def _durum_yaz(self, ek: str = "") -> None:
        metin = f"Sürüm {config.SURUM}  |  Kullanıcı: {self.kullanici.kullanici_adi}"
        self.durum.configure(text=f"{metin}  |  {ek}" if ek else metin)

    # ------------------------------------------------------------ oturum
    def _cikis(self) -> None:
        self._kimlik.cikis_yap(self._token)
        self.cikis_yapildi = True
        self.destroy()

    def _oturum_bitti(self, mesaj: str) -> None:
        if self._kapaniyor:                  # aynı anda birden çok çağrı gelebilir
            return
        self._kapaniyor = True
        messagebox.showwarning("Oturum", mesaj, parent=self)
        self.cikis_yapildi = True            # giriş ekranına dön
        # Hemen değil, o anki olay işlendikten sonra kapat: açık sayfanın
        # yarım kalan kodu silinmiş pencere bileşenlerine erişmesin.
        self.after(0, self.destroy)

    # ------------------------------------------------------------ sayfalar
    def sayfa_goster(self, anahtar: str) -> None:
        try:
            # Asıl yetki kontrolü backend'de: oturum geçerli mi + rol yetkili mi?
            self._kimlik.modul_erisimi(self._token, anahtar)
        except OturumGecersiz as hata:
            self._oturum_bitti(str(hata))
            return
        except YetkisizErisim as hata:
            self._sayfayi_temizle(anahtar)
            self._erisim_engellendi(str(hata))
            return

        self._sayfayi_temizle(anahtar)
        if anahtar == "panel":
            self._panel_sayfasi()
        elif anahtar == "kullanicilar":
            KullanicilarSayfasi(self.icerik, self._kimlik, self._token, self.kullanici,
                                self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Kullanıcılar")
        elif anahtar == "envanter":
            EnvanterSayfasi(self.icerik, self._envanter_servisi, self._token, self.kullanici,
                            self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Envanter Yönetimi")
        elif anahtar == "bagis":
            BagisSayfasi(self.icerik, self._bagis_servisi, self._token, self.kullanici,
                         self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Bağış Girişi")
        elif anahtar == "ihtiyac":
            IhtiyacSayfasi(self.icerik, self._eslestirme_servisi, self._token, self.kullanici,
                           self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("İhtiyaç Eşleştirme")
        elif anahtar == "dagitim":
            RotaSayfasi(self.icerik, self._rota_servisi, self._eslestirme_servisi, self._token, self.kullanici,
                        self._oturum_bitti, self._durum_yaz, self._takip_servisi).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Rota / Dağıtım Planı")
        elif anahtar == "oneri":
            OneriSayfasi(self.icerik, self._oncelik_servisi, self._token, self.kullanici,
                         self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Yapay Zekâ Önerisi")
        elif anahtar == "rapor":
            RaporSayfasi(self.icerik, self._rapor_servisi, self._token, self.kullanici,
                         self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
        elif anahtar == "takip":
            TakipSayfasi(self.icerik, self._takip_servisi, self._token, self.kullanici,
                         self._oturum_bitti, self._durum_yaz).pack(fill=tk.BOTH, expand=True)
            self._durum_yaz("Takip ve Şeffaflık")
        else:
            self._yer_tutucu_sayfa(modul_servisi.modul_bul(anahtar))

    def _sayfayi_temizle(self, anahtar: str) -> None:
        for anahtar_, buton in self._menu_butonlari.items():
            buton.configure(bg=RENK_MENU_SECILI if anahtar_ == anahtar else RENK_MENU)
        for cocuk in self.icerik.winfo_children():
            cocuk.destroy()

    def _baslik(self, metin: str, aciklama: str = "") -> None:
        tk.Label(self.icerik, text=metin, bg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(24, 4))
        if aciklama:
            # Hafta 15: uzun açıklama tek satırda kalıp iki yandan kesiliyordu (Ana Panel); satır kırılsın
            tk.Label(self.icerik, text=aciklama, bg="white", fg="#555", justify=tk.LEFT, wraplength=800,
                     font=("Segoe UI", 10)).pack(anchor="w", padx=24)

    def _erisim_engellendi(self, mesaj: str) -> None:
        self._baslik("Erişim engellendi")
        tk.Label(self.icerik, text=mesaj, bg="#ffebee", fg="#c62828", font=("Segoe UI", 11),
                 padx=12, pady=8).pack(anchor="w", padx=24, pady=20)
        self._durum_yaz("yetkisiz erişim denemesi")

    def _panel_sayfasi(self) -> None:
        self._baslik("Ana Panel",
                     f"Hoş geldiniz, {self.kullanici.ad_soyad}. Bağış malzemelerinin envanterini "
                     "yönetip ihtiyaç noktalarına dağıtımı planlayan masaüstü uygulaması.")
        self._ozet_kartlari()

        tablo = ttk.Treeview(self.icerik, columns=("hafta", "durum", "erisim", "aciklama"), height=8)
        tablo.heading("#0", text="Modül")
        tablo.heading("hafta", text="Hafta")
        tablo.heading("durum", text="Durum")
        tablo.heading("erisim", text="Erişim")
        tablo.heading("aciklama", text="Kapsam")
        tablo.column("#0", width=160)
        tablo.column("hafta", width=50, anchor="center")
        tablo.column("durum", width=75, anchor="center")
        tablo.column("erisim", width=55, anchor="center")
        tablo.column("aciklama", width=380)
        for durum, renk in ((modul_servisi.HAZIR, "#2e7d32"), (modul_servisi.KISMEN, "#ef6c00"),
                            (modul_servisi.PLANLANDI, "#78909c")):
            tablo.tag_configure(durum, foreground=renk)
        for modul in sorted(modul_servisi.modulleri_getir(), key=lambda m: m.hafta):
            erisim = "var" if erisebilir_mi(self.kullanici, modul.anahtar) else "yok"
            tablo.insert("", tk.END, text=modul.ad, tags=(modul.durum,),
                         values=(modul.hafta, modul.durum, erisim, modul.aciklama))
        tablo.pack(fill=tk.BOTH, expand=True, padx=24, pady=16)
        self._durum_yaz()

    def _ozet_kartlari(self) -> None:
        ozet = self._ozet_servisi.panel_ozeti(self._token)
        satir = tk.Frame(self.icerik, bg="white")
        satir.pack(fill=tk.X, padx=24, pady=(16, 0))
        kartlar = (
            ("Malzeme çeşidi", ozet.malzeme_cesidi, "#1565c0"),
            ("Depo", ozet.depo, "#ef6c00"),
            ("İhtiyaç noktası", ozet.ihtiyac_noktasi, "#2e7d32"),
            ("Bekleyen talep", ozet.bekleyen_talep, "#c62828"),
            ("Kritik stok", ozet.kritik_stok, "#6a1b9a"),
        )
        for baslik, deger, renk in kartlar:
            kart = tk.Frame(satir, bg="#f5f5f5", highlightbackground=renk, highlightthickness=2)
            kart.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))
            tk.Label(kart, text=str(deger), bg="#f5f5f5", fg=renk,
                     font=("Segoe UI", 20, "bold")).pack(pady=(8, 0))
            tk.Label(kart, text=baslik, bg="#f5f5f5", fg="#455a64",
                     font=("Segoe UI", 9)).pack(pady=(0, 8))
        if ozet.bos_mu:
            tk.Label(self.icerik, bg="white", fg="#e65100", font=("Segoe UI", 9),
                     text="Veritabanı boş. Örnek veri için: "
                          "python -m backend.data.kurulum --ornek-veri").pack(anchor="w", padx=24, pady=(6, 0))

    def _yer_tutucu_sayfa(self, modul: modul_servisi.ModulBilgisi) -> None:
        self._baslik(modul.ad, modul.aciklama)
        tk.Label(self.icerik, text=f"Bu modül {modul.hafta}. haftada geliştirilecek.",
                 bg="#fff3e0", fg="#e65100", font=("Segoe UI", 11),
                 padx=12, pady=8).pack(anchor="w", padx=24, pady=20)
        self._durum_yaz(f"{modul.ad}: yer tutucu")
