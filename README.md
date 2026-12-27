# WOW Türkçe Kelime Bulucu

Words of Wonders için, verilen harflerden üretilebilen Türkçe kelimeleri bulan Python uygulaması.

## Çalıştırma (Windows 11)

```bat
pip install -r requirements.txt
python scripts\sozluk_hazirla.py
python scripts\wow_cevap_topla.py
python scripts\html_sozluk_yaz.py
python main.py
```

veya `baslat.bat` dosyasına çift tıklayın.

Komut satırı:

```bat
python main.py --harfler "N Ö B E T Ç İ"
python main.py --harfler "K A L İ L V İ" --genis
python main.py --harfler "Z R A K U E V" --cekimli
python tests\test_ornekler.py
```

## Sözlük

İki ayrı liste vardır:

- `data/sozluk_wow_oyun.txt`: yayımlanmış WOW ana oyun, Guru ve günlük bulmaca cevapları. Varsayılan kip budur.
- `data/sozluk_wow.txt`: TDK + Kelimelik geniş liste. Diğer kelime oyunları için durur.
- `data/sozluk_cekimli.txt`: çekimli biçimler.

Cevap listesini yenilemek için `python scripts/wow_cevap_topla.py` yeterlidir. Betik kaldığı yerden devam eder. Ham sayfalar `data/kaynak/wow_cevap` içindedir ve git'e alınmaz.

Geniş sözlük kaynakları:

- TDK kelime listesi
- Kelimelik oyun sözlüğü
- TLA geniş Türkçe liste
- TDD Hunspell-tr (çekimli biçimler)
- Türkiye'nin 81 ili ve ülkelerin Türkçe adları
- Türkçe dil adları

Sınırlamalar `data/sozluk_bilgi.txt` ve `data/sozluk_oyun_bilgi.txt` dosyalarındadır. Oyunun reddettiği kelimeleri `data/wow_kara_liste.txt` içine ekleyebilirsiniz.

## HTML sürümü

Python uygulaması duruyor. Tarayıcı sürümü `html/index.html` dosyasındadır.

Yerelde açmak için `html/index.html` dosyasına çift tıklayın veya:

```bat
python -m http.server 8765
```

ardından `http://127.0.0.1:8765/html/` adresine gidin.

GitHub Pages açılırsa canlı adres `https://ceyhunkanat.github.io/kelime/` olur. `https://github.com/ceyhunkanat/kelime` depo sayfasıdır.
