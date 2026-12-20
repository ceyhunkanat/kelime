"""Türkçe karakter dönüşümleri ve alfabe yardımcıları."""

from __future__ import annotations

TURKCE_ALFABE = "abcçdefgğhıijklmnoöprsştuüvyz"
TURKCE_HARFLER = frozenset(TURKCE_ALFABE)
YABANCI_HARFLER = frozenset("qwx")

_KUCUK_HARITA = str.maketrans(
    {
        "A": "a",
        "B": "b",
        "C": "c",
        "Ç": "ç",
        "D": "d",
        "E": "e",
        "F": "f",
        "G": "g",
        "Ğ": "ğ",
        "H": "h",
        "I": "ı",
        "İ": "i",
        "J": "j",
        "K": "k",
        "L": "l",
        "M": "m",
        "N": "n",
        "O": "o",
        "Ö": "ö",
        "P": "p",
        "R": "r",
        "S": "s",
        "Ş": "ş",
        "T": "t",
        "U": "u",
        "Ü": "ü",
        "V": "v",
        "Y": "y",
        "Z": "z",
        "Â": "a",
        "Î": "i",
        "Û": "u",
        "â": "a",
        "î": "i",
        "û": "u",
    }
)

_BUYUK_HARITA = str.maketrans(
    {
        "a": "A",
        "b": "B",
        "c": "C",
        "ç": "Ç",
        "d": "D",
        "e": "E",
        "f": "F",
        "g": "G",
        "ğ": "Ğ",
        "h": "H",
        "ı": "I",
        "i": "İ",
        "j": "J",
        "k": "K",
        "l": "L",
        "m": "M",
        "n": "N",
        "o": "O",
        "ö": "Ö",
        "p": "P",
        "r": "R",
        "s": "S",
        "ş": "Ş",
        "t": "T",
        "u": "U",
        "ü": "Ü",
        "v": "V",
        "y": "Y",
        "z": "Z",
    }
)

_SIRA = {harf: index for index, harf in enumerate(TURKCE_ALFABE)}


def turkce_kucult(metin: str) -> str:
    """I/İ ayrımını koruyarak Türkçe küçük harfe çevirir."""
    return metin.translate(_KUCUK_HARITA).replace("i̇", "i")


def turkce_buyult(metin: str) -> str:
    """ı/i ayrımını koruyarak Türkçe büyük harfe çevirir."""
    return turkce_kucult(metin).translate(_BUYUK_HARITA)


def sapka_temizle(metin: str) -> str:
    """Oyunlarda kullanılmayan şapkalı harfleri sadeleştirir: â→a, î→i, û→u."""
    return (
        metin.replace("â", "a")
        .replace("î", "i")
        .replace("û", "u")
        .replace("Â", "a")
        .replace("Î", "i")
        .replace("Û", "u")
    )


def turkce_sira_anahtari(kelime: str) -> tuple[int, ...]:
    """Türkçe alfabe sırasına göre sıralama anahtarı üretir."""
    return tuple(_SIRA.get(harf, 99) for harf in kelime)


def sadece_turkce_harf_mi(kelime: str) -> bool:
    return bool(kelime) and all(harf in TURKCE_HARFLER for harf in kelime)


def harfleri_ayikla(ham: str) -> str:
    """Boşluk, virgül ve benzeri ayraçları atarak harf dizisini döndürür."""
    kucuk = turkce_kucult(ham)
    return "".join(harf for harf in kucuk if harf in TURKCE_HARFLER or harf in YABANCI_HARFLER)
