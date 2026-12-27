"""wordsofwonders.net Türkçe seviye cevaplarından WOW oyun sözlüğü üretir."""

from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html import unescape
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kelime_bulucu.filtre import kelimeyi_normallestir  # noqa: E402
from kelime_bulucu.turkce import turkce_sira_anahtari  # noqa: E402

DATA = KOK / "data"
ONBELLEK = DATA / "kaynak" / "wow_cevap"
CIKTI = DATA / "sozluk_wow_oyun.txt"
BILGI = DATA / "sozluk_oyun_bilgi.txt"

SITE = "https://wordsofwonders.net"
HARITALAR = (
    f"{SITE}/sitemap-crossword-tr.xml",
    f"{SITE}/sitemap-guru-tr.xml",
)
UA = "KelimeBulucu/1.0 (kisisel WOW sozluk; +https://github.com/ceyhunkanat/kelime)"

WORDS_BLOK = re.compile(
    r'<div\s+class="words"\s*>(.*?)</div>',
    re.IGNORECASE | re.DOTALL,
)
LET_SPAN = re.compile(
    r'<span\s+class="let"\s*>(.*?)</span>',
    re.IGNORECASE | re.DOTALL,
)
LOC = re.compile(r"<loc>\s*(.*?)\s*</loc>", re.IGNORECASE)
BR = re.compile(r"<br\s*/?>", re.IGNORECASE)


class HizSiniri:
    def __init__(self, aralik: float) -> None:
        self.aralik = max(0.0, aralik)
        self._kilit = threading.Lock()
        self._son = 0.0

    def bekle(self) -> None:
        if self.aralik <= 0:
            return
        with self._kilit:
            simdi = time.monotonic()
            kalan = self.aralik - (simdi - self._son)
            if kalan > 0:
                time.sleep(kalan)
            self._son = time.monotonic()


def _istek(url: str, zaman_asimi: int = 30) -> str:
    istek = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "tr,en;q=0.8",
        },
    )
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
        ham = yanit.read()
        kodlama = yanit.headers.get_content_charset() or "utf-8"
    return ham.decode(kodlama, "replace")


def getir(url: str, deneme: int = 6, hiz: HizSiniri | None = None) -> str:
    son_hata: Exception | None = None
    for i in range(deneme):
        if hiz is not None:
            hiz.bekle()
        try:
            return _istek(url)
        except urllib.error.HTTPError as hata:
            son_hata = hata
            if hata.code in {403, 404, 410}:
                raise
            bekle = min(60.0, (2 ** i) * 1.5)
            if hata.code == 429:
                bekle = min(90.0, 8.0 * (i + 1))
            time.sleep(bekle)
        except (urllib.error.URLError, TimeoutError, OSError) as hata:
            son_hata = hata
            time.sleep(min(60.0, (2 ** i) * 1.5))
    raise RuntimeError(f"{url} alınamadı: {son_hata}")


def kelimeleri_ayikla(html: str) -> list[str]:
    """Sayfadaki bütün div.words bloklarından kelimeleri çıkarır."""
    bulunan: list[str] = []
    gorulen: set[str] = set()
    for blok in WORDS_BLOK.findall(html):
        for parca in BR.split(blok):
            harfler = [unescape(h).strip() for h in LET_SPAN.findall(parca)]
            ham = "".join(h for h in harfler if h)
            kelime = kelimeyi_normallestir(ham)
            if not kelime or len(kelime) < 3 or kelime in gorulen:
                continue
            gorulen.add(kelime)
            bulunan.append(kelime)
    return bulunan


def harita_urlleri(xml: str) -> list[str]:
    return [unescape(u.strip()) for u in LOC.findall(xml) if u.strip()]


def seviye_urlleri(urller: list[str]) -> list[str]:
    sonuc: list[str] = []
    gorulen: set[str] = set()
    for url in urller:
        if "/seviye-" in url or "gunluk-cevaplar" in url:
            if url not in gorulen:
                gorulen.add(url)
                sonuc.append(url)
    return sonuc


def _checkpoint_yukle() -> tuple[set[str], set[str], set[str]]:
    tamam_yol = ONBELLEK / "tamamlanan.txt"
    kelime_yol = ONBELLEK / "kelimeler.txt"
    hata_yol = ONBELLEK / "basarisiz.txt"
    tamam = set()
    kelimeler = set()
    basarisiz = set()
    if tamam_yol.exists():
        tamam = {s.strip() for s in tamam_yol.read_text(encoding="utf-8").splitlines() if s.strip()}
    if kelime_yol.exists():
        for satir in kelime_yol.read_text(encoding="utf-8").splitlines():
            kelime = kelimeyi_normallestir(satir)
            if kelime and len(kelime) >= 3:
                kelimeler.add(kelime)
    if hata_yol.exists():
        basarisiz = {s.strip() for s in hata_yol.read_text(encoding="utf-8").splitlines() if s.strip()}
    return tamam, kelimeler, basarisiz


def _ekle(yol: Path, satir: str) -> None:
    with yol.open("a", encoding="utf-8") as dosya:
        dosya.write(satir + "\n")


def sozlugu_yaz(kelimeler: set[str], yol: Path = CIKTI) -> None:
    sirali = sorted(kelimeler, key=turkce_sira_anahtari)
    yol.write_text("\n".join(sirali) + ("\n" if sirali else ""), encoding="utf-8")


def bilgi_yaz(ozet: dict[str, object]) -> None:
    satirlar = [
        "WOW cevap sözlüğü özeti",
        f"Kaynak: {SITE}/tr/",
        f"Taranan adres: {ozet['toplam']}",
        f"Başarılı sayfa: {ozet['basarili']}",
        f"Boş sayfa: {ozet['bos']}",
        f"Başarısız sayfa: {ozet['basarisiz']}",
        f"Benzersiz kelime: {ozet['kelime']}",
        f"Süre: {ozet['sure']} sn",
        "",
        "Bu liste yayımlanmış ana oyun, Guru ve günlük bulmaca cevaplarından üretilir.",
        "Izgarada görünmeyen bonus kelimeler eksik kalabilir.",
        "Ham sayfalar data/kaynak/wow_cevap altında tutulur ve git'e alınmaz.",
    ]
    BILGI.write_text("\n".join(satirlar) + "\n", encoding="utf-8")


def topla(
    *,
    limit: int | None = None,
    isci: int = 4,
    aralik: float = 0.22,
    yeniden: bool = False,
) -> dict[str, object]:
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    if yeniden:
        for ad in ("tamamlanan.txt", "kelimeler.txt", "basarisiz.txt", "durum.json"):
            yol = ONBELLEK / ad
            if yol.exists():
                yol.unlink()

    hiz = HizSiniri(aralik)
    print("Site haritaları okunuyor...")
    tum: list[str] = []
    for harita in HARITALAR:
        xml = getir(harita, hiz=hiz)
        tum.extend(harita_urlleri(xml))
    hedefler = seviye_urlleri(tum)
    if limit is not None:
        hedefler = hedefler[:limit]
    print(f"Hedef sayfa: {len(hedefler)}")

    tamam, kelimeler, _eski_hata = _checkpoint_yukle()
    kalan = [u for u in hedefler if u not in tamam]
    print(f"Tamamlanan: {len(tamam)}  Kalan: {len(kalan)}  Kelime: {len(kelimeler)}")

    kilit = threading.Lock()
    basarili = len(tamam)
    bos = 0
    basarisiz: list[str] = []
    basla = time.time()
    islenen = 0

    def bir_sayfa(url: str) -> tuple[str, list[str] | None, str | None]:
        try:
            html = getir(url, hiz=hiz)
            return url, kelimeleri_ayikla(html), None
        except Exception as hata:  # noqa: BLE001
            return url, None, str(hata)

    with ThreadPoolExecutor(max_workers=max(1, isci)) as havuz:
        gelecekler = [havuz.submit(bir_sayfa, url) for url in kalan]
        for gelecek in as_completed(gelecekler):
            url, sayfa_kelimeleri, hata = gelecek.result()
            with kilit:
                islenen += 1
                if hata is not None or sayfa_kelimeleri is None:
                    basarisiz.append(url)
                    _ekle(ONBELLEK / "basarisiz.txt", url)
                else:
                    if not sayfa_kelimeleri:
                        bos += 1
                    for kelime in sayfa_kelimeleri:
                        if kelime not in kelimeler:
                            kelimeler.add(kelime)
                            _ekle(ONBELLEK / "kelimeler.txt", kelime)
                    tamam.add(url)
                    _ekle(ONBELLEK / "tamamlanan.txt", url)
                    basarili += 1
                if islenen % 50 == 0 or islenen == len(kalan):
                    gecen = time.time() - basla
                    hiz_sayfa = islenen / gecen if gecen else 0
                    print(
                        f"{len(tamam)}/{len(hedefler)}  "
                        f"kelime={len(kelimeler)}  "
                        f"bos={bos}  hata={len(basarisiz)}  "
                        f"{hiz_sayfa:.2f} sayfa/sn",
                        flush=True,
                    )
                    (ONBELLEK / "durum.json").write_text(
                        json.dumps(
                            {
                                "tamam": len(tamam),
                                "hedef": len(hedefler),
                                "kelime": len(kelimeler),
                                "hata": len(basarisiz),
                            },
                            ensure_ascii=False,
                        ),
                        encoding="utf-8",
                    )

    if basarisiz:
        print(f"Başarısız {len(basarisiz)} sayfa yeniden deneniyor...")
        kalan_hata: list[str] = []
        for url in basarisiz:
            try:
                html = getir(url, deneme=8, hiz=HizSiniri(max(aralik, 0.6)))
                sayfa_kelimeleri = kelimeleri_ayikla(html)
                if not sayfa_kelimeleri:
                    bos += 1
                for kelime in sayfa_kelimeleri:
                    if kelime not in kelimeler:
                        kelimeler.add(kelime)
                        _ekle(ONBELLEK / "kelimeler.txt", kelime)
                tamam.add(url)
                _ekle(ONBELLEK / "tamamlanan.txt", url)
                basarili += 1
            except Exception:
                kalan_hata.append(url)
        basarisiz = kalan_hata
        (ONBELLEK / "basarisiz.txt").write_text(
            "\n".join(basarisiz) + ("\n" if basarisiz else ""),
            encoding="utf-8",
        )

    sozlugu_yaz(kelimeler)
    sure = round(time.time() - basla, 1)
    ozet = {
        "toplam": len(hedefler),
        "basarili": len(tamam),
        "bos": bos,
        "basarisiz": len(basarisiz),
        "kelime": len(kelimeler),
        "sure": sure,
    }
    bilgi_yaz(ozet)
    print(
        f"Bitti: {ozet['kelime']} kelime, "
        f"{ozet['basarili']}/{ozet['toplam']} sayfa, "
        f"başarısız {ozet['basarisiz']}, {sure} sn"
    )
    if basarisiz and len(tamam) == 0:
        raise SystemExit("Hiçbir seviye sayfası okunamadı. Erişim engeli olabilir.")
    return ozet


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="WOW cevap sözlüğü toplayıcı")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--isci", type=int, default=4)
    parser.add_argument("--aralik", type=float, default=0.22)
    parser.add_argument("--yeniden", action="store_true")
    args = parser.parse_args()
    topla(limit=args.limit, isci=args.isci, aralik=args.aralik, yeniden=args.yeniden)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
