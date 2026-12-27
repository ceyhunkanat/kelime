"""Sözlük listelerini HTML tarafının okuyacağı JS dosyalarına yazar."""

from __future__ import annotations

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

from kelime_bulucu.sozluk import KIP_GENIS, KIP_OYUN, sozlugu_yukle  # noqa: E402
from kelime_bulucu.turkce import turkce_sira_anahtari  # noqa: E402

HTML = KOK / "html"


def _yaz(yol: Path, degisken: str, kelimeler: set[str]) -> None:
    sirali = sorted(kelimeler, key=turkce_sira_anahtari)
    yol.write_text(
        f"window.{degisken} = {json.dumps(sirali, ensure_ascii=False)};\n",
        encoding="utf-8",
    )
    print(f"{yol.name}: {len(sirali)} kelime")


def yaz() -> None:
    HTML.mkdir(parents=True, exist_ok=True)
    oyun = sozlugu_yukle(kip=KIP_OYUN)
    genis = sozlugu_yukle(kip=KIP_GENIS)
    _yaz(HTML / "sozluk.js", "SOZLUK", oyun.kelimeler)
    _yaz(HTML / "sozluk_genis.js", "SOZLUK_GENIS", genis.kelimeler)


if __name__ == "__main__":
    yaz()
