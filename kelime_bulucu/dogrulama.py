"""Kullanıcı girişi denetimi."""

from __future__ import annotations

from kelime_bulucu.turkce import (
    TURKCE_HARFLER,
    YABANCI_HARFLER,
    harfleri_ayikla,
    turkce_kucult,
)


class GirisHatasi(ValueError):
    """Kullanıcı girişi geçersiz olduğunda yükseltilir."""


def girisi_dogrula(ham_harfler: str, min_uzunluk: int | str) -> tuple[str, int]:
    if ham_harfler is None or not str(ham_harfler).strip():
        raise GirisHatasi("Lütfen en az 3 harf girin.")

    try:
        uzunluk = int(min_uzunluk)
    except (TypeError, ValueError) as hata:
        raise GirisHatasi("Minimum uzunluk sayı olmalıdır.") from hata

    if uzunluk < 3:
        raise GirisHatasi("Minimum kelime uzunluğu en az 3 olmalıdır.")

    ham = str(ham_harfler).strip()
    kucuk = turkce_kucult(ham)
    gecersiz = sorted(
        {
            karakter
            for karakter in kucuk
            if not karakter.isspace()
            and karakter not in ",;|-/"
            and karakter not in TURKCE_HARFLER
        }
    )
    yabanci = [h for h in gecersiz if h in YABANCI_HARFLER]
    if yabanci:
        raise GirisHatasi(
            "Türkçe alfabede olmayan harfler var: " + ", ".join(turkce_kucult(h) for h in yabanci)
        )
    if gecersiz:
        raise GirisHatasi("Geçersiz karakterler var: " + " ".join(gecersiz))

    harfler = harfleri_ayikla(ham)
    if len(harfler) < 3:
        raise GirisHatasi("En az 3 geçerli Türkçe harf girin.")
    if uzunluk > len(harfler):
        raise GirisHatasi("Minimum uzunluk, girilen harf sayısından büyük olamaz.")
    return harfler, uzunluk
