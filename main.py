"""WOW Türkçe Kelime Bulucu giriş noktası."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from kelime_bulucu.arama import kelimeleri_bul, sonucu_dogrula  # noqa: E402
from kelime_bulucu.dogrulama import GirisHatasi, girisi_dogrula  # noqa: E402
from kelime_bulucu.sozluk import (  # noqa: E402
    KIP_CEKIMLI,
    KIP_GENIS,
    KIP_OYUN,
    sozluk_bilgisi,
    sozlugu_yukle,
)
from kelime_bulucu.turkce import turkce_buyult  # noqa: E402

_KIP_ETIKET = {
    KIP_OYUN: "WOW cevapları",
    KIP_GENIS: "geniş sözlük",
    KIP_CEKIMLI: "çekimli",
}


def cli_calistir(harfler: str, min_uzunluk: int, kip: str) -> int:
    try:
        temiz, uzunluk = girisi_dogrula(harfler, min_uzunluk)
    except GirisHatasi as hata:
        print(f"Hata: {hata}")
        return 1

    sozluk = sozlugu_yukle(kip=kip)
    sonuc = kelimeleri_bul(temiz, sozluk.uzunluga_gore, uzunluk)
    hatalar = sonucu_dogrula(sonuc)

    print(f"Harfler: {turkce_buyult(temiz)}")
    print(f"Sözlük: {len(sozluk)} kelime ({_KIP_ETIKET.get(kip, kip)})")
    print()
    print("Tüm harfleri kullanan kelimeler:")
    if sonuc.tam_kelimeler:
        print("  " + "  ".join(turkce_buyult(k) for k in sonuc.tam_kelimeler))
    else:
        print("  (yok)")
    print()
    for grup_uzunluk, kelimeler in sonuc.gruplar.items():
        print(f"{grup_uzunluk} harfli ({len(kelimeler)}):")
        print("  " + "  ".join(turkce_buyult(k) for k in kelimeler))
        print()
    print(f"Toplam: {sonuc.toplam}")
    if hatalar:
        print("Doğrulama hataları:")
        for hata in hatalar:
            print(" -", hata)
        return 2
    print("Harf adedi doğrulaması: başarılı")
    return 0


def _kip_sec(args: argparse.Namespace) -> str:
    if args.cekimli:
        return KIP_CEKIMLI
    if args.genis:
        return KIP_GENIS
    return KIP_OYUN


def main() -> int:
    parser = argparse.ArgumentParser(description="WOW Türkçe Kelime Bulucu")
    parser.add_argument("--harfler", help="Aranacak harfler")
    parser.add_argument("--min", dest="min_uzunluk", type=int, default=3)
    parser.add_argument("--cekimli", action="store_true", help="Çekimli kelimeleri dahil et")
    parser.add_argument("--genis", action="store_true", help="Geniş sözlüğü kullan")
    parser.add_argument("--bilgi", action="store_true", help="Sözlük kapsamını yazdır")
    parser.add_argument("--cli", action="store_true", help="Grafik arayüz yerine komut satırı")
    args = parser.parse_args()

    if args.bilgi:
        print(sozluk_bilgisi())
        return 0

    if args.harfler or args.cli:
        if not args.harfler:
            print("Hata: --cli için --harfler gerekli.")
            return 1
        return cli_calistir(args.harfler, args.min_uzunluk, _kip_sec(args))

    from kelime_bulucu.arayuz import arayuzu_baslat

    arayuzu_baslat()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
