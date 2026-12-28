(function () {
  const ANAHTAR = "kelime-kapi-v2";
  const SIFRE = "2027.";
  const kok = document.documentElement;

  function oku() {
    try {
      return localStorage.getItem(ANAHTAR);
    } catch (err) {
      return null;
    }
  }

  function yaz(deger) {
    try {
      localStorage.setItem(ANAHTAR, deger);
    } catch (err) {
      // Depolama kapalıysa kilit yalnızca bu oturumda açılır.
    }
  }

  function acikMi() {
    return oku() === SIFRE;
  }

  function uygula(acik) {
    if (acik) kok.setAttribute("data-kapi", "acik");
    else kok.removeAttribute("data-kapi");
  }

  uygula(acikMi());

  function bagla() {
    const form = document.getElementById("kapiForm");
    const giris = document.getElementById("kapiSifre");
    const hata = document.getElementById("kapiHata");
    const harfler = document.getElementById("harfler");

    if (acikMi()) {
      uygula(true);
      if (harfler) harfler.focus();
      return;
    }

    uygula(false);
    if (giris) giris.focus();
    if (!form || !giris) return;

    form.addEventListener("submit", function (olay) {
      olay.preventDefault();
      // Mobil klavye kapansın; yanlış şifre uyarısı görünsün.
      giris.blur();
      // Yalnızca baştaki ve sondaki boşluk kırpılır; nokta silinmez.
      if (giris.value.trim() === SIFRE) {
        yaz(SIFRE);
        uygula(true);
        if (hata) hata.hidden = true;
        giris.value = "";
        return;
      }
      if (hata) {
        hata.hidden = false;
        hata.textContent = "Şifre yanlış.";
      }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bagla);
  else bagla();
})();
