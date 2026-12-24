"""Kaynak listelerden WOW ve çekimli sözlük üretir."""

from __future__ import annotations

import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kelime_bulucu.filtre import (  # noqa: E402
    kara_liste_yukle,
    kelimeyi_normallestir,
    ozel_isim_mi,
    wow_icin_uygun_mu,
    yer_adlari_yukle,
)
from kelime_bulucu.sozluk import Sozluk, pickle_kaydet  # noqa: E402
from kelime_bulucu.turkce import turkce_sira_anahtari  # noqa: E402

KAYNAK = KOK / "data" / "kaynak"
DATA = KOK / "data"
MAX_CEKIM = 15


def _satirlari_oku(yol: Path) -> list[str]:
    return yol.read_text(encoding="utf-8").splitlines()


def tdk_kaynaklarini_ayir(yol: Path) -> tuple[set[str], set[str]]:
    kokler: set[str] = set()
    ozel: set[str] = set()
    for satir in _satirlari_oku(yol):
        ham = satir.strip()
        if not ham:
            continue
        if ozel_isim_mi(ham):
            parca = ham.split()[0]
            kelime = kelimeyi_normallestir(parca)
            if kelime:
                ozel.add(kelime)
            continue
        kelime = kelimeyi_normallestir(ham)
        if kelime:
            kokler.add(kelime)
    # Hem özel isim hem cins isim olanları koru: Abdal / abdal
    ozel -= kokler
    return kokler, ozel


def duz_liste_yukle(yol: Path) -> set[str]:
    sonuc: set[str] = set()
    for satir in _satirlari_oku(yol):
        kelime = kelimeyi_normallestir(satir)
        if kelime:
            sonuc.add(kelime)
    return sonuc


def hunspell_kokleri(yol: Path) -> set[str]:
    sonuc: set[str] = set()
    satirlar = _satirlari_oku(yol)
    for satir in satirlar[1:]:
        govde = satir.split("/", 1)[0].strip()
        kelime = kelimeyi_normallestir(govde)
        if kelime:
            sonuc.add(kelime)
    return sonuc


def _cekime_uygun_kok(stem: str, wow: set[str]) -> bool:
    """Yalnızca gerçek sözlük maddesi veya fiil kökünü çekimler."""
    if stem in wow:
        return True
    return (stem + "mak") in wow or (stem + "mek") in wow


def hunspell_cekimleri(
    sozluk_yolu: Path,
    wow: set[str],
    max_uzunluk: int = MAX_CEKIM,
) -> set[str]:
    from spylls.hunspell import Dictionary

    print("Hunspell sözlüğü yükleniyor...", flush=True)
    dictionary = Dictionary.from_files(str(sozluk_yolu))
    aff = dictionary.aff
    uretilen: set[str] = set()
    toplam = 0
    kullanilan = 0

    for word in dictionary.dic.words:
        toplam += 1
        stem = kelimeyi_normallestir(word.stem)
        if not stem or not _cekime_uygun_kok(stem, wow):
            continue
        kullanilan += 1
        if 3 <= len(stem) <= max_uzunluk:
            uretilen.add(stem)

        suffixes = [
            suffix
            for flag in word.flags
            for suffix in aff.SFX.get(flag, [])
            if suffix.cond_regexp.search(word.stem)
        ]
        for suffix in suffixes:
            ham_kok = word.stem[0 : -len(suffix.strip)] if suffix.strip else word.stem
            ham_form = ham_kok + suffix.add
            form = kelimeyi_normallestir(ham_form)
            if form and 3 <= len(form) <= max_uzunluk:
                uretilen.add(form)

            for flag in suffix.flags:
                for suffix2 in aff.SFX.get(flag, []):
                    if not suffix2.cond_regexp.search(ham_form):
                        continue
                    ham_kok2 = (
                        ham_form[0 : -len(suffix2.strip)] if suffix2.strip else ham_form
                    )
                    form2 = kelimeyi_normallestir(ham_kok2 + suffix2.add)
                    if form2 and 3 <= len(form2) <= max_uzunluk:
                        uretilen.add(form2)

        if toplam % 10000 == 0:
            print(
                f"  {toplam} kök tarandı, {kullanilan} kök çekildi, {len(uretilen)} biçim",
                flush=True,
            )

    print(f"Hunspell çekimleri tamam: {len(uretilen)} biçim", flush=True)
    return uretilen


def sozlugu_yaz(yol: Path, kelimeler: set[str]) -> None:
    sirali = sorted(kelimeler, key=turkce_sira_anahtari)
    yol.write_text("\n".join(sirali) + "\n", encoding="utf-8")


def bilgi_yaz(yol: Path, satirlar: list[str]) -> None:
    yol.write_text("\n".join(satirlar) + "\n", encoding="utf-8")


def hazirla() -> None:
    basla = time.time()
    tdk_yol = KAYNAK / "tdk_kelime_listesi.txt"
    kelimelik_yol = KAYNAK / "kelimelik.txt"
    tla_yol = KAYNAK / "tla.txt"
    hunspell_dic = KAYNAK / "tr_TR.dic"
    hunspell_kok = KAYNAK / "tr_TR"

    for gerekli in (tdk_yol, kelimelik_yol, tla_yol, hunspell_dic, KAYNAK / "tr_TR.aff"):
        if not gerekli.exists():
            raise FileNotFoundError(f"Kaynak bulunamadı: {gerekli}")

    kara_liste = kara_liste_yukle(DATA / "wow_kara_liste.txt")
    yer_adlari = yer_adlari_yukle(DATA / "yer_adlari.txt")
    dil_adlari = yer_adlari_yukle(DATA / "dil_adlari.txt")
    ek_adlar = yer_adlari | dil_adlari
    tdk_kokler, ozel_isimler = tdk_kaynaklarini_ayir(tdk_yol)
    ozel_isimler -= ek_adlar
    kelimelik = duz_liste_yukle(kelimelik_yol)
    tla = duz_liste_yukle(tla_yol)
    hs_kokler = hunspell_kokleri(hunspell_dic)

    # Hunspell kökleri kesik gövde içerebildiği için WOW listesine alınmaz.
    wow: set[str] = set()
    for kelime in tdk_kokler | kelimelik | ek_adlar:
        if wow_icin_uygun_mu(
            kelime,
            ozel_isimler=ozel_isimler,
            kara_liste=kara_liste,
            yer_adlari=ek_adlar,
        ):
            wow.add(kelime)

    cekim_adaylari = hunspell_cekimleri(hunspell_kok, wow, MAX_CEKIM)
    tla_uygun = {k for k in tla if 3 <= len(k) <= MAX_CEKIM}

    cekimli: set[str] = set(wow)
    for kelime in cekim_adaylari | tla_uygun | ek_adlar:
        if wow_icin_uygun_mu(
            kelime,
            ozel_isimler=ozel_isimler,
            kara_liste=kara_liste,
            yer_adlari=ek_adlar,
        ):
            cekimli.add(kelime)

    DATA.mkdir(parents=True, exist_ok=True)
    sozlugu_yaz(DATA / "sozluk_wow.txt", wow)
    sozlugu_yaz(DATA / "sozluk_cekimli.txt", cekimli)
    pickle_kaydet(False, Sozluk(wow))
    pickle_kaydet(True, Sozluk(cekimli))
    (DATA / "ozel_isimler.txt").write_text(
        "\n".join(sorted(ozel_isimler, key=turkce_sira_anahtari)) + "\n",
        encoding="utf-8",
    )

    sure = time.time() - basla
    bilgi = [
        "WOW Türkçe Kelime Bulucu sözlük özeti",
        f"TDK kökleri: {len(tdk_kokler)}",
        f"Kelimelik: {len(kelimelik)}",
        f"Hunspell kökleri: {len(hs_kokler)}",
        f"TLA ham: {len(tla)}",
        f"TLA uygun uzunluk: {len(tla_uygun)}",
        f"Özel isim olarak elenen: {len(ozel_isimler)}",
        f"İl ve ülke adları: {len(yer_adlari)}",
        f"Dil adları: {len(dil_adlari)}",
        f"WOW sözlüğü: {len(wow)}",
        f"Çekimli sözlük: {len(cekimli)}",
        f"Hazırlama süresi: {sure:.1f} sn",
        "",
        "Kaynaklar:",
        "- TDK Güncel Türkçe Sözlük listesi (CanNuhlar/Turkce-Kelime-Listesi)",
        "- Kelimelik oyun sözlüğü (kamilmielnik/scrabble-dictionaries)",
        "- TLA geniş Türkçe liste (aynı arşiv)",
        "- TDD Hunspell-tr 1.1.1 (LibreOffice/dictionaries, MPL 2.0)",
        "- Türkiye'nin 81 ili ve ülkelerin Türkçe adları (data/yer_adlari.txt)",
        "- Türkçe dil adları (data/dil_adlari.txt)",
        "",
        "Sınırlamalar:",
        "- WOW'un resmi kelime listesi kapalıdır; oyun bazı sözlük kelimelerini reddedebilir.",
        "- Kişi adları elenir; il, ülke ve dil adları sözlüğe dahildir.",
        "- Çok sözcüklü ülke adları bitişik yazılır: Yeni Zelanda → yenizelanda.",
        "- Şapkalı harfler sadeleştirilir: zekâ → zeka.",
        "- WOW sözlüğü TDK ve Kelimelik maddelerinden oluşur; Hunspell kesik kökleri elenir.",
        "- Çekimli kip isteğe bağlıdır; WOW çoğu zaman yalın sözlük maddelerini kabul eder.",
        "- Kara liste data/wow_kara_liste.txt dosyasından düzenlenebilir.",
    ]
    bilgi_yaz(DATA / "sozluk_bilgi.txt", bilgi)
    print("\n".join(bilgi))


if __name__ == "__main__":
    hazirla()
