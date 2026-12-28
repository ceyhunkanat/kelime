(function () {
  const ANAHTAR = "kelime-tema";
  const kok = document.documentElement;
  const sistem = window.matchMedia("(prefers-color-scheme: light)");

  function oku() {
    try {
      const deger = localStorage.getItem(ANAHTAR);
      return deger === "acik" || deger === "koyu" ? deger : null;
    } catch (err) {
      return null;
    }
  }

  let secim = oku();
  let dugme = null;

  function uygula() {
    const tema = secim || (sistem.matches ? "acik" : "koyu");
    kok.setAttribute("data-tema", tema);
    if (!dugme) return;
    const hedef = tema === "koyu" ? "Açık tema" : "Koyu tema";
    dugme.setAttribute("aria-label", hedef + "ya geç");
    dugme.title = hedef + "ya geç";
  }

  uygula();

  const sistemDegisti = function () {
    if (!secim) uygula();
  };
  if (sistem.addEventListener) sistem.addEventListener("change", sistemDegisti);
  else sistem.addListener(sistemDegisti);

  function bagla() {
    dugme = document.getElementById("temaDugme");
    if (!dugme) return;
    dugme.addEventListener("click", function () {
      secim = kok.getAttribute("data-tema") === "koyu" ? "acik" : "koyu";
      try {
        localStorage.setItem(ANAHTAR, secim);
      } catch (err) {
        // Depolama kapalıysa seçim yalnızca bu oturumda geçerli olur.
      }
      uygula();
    });
    uygula();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bagla);
  else bagla();
})();
