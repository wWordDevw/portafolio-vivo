/* Movimiento de las plantillas originales. Con «reducir movimiento» todo se ve completo y quieto. */
(function () {
  var quieto = matchMedia('(prefers-reduced-motion:reduce)').matches, cl = document.body.classList;
  function cada(f) { var p; function q() { if (!p) p = requestAnimationFrame(function () { p = 0; f(); }); } addEventListener('scroll', q, { passive: true }); return q; }

  if (cl.contains('p-hilo')) (function () {
    var main = document.querySelector('.hilo'), svg = main.querySelector('.hilo-linea'), ns = 'http://www.w3.org/2000/svg', vivos = [], punta;
    function camino(pts) {
      var d = 'M' + pts[0].x + ' ' + pts[0].y;
      for (var i = 0; i < pts.length; i++) {
        var a = pts[i], b = pts[i + 1];
        if (a.fin > a.y) d += 'L' + a.x + ' ' + a.fin;
        if (b) { var m = (a.fin + b.y) / 2; d += 'C' + a.x + ' ' + m + ' ' + b.x + ' ' + m + ' ' + b.x + ' ' + b.y; }
      }
      return d;
    }
    function pon(d, c) { var p = document.createElementNS(ns, 'path'); p.setAttribute('d', d); p.setAttribute('class', c); svg.appendChild(p); return p; }
    function mide() {
      svg.textContent = ''; vivos = [];
      var o = main.getBoundingClientRect(), pts = [], ramas = [], pend = null;
      main.querySelectorAll('[data-nudo]').forEach(function (n) {
        var r = n.getBoundingClientRect(), q = n.parentElement.getBoundingClientRect(), t = n.dataset.nudo, y = r.top - o.top;
        var p = { x: Math.round(r.left - o.left), y: Math.round(y), fin: Math.round(n.closest('.paso,.rama') ? Math.max(y, q.bottom - o.top) : y) };
        if (t === 'b' && pts.length) { pend = { de: pts[pts.length - 1].rama ? pts[pts.length - 2] : pts[pts.length - 1], p: p }; if (!pts[pts.length - 1].rama) { pts.push(p); pend = null; } return; }
        p.rama = t === 'a'; pts.push(p);
        if (pend) { ramas.push([{ x: pend.de.x, y: pend.de.fin, fin: pend.de.fin }, pend.p, { x: p.x, y: p.y, fin: p.y }]); pend = null; }
      });
      if (pend) ramas.push([{ x: pend.de.x, y: pend.de.fin, fin: pend.de.fin }, pend.p]);
      if (pts.length < 2) return;
      pon(camino(pts), 'fondo'); ramas.forEach(function (r) { pon(camino(r), 'fondo'); });
      ramas.forEach(function (r) { vivos.push(pon(camino(r), 'b')); });
      vivos.push(pon(camino(pts), 'a'));
      vivos = vivos.map(function (p) { var L = p.getTotalLength(), t = []; for (var i = 0; i <= 400; i++) t.push(p.getPointAtLength(L * i / 400).y); p.style.strokeDasharray = L + ' ' + (L + 20); return { p: p, L: L, t: t }; });
      punta = document.createElementNS(ns, 'circle'); punta.setAttribute('r', innerWidth < 820 ? 8 : 12); punta.setAttribute('class', 'punta'); if (!quieto) svg.appendChild(punta);
      pinta();
    }
    function pinta() {
      var y = quieto || innerHeight + scrollY >= document.documentElement.scrollHeight - 4 ? 1e9 : innerHeight * .62 - main.getBoundingClientRect().top;
      vivos.forEach(function (v, k) {
        var t = v.t, i = 0, j = 400;
        if (y >= t[400]) i = 400; else if (y <= t[0]) i = 0; else { while (j - i > 1) { var m = (i + j) >> 1; t[m] <= y ? i = m : j = m; } i += (y - t[i]) / Math.max(1, t[i + 1] - t[i]); }
        var l = v.L * Math.min(i, 400) / 400; v.p.style.strokeDashoffset = v.L - l; v.p.style.visibility = l > 0 ? '' : 'hidden';
        if (k === vivos.length - 1) { var q = v.p.getPointAtLength(l); punta.setAttribute('cx', q.x); punta.setAttribute('cy', q.y); }
      });
    }
    mide(); cada(pinta); new ResizeObserver(mide).observe(main); document.fonts.ready.then(mide);
  })();

  if (cl.contains('p-galeria')) (function () {
    var raiz = document.documentElement, main = document.querySelector('.galeria'), pista = main.querySelector('.pista'), car = [].slice.call(pista.children), mapa = [].slice.call(document.querySelectorAll('.minimapa a')), va = false, largo = 0;
    function prepara() {
      va = !quieto && innerWidth >= 900 && innerHeight >= 600; raiz.classList.toggle('va', va); main.style.height = ''; pista.style.transform = '';
      if (va && car.some(function (c) { return c.firstElementChild && c.querySelector('.cartel-cuerpo').scrollHeight > c.clientHeight + 2; })) { va = false; raiz.classList.remove('va'); }
      if (va) { largo = Math.max(0, pista.scrollWidth - innerWidth); main.style.height = largo + innerHeight + 'px'; }
      pinta();
    }
    function pinta() {
      var x = va ? Math.min(largo, Math.max(0, scrollY - main.offsetTop)) : 0, act = 0;
      if (va) pista.style.transform = 'translate3d(' + -x + 'px,0,0)';
      car.forEach(function (c, i) {
        var a = va ? c.offsetLeft - x : c.getBoundingClientRect().top, t = va ? innerWidth : innerHeight;
        if (a <= t * .5) act = i;
        if (va) c.style.setProperty('--p', Math.max(-1, Math.min(1, a / t)).toFixed(3));
      });
      if (va && x >= largo - 2) act = car.length - 1;
      mapa.forEach(function (m, i) { i === act ? m.setAttribute('aria-current', 'true') : m.removeAttribute('aria-current'); });
    }
    function ve(c, suave) { scrollTo({ top: main.offsetTop + Math.min(largo, c.offsetLeft), behavior: suave ? 'smooth' : 'instant' }); }
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest('a[href^="#"]'), c = a && document.getElementById(a.hash.slice(1));
      if (!va || !c || car.indexOf(c) < 0) return;
      ev.preventDefault(); history.replaceState(null, '', a.hash); ve(c, true);
    });
    addEventListener('keydown', function (ev) {
      var d = { ArrowRight: 1, ArrowLeft: -1 }[ev.key]; if (!va || !d || ev.altKey || ev.ctrlKey || ev.metaKey) return;
      ev.preventDefault(); scrollBy({ top: d * innerWidth * .6, behavior: 'smooth' });
    });
    pista.addEventListener('focusin', function (ev) { if (!va) return; var r = ev.target.getBoundingClientRect(); if (r.left < 0 || r.right > innerWidth) ve(ev.target.closest('.cartel'), false); });
    prepara(); cada(pinta); addEventListener('resize', prepara); document.fonts.ready.then(function () {
      prepara(); var h = document.getElementById(location.hash.slice(1)); if (va && h && car.indexOf(h) >= 0) ve(h, false);
    });
  })();

  if (cl.contains('p-plano') && !quieto) (function () {
    document.documentElement.classList.add('mueve');
    var ds = document.querySelectorAll('.despiece'), io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('visto'); io.unobserve(e.target); } }); }, { threshold: .15 });
    ds.forEach(function (d) { io.observe(d); });
    function pinta() { ds.forEach(function (d) { var r = d.getBoundingClientRect(), v = (innerHeight * .95 - r.top) / (innerHeight * .65); d.style.setProperty('--abre', Math.max(0, Math.min(1, v)).toFixed(3)); }); }
    pinta(); cada(pinta); addEventListener('resize', pinta);
  })();
})();
