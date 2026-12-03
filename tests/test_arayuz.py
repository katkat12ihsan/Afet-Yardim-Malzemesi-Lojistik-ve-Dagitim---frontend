"""Hafta 8 - Arayüz entegrasyon (duman) testi.

Gerçek pencereleri açar: her rol için her menü sayfası ve her sekme açılır, hata
olmamalı ve rol kuralları ekranda da doğru görünmeli. Geçici bir veritabanı kullanır;
kullanıcının gerçek veritabanına dokunmaz.

    .venv\\Scripts\\python.exe -m unittest      (frontend klasöründe)
"""

import os
import tempfile
import unittest
from unittest import mock

# Backend ayarları içe aktarılırken okunur: geçici veritabanını ÖNCE tanımla
_KLASOR = tempfile.TemporaryDirectory()
os.environ["AFET_DB_YOLU"] = os.path.join(_KLASOR.name, "arayuz_testi.db")

from tkinter import TclError, ttk  # noqa: E402

from backend import config  # noqa: E402
from backend.data.database import baglanti_ac, islem, migrasyonlari_uygula  # noqa: E402
from backend.data.ornek_veri import KULLANICILAR, ornek_kullanicilari_yukle, ornek_veri_yukle  # noqa: E402
from backend.models import Rol  # noqa: E402
from backend.services import modul_servisi  # noqa: E402
from backend.services.bagis_servisi import BagisServisi  # noqa: E402
from backend.services.envanter_servisi import EnvanterServisi  # noqa: E402
from backend.services.eslestirme_servisi import EslestirmeServisi  # noqa: E402
from backend.services.kimlik_servisi import KimlikServisi  # noqa: E402
from backend.services.ozet_servisi import OzetServisi  # noqa: E402
from backend.entegrasyon.harita_api import OrsIstemcisi  # noqa: E402
from backend.services.rota_servisi import KAYNAK_TAHMIN, RotaServisi  # noqa: E402
from backend.entegrasyon.yapay_zeka import ClaudeIstemcisi  # noqa: E402
from backend.services.oncelik_servisi import OncelikServisi  # noqa: E402
from backend.services.takip_servisi import TakipServisi  # noqa: E402
from backend.services.rapor_servisi import RaporServisi  # noqa: E402
from backend.services.bildirim_servisi import BildirimServisi  # noqa: E402
from backend.services.yetki import erisebilir_mi  # noqa: E402
from frontend.giris_penceresi import GirisPenceresi  # noqa: E402
from frontend.main_window import AnaPencere  # noqa: E402


def tearDownModule():
    _KLASOR.cleanup()


class ArayuzTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config.PAROLA_ITERASYON = 1_000
        cls.db = baglanti_ac()
        migrasyonlari_uygula(cls.db)
        with islem(cls.db):
            ornek_veri_yukle(cls.db)
            ornek_kullanicilari_yukle(cls.db)
        cls.kimlik = KimlikServisi(cls.db)
        env = EnvanterServisi(cls.db, cls.kimlik)
        # Rota: anahtarsız istemci -> testler gerçek harita servisine gitmez (kuş uçuşu tahmin)
        cls.servisler = (OzetServisi(cls.db, cls.kimlik), env, BagisServisi(cls.db, cls.kimlik, env),
                         EslestirmeServisi(cls.db, cls.kimlik, env),
                         RotaServisi(cls.db, cls.kimlik, OrsIstemcisi("")))
        # Yapay zekâ: anahtarsız istemci -> testler Claude'a gitmez (kural tabanlı öneri)
        cls.oncelik = OncelikServisi(cls.db, cls.kimlik, cls.servisler[3], cls.servisler[4], ClaudeIstemcisi(""))
        cls.takip = TakipServisi(cls.db, cls.kimlik, cls.servisler[3])
        cls.rapor = RaporServisi(cls.db, cls.kimlik, cls.servisler[3], cls.takip)
        cls.bildirim = BildirimServisi(cls.db, cls.kimlik)
        cls.parola = {k: p for k, _, p, _, _ in KULLANICILAR}

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def pencere(self, kadi):
        ozet, env, bagis, esl, rota = self.servisler
        token = self.kimlik.giris_yap(kadi, self.parola[kadi])
        w = AnaPencere(self.kimlik, ozet, env, token, bagis, esl, rota, self.oncelik, self.takip, self.rapor,
                       self.bildirim)
        def kapat():
            try:
                w.destroy()
            except TclError:          # test içinde zaten kapandıysa (ör. Çıkış Yap)
                pass
        self.addCleanup(kapat)
        return w

    def test_giris_penceresi_acilir(self):
        g = GirisPenceresi(self.kimlik)
        g.update()
        self.assertIn("Giriş", g.title())
        g.destroy()

    def test_her_rolde_her_sayfa_ve_sekme_hatasiz_acilir(self):
        for kadi, _, _, rol, _ in KULLANICILAR:
            w = self.pencere(kadi)
            for anahtar in ["panel"] + [m.anahtar for m in modul_servisi.modulleri_getir()]:
                with self.subTest(kullanici=kadi, sayfa=anahtar):
                    w.sayfa_goster(anahtar)
                    w.update()
                    icerik = w.icerik.winfo_children()
                    self.assertTrue(icerik, "sayfa boş")
                    for defter in (c for c in icerik[0].winfo_children() if isinstance(c, ttk.Notebook)):
                        for i in range(len(defter.tabs())):
                            defter.select(i)
                            w.update()
                    yetkili = anahtar == "panel" or erisebilir_mi(w.kullanici, anahtar)
                    engellendi = any(getattr(c, "cget", None) and c.winfo_class() == "Label"
                                     and c.cget("text") == "Erişim engellendi" for c in icerik)
                    self.assertEqual(engellendi, not yetkili)
            w._cikis()

    def test_menude_yetkisiz_moduller_kilitli(self):
        w = self.pencere("depo1")
        kilitli = {a for a, b in w._menu_butonlari.items() if "(kilitli)" in b.cget("text")}
        self.assertEqual(kilitli, {"ihtiyac", "dagitim", "oneri", "rapor", "kullanicilar"})

    def test_rota_sayfasi_secilen_dagitimin_rotasini_cizer(self):
        w = self.pencere("kurum1")
        w.sayfa_goster("dagitim")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        satirlar = sayfa.t_dagitim.get_children()
        self.assertGreater(len(satirlar), 0)
        self.assertIn("tanımlı değil", sayfa.l_servis.cget("text"))      # anahtarsız: uyarı görünür
        sayfa.t_dagitim.selection_set(satirlar[0])
        w.update()                                                        # <<TreeviewSelect>> -> rota
        self.assertEqual(sayfa.son_rota.dagitim_id, int(satirlar[0]))
        self.assertEqual(sayfa.son_rota.kaynak, KAYNAK_TAHMIN)
        self.assertIn("km", sayfa.l_olcu.cget("text"))
        self.assertIn("Kuş uçuşu tahmin", sayfa.l_uyari.cget("text"))
        self.assertTrue(sayfa.tuval.find_all())                           # rota çizildi

    def test_panelde_modul_durumlari_gorunur(self):
        w = self.pencere("yonetici")
        w.update()
        tablo = next(c for c in w.icerik.winfo_children() if isinstance(c, ttk.Treeview))
        durumlar = {tablo.item(i, "text"): tablo.set(i, "durum") for i in tablo.get_children()}
        self.assertEqual(durumlar["Envanter Yönetimi"], modul_servisi.HAZIR)
        self.assertEqual(durumlar["Rota / Dağıtım Planı"], modul_servisi.HAZIR)       # Hafta 9
        self.assertEqual(durumlar["Yapay Zekâ Önerisi"], modul_servisi.HAZIR)         # Hafta 10
        self.assertEqual(durumlar["Şeffaflık Raporu"], modul_servisi.HAZIR)           # Hafta 12


    def test_parola_sifirlama_ve_ilk_giriste_yeni_parola(self):
        """Yönetici sıfırlar -> geçici parola bir kez görünür -> kullanıcı girişte kendi parolasını belirler."""
        self.kimlik.kayit_ol("unutkan", "Unutkan Kişi", "Eski12345", "Eski12345", Rol.KURUM)
        w = self.pencere("yonetici")
        w.sayfa_goster("kullanicilar")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        satir = next(i for i in sayfa.t_kullanici.get_children() if sayfa.t_kullanici.set(i, "kadi") == "unutkan")
        sayfa.t_kullanici.selection_set(satir)
        with mock.patch("frontend.kullanicilar_sayfasi.messagebox.askyesno", return_value=True):
            sayfa._parola_sifirla()
        gecici = sayfa.e_gecici.get()
        sayfa.e_gecici.winfo_toplevel().destroy()
        satir = next(i for i in sayfa.t_kullanici.get_children() if sayfa.t_kullanici.set(i, "kadi") == "unutkan")
        self.assertEqual(sayfa.t_kullanici.set(satir, "durum"), "parola sıfırlandı")
        self.assertEqual(sayfa.t_sifirlama.set(sayfa.t_sifirlama.get_children()[0], "kadi"), "unutkan")

        g = GirisPenceresi(self.kimlik)

        def kapat():
            try:
                g.destroy()
            except TclError:          # başarılı girişte pencere kendini kapatır
                pass
        self.addCleanup(kapat)
        g.e_kadi.insert(0, "unutkan")
        g.e_parola.insert(0, gecici)
        g._giris()                                   # oturum açılmaz, yeni parola formu gelir
        self.assertIsNone(g.token)
        g.y_parola.insert(0, "Yeni12345")
        g.y_tekrar.insert(0, "Yeni12345")
        kaydet = next(c for c in g.govde.winfo_children()
                      if c.winfo_class() == "TButton" and "Kaydet" in c.cget("text"))
        kaydet.invoke()
        self.assertEqual(self.kimlik.oturum_dogrula(g.token).kullanici_adi, "unutkan")


    def test_yapay_zeka_onerisi_sayfasi(self):
        """Öneri Üret -> ayrı iş parçacığı -> sonuç tabloda; anahtarsız: kural tabanlı ve nedeni."""
        import time
        w = self.pencere("kurum1")
        w.sayfa_goster("oneri")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        self.assertGreater(len(sayfa.t_oneri.get_children()), 0)          # Hafta 11: boş açılmaz (ön izleme)
        self.assertIn("ön izleme", sayfa.l_kaynak.cget("text"))
        sayfa.oneri_uret()
        self.assertEqual(str(sayfa.b_uret.cget("state")), "disabled")      # çalışırken düğme kilitli
        bitis = time.monotonic() + 10
        while sayfa.calisiyor and time.monotonic() < bitis:
            w.update()
            time.sleep(0.02)
        self.assertFalse(sayfa.calisiyor)
        satirlar = sayfa.t_oneri.get_children()
        self.assertGreater(len(satirlar), 0)
        self.assertEqual(sayfa.t_oneri.set(satirlar[0], "sira"), "1")
        self.assertIn("Kural tabanlı", sayfa.l_kaynak.cget("text"))
        self.assertIn("anahtarı tanımlı değil", sayfa.l_kaynak.cget("text"))
        self.assertTrue(sayfa.l_gerekce.cget("text"))                     # ilk satırın gerekçesi
        sayfa.defter.select(1)
        w.update()
        self.assertGreater(len(sayfa.t_kayit.get_children()), 0)          # şeffaflık kaydı


    def test_takip_teslim_onayi_ve_bagis_izi(self):
        """Takip: yoldaki dağıtım için teslim onayı penceresi; bağış izi takip koduyla."""
        w = self.pencere("kurum1")
        w.sayfa_goster("takip")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        yolda = sayfa.t_yolda.get_children()
        self.assertEqual(len(yolda), 1)
        pencere = sayfa.teslim_penceresi(int(yolda[0]))
        w.update()
        pencere.kaydet()                                                  # teslim alan boş -> hata, pencere açık
        self.assertIn("3-80", pencere.l_hata.cget("text"))
        pencere.e_alan.insert(0, "Kriz masası sorumlusu")
        pencere.kaydet()
        w.update()
        self.assertEqual(sayfa.t_yolda.get_children(), ())
        self.assertEqual(sayfa.t_teslim.set(sayfa.t_teslim.get_children()[0], "sonuc"), "Tam")
        sayfa.defter.select(1)
        w.update()
        sayfa.izi_goster("BG-00001")
        self.assertGreater(len(sayfa.t_iz.get_children()), 0)
        sayfa.defter.select(2)
        w.update()
        self.assertGreater(len(sayfa.t_ozet.get_children()), 0)

    def test_depo_rolunde_teslim_sekmesi_yok(self):
        w = self.pencere("depo1")
        w.sayfa_goster("takip")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        self.assertFalse(sayfa.teslim_yetkisi)
        self.assertEqual([sayfa.defter.tab(t, "text") for t in sayfa.defter.tabs()], ["Bağış İzi", "Şeffaflık Özeti"])


    def test_seffaflik_raporu_grafik_ve_csv(self):
        import tempfile, os
        w = self.pencere("kurum1")
        w.sayfa_goster("rapor")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        self.assertTrue(sayfa.kartlar["ortalama"].startswith("%"))
        self.assertGreater(len(sayfa.g_malzeme.tuval.find_all()), 10)            # grafik çizildi
        self.assertGreater(len(sayfa.t_malzeme.get_children()), 0)               # aynı verinin tablosu
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "nokta.csv")
            self.assertGreater(sayfa.csv_kaydet("nokta", yol), 0)
            self.assertTrue(os.path.getsize(yol) > 0)

    def test_bildirimler_dugmesi_ve_okundu(self):
        w = self.pencere("yonetici")
        metin = w.b_bildirim.cget("text")
        self.assertRegex(metin, r"Bildirimler \(\d+\)")
        sayi = int(metin.split("(")[1].rstrip(")"))
        pencere = w.bildirimleri_ac()
        w.update()
        ilk = pencere.tablo.get_children()[0]
        pencere.tablo.selection_set(ilk)
        pencere.okundu()
        w.update()
        self.assertEqual(w.b_bildirim.cget("text"), f"Bildirimler ({sayi - 1})" if sayi > 1 else "Bildirimler")
        pencere.destroy()


    def test_beklenmeyen_hata_mesaj_gosterir_ve_hata_log_yazar(self):
        """H13-4: düğme komutundaki yakalanmamış hata exe'de sessizce kaybolmamalı."""
        from frontend import hata_yakalayici
        hata_yakalayici.kur()
        with tempfile.TemporaryDirectory() as klasor,                 mock.patch.object(config, "VERI_KLASORU", klasor),                 mock.patch.object(hata_yakalayici.messagebox, "showerror") as goster,                 mock.patch.object(hata_yakalayici.sys, "stderr"):
            g = GirisPenceresi(self.kimlik)
            self.addCleanup(g.destroy)
            def bozuk():
                raise ValueError("cannot convert float NaN to integer")
            g.after_idle(bozuk)
            g.update()                                                    # Tk geri çağrısı hata verir
            goster.assert_called_once()
            self.assertIn("ValueError", goster.call_args.args[1])
            log = open(os.path.join(klasor, "hata.log"), encoding="utf-8").read()
            self.assertIn("cannot convert float NaN", log)
            self.assertIn("Traceback", log)

    def test_envanterde_gecersiz_sayi_mesajla_reddedilir(self):
        """H13-1: 'nan' girilince çökme değil, doğrulama mesajı."""
        from backend.services.hatalar import DogrulamaHatasi
        env = self.servisler[1]
        token = self.kimlik.giris_yap("depo1", self.parola["depo1"])
        depo = env.erisilebilir_depolar(token)[0].id
        malzeme = env.malzemeler(token)[0].id
        for metin in ("nan", "inf", "1e3"):
            with self.subTest(metin=metin), self.assertRaises(DogrulamaHatasi):
                env.stok_girisi(token, depo, malzeme, metin)


    def test_envanter_aramasi_ve_klavye(self):
        """Hafta 14: aksansız/kategori araması; iletişim penceresi Enter ile kaydeder, Esc ile kapanır."""
        import tkinter as tk
        w = self.pencere("depo1")
        w.sayfa_goster("envanter")
        w.update()
        s = w.icerik.winfo_children()[0]
        s.e_ara.insert(0, "cadir")
        s.yenile()
        self.assertEqual([s._satirlar[i].malzeme for i in s.t_stok.get_children()], ["Çadır (4 kişilik)"])
        s.e_ara.delete(0, tk.END)
        s.e_ara.insert(0, "xyz")
        s.yenile()
        self.assertIn("eşleşen yok", s.l_ozet.cget("text"))
        s.e_ara.delete(0, tk.END)
        s.yenile()

        def acik_pencereler():
            def tum(x):
                for c in x.winfo_children():
                    yield c
                    yield from tum(c)
            return [x for x in tum(w) if isinstance(x, tk.Toplevel) and x.winfo_exists()]

        satir = next(i for i in s.t_stok.get_children() if s._satirlar[i].malzeme == "Battaniye")
        once = s._satirlar[satir].miktar
        s.t_stok.selection_set(satir)
        s._hareket_penceresi("giris")
        w.update()
        [p] = acik_pencereler()
        self.assertEqual(p.focus_lastfor().winfo_class(), "TEntry")          # imleç miktar alanında
        alan = p.focus_lastfor()
        alan.focus_force()
        w.update()
        alan.event_generate("<Escape>")
        w.update()
        self.assertEqual(acik_pencereler(), [])                          # Esc: kapandı, kayıt yok
        s.t_stok.selection_set(next(i for i in s.t_stok.get_children() if s._satirlar[i].malzeme == "Battaniye"))
        s._hareket_penceresi("giris")
        w.update()
        [p] = acik_pencereler()
        p.focus_lastfor().insert(0, "5")
        alan = p.focus_lastfor()
        alan.focus_force()
        w.update()
        alan.event_generate("<Return>")
        w.update()
        self.assertEqual(acik_pencereler(), [])
        yeni_satir = next(i for i in s.t_stok.get_children() if s._satirlar[i].malzeme == "Battaniye")
        self.assertEqual(s._satirlar[yeni_satir].miktar, once + 5)         # Enter: kaydedildi


    def test_baslangic_dosyalari_derlenir(self):
        """Hafta 14: main.py ve dagitim betikleri sözdizimi hatasız (arayüz testleri main.py'yi içe aktarmıyordu).

        Temiz ortam denemesinde main.py'deki bir sözdizimi hatası ancak 'import main' ile görüldü.
        """
        import importlib
        import py_compile
        from pathlib import Path
        kok = Path(__file__).resolve().parent.parent
        for dosya in ["main.py", *sorted(str(p.relative_to(kok)) for p in (kok / "dagitim").glob("*.py"))]:
            with self.subTest(dosya=dosya):
                py_compile.compile(str(kok / dosya), doraise=True)
        main = importlib.import_module("main")
        self.assertTrue(callable(main.main))


    def test_bagis_izi_kod_yazilisi_ve_eski_kayit_uyarisi(self):
        """v1.0.2: 'BG00001' gibi yazılış tanınır; giriş hareketi olmayan eski bağışta neden yazılır."""
        with islem(self.db):
            eski = self.db.execute("INSERT INTO bagis (bagisci_id, depo_id, tarih, aciklama) VALUES (1, 1, ?, '')",
                                   ("2026-10-01T10:00:00",)).lastrowid
            self.db.execute("INSERT INTO bagis_kalemi (bagis_id, malzeme_id, miktar) VALUES (?, 1, 10)", (eski,))
        w = self.pencere("yonetici")
        w.sayfa_goster("takip")
        w.update()
        sayfa = w.icerik.winfo_children()[0]
        sayfa.defter.select(1)
        sayfa._bagislari_doldur()
        w.update()
        sayfa.izi_goster("BG00001")                                   # tiresiz yazılış
        w.update()
        self.assertIn("BG-00001", sayfa.l_iz_baslik.cget("text"))
        self.assertEqual(sayfa.t_bagis.selection(), ("1",))           # listede de seçili
        sayfa.izi_goster(f"bg {eski:05d}")
        w.update()
        self.assertIn("giriş hareketi kayıtlı değil", sayfa.l_iz_not.cget("text"))
        ilk = sayfa.t_iz.get_children()[0]
        self.assertIn("iz yok", sayfa.t_iz.set(ilk, "durum"))
        with islem(self.db):
            self.db.execute("DELETE FROM bagis WHERE id = ?", (eski,))


if __name__ == "__main__":
    unittest.main()
