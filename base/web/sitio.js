/* Menú en móvil y botones de copiar. Sin JavaScript la página se lee igual. */
document.addEventListener('click', function (ev) {
  var a = ev.target.closest('[data-abre]'), c = ev.target.closest('[data-cierra],.menu-completo a'), k = ev.target.closest('[data-copia]');
  if (a) document.getElementById(a.dataset.abre).showModal();
  if (c) c.closest('dialog').close();
  if (k) navigator.clipboard.writeText(document.getElementById(k.dataset.copia).textContent).then(function () {
    var t = k.textContent; if (t === k.dataset.hecho) return;
    k.textContent = k.dataset.hecho; setTimeout(function () { k.textContent = t; }, 1800);
  });
});
if (navigator.clipboard) document.querySelectorAll('[data-copia]').forEach(function (b) { b.hidden = false; });
/* Ficha: luz del cursor y sección actual */
if (document.body.classList.contains('p-ficha')) {
  addEventListener('pointermove', function (ev) { var s = document.body.style; s.setProperty('--mx', ev.clientX + 'px'); s.setProperty('--my', ev.clientY + 'px'); }, { passive: true });
  var enlaces = document.querySelectorAll('.lateral nav a'), marcar = function () {
    var act = null; enlaces.forEach(function (a) { var s = document.getElementById(a.hash.slice(1)); if (s && s.getBoundingClientRect().top < innerHeight * .4) act = a; });
    if (enlaces.length && innerHeight + scrollY >= document.documentElement.scrollHeight - 4 && scrollY > 0) act = enlaces[enlaces.length - 1];
    enlaces.forEach(function (a) { a === act ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); });
  };
  addEventListener('scroll', marcar, { passive: true }); marcar();
}
