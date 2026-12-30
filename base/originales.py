"""Plantillas originales: hilo, galeria y plano. Cada una parte de una idea que ordena toda la página.
El HTML se lee completo sin JavaScript; web/originales.js solo añade el movimiento."""
from html import escape as e

# (clave, campo del título, campo del lugar) de los bloques que son una lista de etapas
ETAPAS = {'experiencia': ('puesto', 'empresa'), 'educacion': ('titulo', 'entidad')}


def cuerpo(s, bloques):
    return {'hilo': hilo, 'galeria': galeria, 'plano': plano}[s.plantilla](s, bloques)


def datos(s):
    x = {k: s.x(s.p.get(k)) for k in ('nombre', 'rol', 'frase', 'resumen', 'lugar', 'disponible')}
    x['sitio'] = ', '.join(v for v in (x['rol'], x['lugar']) if v)
    return x


def parrafo(t, clase):
    return f'<p class="{clase}">{t}</p>' if t else ''


def ia_de(s, p):
    ia = p.get('ia') or {}
    return {k: s.x(ia.get(k)) for k in ('decidi', 'delegue', 'comprobe') if s.t(ia.get(k))}


# --- El hilo: una línea recorre la página, se divide entre la persona y la IA y se une al comprobar

def hilo(s, bloques):
    d, partes, lado = datos(s), '', 0
    for k in bloques:
        if k == 'contacto':
            continue
        items = ''
        if k == 'proyectos':
            for p in s.proyectos:
                lado ^= 1
                ia = ia_de(s, p)
                items += (f'<article class="paso paso--proyecto{" paso--der" if not lado else ""}"><i class="nudo" data-nudo></i><h3>{s.x(p["nombre"])}</h3>'
                          f'{parrafo(s.x(p.get("resumen")), "entradilla")}{s.etiquetas(p)}{s.img(p.get("imagen"), "imagen imagen--ancha")}{s.acciones(p)}</article>')
                if ia:
                    ramas = ''.join(f'<div class="rama rama--{c}"><i class="nudo" data-nudo="{c}"></i><p class="rama-titulo">{e(s.w(k2))}</p><p>{ia[k2]}</p></div>'
                                    for k2, c in (('decidi', 'a'), ('delegue', 'b')) if k2 in ia)
                    junta = f'<div class="junta"><i class="nudo nudo--fuerte" data-nudo></i><p class="rama-titulo">{e(s.w("comprobe"))}</p><p>{ia["comprobe"]}</p></div>' if 'comprobe' in ia else ''
                    items += f'<div class="bifurca">{ramas}{junta}</div>'
        elif k in ETAPAS:
            for x in s.lista(k):
                lado ^= 1
                c = s.cuando(x)
                items += f'<article class="paso{" paso--der" if not lado else ""}"><i class="nudo" data-nudo></i>{parrafo(c, "fecha")}{s.etapa(ETAPAS[k][0], x, ETAPAS[k][1])}</article>'
        elif k == 'servicios':
            for x in s.lista(k):
                lado ^= 1
                v = s.servicio(x)
                items += f'<article class="paso{" paso--der" if not lado else ""}"><i class="nudo" data-nudo></i><h3>{v["nombre"]}</h3>{v["texto"]}{s.recibes(v)}{v["prueba"]}{v["pedir"]}</article>'
        if items:
            partes += f'<section class="tramo" id="{k}"><h2>{e(s.w(k))}</h2>{items}</section>'
        else:
            lado ^= 1
            partes += f'<section class="tramo" id="{k}"><div class="paso paso--ancho{" paso--der" if not lado else ""}"><i class="nudo" data-nudo></i>{bloques[k]}</div></section>'
    fin = f'<section class="tramo tramo--fin" id="contacto"><i class="nudo nudo--fuerte" data-nudo></i>{bloques["contacto"]}</section>' if 'contacto' in bloques else ''
    return (s.barra(bloques, 'index.html') + f'<main id="contenido" class="hilo contenedor"><svg class="hilo-linea" aria-hidden="true"></svg>'
            f'<header class="hilo-inicio">{s.img(s.p.get("foto"), "imagen foto", True)}<h1>{d["nombre"]}<i class="nudo nudo--fuerte" data-nudo></i></h1>'
            f'<div class="pila">{parrafo(d["sitio"], "rol")}{parrafo(d["frase"], "postura")}{parrafo(d["resumen"], "entradilla")}{parrafo(d["disponible"], "disp")}{s.contactar()}</div></header>{partes}{fin}</main>')


# --- La galería: se recorre de lado; cada proyecto es un cartel con color y forma propios

CARTELES = 6
FORMAS = ('circulo', 'barras', 'cuarto', 'rombo', 'arcos', 'escalera')
_F = {
    'circulo': '<circle cx="62" cy="50" r="46"/>',
    'barras': ''.join(f'<rect x="{6 + i * 17}" y="{(i * 23) % 46}" width="9" height="100"/>' for i in range(6)),
    'cuarto': '<path d="M100 0v100H0A100 100 0 0 1 100 0z"/>',
    'rombo': '<path d="M58 -8 116 50 58 108 0 50z"/>',
    'arcos': ''.join(f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="currentColor" stroke-width="9"/>' for r in (22, 44, 66, 88)),
    'escalera': '<path d="M0 100V80h20V60h20V40h20V20h20V0h20v100z"/>',
}


def medida(nombre):
    """Tamaño del título para que llene el cartel sin salirse: la palabra más larga manda en el ancho; las líneas, en el alto."""
    palabras = str(nombre).split() or ['']
    ancho = max(max(map(len, palabras)), 7)
    lineas, uso = 1, 0
    for p in palabras:
        if uso and uso + 1 + len(p) > ancho:
            lineas, uso = lineas + 1, len(p)
        else:
            uso += len(p) + bool(uso)
    return f'--letras:{ancho};--lineas:{lineas}'


def galeria(s, bloques):
    d, c = datos(s), []
    idi = s.otros_idiomas('index.html')
    c.append(('inicio', d['nombre'], f'<section class="cartel cartel--inicio" id="inicio"><div class="cartel-cuerpo"><h1 style="{medida(s.t(s.p["nombre"]))}">{d["nombre"]}</h1>'
              f'<div class="cartel-pie"><div class="pila pila--junta">{parrafo(d["sitio"], "rol")}{parrafo(d["frase"] or d["resumen"], "entradilla")}{parrafo(d["disponible"], "disp")}</div>'
              f'<div class="pila">{s.img(s.p.get("foto"), "imagen foto", True)}{s.contactar()}{f"<p class=enlaces>{idi}</p>" if idi else ""}</div></div></div></section>'))
    for k, v in bloques.items():
        if k == 'proyectos':
            for i, p in enumerate(s.proyectos):
                ia = ia_de(s, p)
                ls = ''.join(f'<div><dt>{e(s.w(z))}</dt><dd>{t}</dd></div>' for z, t in ia.items())
                forma = f'<svg class="forma" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true" fill="currentColor">{_F[FORMAS[i % CARTELES]]}</svg>'
                foto = s.img(p.get('imagen'), 'cartel-foto')
                lado = f'<div class="cartel-lado">{foto}{f"<dl>{ls}</dl>" if ls else ""}</div>' if foto or ls else ''
                c.append((f'cartel-{p["id"]}', s.x(p['nombre']), f'<article class="cartel cartel--obra c{i % CARTELES}" id="cartel-{p["id"]}">{forma}<div class="cartel-cuerpo"><h2 style="{medida(s.t(p["nombre"]))}">{s.x(p["nombre"])}</h2>'
                          f'<div class="cartel-pie"><div class="pila pila--junta"><p class="cartel-que">{s.x(p.get("resumen"))}</p>{s.etiquetas(p)}{s.acciones(p)}</div>{lado}</div></div></article>'))
        else:
            c.append((k, e(s.w(k)), f'<section class="cartel cartel--texto{" seccion--inversa" if k == "contacto" else ""}" id="{k}"><div class="cartel-cuerpo">{v}</div></section>'))
    mapa = ''.join(f'<a href="#{i}"><span>{n}</span></a>' for i, n, _ in c)
    return (f'<nav class="minimapa" aria-label="{e(s.w("principal"))}">{mapa}</nav><main id="contenido" class="galeria"><div class="galeria-fija"><div class="pista">{"".join(h for _, _, h in c)}</div></div></main>')


# --- El plano: cada proyecto se despieza en sus tecnologías y las decisiones van como notas a mano

def despiece(s, p):
    """Una placa por tecnología. Las placas se separan al llegar con el scroll."""
    tec = [str(s.t(x)) for x in p.get('tecnologias') or []][:8] or [str(s.t(p['nombre']))]
    n, w, h, g, paso = len(tec), 116, 58, 13, 62
    alto = 2 * h + g + paso * (n - 1) + 50
    placas = ''
    for i, t in enumerate(tec):  # de abajo arriba: la primera tecnología es la base
        y = 25 + paso * (n - 1 - i)
        cx = 140
        cara = f'M{cx} {y}L{cx + w} {y + h}L{cx} {y + 2 * h}L{cx - w} {y + h}Z'
        canto = f'M{cx - w} {y + h}v{g}L{cx} {y + 2 * h + g}L{cx + w} {y + h + g}v-{g}M{cx} {y + 2 * h}v{g}'
        rayas = ''
        for j in range(1, 6):
            a = j / 6
            if i % 3 != 1:
                rayas += f'M{cx + w * a:.0f} {y + h * a:.0f}l-{w} {h}'
            if i % 3 != 0:
                rayas += f'M{cx - w * a:.0f} {y + h * a:.0f}l{w} {h}'
        corto = t if len(t) <= 20 else t[:19].rstrip() + '…'
        placas += (f'<g class="placa" style="--i:{n - 1 - i};--n:{i}"><path class="cara" d="{cara}{canto}"/><path class="rayas" pathLength="1" d="{rayas}"/><path class="trazo" pathLength="1" d="{cara}"/><path class="trazo" pathLength="1" d="{canto}"/>'
                   f'<path class="guia" d="M{cx + w} {y + h}h34"/><circle cx="{cx + w}" cy="{y + h}" r="3.5"/><text x="{cx + w + 42}" y="{y + h + 6}">{e(corto)}</text></g>')
    return f'<svg class="despiece" viewBox="0 0 510 {alto}" aria-hidden="true" style="--total:{n}">{placas}</svg>'


FLECHA = '<svg viewBox="0 0 70 40" aria-hidden="true"><path d="M66 8C48 34 26 36 6 22M6 22l14-3M6 22l7 13"/></svg>'


def plano(s, bloques):
    d, partes = datos(s), ''
    for k, v in bloques.items():
        if k == 'proyectos':
            lam = ''
            for i, p in enumerate(s.proyectos):
                ia = ia_de(s, p)
                notas = [(e(s.w(z)), t) for z, t in ia.items()] or [(e(s.w(z)), s.x(p[z])) for z in ('papel', 'resultado') if s.t(p.get(z))]
                hn = ''.join(f'<li>{FLECHA}<p><strong>{a}:</strong> {b}</p></li>' for a, b in notas)
                lam += (f'<article class="lamina{" lamina--sin-notas" if not hn else ""}"><div class="lamina-dibujo">{despiece(s, p)}</div><div class="lamina-texto pila pila--junta"><h3>{s.x(p["nombre"])}</h3>'
                        f'{parrafo(s.x(p.get("resumen")), "entradilla")}<div class="oculto">{s.etiquetas(p)}</div>{s.img(p.get("imagen"), "imagen imagen--ancha")}{s.acciones(p)}</div>{f"<ul class=a-mano>{hn}</ul>" if hn else ""}</article>')
            partes += f'<section class="hoja-plano" id="{k}">{s.cabecera(k)}{lam}</section>'
        elif k == 'servicios':
            lam = ''
            for x in s.lista(k):
                z = s.servicio(x)
                hn = ''.join(f'<li>{FLECHA}<p>{i}</p></li>' for i in z['recibes'])
                notas = f'<div><p class="curso">{e(s.w("recibes"))}</p><ul class="a-mano">{hn}</ul></div>' if hn else ''
                lam += (f'<article class="lamina lamina--servicio"><div class="pila pila--junta"><h3>{z["nombre"]}</h3>{z["texto"]}{z["prueba"]}{z["pedir"]}</div>'
                        f'{notas}</article>')
            partes += f'<section class="hoja-plano" id="{k}">{s.cabecera(k)}{lam}</section>'
        else:
            partes += f'<section class="hoja-plano{" hoja-plano--fin" if k == "contacto" else ""}" id="{k}">{v}</section>'
    caj = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in ((e(s.w('rol')), d['rol']), (e(s.w('lugar')), d['lugar']), (e(s.w('ahora')), d['disponible'])) if b)
    n = len(str(s.t(s.p['nombre'])))
    return (s.barra(bloques, 'index.html') + f'<main id="contenido" class="plano contenedor"><header class="portada-plano"><div class="cota" aria-hidden="true"></div><h1 style="--largo:{max(n, 10)}">{d["nombre"]}</h1>'
            f'<div class="portada-datos"><div class="pila">{parrafo(d["frase"], "postura")}{parrafo(d["resumen"], "entradilla")}{s.contactar()}</div><div class="pila">{s.img(s.p.get("foto"), "imagen foto", True)}{f"<dl class=cajetin>{caj}</dl>" if caj else ""}</div></div></header>{partes}</main>')
