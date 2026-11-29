# P16 · Afet Yardım Malzemesi Lojistik ve Dağıtım — **Frontend**

Bağış malzemelerinin envanterini yönetip ihtiyaç noktalarına dağıtımı planlayan **Python masaüstü uygulaması**nın arayüzü (Tkinter).

| Depo | İçerik |
|---|---|
| [Backend](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend) | Varlık, iş ve veri erişim katmanları, veritabanı şeması, testler, **proje dokümantasyonu** |
| **Frontend (bu depo)** | Tkinter arayüzü (`frontend/`) ve başlangıç noktası (`main.py`) |

> Bilgisayar Uygulamaları I — Proje Tabanlı Öğrenme dersi projesi · İhsan Katkat (251161036)
> Durum: **Hafta 14 — Dokümantasyon ve Dağıtım Hazırlığı [`v0.12.0`](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---frontend/tree/v0.12.0)** (backend de `v0.12.0`: [teknik dokümantasyon](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Teknik-Dokumantasyon.md), [servis API](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Servis-API.md)) · exe derlemesi: [dagitim/](dagitim/README.md) · vize sürümü [`v0.6.0`](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---frontend/tree/v0.6.0) · [Değişiklik günlüğü](CHANGELOG.md)

## Hızlı başlangıç

| Kim | Ne yapar | Gereken |
|---|---|---|
| **Kullanıcı / sunum** | `AfetLojistik.exe`'ye çift tıklar (demo için `--demo` kısayolu) | Windows; Python gerekmez. Exe'nin nasıl üretildiği: [dagitim/README.md](dagitim/README.md) |
| **Öğretim elemanı / değerlendirici** | Depoyu klonlar, `baslat.bat`'a çift tıklar | Windows, Python 3.10+, Git, internet (ilk kurulumda) |
| **Geliştirici** | Elle kurulum (aşağıda), iki depo yan yana, `pip install -e` | Aynı |

Uygulama açılınca giriş ekranı gelir; test hesapları `yonetici`, `kurum1`, `depo1` (parolalar backend `backend/data/ornek_veri.py` → `KULLANICILAR`). Ne göstereceğinizi bilmiyorsanız: [Demo senaryosu](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Demo-Senaryosu.md).

## Kurulum ve çalıştırma

Gereksinim: Python 3.10+ ve Git (backend paketi GitHub'dan kurulur).

**İlk kurulum (bir kez):** depoyu klonlayın ve **`baslat.bat`** dosyasına çift tıklayın. Sanal ortamı (`.venv`) kurar, backend'i GitHub'dan yükler ve örnek veritabanını oluşturur.

**Sonrasında:** uygulamayı istediğiniz yoldan açın: VS Code'da `main.py` → Run (▶), `python main.py` ya da `baslat.bat`. `main.py` genel Python ile açılırsa backend'i bulamaz ve kendini otomatik olarak `.venv` Python'u ile yeniden başlatır.

| Dosya | Ne zaman |
|---|---|
| `baslat.bat` | İlk kurulum; istenirse her açışta da kullanılabilir |
| `guncelle.bat` | Backend deposuna yeni hafta gönderildiğinde: backend'i `requirements.txt`'teki sürüme günceller, şemayı yükseltir |
| `demo.bat` | **Vize/sınıf demosu:** ayrı bir demo veritabanını (`%USERPROFILE%\AfetLojistik\demo.db`) her açılışta temiz örnek veriyle kurar. Gerçek veritabanına dokunmaz. Adımlar: [Demo senaryosu](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Demo-Senaryosu.md) |

> **Sürüm sabitleme:** `requirements.txt` backend'i etiketli sürümden kurar (`...backend.git@v0.12.0`). Böylece etiketli sürümün kodu her kurulumda aynıdır; yeni hafta etiketlenince bu satır da güncellenir.

> **Neden `.venv`?** Backend ayrı bir depodadır ve bu projenin `.venv` sanal ortamına paket olarak kuruludur; genel Python onu görmez. `main.py` bu yüzden açılışta backend'i bulamazsa `.venv` ile yeniden başlar. **"Backend paketi bulunamadı"** uyarısı yalnızca `.venv` hiç kurulmamışsa çıkar; çözüm `baslat.bat`'ı bir kez çalıştırmaktır.

Elle kurulum (komut satırı):

```bash
git clone https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---frontend.git
cd Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---frontend
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m backend.data.kurulum --ornek-veri
.venv\Scripts\python.exe main.py
```

Kurulum komutu (`backend.data.kurulum --ornek-veri`) veritabanını oluşturur ve her rolden bir test kullanıcısı ekler: `yonetici`, `kurum1`, `depo1`. Parolalar backend deposunda, `backend/data/ornek_veri.py` → `KULLANICILAR` içindedir (yalnızca yerel demo içindir). Hiç kullanıcı yoksa kayıt ekranından ilk Yönetici hesabı açılabilir.

**İki depoyu birlikte geliştirirken:** depoları yan yana klonlayın ve backend'i düzenlenebilir kurun; backend'de yapılan değişiklik arayüze hemen yansır:

```bash
pip install -e ../Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend
```

## Ayarlar ve gizli bilgiler

Uygulama ayarları **ortam değişkeninden** ya da depo dışındaki `C:\Users\<kullanıcı>\AfetLojistik\.env` dosyasından okunur (öncelik: ortam değişkeni > `.env` > varsayılan). API anahtarları **hiçbir depoya** yazılmaz; `.env` `.gitignore`'dadır ve zaten depo klasöründe değildir. Anahtar yoksa uygulama yine çalışır.

| Ayar | Ne işe yarar | Yoksa |
|---|---|---|
| `HARITA_API_ANAHTARI` | OpenRouteService karayolu rotası (ücretsiz anahtar) | Kuş uçuşu × 1,3 tahmin |
| `LLM_API_ANAHTARI` (ya da `ANTHROPIC_API_KEY`) | Claude ile dağıtım önceliği önerisi (ücretli) | Kural tabanlı öncelik |
| `AFET_DB_YOLU` | Veritabanı dosyası | `AfetLojistik\afet_lojistik.db` |
| `AFET_VERI_KLASORU` | Veri klasörü (yalnızca ortam değişkeni) | `C:\Users\<kullanıcı>\AfetLojistik` |

Tam liste ve açıklamalar: backend [`.env.example`](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/.env.example) ve [Teknik dokümantasyon](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Teknik-Dokumantasyon.md#3-ayarlar-ve-ortam-de%C4%9Fi%C5%9Fkenleri).

```powershell
setx HARITA_API_ANAHTARI "anahtariniz"     # yeni açılan pencerelerde geçerli; uygulamayı yeniden açın
```

## Ekranlar

| Ekran | Açıklama |
|---|---|
| Giriş / kayıt | Parola alanı maskeli; hatalı girişte "Kullanıcı adı veya parola hatalı." |
| Ana panel | Veritabanından gelen özet kartları; modüllerin haftası, **durumu (Hazır / Kısmen / Planlandı)** ve kullanıcının erişimi |
| Rol bazlı menü | Yetkisiz modüller "(kilitli)"; tıklanınca "Erişim engellendi" (karar backend'de verilir) |
| Kullanıcılar | Yalnızca Yönetici. Hesap listesi, **Rolü Düzenle** penceresi (Depo rolünde depo seçimi) ve son rol değişiklikleri. Kişi kendi rolünü değiştiremez. |
| Envanter Yönetimi (Hafta 6) | Stok durumu (Normal/Kritik/Tükendi), **Rezerve** sütunu (planlanmış dağıtımlara ayrılan; Envanter'den çıkarılamaz, Hafta 8), giriş/çıkış/sayım/kritik seviye pencereleri, hareket geçmişi, malzeme tanımları (Yönetici). Depo görevlisi yalnızca kendi deposunu görür. |
| Bağış Girişi (Hafta 7) | Yeni bağış formu (bağışçı, depo, kalemler, son kullanma), bağış geçmişi ve kalemleri. Depo görevlisi yalnızca kendi deposuna girer. |
| İhtiyaç Eşleştirme (Hafta 7) | Öncelik sıralı talepler, en yakın depodan öneri ve eksik uyarısı, dağıtımı planla; Dağıtımlar (Yola Çıkar / Teslim Edildi / İptal); Stok–Talep Dengesi. |
| Rota / Dağıtım Planı (Hafta 9) | Dağıtımlar; seçilen dağıtımın karayolu mesafesi, süresi ve rotası (OpenRouteService), Canvas'ta çizim. API anahtarı yoksa ya da servis hata verirse kuş uçuşu tahmin ve nedeni (turuncu). Yola Çıkar / Teslim Edildi / İptal. Anahtar: `HARITA_API_ANAHTARI` ortam değişkeni ya da `C:\Users\<kullanıcı>\AfetLojistik\.env` (ayrıntı: backend `docs/Rota-API.md`). |
| Yapay Zekâ Önerisi (Hafta 10) | **Öneri Üret:** açık talepler Claude'a gönderilir, gerekçeli öncelik sırası gelir; çıktı doğrulanır (D1–D6), doğrulanmazsa ya da anahtar/servis yoksa kural tabanlı sıra ve nedeni gösterilir. "Kural" sütunu ve ▲▼ farkı, uyarılar, genel değerlendirme. **Dağıtımı Planla** onayla. **Öneri Kayıtları** sekmesi (şeffaflık). İstek ayrı iş parçacığında: pencere donmaz. Anahtar: `LLM_API_ANAHTARI` ya da `ANTHROPIC_API_KEY` (ayrıntı: backend `docs/Yapay-Zeka-Bileseni.md`). |
| Takip ve Şeffaflık (Hafta 11) | **Teslim Onayı:** yoldaki dağıtım ancak onayla teslim edilir (teslim alan, kalem kalem sağlam/hasarlı, eksikse açıklama); eksik gelen miktar talebe geri döner. **Bağış İzi:** takip koduyla (`BG-00001`) bağışın hangi noktaya ulaştığı. **Şeffaflık Özeti:** bağıştan teslime malzeme bazında. Depo görevlisi kendi deposunu görür. |
| Kullanılabilirlik (Hafta 13–14) | Envanter araması Türkçe karakter ve büyük/küçük harf gözetmez, kategori adıyla da arar ("cadir", "gida konserve"); Esc aramayı temizler, eşleşme yoksa ne yazılacağını söyler. Her pencerede **Enter kaydeder, Esc kapatır**, imleç ilk alanda başlar. Beklenmeyen hata uygulamayı kapatmaz: mesaj + `hata.log`. |
| Şeffaflık Raporu ve Bildirimler (Hafta 12) | **Özet:** ortalama karşılanma, tam/kısmen/ulaşmayan talepler, teslim süresi, tam teslim oranı; iki grafik. **Malzeme / Nokta** tabloları ve **İsraf** (son kullanma riski, atıl stok, kayıp); CSV. **Bildirimler** üst bantta (kritik stok, son kullanma, bekleyen öncelikli talep, uzun yolda, sorunlu teslim); dakikada bir güncellenir. |

| Rol | Erişebildiği modüller |
|---|---|
| Yönetici | Tümü + Kullanıcılar |
| Kurum | Panel, İhtiyaç, Dağıtım, YZ Önerisi, Takip, Rapor |
| Depo | Panel, Envanter, Bağış, Takip |

![Ana panel - modül durumu](https://raw.githubusercontent.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/main/docs/ekran-goruntuleri/hafta-08-ana-panel-modul-durumu.png)

![Envanter - rezerve stok çıkarılamaz](https://raw.githubusercontent.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/main/docs/ekran-goruntuleri/hafta-08-rezerve-cikis-engeli.png)

![Envanter - stok durumu](https://raw.githubusercontent.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/main/docs/ekran-goruntuleri/hafta-06-envanter-stok-durumu.png)

![Envanter - yetersiz stok uyarısı](https://raw.githubusercontent.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/main/docs/ekran-goruntuleri/hafta-06-yetersiz-stok-uyarisi.png)

## Erişilebilirlik

- **Klavye:** pencereler fareye dokunmadan doldurulup kapatılabilir (Tab ile alanlar arası, Enter kaydet, Esc vazgeç).
- **Renk tek başına anlam taşımaz:** stok durumu ("Kritik", "Tükendi"), bildirim seviyesi ("▲ Kritik", "● Uyarı"), teslim sonucu ve grafiklerdeki durumlar her zaman yazıyla da gösterilir.
- **Grafiklerin tablo karşılığı** vardır (Şeffaflık Raporu → Malzeme / Nokta): ekran okuyucu ve kopyalama için.
- **Hata mesajları** neyin yanlış olduğunu ve nasıl düzeltileceğini söyler ("Miktar sayı olmalı (ör. 25 ya da 12,5)"), pencere açık kalır, girilen veri kaybolmaz.
- Bilinen eksik: yazı boyutu sabit (Windows ölçeklendirmesine uyar ama uygulama içinden büyütülemez).

## Sorun giderme

| Belirti | Çözüm |
|---|---|
| "Backend paketi bulunamadı" | `.venv` kurulmamış: `baslat.bat`'ı bir kez çalıştırın |
| `baslat.bat` "Kurulum başarısız" diyor | Git kurulu ve internet açık olmalı (backend GitHub'dan kurulur) |
| `python` tanınmıyor | Python 3.10+ kurun, kurulumda "Add python.exe to PATH" işaretli olsun |
| Giriş yapılamıyor, test hesabı yok | `.venv\Scripts\python.exe -m backend.data.kurulum --ornek-veri` |
| Backend yeni haftaya geçti, uygulama eski | `guncelle.bat` |
| Mesafeler "tahmin", öneri "kural tabanlı" | API anahtarı tanımlı değil (normal); bkz. Ayarlar |
| Beklenmeyen hata mesajı | Ayrıntı `C:\Users\<kullanıcı>\AfetLojistik\hata.log`'da |
| Exe'de SmartScreen uyarısı | "Ek bilgi" → "Yine de çalıştır" (exe imzasız); bkz. [dagitim/README.md](dagitim/README.md) |

## Klasör yapısı

```
baslat.bat               çift tıkla aç (ilk seferde kurulum)
guncelle.bat             backend'i requirements.txt'teki sürüme güncelle
demo.bat                 vize demosu: ayrı demo veritabanı, temiz örnek veri
CHANGELOG.md             sürümler ve değişiklikler
dagitim/                 masaüstü exe derlemesi (exe_derle.ps1, başlangıç noktası, sürüm bilgisi, simge)
tests/test_arayuz.py     arayüz testi: her rol/sayfa/sekme, parola sıfırlama, rota, yapay zekâ, takip, rapor, bildirimler, beklenmeyen hata, arama ve klavye, başlangıç dosyaları (15 test)
main.py                  başlangıç noktası: giriş -> ana pencere -> çıkış -> giriş
frontend/
  giris_penceresi.py     giriş / kayıt penceresi
  main_window.py         ana pencere, rol bazlı menü, sayfalar
  envanter_sayfasi.py    envanter: stok durumu, hareket geçmişi, malzeme tanımları
  kullanicilar_sayfasi.py  kullanıcılar: liste, rolü düzenle, rol değişikliği geçmişi
  bagis_sayfasi.py       bağış girişi: yeni bağış, bağış geçmişi
  ihtiyac_sayfasi.py     ihtiyaç eşleştirme: talepler/öneri, dağıtımlar, stok–talep dengesi
  rota_sayfasi.py        rota / dağıtım planı: mesafe, süre, rota çizimi, durum düğmeleri
  oneri_sayfasi.py       yapay zekâ önerisi: öncelik sırası, gerekçe, kural karşılaştırması, kayıtlar
  takip_sayfasi.py       takip ve şeffaflık: teslim onayı, bağış izi, şeffaflık özeti
  teslim_penceresi.py    teslim onayı penceresi (Takip ve Rota sayfasından)
  rapor_sayfasi.py       şeffaflık raporu: kartlar, grafikler, dökümler, israf, CSV
  grafik.py              Canvas çubuk grafik (ek paket yok)
  bildirim_penceresi.py  bildirimler penceresi
  hata_yakalayici.py     beklenmeyen hata: mesaj + hata.log (exe'de konsol yok)
  ortak.py               sayfaların ortak tablo/biçim yardımcıları, klavye (Enter/Esc)
requirements.txt         backend paketi (GitHub, etiketli sürüm @v0.12.0; anthropic ile birlikte)
```

**Kural:** Frontend veritabanına doğrudan erişmez; yalnızca `backend.services` (Kimlik, Özet, Envanter, Bağış, Eşleştirme, Rota, Öncelik, Takip, Rapor, Bildirim servisleri ve modül planı; metotların listesi: [Servis API](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Servis-API.md)) ve `backend.models` kullanır. Yetki kontrolü arayüzde değil backend'de yapılır; menüdeki kilit yalnızca kullanım kolaylığıdır.

## Testler

Arayüz testi gerçek pencereleri açar ama geçici bir veritabanı kullanır (gerçek veriye dokunmaz):

```bash
.venv\Scripts\python.exe -m unittest
```

## Dokümantasyon

Tüm proje dokümantasyonu backend deposundadır. Başlangıç noktası: **[Teknik dokümantasyon](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Teknik-Dokumantasyon.md)** (mimari, modüller, veri akışı, ayarlar, dağıtım) · [Servis API](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Servis-API.md) · [Test raporu](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Test-Raporu.md) · [Hata kaydı](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Hata-Kaydi.md)
[ER diyagramı](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/ER-Diyagrami.md) ·
[Mimari](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Mimari.md) ·
[Güvenlik notu](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Guvenlik-Notu.md) ·
[Envanter](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Envanter.md) ·
[Bağış ve Eşleştirme](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Bagis-ve-Eslestirme.md) ·
[Demo senaryosu](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/Demo-Senaryosu.md) ·
[Haftalık raporlar](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/tree/main/docs/haftalik-raporlar) ·
[Formlar](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/tree/main/docs/formlar) ·
[AI kullanım günlüğü](https://github.com/katkat12ihsan/Afet-Yardim-Malzemesi-Lojistik-ve-Dagitim---backend/blob/main/docs/ai-kullanim-gunlugu.md)
