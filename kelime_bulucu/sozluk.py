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

KIP_OYUN = "oyun"
KIP_GENIS = "genis"
KIP_CEKIMLI = "cekimli"

_KIP_DOSYA = {
    KIP_OYUN: ("sozluk_wow_oyun.txt", "sozluk_wow_oyun.pkl"),
    KIP_GENIS: ("sozluk_wow.txt", "sozluk_wow.pkl"),
    KIP_CEKIMLI: ("sozluk_cekimli.txt", "sozluk_cekimli.pkl"),
}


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


def kip_adi(cekimli: bool = False, kip: str | None = None) -> str:
    if kip in _KIP_DOSYA:
        return kip
    return KIP_CEKIMLI if cekimli else KIP_GENIS


def sozluk_hazir_mi() -> bool:
    return (DATA / "sozluk_wow.txt").exists() and (DATA / "sozluk_cekimli.txt").exists()


def oyun_sozlugu_hazir_mi() -> bool:
    return (DATA / "sozluk_wow_oyun.txt").exists()


def _pickle_yolu(kip: str) -> Path:
    return DATA / _KIP_DOSYA[kip][1]


def _txt_yolu(kip: str) -> Path:
    return DATA / _KIP_DOSYA[kip][0]


def _pickle_guncel_mi(kip: str) -> bool:
    pkl = _pickle_yolu(kip)
    txt = _txt_yolu(kip)
    if not pkl.exists() or not txt.exists():
        return False
    pkl_zaman = pkl.stat().st_mtime
    if pkl_zaman < txt.stat().st_mtime:
        return False
    if kip == KIP_OYUN:
        return True
    kara = DATA / "wow_kara_liste.txt"
    yer = DATA / "yer_adlari.txt"
    dil = DATA / "dil_adlari.txt"
    if kara.exists() and pkl_zaman < kara.stat().st_mtime:
        return False
    if yer.exists() and pkl_zaman < yer.stat().st_mtime:
        return False
    if dil.exists() and pkl_zaman < dil.stat().st_mtime:
        return False
    return True


def pickle_kaydet(cekimli: bool, sozluk: Sozluk, kip: str | None = None) -> None:
    hedef = kip_adi(cekimli, kip)
    with _pickle_yolu(hedef).open("wb") as dosya:
        pickle.dump(
            {"kelimeler": sozluk.kelimeler, "uzunluga_gore": sozluk.uzunluga_gore},
            dosya,
            protocol=pickle.HIGHEST_PROTOCOL,
        )


def _oyun_sozlugu_yukle() -> Sozluk:
    yol = _txt_yolu(KIP_OYUN)
    if not yol.exists():
        raise FileNotFoundError(
            "WOW cevap sözlüğü yok. Önce python scripts/wow_cevap_topla.py çalıştırın."
        )
    kelimeler = {kelime for kelime in _liste_yukle(yol) if len(kelime) >= 3}
    sozluk = Sozluk(kelimeler)
    pickle_kaydet(False, sozluk, kip=KIP_OYUN)
    return sozluk


def sozlugu_yukle(cekimli: bool = False, kip: str | None = None) -> Sozluk:
    hedef = kip_adi(cekimli, kip)
    if hedef == KIP_OYUN:
        if _pickle_guncel_mi(KIP_OYUN):
            with _pickle_yolu(KIP_OYUN).open("rb") as dosya:
                veri = pickle.load(dosya)
            if isinstance(veri, dict) and "kelimeler" in veri:
                return Sozluk(veri["kelimeler"], veri["uzunluga_gore"])
        return _oyun_sozlugu_yukle()

    if not sozluk_hazir_mi():
        from scripts.sozluk_hazirla import hazirla

        hazirla()

    if _pickle_guncel_mi(hedef):
        with _pickle_yolu(hedef).open("rb") as dosya:
            veri = pickle.load(dosya)
        if isinstance(veri, dict) and "kelimeler" in veri:
            return Sozluk(veri["kelimeler"], veri["uzunluga_gore"])

    yol = _txt_yolu(hedef)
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
    pickle_kaydet(hedef == KIP_CEKIMLI, sozluk, kip=hedef)
    return sozluk


def sozluk_bilgisi() -> str:
    parcalar: list[str] = []
    oyun = DATA / "sozluk_oyun_bilgi.txt"
    genel = DATA / "sozluk_bilgi.txt"
    if oyun.exists():
        parcalar.append(oyun.read_text(encoding="utf-8").strip())
    if genel.exists():
        parcalar.append(genel.read_text(encoding="utf-8").strip())
    if parcalar:
        return "\n\n".join(parcalar)
    return "Sözlük henüz hazırlanmadı."
