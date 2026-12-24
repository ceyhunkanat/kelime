"""Örnek harf setleri ve harf adedi doğrulaması."""

from __future__ import annotations

import sys
import unittest
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kelime_bulucu.arama import kelime_harfleri_uyuyor_mu, kelimeleri_bul, sonucu_dogrula
from kelime_bulucu.dogrulama import GirisHatasi, girisi_dogrula
from kelime_bulucu.sozluk import sozlugu_yukle
from kelime_bulucu.turkce import turkce_buyult, turkce_kucult


class TurkceKarakterTest(unittest.TestCase):
    def test_i_ayrimi(self) -> None:
        self.assertEqual(turkce_kucult("KALİL"), "kalil")
        self.assertEqual(turkce_kucult("KALIL"), "kalıl")
        self.assertEqual(turkce_buyult("kalil"), "KALİL")
        self.assertEqual(turkce_buyult("kalıl"), "KALIL")
        self.assertNotEqual(turkce_kucult("I"), turkce_kucult("İ"))


class GirisTest(unittest.TestCase):
    def test_bosluklu_giris(self) -> None:
        harfler, uzunluk = girisi_dogrula("K A L İ L V İ", 3)
        self.assertEqual(harfler, "kalilvi")
        self.assertEqual(uzunluk, 3)

    def test_gecersiz_karakter(self) -> None:
        with self.assertRaises(GirisHatasi):
            girisi_dogrula("ABC1", 3)

    def test_kisa_giris(self) -> None:
        with self.assertRaises(GirisHatasi):
            girisi_dogrula("AL", 3)


class OrnekAramaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sozluk = sozlugu_yukle(False)

    def _ara(self, ham: str):
        harfler, uzunluk = girisi_dogrula(ham, 3)
        sonuc = kelimeleri_bul(harfler, self.sozluk.uzunluga_gore, uzunluk)
        hatalar = sonucu_dogrula(sonuc)
        self.assertEqual(hatalar, [], msg="\n".join(hatalar))
        mevcut = Counter(harfler)
        for kelime in sonuc.tam_kelimeler:
            self.assertTrue(kelime_harfleri_uyuyor_mu(kelime, mevcut), kelime)
            self.assertEqual(Counter(kelime), Counter({h: Counter(kelime)[h] for h in kelime}))
            self.assertLessEqual(Counter(kelime), mevcut)
        for kelimeler in sonuc.gruplar.values():
            for kelime in kelimeler:
                self.assertTrue(kelime_harfleri_uyuyor_mu(kelime, mevcut), kelime)
                self.assertLessEqual(Counter(kelime), mevcut)
        return sonuc

    def test_kalilvi(self) -> None:
        sonuc = self._ara("K A L İ L V İ")
        tam = set(sonuc.tam_kelimeler)
        self.assertIn("valilik", tam)
        diger = {k for grup in sonuc.gruplar.values() for k in grup}
        self.assertIn("villa", diger)
        self.assertNotIn("villa", tam)

    def test_zrakuev(self) -> None:
        sonuc = self._ara("Z R A K U E V")
        bulunan = set(sonuc.tam_kelimeler)
        for grup in sonuc.gruplar.values():
            bulunan.update(grup)
        self.assertIn("evrak", bulunan)
        self.assertGreaterEqual(len(bulunan), 3)

    def test_sinop_ve_yer_adlari(self) -> None:
        sonuc = self._ara("S İ N O P")
        self.assertIn("sinop", sonuc.tam_kelimeler)
        self.assertIn("sinop", self.sozluk)
        self.assertIn("ankara", self.sozluk)
        self.assertIn("istanbul", self.sozluk)
        self.assertIn("almanya", self.sozluk)
        self.assertIn("japonya", self.sozluk)
        iller = [
            "adana", "sinop", "istanbul", "izmir", "hakkari", "şanlıurfa",
            "kahramanmaraş", "afyonkarahisar",
        ]
        for il in iller:
            self.assertIn(il, self.sozluk, il)

    def test_japonca_ve_dil_adlari(self) -> None:
        sonuc = self._ara("J A P O N C A")
        self.assertIn("japonca", sonuc.tam_kelimeler)
        for dil in ("japonca", "ingilizce", "almanca", "türkçe", "arapça", "korece"):
            self.assertIn(dil, self.sozluk, dil)


if __name__ == "__main__":
    unittest.main(verbosity=2)
