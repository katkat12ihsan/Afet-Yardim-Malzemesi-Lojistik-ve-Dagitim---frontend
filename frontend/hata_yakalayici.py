"""Beklenmeyen hataların yakalanması (Hafta 13, Hata-Kaydi H13-4).

Sorun: Tkinter bir düğmenin komutunda yakalanmamış bir hata olursa traceback'i
konsola yazar ve devam eder. Masaüstü exe'de (pencereli, konsolsuz) konsol yok:
kullanıcı düğmeye basar, hiçbir şey olmaz, neden olduğunu kimse bilmez.
(Hafta 13'te miktar kutusuna "nan" yazılınca tam olarak bu oluyordu.)

Çözüm: Tk'nin `report_callback_exception` kancası. Beklenmeyen hata
  1) veri klasöründeki `hata.log` dosyasına tarih + traceback ile yazılır,
  2) kullanıcıya anlaşılır bir mesaj gösterilir (traceback değil),
  3) uygulama çalışmaya devam eder.
İş kuralı hataları (DogrulamaHatasi vb.) sayfalar tarafından zaten yakalanıp
gösterilir; bu kanca yalnızca "olmaması gereken" hatalar içindir.
"""

from __future__ import annotations

import sys
import tkinter as tk
import traceback
from datetime import datetime
from pathlib import Path
from tkinter import messagebox

from backend import config

MAKS_LOG_BAYT = 1_000_000          # günlük 1 MB'ı geçerse yenisi başlar (eskisi .1 olur)


def log_yolu() -> Path:
    return Path(config.VERI_KLASORU) / "hata.log"


def hatayi_kaydet(tur, deger, iz) -> Path | None:
    """Traceback'i hata.log'a ekler; yazılamazsa (izin, disk) None döner, uygulamayı düşürmez."""
    yol = log_yolu()
    try:
        yol.parent.mkdir(parents=True, exist_ok=True)
        if yol.exists() and yol.stat().st_size > MAKS_LOG_BAYT:
            yol.replace(yol.with_suffix(".log.1"))
        with yol.open("a", encoding="utf-8") as f:
            f.write(f"\n=== {datetime.now():%d.%m.%Y %H:%M:%S} · sürüm {config.SURUM}\n")
            f.write("".join(traceback.format_exception(tur, deger, iz)))
        return yol
    except OSError:
        return None


def beklenmeyen_hata(pencere: tk.Misc, tur, deger, iz) -> None:
    yol = hatayi_kaydet(tur, deger, iz)
    traceback.print_exception(tur, deger, iz, file=sys.stderr)     # geliştirirken konsolda da görünsün
    ek = f"\n\nAyrıntı şu dosyaya yazıldı:\n{yol}" if yol else ""
    try:
        messagebox.showerror(
            "Beklenmeyen hata",
            "İşlem tamamlanamadı; beklenmeyen bir hata oluştu. Veritabanı kayıtları yarım "
            "kalmaz (her işlem ya tamamen yapılır ya hiç yapılmaz); ekranı yenileyip kontrol edin.\n\n"
            f"Hata: {tur.__name__}: {deger}{ek}",
            parent=pencere)
    except tk.TclError:
        pass                                                        # pencere kapanıyorsa sessiz geç


def kur() -> None:
    """Tüm Tk pencerelerinde (giriş + ana pencere) geçerli olur; main.py başında bir kez çağrılır."""
    tk.Tk.report_callback_exception = beklenmeyen_hata
