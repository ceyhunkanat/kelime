"""Tkinter tabanlı basit kullanıcı arayüzü."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

from kelime_bulucu.arama import AramaSonucu, kelimeleri_bul, sonucu_dogrula
from kelime_bulucu.dogrulama import GirisHatasi, girisi_dogrula
from kelime_bulucu.sozluk import (
    KIP_CEKIMLI,
    KIP_GENIS,
    KIP_OYUN,
    Sozluk,
    sozluk_bilgisi,
    sozlugu_yukle,
)
from kelime_bulucu.turkce import turkce_buyult


class KelimeBulucuArayuz(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("WOW Türkçe Kelime Bulucu")
        self.geometry("920x680")
        self.minsize(760, 560)
        self.configure(bg="#f4efe6")

        self._sozlukler: dict[str, Sozluk] = {}
        self._mesgul = False

        self._stil_ayarla()
        self._bilesenleri_kur()
        self.after(100, self._sozlukleri_isit)

    def _stil_ayarla(self) -> None:
        stil = ttk.Style(self)
        if "vista" in stil.theme_names():
            stil.theme_use("vista")
        stil.configure("Baslik.TLabel", font=("Segoe UI", 16, "bold"), background="#f4efe6")
        stil.configure("TLabel", font=("Segoe UI", 10), background="#f4efe6")
        stil.configure("TFrame", background="#f4efe6")
        stil.configure("TLabelframe", background="#f4efe6")
        stil.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), background="#f4efe6")
        stil.configure("TCheckbutton", background="#f4efe6", font=("Segoe UI", 10))
        stil.configure("TRadiobutton", background="#f4efe6", font=("Segoe UI", 10))
        stil.configure("TButton", font=("Segoe UI", 10, "bold"))

    def _bilesenleri_kur(self) -> None:
        ana = ttk.Frame(self, padding=16)
        ana.pack(fill=tk.BOTH, expand=True)

        ttk.Label(ana, text="WOW Türkçe Kelime Bulucu", style="Baslik.TLabel").pack(anchor="w")
        ttk.Label(
            ana,
            text="Harfleri boşluklu veya bitişik yazabilirsiniz. Örnek: K A L İ L V İ",
        ).pack(anchor="w", pady=(0, 12))

        form = ttk.Frame(ana)
        form.pack(fill=tk.X)

        ttk.Label(form, text="Harfler").grid(row=0, column=0, sticky="w")
        self.harf_giris = ttk.Entry(form, font=("Segoe UI", 14), width=36)
        self.harf_giris.grid(row=1, column=0, sticky="ew", padx=(0, 12))
        self.harf_giris.focus()
        self.harf_giris.bind("<Return>", lambda _e: self._arama_baslat())

        ttk.Label(form, text="Minimum uzunluk").grid(row=0, column=1, sticky="w")
        self.min_uzunluk = tk.IntVar(value=3)
        self.min_kutu = ttk.Spinbox(form, from_=3, to=15, textvariable=self.min_uzunluk, width=6)
        self.min_kutu.grid(row=1, column=1, sticky="w", padx=(0, 12))

        self.bul_dugme = ttk.Button(form, text="Kelimeleri Bul", command=self._arama_baslat)
        self.bul_dugme.grid(row=1, column=2, sticky="e")
        form.columnconfigure(0, weight=1)

        secenek = ttk.Frame(ana)
        secenek.pack(fill=tk.X, pady=(10, 8))
        self.kip = tk.StringVar(value=KIP_OYUN)
        ttk.Radiobutton(
            secenek,
            text="WOW cevapları",
            value=KIP_OYUN,
            variable=self.kip,
        ).pack(side=tk.LEFT)
        ttk.Radiobutton(
            secenek,
            text="Geniş sözlük",
            value=KIP_GENIS,
            variable=self.kip,
        ).pack(side=tk.LEFT, padx=(12, 0))
        self.cekimli = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            secenek,
            text="Çekimli kelimeleri de dahil et (çoğul, hâl ekleri vb.)",
            variable=self.cekimli,
        ).pack(side=tk.LEFT, padx=(12, 0))
        ttk.Button(secenek, text="Sözlük bilgisi", command=self._bilgi_goster).pack(side=tk.RIGHT)

        self.durum = ttk.Label(ana, text="Sözlük yükleniyor...")
        self.durum.pack(anchor="w", pady=(0, 8))

        paneller = ttk.Panedwindow(ana, orient=tk.VERTICAL)
        paneller.pack(fill=tk.BOTH, expand=True)

        tam_cerceve = ttk.Labelframe(paneller, text="Tüm harfleri kullanan kelimeler", padding=8)
        self.tam_alan = tk.Text(tam_cerceve, height=6, wrap=tk.WORD, font=("Consolas", 12), bg="#fffdf8")
        self.tam_alan.pack(fill=tk.BOTH, expand=True)
        paneller.add(tam_cerceve, weight=1)

        diger_cerceve = ttk.Labelframe(paneller, text="Uzunluğa göre diğer kelimeler", padding=8)
        self.diger_alan = tk.Text(diger_cerceve, wrap=tk.WORD, font=("Consolas", 11), bg="#fffdf8")
        kaydir = ttk.Scrollbar(diger_cerceve, command=self.diger_alan.yview)
        self.diger_alan.configure(yscrollcommand=kaydir.set)
        self.diger_alan.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydir.pack(side=tk.RIGHT, fill=tk.Y)
        paneller.add(diger_cerceve, weight=3)

        self.tam_alan.configure(state=tk.DISABLED)
        self.diger_alan.configure(state=tk.DISABLED)

    def _sozlukleri_isit(self) -> None:
        def is_yuku() -> None:
            try:
                self._sozlukler[KIP_OYUN] = sozlugu_yukle(kip=KIP_OYUN)
                self.after(
                    0,
                    lambda: self.durum.configure(
                        text=f"Sözlük hazır: {len(self._sozlukler[KIP_OYUN])} kelime (WOW cevapları)"
                    ),
                )
            except Exception as hata:  # noqa: BLE001
                self.after(0, lambda: self._hata_goster(f"Sözlük yüklenemedi:\n{hata}"))

        threading.Thread(target=is_yuku, daemon=True).start()

    def _aktif_kip(self) -> str:
        if self.cekimli.get():
            return KIP_CEKIMLI
        return self.kip.get() or KIP_OYUN

    def _sozluk_al(self, kip: str) -> Sozluk:
        if kip not in self._sozlukler:
            self._sozlukler[kip] = sozlugu_yukle(kip=kip)
        return self._sozlukler[kip]

    def _arama_baslat(self) -> None:
        if self._mesgul:
            return
        try:
            harfler, min_uzunluk = girisi_dogrula(self.harf_giris.get(), self.min_uzunluk.get())
        except GirisHatasi as hata:
            messagebox.showwarning("Geçersiz giriş", str(hata))
            return

        self._mesgul = True
        self.bul_dugme.configure(state=tk.DISABLED)
        self.durum.configure(text="Aranıyor...")
        kip = self._aktif_kip()

        def is_yuku() -> None:
            try:
                sozluk = self._sozluk_al(kip)
                sonuc = kelimeleri_bul(harfler, sozluk.uzunluga_gore, min_uzunluk)
                hatalar = sonucu_dogrula(sonuc)
                self.after(0, lambda: self._sonucu_goster(sonuc, hatalar, len(sozluk)))
            except Exception as hata:  # noqa: BLE001
                self.after(0, lambda: self._hata_goster(str(hata)))
            finally:
                self.after(0, self._arama_bitti)

        threading.Thread(target=is_yuku, daemon=True).start()

    def _arama_bitti(self) -> None:
        self._mesgul = False
        self.bul_dugme.configure(state=tk.NORMAL)

    def _sonucu_goster(self, sonuc: AramaSonucu, hatalar: list[str], sozluk_boyutu: int) -> None:
        self._yaz(self.tam_alan, self._tam_metin(sonuc))
        self._yaz(self.diger_alan, self._grup_metin(sonuc))
        durum = (
            f"{turkce_buyult(sonuc.harfler)}  •  {sonuc.toplam} kelime  •  "
            f"sözlük {sozluk_boyutu}"
        )
        if hatalar:
            durum += "  •  doğrulama uyarısı"
        self.durum.configure(text=durum)

    def _tam_metin(self, sonuc: AramaSonucu) -> str:
        if not sonuc.tam_kelimeler:
            return "Bu harflerin tümünü kullanan kelime bulunamadı."
        return "   ".join(turkce_buyult(k) for k in sonuc.tam_kelimeler)

    def _grup_metin(self, sonuc: AramaSonucu) -> str:
        if not sonuc.gruplar:
            return "Minimum uzunluğa uyan başka kelime bulunamadı."
        parcalar: list[str] = []
        for uzunluk, kelimeler in sonuc.gruplar.items():
            parcalar.append(f"{uzunluk} harfli ({len(kelimeler)})")
            parcalar.append("   ".join(turkce_buyult(k) for k in kelimeler))
            parcalar.append("")
        return "\n".join(parcalar).strip()

    def _yaz(self, alan: tk.Text, metin: str) -> None:
        alan.configure(state=tk.NORMAL)
        alan.delete("1.0", tk.END)
        alan.insert(tk.END, metin)
        alan.configure(state=tk.DISABLED)

    def _bilgi_goster(self) -> None:
        messagebox.showinfo("Sözlük kapsamı ve sınırlamalar", sozluk_bilgisi())

    def _hata_goster(self, mesaj: str) -> None:
        self.durum.configure(text="Hata oluştu")
        messagebox.showerror("Hata", mesaj)


def arayuzu_baslat() -> None:
    uygulama = KelimeBulucuArayuz()
    uygulama.mainloop()
