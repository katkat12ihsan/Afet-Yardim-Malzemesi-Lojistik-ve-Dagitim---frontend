# Değişiklik Günlüğü — Frontend

Sürüm numaraları [anlamsal sürümleme](https://semver.org/lang/tr/) kuralına uyar ve backend ile aynı numarayı kullanır: frontend `v0.6.0`, backend `v0.6.0` ile çalışır (`requirements.txt` bu etiketi kurar).

## [1.0.2] — 03.12.2026 · Bağış izi düzeltmesi (etiket: `v1.0.2`, backend `v1.0.2`)

### Düzeltilenler
- Bağış İzi: giriş hareketi olmayan eski bağışta (gerçek veritabanındaki Hafta 6 dönemi kayıtları) kalem satırında "iz yok (eski kayıt)" ve altta turuncu açıklama; önceden "sağlam ulaşan: 0" ile boş görünüyordu (backend H15-3).
- Takip kodu `BG00002`, `BG 00002` gibi yazılışlarda da tanınır; boş kutuda yönlendirici mesaj (backend H15-4). Kutuya yazılan kod soldaki listede de seçili görünür.
- Arayüz testi: kod yazılışı ve eski kayıt uyarısı. Toplam 16.
- `requirements.txt` backend'i `@v1.0.2`'ye sabitler.

## [1.0.0] — 29.11.2026 · Hafta 15 · FİNAL SÜRÜM (etiket: `v1.0.0`, backend `v1.0.0`)

### Değişenler
- Ana Panel açıklaması satır kırar (1120 px'te iki yandan kesiliyordu; final GUI provasında görüldü, H15-2).
- `requirements.txt` backend'i `@v1.0.0`'a sabitler.

Final doğrulama: savunma demosu arayüz üzerinden baştan sona çalıştırıldı (backend `docs/ekran-goruntuleri/final-*.png`), etiketli sürüm temiz bir klasörde GitHub'dan kuruldu ve testleri geçti, exe `v1.0.0` etiketinden `dagitim/exe_derle.ps1` ile derlendi.

## [0.12.0] — 29.11.2026 · Hafta 14 · Dokümantasyon, Arayüz İyileştirme ve Dağıtım Hazırlığı (etiket: `v0.12.0`, backend `v0.12.0`)

### Eklenenler
- **`dagitim/`**: exe derleme betiği depoda (`exe_derle.ps1`: ayrı sanal ortam, `requirements.txt`'deki etiketli backend, sabit PyInstaller 6.22.3, sürüm bilgisi backend'den, exe `--kontrol` ile doğrulanır), `afet_lojistik_exe.py` (exe başlangıç noktası), `surum_dosyasi.py`, `README.md` (dağıtım seçenekleri, olası sorunlar). Önceden derleme yalnızca geliştiricinin bilgisayarındaydı.
- `ortak.klavye`: her iletişim penceresinde **Enter kaydeder, Esc kapatır**, imleç ilk alanda (envanter hareketi, yeni talep, rol, geçici parola, teslim, bildirimler).
- README: hızlı başlangıç (kullanıcı / değerlendirici / geliştirici), ayarlar ve gizli bilgiler, erişilebilirlik, sorun giderme. Kurulum adımları temiz bir klasörde GitHub'dan sıfırdan denendi.
- Arayüz testleri: arama + Enter/Esc; `main.py` ve `dagitim` betikleri derlenir. Toplam 15.

### Değişenler
- Envanter araması Türkçe karakter ve büyük/küçük harf gözetmez, kategori adıyla da arar (backend); Esc temizler, sonuç yoksa ne yazılacağını söyler.
- Pencere 1120×700 (1366×768 ekrana sığar): rapor grafiği, öneri sütunları ve durum çubuğu kesilmiyor; üst bantta kısa ad, yan menüde "(kilitli)" taşmıyor.
- Giriş ekranında ayar uyarısı (backend H14-2: `.env`'de geçersiz değer → varsayılan + uyarı), exe `--kontrol` raporunda da.
- `requirements.txt` backend'i `@v0.12.0`'a sabitler.

### Düzeltilenler
- **H14-3** `main.py` sözdizimi hatası (yalnızca `hafta-14` dalında; temiz ortam denemesi buldu, sürüme girmedi).

## [0.11.0] — 29.11.2026 · Hafta 13 · Test ve Hata Ayıklama (etiket: `v0.11.0`, backend `v0.11.0`)

### Düzeltilenler
- **H13-4** Bir düğmenin komutunda beklenmeyen hata olursa exe'de hiçbir şey görünmüyordu (konsol yok). `frontend/hata_yakalayici.py`: Tkinter `report_callback_exception` kancası hatayı `~/AfetLojistik/hata.log`'a yazar ve anlaşılır bir mesaj gösterir; uygulama çalışmaya devam eder.
- **H13-3** (backend ile) Bağış izinde "ulaşan" artık sağlam teslim edilen miktar; eksik/hasarlı teslimde satırda "(sağlam 35)" yazar.
- Backend `v0.11.0` düzeltmeleri arayüze de yansır: miktar kutusuna `nan`/`1e3` yazınca çökme yerine "sayı olmalı" mesajı (H13-1); Kurum'un kritik stok bildirimi İhtiyaç > Stok–Talep Dengesi'ne gider (H13-5).

### Eklenenler
- Arayüz testleri: beklenmeyen hata yakalayıcı (mesaj + `hata.log`), geçersiz sayı girişi. Toplam 13. Arayüz kapsamı %71.

### Değişenler
- `requirements.txt` backend'i `@v0.11.0`'a sabitler.

## [0.10.0] — 28.11.2026 · Hafta 12 · Dağıtım Raporu ve Bildirimler (etiket: `v0.10.0`, backend `v0.10.0`)

### Eklenenler
- **Şeffaflık Raporu** sayfası (`frontend/rapor_sayfasi.py`): özet kartları (ortalama karşılanma, tam karşılanan talep, teslim süresi, tam teslim oranı, SKT riski), iki grafik (talep durumu; malzeme bazında karşılanma), Malzeme / Nokta tabloları, İsraf sekmesi (son kullanma riski, atıl stok, hasarlı/kayıp), CSV olarak kaydetme.
- `frontend/grafik.py`: Canvas yatay çubuk grafik (0'dan başlayan ölçek, yüzde ekseni sabit 0-100, durum adı yazılı çubuklar, değerler metin renginde, hover ayrıntı satırı; ek paket yok).
- **Bildirimler**: üst bantta okunmamış sayısı (dakikada bir güncellenir, pencere kapanınca zamanlayıcı iptal), `frontend/bildirim_penceresi.py` (seviye yazıyla, okundu işaretle, ilgili sayfaya git, seçilenin tam metni).
- Arayüz testleri: rapor (kartlar, grafik, tablo, CSV), bildirim düğmesi ve okundu. Toplam 11.

### Değişenler
- `requirements.txt` backend'i `@v0.10.0`'a sabitler.

## [0.9.0] — 28.11.2026 · Hafta 11 · Takip ve Şeffaflık (etiket: `v0.9.0`, backend `v0.9.0`)

### Eklenenler
- **Takip ve Şeffaflık** sayfası (`frontend/takip_sayfasi.py`): Teslim Onayı (yoldaki dağıtımlar, teslim edilenler: sonuç, sağlam/hasarlı/kayıp, açıklama), Bağış İzi (takip kodu `BG-00012` ya da listeden; her kalem hangi noktaya gitti, teslim sonucu, ne kadarı depoda; FIFO notu), Şeffaflık Özeti (malzeme bazında; ulaşma oranı). Depo rolünde Teslim Onayı sekmesi yok.
- **Teslim Onayı** penceresi (`frontend/teslim_penceresi.py`): teslim alan (görev/birim), zaman, kalem kalem sağlam/hasarlı, açıklama; hata pencere kapanmadan.
- Arayüz testleri: teslim onayı (hata → düzelt → onay), bağış izi, özet; Depo rolünde teslim sekmesi yok. Toplam 9.

### Değişenler
- Rota / Dağıtım Planı'ndaki **Teslim Edildi** teslim onayı penceresini açar; İhtiyaç sayfasındaki onaysız teslim düğmesi kaldırıldı.
- `requirements.txt` backend'i `@v0.9.0`'a sabitler.

### Düzeltilenler
- Yapay Zekâ Önerisi sayfası boş açılıyordu: açılışta oturumdaki son öneri ya da kural tabanlı ön izleme; dağıtım planlanınca sıra yenilenir.

## [0.8.0] — 27.11.2026 · Hafta 10 · Yapay Zekâ Önerisi (etiket: `v0.8.0`, backend `v0.8.0`)

### Eklenenler
- **Yapay Zekâ Önerisi** sayfası (`frontend/oneri_sayfasi.py`): Öneri Üret; öncelik sırası (nokta, malzeme · kalan, öncelik, nüfus, bekleme, depo, yol, puan, kural sırası ve ▲▼ farkı); seçili satırın gerekçesi; genel değerlendirme; uyarılar; kaynak etiketi (yapay zekâ / kural tabanlı ve nedeni).
- Yapay zekâ isteği ayrı iş parçacığında (`threading` + `queue`, `after` ile bekleme): pencere donmaz, düğme kilitlenir. Veritabanı işleri ana iş parçacığında.
- **Dağıtımı Planla**: seçili talep için onay ve plaka sorulur, güncel eşleştirme önerisi planlanır.
- **Öneri Kayıtları (şeffaflık)** sekmesi: tarih, kullanıcı, sonuç, model, talep sayısı, süre, neden.
- Arayüz testi: öneri sayfası (iş parçacığı, kural tabanlı geri dönüş, kayıtlar). Toplam 7.

### Değişenler
- `main.py` `OncelikServisi` oluşturur; `AnaPencere` onu alır. Panelde Yapay Zekâ Önerisi **Hazır**.
- `requirements.txt` backend'i `@v0.8.0`'a sabitler (backend `anthropic` paketini birlikte kurar).

## [0.7.0] — 18.11.2026 · Hafta 9 · Harita / Rota (etiket: `v0.7.0`, backend `v0.7.0`)

### Eklenenler
- **Rota / Dağıtım Planı** sayfası (`frontend/rota_sayfasi.py`): dağıtım listesi (mesafe/süre önbellekten, liste açılırken servise istek gitmez); seçilen dağıtımın karayolu mesafesi, süresi ve kaynağı; rota Canvas'a çizilir (harita karosu indirilmez, ek paket yok). Servis yoksa / hata verirse kesikli turuncu kuş uçuşu çizgisi ve nedeni. Yeniden Hesapla; Yola Çıkar / Teslim Edildi / İptal.
- Sayfanın üstünde rota servisinin durumu (anahtar tanımlı mı; anahtarın kendisi gösterilmez).
- Arayüz testi: rota sayfası (seçim → rota, anahtarsız tahmin uyarısı).

### Değişenler
- "Rota / Dağıtım Planı" menüsü İhtiyaç sayfasının sekmesi yerine kendi sayfasını açar; `IhtiyacSayfasi(ilk_sekme=...)` kaldırıldı. Panelde modül **Hazır**.
- `main.py` `RotaServisi` oluşturur; `AnaPencere` onu alır.
- `requirements.txt` backend'i `@v0.7.0`'a sabitler; Hafta 9 için planlanan `tkintermapview` gerekmedi.

## [0.6.1] — 17.11.2026 · Parola sıfırlama (etiket: `v0.6.1`, backend `v0.6.1`)

### Eklenenler
- **Kullanıcılar → Parolayı Sıfırla** (yalnızca Yönetici): onaydan sonra tek kullanımlık geçici parola üretilir ve yalnızca bir kez, ayrı bir pencerede gösterilir (Panoya Kopyala). Durum sütununda "parola sıfırlandı". Rol değişiklikleri ve parola sıfırlamaları alt kısımda iki sekmede.
- **Giriş → Parolamı unuttum**: parolanın Yönetici tarafından sıfırlandığını anlatan bilgi (uygulama internetsiz çalıştığı için e-posta/SMS ile sıfırlama yok).
- **Yeni Parola Belirle** formu: geçici parolayla girince oturum açılmaz, kullanıcı kendi parolasını belirler ve doğrudan giriş yapar.
- Arayüz testi: sıfırla → geçici parola → ilk girişte yeni parola (toplam 6 test).

### Değişenler
- `requirements.txt` backend'i `@v0.6.1`'e sabitler.

## [0.6.0] — 04.11.2026 · Hafta 8 · VİZE ara sürümü (etiket: `v0.6.0`)

### Değişenler
- Ana panelde modül tablosuna **Durum** sütunu (Hazır / Kısmen / Planlandı), modüller haftaya göre sıralı ve renkli.
- **Rota / Dağıtım Planı** menüsü artık yer tutucu sayfa yerine İhtiyaç Eşleştirme'nin **Dağıtımlar** sekmesini açar (harita/rota Hafta 9'da eklenecek).
- Envanter stok tablosuna **Rezerve** sütunu; Stok Çıkışı penceresi "rezerve X, serbest Y" bilgisini gösterir ve rezerve stoğa dokunan çıkışta backend'in mesajını gösterir.
- `requirements.txt` backend'i `@main` yerine etiketli `@v0.6.0` sürümüne sabitler: sınavda kurulan kod etiketli sürümün aynısıdır.

### Eklenenler
- `demo.bat`: gerçek veritabanına dokunmadan, her açılışta temiz örnek veriyle (`%USERPROFILE%\AfetLojistik\demo.db`) vize demosu.
- `tests/test_arayuz.py`: arayüz duman testi. Her rol × her menü sayfası × her sekme hatasız açılıyor; yetkisiz sayfada "Erişim engellendi"; Depo rolünde doğru menüler kilitli; panelde durumlar görünüyor (5 test).

## [0.5.0] — 29.10.2026 · Hafta 7
- Bağış Girişi sayfası (yeni bağış, bağış geçmişi), İhtiyaç Eşleştirme sayfası (talepler ve öneri, dağıtımlar, stok–talep dengesi), `ortak.py`.

## [0.4.3] — 23.10.2026
- Kullanıcılar sayfası ayrı dosyada; Rolü Düzenle penceresi ve son rol değişiklikleri.
- `main.py`, backend'i bulamazsa kendini `.venv` Python'u ile yeniden başlatır; `baslat.bat`, `guncelle.bat`.

## [0.4.0] — 21.10.2026 · Hafta 6
- Envanter sayfası: stok durumu, giriş/çıkış/sayım/kritik seviye pencereleri, hareket geçmişi, malzeme tanımları.

## [0.3.0] — 09.10.2026 · Hafta 5
- Giriş/kayıt penceresi, kullanıcı-rol bilgisi, çıkış, rol bazlı menü. 16.10.2026: ayrı depo; backend GitHub'dan kurulur.

## [0.2.0] — 09.10.2026 · Hafta 4
- Ana panelde veritabanı özet kartları; açılışta migration.

## [0.1.0] — 09.10.2026 · Hafta 3
- Tkinter ana pencere iskeleti ve başlangıç noktası.
