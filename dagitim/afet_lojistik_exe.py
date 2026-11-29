"""AfetLojistik.exe başlangıç noktası (PyInstaller ile tek dosya olarak paketlenir).

Uygulamanın kendisi main.py'dir; bu dosya yalnızca exe'ye şunları ekler:

    AfetLojistik.exe            gerçek veritabanı: C:\\Users\\<kullanıcı>\\AfetLojistik\\afet_lojistik.db
    AfetLojistik.exe --demo     demo veritabanı (demo.db) her açılışta silinip temiz örnek veriyle kurulur
    AfetLojistik.exe --kontrol  pencere açmadan tanılama: paketler (anthropic), sürüm, ayarların
                                tanımlı olup olmadığı -> <veri klasörü>\\exe_kontrol.txt
                                (anahtarların kendisi yazılmaz)

Veritabanı hiç yoksa (ör. başka bir bilgisayarda ilk açılış) örnek veri ve test kullanıcıları
(yonetici, kurum1, depo1) otomatik kurulur; böylece exe tek başına çalışır.
Derleme: dagitim\\exe_derle.ps1 (ayrıntı: dagitim\\README.md).
"""

import os
import sys
from pathlib import Path

# Veri klasörü backend/config.py ile aynı kuralla (AFET_VERI_KLASORU ya da ~/AfetLojistik)
VERI_KLASORU = Path(os.getenv("AFET_VERI_KLASORU") or Path.home() / "AfetLojistik")
DEMO = "--demo" in sys.argv
if DEMO:
    # Backend ayarları içe aktarılırken okunur: demo veritabanı ÖNCE tanımlanmalı
    os.environ["AFET_DB_YOLU"] = str(VERI_KLASORU / "demo.db")

from backend import config                                                    # noqa: E402
from backend.data.database import baglanti_ac, islem, migrasyonlari_uygula   # noqa: E402
from backend.data.ornek_veri import ornek_kullanicilari_yukle, ornek_veri_yukle  # noqa: E402


def veritabanini_hazirla() -> None:
    yol = Path(config.VERITABANI_YOLU)
    if DEMO and yol.exists():
        yol.unlink()
    if yol.exists():
        return                       # gerçek veri: yalnızca main.py şemayı günceller
    yol.parent.mkdir(parents=True, exist_ok=True)
    baglanti = baglanti_ac()
    try:
        migrasyonlari_uygula(baglanti)
        with islem(baglanti):
            ornek_veri_yukle(baglanti)
        with islem(baglanti):
            ornek_kullanicilari_yukle(baglanti)
    finally:
        baglanti.close()


def kontrol() -> None:
    """Tanılama: exe'nin içindeki paketler ve ayarlar. Veritabanına dokunmaz."""
    satirlar = [f"Afet Lojistik exe kontrolü - sürüm {config.SURUM}", f"Python {sys.version.split()[0]}"]
    for paket in ("anthropic", "httpx2", "pydantic"):
        try:
            modul = __import__(paket)
            satirlar.append(f"{paket}: {getattr(modul, '__version__', 'kurulu')}")
        except Exception as hata:                      # noqa: BLE001 - tanılama her hatayı yazar
            satirlar.append(f"{paket}: YOK ({type(hata).__name__}: {hata})")
    try:
        from backend.entegrasyon.yapay_zeka import ClaudeIstemcisi
        ist = ClaudeIstemcisi("kontrol-anahtari")
        ist._istemci()                                 # SDK istemcisi kurulabiliyor mu (istek gönderilmez)
        satirlar.append("Claude SDK istemcisi: kurulabiliyor")
    except Exception as hata:                          # noqa: BLE001
        satirlar.append(f"Claude SDK istemcisi: HATA ({type(hata).__name__}: {hata})")
    satirlar.append(f"Harita API anahtarı: {'tanımlı' if config.HARITA_API_ANAHTARI else 'yok'}")
    satirlar.append(f"Yapay zekâ API anahtarı: {'tanımlı' if config.LLM_API_ANAHTARI else 'yok'} "
                    f"(model {config.LLM_MODEL})")
    satirlar.append(f"Veritabanı: {config.VERITABANI_YOLU}")
    satirlar += [f"Ayar uyarısı: {u}" for u in config.AYAR_UYARILARI] or ["Ayarlar: geçerli"]
    hedef = VERI_KLASORU / "exe_kontrol.txt"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text("\n".join(satirlar) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "--kontrol" in sys.argv:
        kontrol()
        sys.exit(0)
    veritabanini_hazirla()
    import main                      # frontend deposunun main.py'si
    main.main()
