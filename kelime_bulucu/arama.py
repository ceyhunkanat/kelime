"""Harf çarkından kelime arama."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from kelime_bulucu.turkce import turkce_sira_anahtari


@dataclass
class AramaSonucu:
    harfler: str
    min_uzunluk: int
    tam_kelimeler: list[str] = field(default_factory=list)
    gruplar: dict[int, list[str]] = field(default_factory=dict)

    @property
    def toplam(self) -> int:
        return len(self.tam_kelimeler) + sum(len(v) for v in self.gruplar.values())


def harf_sayaci(harfler: str) -> Counter[str]:
    return Counter(harfler)


def kelime_harfleri_uyuyor_mu(kelime: str, mevcut: Counter[str]) -> bool:
    """Kelimedeki her harf, eldeki adetten fazla kullanılmamış mı?"""
    gerekli = Counter(kelime)
    return all(gerekli[harf] <= mevcut[harf] for harf in gerekli)


def kelimeleri_bul(
    harfler: str,
    sozluk: dict[int, list[str]],
    min_uzunluk: int = 3,
) -> AramaSonucu:
    mevcut = harf_sayaci(harfler)
    izinli = set(harfler)
    max_uzunluk = len(harfler)
    tam: list[str] = []
    gruplar: dict[int, list[str]] = defaultdict(list)
    gorulen: set[str] = set()

    for uzunluk in range(min_uzunluk, max_uzunluk + 1):
        for kelime in sozluk.get(uzunluk, ()):
            if kelime in gorulen:
                continue
            if not set(kelime) <= izinli:
                continue
            if not kelime_harfleri_uyuyor_mu(kelime, mevcut):
                continue
            gorulen.add(kelime)
            if uzunluk == max_uzunluk:
                tam.append(kelime)
            else:
                gruplar[uzunluk].append(kelime)

    tam.sort(key=turkce_sira_anahtari)
    sirali_gruplar = {
        uzunluk: sorted(kelimeler, key=turkce_sira_anahtari)
        for uzunluk, kelimeler in sorted(gruplar.items(), reverse=True)
    }
    return AramaSonucu(
        harfler=harfler,
        min_uzunluk=min_uzunluk,
        tam_kelimeler=tam,
        gruplar=sirali_gruplar,
    )


def sonucu_dogrula(sonuc: AramaSonucu) -> list[str]:
    """Bulunan her kelimenin harf adetlerini otomatik doğrular."""
    hatalar: list[str] = []
    mevcut = harf_sayaci(sonuc.harfler)
    tum = list(sonuc.tam_kelimeler)
    for kelimeler in sonuc.gruplar.values():
        tum.extend(kelimeler)

    if len(tum) != len(set(tum)):
        hatalar.append("Tekrarlanan kelime bulundu.")

    for kelime in sonuc.tam_kelimeler:
        if len(kelime) != len(sonuc.harfler):
            hatalar.append(f"{kelime}: tüm harfleri kullanmıyor.")
        if not kelime_harfleri_uyuyor_mu(kelime, mevcut):
            hatalar.append(f"{kelime}: harf adedi uyuşmuyor.")

    for uzunluk, kelimeler in sonuc.gruplar.items():
        for kelime in kelimeler:
            if len(kelime) != uzunluk:
                hatalar.append(f"{kelime}: grup uzunluğu hatalı.")
            if len(kelime) == len(sonuc.harfler):
                hatalar.append(f"{kelime}: tam kelime gruplarda tekrarlandı.")
            if not kelime_harfleri_uyuyor_mu(kelime, mevcut):
                hatalar.append(f"{kelime}: harf adedi uyuşmuyor.")
            if len(kelime) < sonuc.min_uzunluk:
                hatalar.append(f"{kelime}: minimum uzunluğun altında.")
    return hatalar
