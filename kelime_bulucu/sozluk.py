"""Sözlük yükleme ve uzunluğa göre indeksleme."""

from __future__ import annotations

import pickle
from collections import defaultdict
from pathlib import Path

from kelime_bulucu.filtre import (
    kara_liste_yukle,
    kelimeyi_normallestir,
    wow_icin_uygun_mu,
    yer_adlari_yukle,
)
from kelime_bulucu.turkce import turkce_sira_anahtari

KOK = Path(__file__).resolve().parents[1]
DATA = KOK / "data"


class Sozluk:
    def __init__(
        self,
        kelimeler: set[str],
        uzunluga_gore: dict[int, list[str]] | None = None,
    ) -> None:
        self.kelimeler = kelimeler
        if uzunluga_gore is None:
            indeks: dict[int, list[str]] = defaultdict(list)
            for kelime in kelimeler:
                indeks[len(kelime)].append(kelime)
            for liste in indeks.values():
                liste.sort(key=turkce_sira_anahtari)
            self.uzunluga_gore = dict(indeks)
        else:
            self.uzunluga_gore = uzunluga_gore

    def __len__(self) -> int:
        return len(self.kelimeler)

    def __contains__(self, kelime: str) -> bool:
        return kelime in self.kelimeler


def _liste_yukle(yol: Path) -> set[str]:
    kelimeler: set[str] = set()
    for satir in yol.read_text(encoding="utf-8").splitlines():
        kelime = kelimeyi_normallestir(satir)
        if kelime:
            kelimeler.add(kelime)
    return kelimeler


def sozluk_hazir_mi() -> bool:
    return (DATA / "sozluk_wow.txt").exists() and (DATA / "sozluk_cekimli.txt").exists()


def _pickle_yolu(cekimli: bool) -> Path:
    return DATA / ("sozluk_cekimli.pkl" if cekimli else "sozluk_wow.pkl")


def _pickle_guncel_mi(cekimli: bool) -> bool:
    pkl = _pickle_yolu(cekimli)
    txt = DATA / ("sozluk_cekimli.txt" if cekimli else "sozluk_wow.txt")
    kara = DATA / "wow_kara_liste.txt"
    yer = DATA / "yer_adlari.txt"
    dil = DATA / "dil_adlari.txt"
    if not pkl.exists() or not txt.exists():
        return False
    pkl_zaman = pkl.stat().st_mtime
    if pkl_zaman < txt.stat().st_mtime:
        return False
    if kara.exists() and pkl_zaman < kara.stat().st_mtime:
        return False
    if yer.exists() and pkl_zaman < yer.stat().st_mtime:
        return False
    if dil.exists() and pkl_zaman < dil.stat().st_mtime:
        return False
    return True


def pickle_kaydet(cekimli: bool, sozluk: Sozluk) -> None:
    with _pickle_yolu(cekimli).open("wb") as dosya:
        pickle.dump(
            {"kelimeler": sozluk.kelimeler, "uzunluga_gore": sozluk.uzunluga_gore},
            dosya,
            protocol=pickle.HIGHEST_PROTOCOL,
        )


def sozlugu_yukle(cekimli: bool = False) -> Sozluk:
    if not sozluk_hazir_mi():
        from scripts.sozluk_hazirla import hazirla

        hazirla()

    if _pickle_guncel_mi(cekimli):
        with _pickle_yolu(cekimli).open("rb") as dosya:
            veri = pickle.load(dosya)
        if isinstance(veri, dict) and "kelimeler" in veri:
            return Sozluk(veri["kelimeler"], veri["uzunluga_gore"])

    yol = DATA / ("sozluk_cekimli.txt" if cekimli else "sozluk_wow.txt")
    kelimeler = _liste_yukle(yol)
    kara_liste = kara_liste_yukle(DATA / "wow_kara_liste.txt")
    yer_adlari = yer_adlari_yukle(DATA / "yer_adlari.txt")
    dil_adlari = yer_adlari_yukle(DATA / "dil_adlari.txt")
    ek_adlar = yer_adlari | dil_adlari
    ozel_yol = DATA / "ozel_isimler.txt"
    ozel = _liste_yukle(ozel_yol) if ozel_yol.exists() else set()
    ozel -= ek_adlar
    kelimeler |= ek_adlar
    uygun = {
        kelime
        for kelime in kelimeler
        if wow_icin_uygun_mu(
            kelime,
            ozel_isimler=ozel,
            kara_liste=kara_liste,
            yer_adlari=ek_adlar,
        )
    }
    sozluk = Sozluk(uygun)
    pickle_kaydet(cekimli, sozluk)
    return sozluk


def sozluk_bilgisi() -> str:
    yol = DATA / "sozluk_bilgi.txt"
    if yol.exists():
        return yol.read_text(encoding="utf-8")
    return "Sözlük henüz hazırlanmadı."
