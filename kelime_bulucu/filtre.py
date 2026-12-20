"""Sözlük ve WOW filtreleri."""

from __future__ import annotations

from pathlib import Path

from kelime_bulucu.turkce import (
    YABANCI_HARFLER,
    sapka_temizle,
    sadece_turkce_harf_mi,
    turkce_kucult,
)

KISALTMALAR = frozenset(
    {
        "tv",
        "dvd",
        "cd",
        "tl",
        "kg",
        "cm",
        "mm",
        "km",
        "vs",
        "vb",
        "bkz",
        "dr",
        "mah",
        "sok",
        "cad",
        "apt",
        "pdf",
        "xml",
        "html",
        "sms",
        "www",
    }
)


def kelimeyi_normallestir(ham: str) -> str | None:
    """Ham sözlük satırını oyun için kullanılabilir kelimeye çevirir."""
    kelime = sapka_temizle(turkce_kucult(ham.strip()))
    if not kelime:
        return None
    if any(ayrac in kelime for ayrac in (" ", "-", "/", "'", "’", ".", ",")):
        return None
    if not sadece_turkce_harf_mi(kelime):
        return None
    return kelime


def yer_adi_normallestir(ham: str) -> str | None:
    """İl ve ülke adlarını bitişik, şapkasız oyun biçimine çevirir."""
    kelime = sapka_temizle(turkce_kucult(ham.strip()))
    for ayrac in (" ", "-", "/", "'", "’", ".", ","):
        kelime = kelime.replace(ayrac, "")
    if not kelime or not sadece_turkce_harf_mi(kelime):
        return None
    return kelime


def kara_liste_yukle(yol: Path) -> set[str]:
    if not yol.exists():
        return set()
    sonuc: set[str] = set()
    for satir in yol.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#"):
            continue
        kelime = kelimeyi_normallestir(satir)
        if kelime:
            sonuc.add(kelime)
    return sonuc


def yer_adlari_yukle(yol: Path) -> set[str]:
    if not yol.exists():
        return set()
    sonuc: set[str] = set()
    for satir in yol.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#"):
            continue
        kelime = yer_adi_normallestir(satir)
        if kelime and len(kelime) >= 3:
            sonuc.add(kelime)
    return sonuc


def ozel_isim_mi(ham: str) -> bool:
    """TDK listesinde büyük harfle başlayan maddeleri özel isim kabul eder."""
    temiz = ham.strip()
    if not temiz:
        return False
    ilk = temiz[0]
    return ilk.isupper() or ilk in "ÇĞİÖŞÜ"


def yabanci_veya_anlamsiz_mi(kelime: str) -> bool:
    if any(harf in YABANCI_HARFLER for harf in kelime):
        return True
    if kelime in KISALTMALAR:
        return True
    if len(set(kelime)) == 1 and len(kelime) >= 3:
        return True
    return False


def wow_icin_uygun_mu(
    kelime: str,
    *,
    ozel_isimler: set[str],
    kara_liste: set[str],
    yer_adlari: set[str] | None = None,
    min_uzunluk: int = 3,
) -> bool:
    if len(kelime) < min_uzunluk:
        return False
    if kelime in kara_liste:
        return False
    if yer_adlari and kelime in yer_adlari:
        return True
    if kelime in ozel_isimler:
        return False
    if yabanci_veya_anlamsiz_mi(kelime):
        return False
    return True
