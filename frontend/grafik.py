"""Sunum katmanı - Tkinter Canvas ile yatay çubuk grafik (Hafta 12; ek paket yok).

Kurallar (yanıltıcı görsel olmasın):
  * Ölçek SIFIRDAN başlar; yüzde grafikleri her zaman 0-100 (en yüksek değere göre büyütülmez).
  * Tek seri = tek renk (mavi). Durum grafiğinde ayrılmış durum renkleri ve her çubukta durum ADI yazar:
    renk tek başına anlam taşımaz (renk körlüğü, siyah-beyaz çıktı).
  * Değer yazıları metin renginde, çubuk renginde değil; her çubukta değer ve mutlak sayı ("%30 · 150/500 adet").
  * İnce çubuk, yuvarlatılmış uç; açık gri iz (track) çubuğun %100'ünü gösterir.
  * Üzerine gelince (hover) çubuk koyulaşır, altta ayrıntı satırı görünür. Aynı veri tablolarda da var.
Renkler veri görselleştirme rehberinin doğrulanmış paletinden (dataviz references/palette.md).
"""

import tkinter as tk
from dataclasses import dataclass
from typing import Optional

SERI_MAVI, SERI_MAVI_KOYU = "#2a78d6", "#1c5cab"
IZ_GRI, IZGARA, YUZEY = "#ecebe7", "#e2e1dc", "#fcfcfb"
METIN, METIN_IKINCIL = "#0b0b0b", "#52514e"
DURUM_RENGI = {"iyi": "#0ca30c", "uyari": "#fab219", "ciddi": "#ec835a", "kritik": "#d03b3b"}


@dataclass(frozen=True)
class Cubuk:
    etiket: str                      # sol tarafta (ör. malzeme adı)
    deger: Optional[float]           # None = veri yok (çizilmez, "-" yazar)
    deger_metni: str                 # çubuğun sağında (ör. "%30 · 150/500 adet")
    ayrinti: str = ""                # hover satırı
    renk: str = SERI_MAVI


def yatay_cubuk_grafik(ust: tk.Widget, baslik: str, cubuklar: list[Cubuk], olcek_ust: float,
                       genislik: int = 380, satir: int = 26, etiket_gen: int = 120, birim_metni: str = "") -> tk.Frame:
    """Başlık + Canvas + hover satırı içeren çerçeve döndürür. olcek_ust: eksenin üst sınırı (ör. 100)."""
    cerceve = tk.Frame(ust, bg="white")
    tk.Label(cerceve, text=baslik, bg="white", fg=METIN, font=("Segoe UI", 10, "bold")).pack(anchor="w")
    yukseklik = max(len(cubuklar), 1) * satir + 26
    tuval = tk.Canvas(cerceve, width=genislik, height=yukseklik, bg=YUZEY, highlightthickness=0)
    tuval.pack(anchor="w", pady=(4, 0))
    ayrinti = tk.Label(cerceve, bg="white", fg=METIN_IKINCIL, font=("Segoe UI", 8), anchor="w", justify=tk.LEFT,
                       wraplength=genislik)
    ayrinti.pack(fill=tk.X)
    cerceve.tuval, cerceve.ayrinti = tuval, ayrinti

    sol, sag = etiket_gen, genislik - 112         # sağda değer yazısına yer
    cizim_gen = sag - sol
    # recessive ızgara: 0, %50, %100 (ya da üst sınırın yarısı)
    # sayım ölçeğinde (birimsiz) ara çizgi tam sayıya yuvarlanır: "4,5 talep" olmaz
    ara = olcek_ust / 2 if birim_metni else round(olcek_ust / 2)
    for deger in (0, ara, olcek_ust):
        x = sol + cizim_gen * (deger / olcek_ust if olcek_ust else 0)
        tuval.create_line(x, 4, x, yukseklik - 18, fill=IZGARA)
        tuval.create_text(x, yukseklik - 8, text=f"{deger:g}{birim_metni}", fill=METIN_IKINCIL,
                          font=("Segoe UI", 7))
    if not cubuklar:
        tuval.create_text(genislik / 2, 16, text="Veri yok", fill=METIN_IKINCIL, font=("Segoe UI", 9))
    for i, c in enumerate(cubuklar):
        y = 8 + i * satir
        orta = y + 8
        tuval.create_text(sol - 8, orta, text=c.etiket, anchor="e", fill=METIN, font=("Segoe UI", 8))
        tuval.create_rectangle(sol, y + 3, sag, y + 13, fill=IZ_GRI, outline="")           # iz (track)
        if c.deger is not None and olcek_ust > 0:
            bitis = sol + cizim_gen * max(0.0, min(c.deger / olcek_ust, 1.0))
            if bitis > sol:
                cubuk = tuval.create_rectangle(sol, y + 3, bitis, y + 13, fill=c.renk, outline="",
                                               tags=(f"cubuk{i}",))
                tuval.tag_bind(cubuk, "<Enter>", lambda _e, k=cubuk, cb=c: (tuval.itemconfigure(k, fill=_koyu(cb.renk)),
                                                                           ayrinti.configure(text=cb.ayrinti)))
                tuval.tag_bind(cubuk, "<Leave>", lambda _e, k=cubuk, cb=c: (tuval.itemconfigure(k, fill=cb.renk),
                                                                           ayrinti.configure(text="")))
        tuval.create_text(sag + 6, orta, text=c.deger_metni, anchor="w", fill=METIN, font=("Segoe UI", 8))
    return cerceve


def _koyu(renk: str) -> str:
    if renk == SERI_MAVI:
        return SERI_MAVI_KOYU
    r, g, b = (int(renk[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * 0.8), int(g * 0.8), int(b * 0.8))
