(function () {
  const ALFABE = "abcçdefgğhıijklmnoöprsştuüvyz";
  const HARFLER = new Set(ALFABE);
  const YABANCI = new Set(["q", "w", "x"]);
  const SIRA = Object.fromEntries([...ALFABE].map((h, i) => [h, i]));

  const KUCUK = {
    A: "a", B: "b", C: "c", Ç: "ç", D: "d", E: "e", F: "f", G: "g", Ğ: "ğ",
    H: "h", I: "ı", İ: "i", J: "j", K: "k", L: "l", M: "m", N: "n", O: "o",
    Ö: "ö", P: "p", R: "r", S: "s", Ş: "ş", T: "t", U: "u", Ü: "ü", V: "v",
    Y: "y", Z: "z", Â: "a", Î: "i", Û: "u", â: "a", î: "i", û: "u",
  };
  const BUYUK = {
    a: "A", b: "B", c: "C", ç: "Ç", d: "D", e: "E", f: "F", g: "G", ğ: "Ğ",
    h: "H", ı: "I", i: "İ", j: "J", k: "K", l: "L", m: "M", n: "N", o: "O",
    ö: "Ö", p: "P", r: "R", s: "S", ş: "Ş", t: "T", u: "U", ü: "Ü", v: "V",
    y: "Y", z: "Z",
  };

  const form = document.getElementById("form");
  const harfGiris = document.getElementById("harfler");
  const minGiris = document.getElementById("minUzunluk");
  const kipGiris = document.getElementById("sozlukKip");
  const durum = document.getElementById("durum");
  const hata = document.getElementById("hata");
  const tamAlan = document.getElementById("tamKelimeler");
  const digerAlan = document.getElementById("digerKelimeler");

  function turkceKucult(metin) {
    return [...metin].map((k) => KUCUK[k] || k).join("").replaceAll("i̇", "i");
  }

  function turkceBuyult(metin) {
    return [...turkceKucult(metin)].map((k) => BUYUK[k] || k).join("");
  }

  function siraAnahtari(a, b) {
    const n = Math.max(a.length, b.length);
    for (let i = 0; i < n; i += 1) {
      const fark = (SIRA[a[i]] ?? 99) - (SIRA[b[i]] ?? 99);
      if (fark) return fark;
    }
    return a.length - b.length;
  }

  function sayac(metin) {
    const c = Object.create(null);
    for (const harf of metin) c[harf] = (c[harf] || 0) + 1;
    return c;
  }

  function uyuyorMu(kelime, mevcut) {
    const gerekli = sayac(kelime);
    return Object.keys(gerekli).every((harf) => (mevcut[harf] || 0) >= gerekli[harf]);
  }

  function girisiDogrula(ham, minUzunluk) {
    if (!ham || !ham.trim()) throw new Error("Lütfen en az 3 harf girin.");
    const uzunluk = Number(minUzunluk);
    if (!Number.isInteger(uzunluk) || uzunluk < 3) {
      throw new Error("Minimum kelime uzunluğu en az 3 olmalıdır.");
    }

    const kucuk = turkceKucult(ham.trim());
    const gecersiz = [...new Set([...kucuk].filter((k) => (
      !/\s/.test(k) && !",;|-/".includes(k) && !HARFLER.has(k)
    )))];
    const yabanci = gecersiz.filter((k) => YABANCI.has(k));
    if (yabanci.length) {
      throw new Error("Türkçe alfabede olmayan harfler var: " + yabanci.join(", "));
    }
    if (gecersiz.length) {
      throw new Error("Geçersiz karakterler var: " + gecersiz.join(" "));
    }

    const harfler = [...kucuk].filter((k) => HARFLER.has(k)).join("");
    if (harfler.length < 3) throw new Error("En az 3 geçerli Türkçe harf girin.");
    if (uzunluk > harfler.length) {
      throw new Error("Minimum uzunluk, girilen harf sayısından büyük olamaz.");
    }
    return { harfler, uzunluk };
  }

  function indeksle(kelimeler) {
    const grup = {};
    for (const kelime of kelimeler) {
      const n = kelime.length;
      if (!grup[n]) grup[n] = [];
      grup[n].push(kelime);
    }
    return grup;
  }

  function kelimeleriBul(harfler, sozluk, minUzunluk) {
    const mevcut = sayac(harfler);
    const izinli = new Set(harfler);
    const tam = [];
    const gruplar = {};
    const gorulen = new Set();

    for (let uzunluk = minUzunluk; uzunluk <= harfler.length; uzunluk += 1) {
      for (const kelime of sozluk[uzunluk] || []) {
        if (gorulen.has(kelime)) continue;
        if (![...kelime].every((h) => izinli.has(h))) continue;
        if (!uyuyorMu(kelime, mevcut)) continue;
        gorulen.add(kelime);
        if (uzunluk === harfler.length) tam.push(kelime);
        else {
          if (!gruplar[uzunluk]) gruplar[uzunluk] = [];
          gruplar[uzunluk].push(kelime);
        }
      }
    }

    tam.sort(siraAnahtari);
    const sirali = {};
    Object.keys(gruplar)
      .map(Number)
      .sort((a, b) => b - a)
      .forEach((uzunluk) => {
        sirali[uzunluk] = gruplar[uzunluk].slice().sort(siraAnahtari);
      });
    return { tam, gruplar: sirali };
  }

  function goster(sonuc) {
    tamAlan.textContent = sonuc.tam.length
      ? sonuc.tam.map(turkceBuyult).join("   ")
      : "Bu harflerin tümünü kullanan kelime bulunamadı.";

    const uzunluklar = Object.keys(sonuc.gruplar).sort((a, b) => Number(b) - Number(a));
    if (!uzunluklar.length) {
      digerAlan.textContent = "Minimum uzunluğa uyan başka kelime bulunamadı.";
      return;
    }

    digerAlan.innerHTML = "";
    for (const uzunluk of uzunluklar) {
      const kelimeler = sonuc.gruplar[uzunluk];
      const baslik = document.createElement("h3");
      baslik.textContent = uzunluk + " harfli (" + kelimeler.length + ")";
      const satir = document.createElement("div");
      satir.textContent = kelimeler.map(turkceBuyult).join("   ");
      digerAlan.append(baslik, satir);
    }
  }

  const oyunListe = Array.isArray(window.SOZLUK) ? window.SOZLUK : [];
  const genisListe = Array.isArray(window.SOZLUK_GENIS) ? window.SOZLUK_GENIS : [];
  const indeksler = {
    oyun: indeksle(oyunListe),
    genis: indeksle(genisListe),
  };

  function aktifListe() {
    return kipGiris && kipGiris.value === "genis" ? genisListe : oyunListe;
  }

  function aktifSozluk() {
    return kipGiris && kipGiris.value === "genis" ? indeksler.genis : indeksler.oyun;
  }

  function kipAdi() {
    return kipGiris && kipGiris.value === "genis" ? "geniş sözlük" : "WOW cevapları";
  }

  function durumuYaz() {
    const liste = aktifListe();
    durum.textContent = liste.length
      ? "Sözlük hazır: " + liste.length + " kelime (" + kipAdi() + ")"
      : "Sözlük yüklenemedi.";
  }

  durumuYaz();
  if (kipGiris) kipGiris.addEventListener("change", durumuYaz);

  form.addEventListener("submit", function (olay) {
    olay.preventDefault();
    hata.hidden = true;
    try {
      const { harfler, uzunluk } = girisiDogrula(harfGiris.value, minGiris.value);
      const liste = aktifListe();
      const sonuc = kelimeleriBul(harfler, aktifSozluk(), uzunluk);
      const toplam = sonuc.tam.length + Object.values(sonuc.gruplar).reduce((a, b) => a + b.length, 0);
      goster(sonuc);
      durum.textContent = turkceBuyult(harfler) + "  •  " + toplam + " kelime  •  " + kipAdi() + " " + liste.length;
    } catch (err) {
      hata.hidden = false;
      hata.textContent = err.message;
    }
  });

  if (document.documentElement.getAttribute("data-kapi") === "acik") harfGiris.focus();
})();
