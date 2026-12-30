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
