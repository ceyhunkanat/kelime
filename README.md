# WOW Türkçe Kelime Bulucu

Words of Wonders için, verilen harflerden üretilebilen Türkçe kelimeleri bulan Python uygulaması.

## Çalıştırma (Windows 11)

```bat
pip install -r requirements.txt
python scripts\sozluk_hazirla.py
python main.py
```

veya `baslat.bat` dosyasına çift tıklayın.

Komut satırı:

```bat
python main.py --harfler "K A L İ L V İ"
python main.py --harfler "Z R A K U E V" --cekimli
python tests\test_ornekler.py
```

## Sözlük

Kaynaklar `data/kaynak` içine indirilir, işlenmiş listeler `data/sozluk_wow.txt` ve `data/sozluk_cekimli.txt` olur.

- TDK kelime listesi
- Kelimelik oyun sözlüğü
- TLA geniş Türkçe liste
- TDD Hunspell-tr (çekimli biçimler)
- Türkiye'nin 81 ili ve ülkelerin Türkçe adları
- Türkçe dil adları

Varsayılan kip WOW için TDK + Kelimelik yalın maddelerini kullanır. Hunspell kesik kökleri bu listeye alınmaz. Çekimli kip çoğul, hâl ekleri ve TLA türevlerini de tarar.

Sınırlamalar `data/sozluk_bilgi.txt` dosyasındadır. Oyunun reddettiği kelimeleri `data/wow_kara_liste.txt` içine ekleyebilirsiniz.

## HTML sürümü

Python uygulaması duruyor. Tarayıcı sürümü `html/index.html` dosyasındadır.

Yerelde açmak için `html/index.html` dosyasına çift tıklayın veya:

```bat
python -m http.server 8765
```

ardından `http://127.0.0.1:8765/html/` adresine gidin.

GitHub Pages açılırsa canlı adres `https://ceyhunkanat.github.io/kelime/` olur. `https://github.com/ceyhunkanat/kelime` depo sayfasıdır.
