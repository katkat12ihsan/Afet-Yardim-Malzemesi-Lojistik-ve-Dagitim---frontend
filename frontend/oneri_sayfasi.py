"""Sunum katmanı - Yapay Zekâ Önerisi: dağıtım önceliği ve rota (Hafta 10).

"Öneri Üret":
  1. Ana iş parçacığında OncelikServisi.girdi_hazirla (veritabanı: talepler, stok, rota önbelleği).
  2. AYRI iş parçacığında yapay_zekaya_sor (yalnızca ağ; Claude birkaç saniye ile bir dakika
     arasında yanıt verebilir). Pencere bu sırada donmaz; düğme kilitlenir, durum yazısı görünür.
     sqlite bağlantısı iş parçacıkları arasında paylaşılmaz: veritabanı işleri ana iş parçacığında.
  3. Ana iş parçacığında sonuclandir (doğrulama, kural tabanlıya geri dönüş, kayıt) ve tablo.

Yapay zekâ öneri verir, karar insandadır: "Dağıtımı Planla" seçili talep için onay ister.
"""

import queue
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from typing import Callable, Optional

from backend.entegrasyon.yapay_zeka import YapayZekaHatasi
from backend.models import Kullanici
from backend.services.oncelik_servisi import OncelikOnerisi, OncelikServisi
from backend.services.rota_servisi import sure_yaz

from frontend.ortak import ServisCagirici, bilgi, sayi_yaz, tablo, tarih_yaz

RENK_AI, RENK_KURAL, RENK_UYARI = "#2e7d32", "#ef6c00", "#c62828"
ONCELIK_RENGI = {"Kritik": "#c62828", "Yüksek": "#ef6c00", "Orta": "#1565c0", "Düşük": "#607d8b"}
DURUM_ADI = {"gecerli": "Yapay zekâ (geçerli)", "gecersiz": "Geçersiz çıktı → kural", "hata": "Hata → kural",
             "kural": "Kural tabanlı"}


class OneriSayfasi(tk.Frame):
    def __init__(self, ust: tk.Widget, servis: OncelikServisi, token: str, kullanici: Kullanici,
                 oturum_bitti: Callable[[str], None], durum_yaz: Callable[[str], None]) -> None:
        super().__init__(ust, bg="white")
        self._servis = servis
        self._token = token
        self._durum_yaz = durum_yaz
        self._cagir = ServisCagirici(self, token, oturum_bitti)
        self._kuyruk: "queue.Queue" = queue.Queue()
        self.calisiyor = False
        self.oneri: Optional[OncelikOnerisi] = None
        self._satirlar: dict[str, object] = {}

        tk.Label(self, text="Yapay Zekâ Önerisi — Dağıtım Önceliği", bg="white",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=24, pady=(18, 2))
        durum = servis.servis_durumu()
        tk.Label(self, text=durum, bg="white", font=("Segoe UI", 9), wraplength=760, justify=tk.LEFT,
                 fg=RENK_AI if "tanımlı değil" not in durum else RENK_KURAL).pack(anchor="w", padx=24)

        ust_satir = tk.Frame(self, bg="white")
        ust_satir.pack(fill=tk.X, padx=24, pady=(6, 0))
        self.b_uret = ttk.Button(ust_satir, text="Öneri Üret", command=self.oneri_uret)
        self.b_uret.pack(side=tk.LEFT)
        ttk.Button(ust_satir, text="Seçili Talep için Dağıtımı Planla", command=self._planla).pack(side=tk.LEFT, padx=8)
        self.l_kaynak = tk.Label(ust_satir, bg="white", font=("Segoe UI", 9, "bold"), fg="#546e7a",
                                 wraplength=470, justify=tk.LEFT)
        self.l_kaynak.pack(side=tk.LEFT, padx=8)

        self.defter = ttk.Notebook(self)
        self.defter.pack(fill=tk.BOTH, expand=True, padx=24, pady=(6, 10))
        self._oneri_sekmesi()
        self._kayit_sekmesi()
        self.defter.bind("<<NotebookTabChanged>>", lambda _: self._kayitlari_doldur())
        # Hafta 11 düzeltmesi: sayfa boş açılmasın. Bu oturumda üretilmiş son öneri varsa o,
        # yoksa kural tabanlı ön izleme (yapay zekâya sorulmaz, kayıt yazılmaz).
        ilk = self._cagir(servis.son_oneri) or self._cagir(servis.onizleme)
        if ilk is not None:
            self.goster(ilk)

    # ------------------------------------------------------------ sekmeler
    def _oneri_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Öncelik Sırası")
        bilgi(s, "Sıra yapay zekâdan gelir ve doğrulanır; doğrulanmazsa kural tabanlı sıra gösterilir. "
                 "\"Kural\" sütunu kural tabanlı sırayı, ▲▼ farkı gösterir. Bir satır seçin: gerekçe aşağıda.")
        self.t_oneri = tablo(s, (
            ("sira", "Sıra", 38, "center"), ("nokta", "İhtiyaç noktası", 132), ("malzeme", "Malzeme · kalan", 132),
            ("oncelik", "Öncelik", 55, "center"), ("nufus", "Nüfus", 45, "e"), ("bekleme", "Bekleme", 55, "e"),
            ("depo", "Depo", 118), ("yol", "Yol", 105, "e"), ("puan", "Puan", 40, "e"), ("kural", "Kural", 45, "center")),
            yukseklik=7)
        for ad, renk in ONCELIK_RENGI.items():
            self.t_oneri.tag_configure(ad, foreground=renk)
        self.t_oneri.tag_configure("stoksuz", background="#fff3e0")
        self.t_oneri.bind("<<TreeviewSelect>>", lambda _: self._gerekce_goster())
        self.l_gerekce = tk.Label(s, bg="white", fg="#263238", font=("Segoe UI", 9), justify=tk.LEFT,
                                  wraplength=760, anchor="w")
        self.l_gerekce.pack(fill=tk.X, pady=(6, 0))
        self.l_ozet = tk.Label(s, bg="white", fg="#1b5e20", font=("Segoe UI", 9, "italic"), justify=tk.LEFT,
                               wraplength=760, anchor="w")
        self.l_ozet.pack(fill=tk.X, pady=(4, 0))
        self.l_uyari = tk.Label(s, bg="white", fg=RENK_UYARI, font=("Segoe UI", 9), justify=tk.LEFT,
                                wraplength=760, anchor="w")
        self.l_uyari.pack(fill=tk.X, pady=(4, 0))

    def _kayit_sekmesi(self) -> None:
        s = tk.Frame(self.defter, bg="white", padx=8, pady=6)
        self.defter.add(s, text="Öneri Kayıtları (şeffaflık)")
        bilgi(s, "Her öneri isteği silinmeden saklanır: kim, ne zaman, hangi model ve istem sürümü, sonuç ve "
                 "kural tabanlıya geçildiyse nedeni. Modele giden veri ve ham yanıt veritabanında durur.")
        self.t_kayit = tablo(s, (
            ("tarih", "Tarih", 118), ("kadi", "Kullanıcı", 70), ("durum", "Sonuç", 135), ("model", "Model", 118),
            ("talep", "Talep", 42, "e"), ("sure", "Süre", 50, "e"), ("aciklama", "Açıklama / neden", 232)),
            yukseklik=12)

    # -------------------------------------------------------- öneri üretimi
    def oneri_uret(self) -> None:
        if self.calisiyor:
            return
        girdi = self._cagir(self._servis.girdi_hazirla, baslik="Öneri hazırlanamadı")
        if girdi is None:
            return
        self.calisiyor = True
        self.b_uret.configure(state="disabled")
        self.configure(cursor="watch")
        self.l_kaynak.configure(text=f"Yapay zekâ önerisi hazırlanıyor… ({len(girdi.talepler)} açık talep)",
                                fg="#546e7a")
        self._durum_yaz("Yapay zekâ önerisi hazırlanıyor…")

        def isci() -> None:                                  # yalnızca ağ; veritabanına dokunmaz
            try:
                self._kuyruk.put((girdi, self._servis.yapay_zekaya_sor(girdi), None))
            except YapayZekaHatasi as hata:
                self._kuyruk.put((girdi, None, hata))
            except Exception as hata:                         # beklenmeyen hata da arayüzü kilitlemesin
                self._kuyruk.put((girdi, None, YapayZekaHatasi("servis_hatasi", type(hata).__name__)))

        threading.Thread(target=isci, daemon=True).start()
        self.after(150, self._bekle)

    def _bekle(self) -> None:
        try:
            girdi, yanit, hata = self._kuyruk.get_nowait()
        except queue.Empty:
            if self.winfo_exists():
                self.after(150, self._bekle)
            return
        self.calisiyor = False
        if not self.winfo_exists():
            return
        self.b_uret.configure(state="normal")
        self.configure(cursor="")
        oneri = self._cagir(self._servis.sonuclandir, girdi, yanit, hata, baslik="Öneri tamamlanamadı")
        if oneri is not None:
            self.goster(oneri)

    # -------------------------------------------------------------- gösterim
    def goster(self, oneri: OncelikOnerisi) -> None:
        self.oneri = oneri
        self.l_kaynak.configure(text=oneri.kaynak_metni, fg=RENK_AI if oneri.yapay_zeka_mi else RENK_KURAL)
        self.t_oneri.delete(*self.t_oneri.get_children())
        self._satirlar = {}
        for s in oneri.satirlar:
            t = s.talep
            yol = f"{sayi_yaz(t.yol_km)} km · {sure_yaz(t.yol_sure_dk)}" if t.yol_km is not None else "-"
            fark = "" if s.sira_farki == 0 else (f" ▲{s.sira_farki}" if s.sira_farki > 0 else f" ▼{-s.sira_farki}")
            iid = self.t_oneri.insert("", tk.END, tags=(t.oncelik_adi, "stoksuz") if t.karsilanabilir <= 0
                                      else (t.oncelik_adi,), values=(
                s.sira, t.nokta, f"{t.malzeme} · {sayi_yaz(t.kalan)} {t.birim}", t.oncelik_adi, t.nufus,
                f"{t.bekleme_gun} gün", t.depo or "stok yok", yol, s.puan, f"{s.kural_sira}{fark}"))
            self._satirlar[iid] = s
        self.l_ozet.configure(text=f"Genel değerlendirme: {oneri.genel_degerlendirme}" if oneri.genel_degerlendirme else "")
        self.l_uyari.configure(text="\n".join(f"⚠ {u}" for u in oneri.uyarilar))
        cocuklar = self.t_oneri.get_children()
        if cocuklar:
            self.t_oneri.selection_set(cocuklar[0])
        else:
            self.l_gerekce.configure(text="Açık talep yok.")
        self._durum_yaz(f"Öneri: {len(oneri.satirlar)} talep · {'yapay zekâ' if oneri.yapay_zeka_mi else 'kural tabanlı'}")

    def _gerekce_goster(self) -> None:
        secim = self.t_oneri.selection()
        if not secim:
            return
        s = self._satirlar[secim[0]]
        t = s.talep
        ek = f" Eksik: {sayi_yaz(t.eksik)} {t.birim}." if t.eksik > 0 else ""
        self.l_gerekce.configure(text=f"{s.sira}. {t.nokta} — {t.malzeme}: {s.gerekce}{ek}  "
                                      f"(depo: {t.depo or 'stok yok'}; rota: {t.rota_kaynagi}; "
                                      f"kural puanı {t.kural_puani})")

    # -------------------------------------------------------------- planlama
    def _planla(self) -> None:
        secim = self.t_oneri.selection()
        if not secim:
            messagebox.showinfo("Talep seçin", "Önce öneri üretip listeden bir talep seçin.", parent=self)
            return
        t = self._satirlar[secim[0]].talep
        if not messagebox.askyesno(
                "Dağıtımı planla",
                f"{t.nokta} — {t.malzeme} ({sayi_yaz(t.kalan)} {t.birim}) için güncel eşleştirme önerisi "
                "dağıtım olarak planlansın mı?\n\nÖneri yapay zekâdan gelse de karar sizindir.", parent=self):
            return
        plaka = simpledialog.askstring("Araç plakası", "Araç plakası (isteğe bağlı):", parent=self) or ""
        dagitimlar = self._cagir(self._servis.dagitimi_planla, t.talep_id, plaka, baslik="Planlanamadı")
        if dagitimlar:
            self._durum_yaz(f"{len(dagitimlar)} dağıtım planlandı: {t.nokta} — {t.malzeme}")
            guncel = self._cagir(self._servis.onizleme)      # veri değişti: sıra güncel kural ön izlemesiyle
            if guncel is not None:
                self.goster(guncel)
            messagebox.showinfo("Planlandı", f"{len(dagitimlar)} dağıtım planlandı. Rota / Dağıtım Planı "
                                             "sayfasından yola çıkarabilirsiniz.", parent=self)

    # -------------------------------------------------------------- kayıtlar
    def _kayitlari_doldur(self) -> None:
        if self.defter.index("current") != 1:
            return
        self.t_kayit.delete(*self.t_kayit.get_children())
        for k in self._cagir(self._servis.kayitlar, 50) or []:
            self.t_kayit.insert("", tk.END, values=(
                tarih_yaz(k["tarih"]), k["kullanici_adi"], DURUM_ADI.get(k["durum"], k["durum"]),
                k["model"], k["talep_sayisi"], f"{k['sure_ms'] / 1000:.1f} sn" if k["sure_ms"] else "-",
                k["aciklama"] or "-"))
