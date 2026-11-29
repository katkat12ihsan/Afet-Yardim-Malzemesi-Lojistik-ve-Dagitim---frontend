# Dağıtım: masaüstü exe

Uygulamayı Python kurulu olmayan bir Windows bilgisayarda çalıştırmak için tek dosyalık `AfetLojistik.exe` üretilir.

## Dağıtım seçenekleri (neden exe?)

| Seçenek | Artı | Eksi | Bu proje |
|---|---|---|---|
| **Kaynak koddan** (`baslat.bat`) | Her zaman son kod, küçük | Python 3.10+ ve internet (ilk kurulum) gerekir | Geliştirme ve ders |
| **Tek dosya exe** (PyInstaller) | Kurulum yok, çift tıkla açılır, Python gerekmez | ~21 MB; imzasız olduğu için SmartScreen uyarısı; yalnızca Windows | **Son kullanıcı / demo** |
| Kurulum programı (Inno Setup, MSI) | Başlat menüsü, kaldırma | Ek araç ve bakım | Gerekmedi |
| Web uygulaması / sunucu | Çok kullanıcı, her yerden erişim | Arayüz baştan yazılır, sunucu ve güvenlik gerekir | Kapsam dışı (bkz. Hata-Kaydi B-4) |

## Derleme

```powershell
git checkout v0.12.0                                              # hangi sürüm derlenecekse
powershell -ExecutionPolicy Bypass -File dagitim\exe_derle.ps1
```

Betik ayrı bir sanal ortam (`dagitim\.derle-venv`, depoya girmez) kurar, `requirements.txt`'deki **etiketli** backend sürümünü ve sabit PyInstaller sürümünü (6.22.3) yükler, sürüm bilgisini backend'den üretir, `dist\AfetLojistik.exe`'yi oluşturur ve `--kontrol` ile doğrular. Süre: ilk seferde birkaç dakika (paketler iner), sonra ≈ 1 dakika.

| Dosya | Görev |
|---|---|
| `exe_derle.ps1` | Derleme adımları (yukarıda) |
| `afet_lojistik_exe.py` | Exe'nin başlangıç noktası: `--demo`, `--kontrol`, ilk açılışta örnek veri; sonra `main.py` |
| `surum_dosyasi.py` | Windows sürüm bilgisi (Özellikler > Ayrıntılar) `backend/config.py`'deki `SURUM`'dan |
| `afet.ico` | Simge |

## Exe'nin kullanımı

| Komut | Ne olur |
|---|---|
| `AfetLojistik.exe` | Gerçek veritabanı: `C:\Users\<kullanıcı>\AfetLojistik\afet_lojistik.db`. Yoksa örnek veri ve test hesaplarıyla kurulur. Varsa yalnızca şema güncellenir (migration), veri korunur. |
| `AfetLojistik.exe --demo` | `demo.db` her açılışta silinip temiz örnek veriyle kurulur; gerçek veriye dokunmaz. Sunum için. |
| `AfetLojistik.exe --kontrol` | Pencere açmaz; paketleri, sürümü ve anahtarların **tanımlı olup olmadığını** `exe_kontrol.txt`'ye yazar (anahtarların kendisi yazılmaz). |

API anahtarları exe'nin içine **girmez**: ortam değişkeninden ya da `C:\Users\<kullanıcı>\AfetLojistik\.env` dosyasından okunur (backend deposu `.env.example`). Anahtarsız exe kuş uçuşu mesafe ve kural tabanlı öncelikle çalışır.

## Dağıtımda karşılaşılabilecek sorunlar

| Sorun | Neden | Çözüm |
|---|---|---|
| "Bilgisayarınız korundu" (SmartScreen) | Exe dijital olarak imzalı değil | "Ek bilgi" → "Yine de çalıştır". Kalıcı çözüm: kod imzalama sertifikası (ücretli). |
| Antivirüs exe'yi karantinaya alıyor | Tek dosya PyInstaller exe'leri açılışta kendini geçici klasöre açar; bazı antivirüsler bunu şüpheli bulur | Exe'yi kaynaktan kendiniz derleyin ya da istisna ekleyin |
| İlk açılış birkaç saniye sürüyor | Exe her açılışta kendini geçici klasöre açar | Normal; `--onedir` derlemesi daha hızlı açılır ama klasör olarak dağıtılır |
| Beklenmeyen hata | — | Uygulama kapanmaz; mesaj gösterir ve ayrıntıyı `AfetLojistik\hata.log`'a yazar (Hafta 13) |
| Eski exe yeni veritabanını açıyor | Yeni sürüm migration'ı uyguladıysa eski kod yeni sütunları bilmez | Her zaman son exe'yi kullanın; veritabanı geriye doğru taşınmaz |
| Başka bilgisayarda veriler yok | Veritabanı exe'nin içinde değil, kullanıcının ev klasöründe | `afet_lojistik.db` dosyasını kopyalayın (yedek de böyle alınır) |
