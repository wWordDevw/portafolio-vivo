#!/usr/bin/env python3
"""Convierte contenido.json en un sitio estático dentro de docs/. No necesita instalar nada.
  python3 construir.py          genera el sitio
  python3 construir.py imagen   crea img/compartir.png (usa Chrome o Chromium) y genera el sitio"""
import html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote, urlsplit

PLANTILLAS = {
    'ficha': ['experiencia', 'proyectos', 'servicios', 'ia', 'skills', 'habilidades', 'educacion', 'cursos', 'idiomas', 'notas'],
    'servicios': ['servicios', 'proyectos', 'ia', 'experiencia', 'skills', 'habilidades', 'cursos', 'educacion', 'idiomas', 'notas', 'contacto'],
    'casos': ['proyectos', 'servicios', 'ia', 'skills', 'experiencia', 'habilidades', 'cursos', 'educacion', 'idiomas', 'notas', 'contacto'],
    'taller': ['skills', 'proyectos', 'servicios', 'ia', 'experiencia', 'habilidades', 'cursos', 'educacion', 'idiomas', 'notas', 'contacto'],
    'una-hoja': ['proyectos', 'servicios', 'ia', 'skills', 'experiencia', 'habilidades', 'educacion', 'cursos', 'idiomas', 'notas'],
    'hilo': ['proyectos', 'ia', 'skills', 'servicios', 'experiencia', 'habilidades', 'educacion', 'cursos', 'idiomas', 'notas', 'contacto'],
    'galeria': ['proyectos', 'ia', 'skills', 'servicios', 'experiencia', 'habilidades', 'educacion', 'cursos', 'idiomas', 'notas', 'contacto'],
    'plano': ['proyectos', 'ia', 'skills', 'servicios', 'experiencia', 'habilidades', 'educacion', 'cursos', 'idiomas', 'notas', 'contacto'],
}
ORIGINALES = ('hilo', 'galeria', 'plano')
# Todo es opcional. 'ia-proyectos' son las líneas decidí, delegué y comprobé de cada proyecto
BLOQUES = ['proyectos', 'ia-proyectos', 'ia', 'experiencia', 'habilidades', 'educacion', 'cursos', 'idiomas', 'skills', 'servicios', 'notas', 'contacto']
CON_OSCURO = {'minimalismo', 'editorial', 'suizo', 'organico'}
PALABRAS = {
    'es': dict(experiencia='Experiencia', proyectos='Proyectos', ia='Cómo trabajo con IA', skills='Skills y herramientas', cursos='Cursos', notas='Escritos', habilidades='Habilidades', educacion='Educación', idiomas='Idiomas', lugar='Lugar', rol='Rol', ahora='Ahora',
               servicios='En qué puedo ayudarte', contacto='Contacto', nav_ia='IA', nav_skills='Skills', nav_servicios='Servicios', decidi='Decidí', delegue='Delegué en la IA', comprobe='Comprobé',
               problema='El problema', papel='Mi papel', resultado='El resultado', escribir='Escríbeme', cv='Ver mi CV', ver='Ver el proyecto', leer='Leer cómo lo hice', detalles='Más detalles', copiar='Copiar', copiado='Copiado',
               uso='Lo usé en', volver='Todos los proyectos', saltar='Ir al contenido', menu='Menú', cerrar='Cerrar', principal='Principal', actual='Actualidad', pide='Pídelo así', codigo='Ver el código',
               hablemos='¿Trabajamos juntos?', no_esta='Esta página no existe', inicio='Ir al inicio', instalar='Instalar', idioma='Idioma', con_ia='Qué hice yo y qué hizo la IA', hecho='Hecho con', foto='Foto de', para='Para', recibes='Qué recibes', ya_lo_hice='Ya lo hice en', preguntar='Preguntar por esto'),
    'en': dict(experiencia='Experience', proyectos='Projects', ia='How I work with AI', skills='Skills and tools', cursos='Courses', notas='Writing', habilidades='Skill set', educacion='Education', idiomas='Languages', lugar='Place', rol='Role', ahora='Now',
               servicios='How I can help', contacto='Contact', nav_ia='AI', nav_skills='Skills', nav_servicios='Services', decidi='I decided', delegue='I delegated to AI', comprobe='I checked',
               problema='The problem', papel='My role', resultado='The result', escribir='Email me', cv='See my résumé', ver='View the project', leer='Read how I built it', detalles='More details', copiar='Copy', copiado='Copied',
               uso='I used it in', volver='All projects', saltar='Skip to content', menu='Menu', cerrar='Close', principal='Main', actual='Present', pide='Ask for it like this', codigo='View the code',
               hablemos='Shall we work together?', no_esta='This page does not exist', inicio='Go home', instalar='Install', idioma='Language', con_ia='What I did and what AI did', hecho='Built with', foto='Photo of', para='For', recibes='What you get', ya_lo_hice='I did it in', preguntar='Ask about this'),
}


class ErrorDeContenido(Exception):
    """Un dato de contenido.json impide generar el sitio. El mensaje dice cuál y cómo arreglarlo."""


def e(x):
    return html.escape(str(x), quote=True)


def enlace(u):
    """Solo http(s), correo, teléfono o una ruta relativa dentro del sitio."""
    u = str(u).strip()
    if re.match(r'(https?://[^\s]+|mailto:[^\s]+|tel:[+\d\s-]+)$', u, re.I) or re.match(r'(?!//)(?!.*\.\.)[\w#][\w./#%-]*$', u):
        return u
    raise ErrorDeContenido(f'Enlace no válido: {u!r}. Usa https://, mailto: o una ruta como img/foto.jpg')


class Sitio:
    def __init__(self, raiz):
        self.raiz = Path(raiz).resolve()
        try:
            self.d = json.loads((self.raiz / 'contenido.json').read_text(encoding='utf-8'))
        except json.JSONDecodeError as x:
            raise ErrorDeContenido(f'contenido.json tiene un error de escritura en la línea {x.lineno}: {x.msg}')
        s = self.s = self.d.get('sitio', {})
        self.p = self.d.get('persona', {})
        if not self.p.get('nombre'):
            raise ErrorDeContenido('Falta persona.nombre en contenido.json')
        self.plantilla, self.estilo = s.get('plantilla', 'ficha'), s.get('estilo', 'minimalismo')
        if self.plantilla not in PLANTILLAS:
            raise ErrorDeContenido(f'No existe la plantilla {self.plantilla!r}. Hay: {", ".join(PLANTILLAS)}')
        if not re.fullmatch(r'[\w-]+', self.estilo) or not (self.raiz / 'web/estilos' / f'{self.estilo}.css').is_file():
            raise ErrorDeContenido(f'No existe web/estilos/{self.estilo}.css')
        self.idiomas = s.get('idiomas') or ['es']
        if [i for i in self.idiomas if i not in PALABRAS]:
            raise ErrorDeContenido('Idiomas disponibles: ' + ', '.join(PALABRAS))
        self.url = enlace(s['url']).rstrip('/') if s.get('url') else ''
        self.avisos = [] if self.url else ['Falta sitio.url: sin ella no hay enlace canónico, sitemap ni imagen al compartir.']
        self.proyectos = self.d.get('proyectos') or []
        ids = [x.get('id', '') for x in self.proyectos]
        for i in ids:
            if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', i):
                raise ErrorDeContenido(f'Cada proyecto necesita un id en minúsculas y con guiones, como "mi-proyecto". Está: {i!r}')
            if ids.count(i) > 1:
                raise ErrorDeContenido(f'Hay dos proyectos con el id {i!r}')
        for c in self.d.get('cursos') or []:
            if c.get('proyecto') and c['proyecto'] not in ids:
                raise ErrorDeContenido(f'El curso {self.t(c.get("nombre", ""), self.idiomas[0])!r} apunta al proyecto {c["proyecto"]!r}, que no existe')
        for c in self.d.get('servicios') or []:
            if c.get('proyecto') and c['proyecto'] not in ids:
                raise ErrorDeContenido(f'El servicio {self.t(c.get("nombre", ""), self.idiomas[0])!r} apunta al proyecto {c["proyecto"]!r}, que no existe')
        # sitio.bloques elige qué se enseña y en qué orden. Lo demás sigue en contenido.json, pero no llega a ninguna página
        elegidos = s.get('bloques')
        self.orden = [k for k in PLANTILLAS[self.plantilla] if k != 'servicios' or self.d.get('servicios')]
        if elegidos is not None:
            raros = [k for k in elegidos if k not in BLOQUES]
            if raros:
                raise ErrorDeContenido(f'No existe el bloque {raros[0]!r}. Hay: {", ".join(BLOQUES)}')
            for k in BLOQUES:
                if k in elegidos:
                    continue
                if k == 'contacto':
                    self.p = {c: v for c, v in self.p.items() if c not in ('correo', 'enlaces', 'cv')}
                elif k == 'ia-proyectos':
                    self.d['proyectos'] = [{c: v for c, v in x.items() if c != 'ia'} for x in self.d.get('proyectos') or []]
                else:
                    self.d[k] = None
            self.proyectos = self.d.get('proyectos') or []
            con_contacto = 'contacto' in PLANTILLAS[self.plantilla]
            self.orden = [k for k in dict.fromkeys(elegidos) if k != 'ia-proyectos' and (k != 'contacto' or con_contacto)]
        self.compartir = (self.raiz / 'img/compartir.png').is_file()
        self.salida, self.usadas = {}, set()

    # Utilidades de texto
    def t(self, v, l=None):
        l = l or self.l
        if isinstance(v, dict):
            if not v.get(l):
                otro = next((x for x in v.values() if x), '')
                if otro and f'Falta la traducción a {l}: {str(otro)[:50]!r}' not in self.avisos:
                    self.avisos.append(f'Falta la traducción a {l}: {str(otro)[:50]!r}')
                return otro
            return v[l]
        return '' if v is None else v

    def x(self, v):
        return e(self.t(v))

    def w(self, k):
        return PALABRAS[self.l][k]

    def lista(self, k):
        return self.d.get(k) or []

    def href(self, u):
        u = enlace(u)
        self.usadas.add(u.split('#')[0])
        return e(u if re.match(r'(https?:|mailto:|tel:|#)', u, re.I) else self.r + u)

    def boton(self, u, texto, clase=''):
        return f'<a class="boton {clase}" href="{self.href(u)}">{e(texto)}</a>'

    def img(self, i, clase='imagen', pronto=False):
        if not i or not i.get('src'):
            return ''
        src = enlace(i['src'])
        if not src.startswith('http') and not (self.raiz / src).is_file():
            raise ErrorDeContenido(f'No encuentro la imagen {src}')
        if not self.t(i.get('alt')):
            raise ErrorDeContenido(f'La imagen {src} necesita "alt": di qué se ve en ella')
        carga = 'fetchpriority="high"' if pronto else 'loading="lazy"'
        return f'<div class="{clase}"><img src="{self.href(src)}" alt="{self.x(i["alt"])}" {carga}></div>'

    def tiene_pagina(self, p):
        return bool(p.get('problema') or p.get('papel') or p.get('resultado') or p.get('ia'))

    def cuenta_como(self, p):
        ia = p.get('ia') or {}
        return bool(self.t(p.get('papel')) or any(self.t(ia.get(k)) for k in ('decidi', 'comprobe')))

    # Bloques
    def cabecera(self, k, texto=''):
        return f'<div class="cabecera-seccion"><h2>{e(self.w(k))}</h2>{f"<p class=texto-2>{texto}</p>" if texto else ""}</div>'

    def decisiones(self, ia):
        filas = ''.join(f'<div><dt>{e(self.w(k))}</dt><dd>{self.x(ia[k])}</dd></div>' for k in ('decidi', 'delegue', 'comprobe') if ia and self.t(ia.get(k)))
        return f'<dl class="decisiones">{filas}</dl>' if filas else ''

    def etiquetas(self, p):
        x = ''.join(f'<li>{self.x(i)}</li>' for i in p.get('tecnologias') or [])
        return f'<ul class="tecnologias" aria-label="{e(self.w("hecho"))}">{x}</ul>' if x else ''

    def acciones(self, p, detalle=True):
        nombre = self.x(p['nombre'])
        a = [f'<a href="{self.r}{self.base}proyectos/{p["id"]}.html">{e(self.w("leer" if self.cuenta_como(p) else "detalles"))}<span class="oculto">: {nombre}</span></a>'] if detalle and self.tiene_pagina(p) else []
        a += [f'<a href="{self.href(u["url"])}">{self.x(u["nombre"])}<span class="oculto">: {nombre}</span></a>' for u in p.get('enlaces') or []]
        return f'<p class="enlaces">{"".join(a)}</p>' if a else ''

    def b_proyectos(self):
        if not self.proyectos:
            return ''
        if self.plantilla == 'casos':
            c = ''.join(f'<article class="caso"><div class="pila pila--junta"><h3>{self.x(p["nombre"])}</h3><p class="texto-2">{self.x(p.get("resumen"))}</p>{self.etiquetas(p)}{self.acciones(p)}</div>'
                        f'<div class="pila">{self.img(p.get("imagen"), "imagen imagen--ancha")}{self.decisiones(p.get("ia"))}</div></article>' for p in self.proyectos)
            return self.cabecera('proyectos') + c
        if self.plantilla in ('ficha', 'una-hoja'):
            c = ''.join(f'<article class="renglon"><h3>{self.x(p["nombre"])}</h3><p>{self.x(p.get("resumen"))}</p>{self.etiquetas(p) if self.plantilla == "ficha" else ""}{self.acciones(p)}</article>' for p in self.proyectos)
            return self.cabecera('proyectos') + f'<div class="renglones">{c}</div>'
        c = ''.join(f'<article class="tarjeta">{self.img(p.get("imagen"), "imagen imagen--ancha")}<h3>{self.x(p["nombre"])}</h3><p class="texto-2">{self.x(p.get("resumen"))}</p>{self.etiquetas(p)}{self.acciones(p)}</article>' for p in self.proyectos)
        return self.cabecera('proyectos') + f'<div class="rejilla rejilla--ancha">{c}</div>'

    def b_ia(self):
        ia = self.d.get('ia') or {}
        postura = '' if self.plantilla == 'casos' else self.t(ia.get('postura'))
        f = ''.join(f'<li><h3>{self.x(i["titulo"])}</h3><p class="texto-2">{self.x(i.get("texto"))}</p></li>' for i in ia.get('flujo') or [])
        if not postura and not f:
            return ''
        return self.cabecera('ia') + (f'<p class="postura">{e(postura)}</p>' if postura else '') + (f'<ul class="flujo">{f}</ul>' if f else '')

    def b_skills(self):
        c = ''
        for i, k in enumerate(self.lista('skills')):
            ins = k.get('instalar')
            cod = f'<div class="comando"><code id="i-{self.l}-{i}">{e(ins)}</code><button class="boton" type="button" data-copia="i-{self.l}-{i}" data-hecho="{e(self.w("copiado"))}" hidden>{e(self.w("copiar"))}</button></div>' if ins else ''
            pide = f'<p class="texto-2">{e(self.w("pide"))}: <q>{self.x(k["pide"])}</q></p>' if self.t(k.get('pide')) else ''
            u = f'<p class="enlaces"><a href="{self.href(k["enlace"])}">{e(self.w("codigo"))}<span class="oculto">: {self.x(k["nombre"])}</span></a></p>' if k.get('enlace') else ''
            c += f'<article class="tarjeta"><h3>{self.x(k["nombre"])}</h3><p>{self.x(k.get("que_hace"))}</p>{cod}{pide}{u}</article>'
        return self.cabecera('skills') + f'<div class="rejilla rejilla--ancha">{c}</div>' if c else ''

    def cuando(self, k):
        d, h = self.x(k.get('desde')), self.x(k.get('hasta'))
        if not d or d == h:
            return d or h
        return f'{d}{" a " if self.l == "es" else " to "}{h or e(self.w("actual"))}'

    def puntos(self, k):
        x = ''.join(f'<li>{self.x(i)}</li>' for i in k.get('puntos') or [])
        return f'<ul class="puntos">{x}</ul>' if x else ''

    def etapa(self, titulo, k, donde):
        t = f'<p class="texto-2">{self.x(k["texto"])}</p>' if self.t(k.get('texto')) else ''
        return f'<h3>{self.x(k[titulo])}{", " + self.x(k[donde]) if self.t(k.get(donde)) else ""}</h3>{t}{self.puntos(k)}'

    def tiempo(self, clave, titulo, donde):
        c = ''.join(f'<li><p class="cuando">{self.cuando(k)}</p><div>{self.etapa(titulo, k, donde)}</div></li>' for k in self.lista(clave))
        return self.cabecera(clave) + f'<ol class="tiempo">{c}</ol>' if c else ''

    def b_experiencia(self):
        return self.tiempo('experiencia', 'puesto', 'empresa')

    def b_educacion(self):
        return self.tiempo('educacion', 'titulo', 'entidad')

    def b_habilidades(self):
        c = ''.join(f'<div><dt>{self.x(k.get("grupo"))}</dt><dd>{", ".join(self.x(i) for i in k.get("lista") or [])}</dd></div>' for k in self.lista('habilidades'))
        return self.cabecera('habilidades') + f'<div class="consulta"><dl class="decisiones">{c}</dl></div>' if c else ''

    def b_idiomas(self):
        c = ''.join(f'<li><p class="curso">{self.x(k["idioma"])}</p><p class="texto-2">{self.x(k.get("nivel"))}</p></li>' for k in self.lista('idiomas'))
        return self.cabecera('idiomas') + f'<ul class="cursos">{c}</ul>' if c else ''

    def b_cursos(self):
        c = ''
        for k in self.lista('cursos'):
            n = self.x(k['nombre'])
            n = f'<a href="{self.href(k["enlace"])}">{n}</a>' if k.get('enlace') else n
            p = next((x for x in self.proyectos if x['id'] == k.get('proyecto')), None)
            uso = ''
            if p:
                q = self.x(p['nombre'])
                uso = f'<p>{e(self.w("uso"))} ' + (f'<a href="{self.r}{self.base}proyectos/{p["id"]}.html">{q}</a>' if self.tiene_pagina(p) else q) + '</p>'
            c += f'<li><p class="curso">{n}</p><p class="texto-2">{", ".join(z for z in (self.x(k.get("entidad")), self.x(k.get("fecha"))) if z)}</p>{uso}</li>'
        return self.cabecera('cursos') + f'<ul class="cursos">{c}</ul>' if c else ''

    # Servicios: qué hace, para quién, qué recibe y dónde se hizo ya. Solo el nombre es obligatorio
    def servicio(self, k):
        """Las piezas de un servicio, para que cada plantilla las coloque a su manera."""
        t = f'<p>{self.x(k["texto"])}</p>' if self.t(k.get('texto')) else ''
        t += f'<p class="texto-2"><strong>{e(self.w("para"))}:</strong> {self.x(k["para"])}</p>' if self.t(k.get('para')) else ''
        p, prueba = next((x for x in self.proyectos if x['id'] == k.get('proyecto')), None), self.x(k.get('prueba'))
        if p:
            q = self.x(p['nombre'])
            q = f'<a href="{self.r}{self.base}proyectos/{p["id"]}.html">{q}</a>' if self.tiene_pagina(p) else q
            prueba += f'{" " if prueba else ""}{e(self.w("ya_lo_hice"))} {q}.'
        nombre = self.t(k['nombre'])
        pedir = f'<p class="enlaces"><a href="{self.href("mailto:" + self.p["correo"] + "?subject=" + quote(str(nombre)))}">{e(self.w("preguntar"))}<span class="oculto">: {e(nombre)}</span></a></p>' if self.p.get('correo') else ''
        return dict(nombre=self.x(k['nombre']), texto=t, recibes=[self.x(i) for i in k.get('recibes') or [] if self.t(i)], prueba=f'<p class="prueba">{prueba}</p>' if prueba else '', pedir=pedir)

    def recibes(self, v):
        return f'<div class="recibes"><p class="curso">{e(self.w("recibes"))}</p><ul class="puntos">{"".join(f"<li>{i}</li>" for i in v["recibes"])}</ul></div>' if v['recibes'] else ''

    def b_servicios(self):
        c = ''
        for k in self.lista('servicios'):
            v = self.servicio(k)
            lado = self.recibes(v) + v['prueba']
            c += f'<li class="servicio{"" if lado else " servicio--breve"}"><div class="pila pila--junta"><h3>{v["nombre"]}</h3>{v["texto"]}{v["pedir"]}</div>{f"<div class=servicio-lado>{lado}</div>" if lado else ""}</li>'
        return self.cabecera('servicios') + f'<ul class="servicios">{c}</ul>' if c else ''

    def b_notas(self):
        c = ''.join(f'<li><p class="curso"><a href="{self.href(k["enlace"])}">{self.x(k["titulo"])}</a></p><p class="texto-2">{self.x(k.get("fecha"))}</p></li>' for k in self.lista('notas'))
        return self.cabecera('notas') + f'<ul class="cursos">{c}</ul>' if c else ''

    def redes(self):
        x = ''.join(f'<a href="{self.href(u["url"])}" rel="me">{self.x(u["nombre"])}</a>' for u in self.p.get('enlaces') or [])
        return f'<p class="enlaces">{x}</p>' if x else ''

    def contactar(self):
        b = self.boton('mailto:' + self.p['correo'], self.w('escribir'), 'boton--principal') if self.p.get('correo') else ''
        b += self.boton(self.p['cv'], self.w('cv')) if self.p.get('cv') else ''
        return f'<div class="fila">{b}</div>' if b else ''

    def b_contacto(self):
        c = self.contactar() + self.redes()
        return f'<div class="pila"><h2>{e(self.w("hablemos"))}</h2><p class="entradilla">{self.x(self.p.get("disponible"))}</p>{c}</div>' if c else ''

    # Páginas
    def nav(self, bloques):
        corto = {'ia': 'nav_ia', 'skills': 'nav_skills', 'servicios': 'nav_servicios'}
        return ''.join(f'<a href="{self.r}{self.base}index.html#{k}">{e(self.w(corto.get(k, k)))}</a>' for k in bloques if k not in ('cursos', 'notas', 'educacion', 'idiomas'))

    def otros_idiomas(self, ruta):
        return ''.join(f'<a href="{self.r}{self.prefijo(l)}{ruta}" lang="{l}" hreflang="{l}">{dict(es="Español", en="English")[l]}</a>' for l in self.idiomas if l != self.l)

    def prefijo(self, l):
        return '' if l == self.idiomas[0] else l + '/'

    def barra(self, bloques, ruta):
        n, i = self.nav(bloques), self.otros_idiomas(ruta)
        nombre = self.x(self.p['nombre'])
        if not n and not i:
            return ''
        return (f'<header class="barra"><div class="contenedor"><a class="marca" href="{self.r}{self.base}index.html">{nombre}</a><nav aria-label="{e(self.w("principal"))}">{n}{i}</nav>'
                f'<button class="boton solo-movil" type="button" data-abre="menu" aria-haspopup="dialog">{e(self.w("menu"))}</button></div></header>'
                f'<dialog class="menu-completo" id="menu" aria-label="{e(self.w("menu"))}"><div class="contenedor"><div class="entre"><span class="marca">{nombre}</span><button class="boton" type="button" data-cierra>{e(self.w("cerrar"))}</button></div><nav>{n}{i}</nav></div></dialog>')

    def direccion(self, l, ruta):
        return f'{self.url}/{self.prefijo(l)}{"" if ruta == "index.html" else ruta}'

    def pagina(self, ruta, titulo, desc, cuerpo, clase, datos=None, indexar=True):
        """ruta es relativa al idioma: index.html o proyectos/x.html"""
        cab = [f'<title>{e(titulo)}</title>', f'<meta name="description" content="{e(desc)}">']
        if not indexar:
            cab.append('<meta name="robots" content="noindex">')
        if self.url and indexar:
            aqui = self.direccion(self.l, ruta)
            cab += [f'<link rel="canonical" href="{e(aqui)}">', f'<meta property="og:url" content="{e(aqui)}">']
            if len(self.idiomas) > 1:
                cab += [f'<link rel="alternate" hreflang="{l}" href="{e(self.direccion(l, ruta))}">' for l in self.idiomas] + [f'<link rel="alternate" hreflang="x-default" href="{e(self.direccion(self.idiomas[0], ruta))}">']
        cab += [f'<meta property="og:title" content="{e(titulo)}">', f'<meta property="og:description" content="{e(desc)}">', '<meta property="og:type" content="website">']
        if self.compartir and self.url:
            cab += [f'<meta property="og:image" content="{e(self.url)}/img/compartir.png">', '<meta name="twitter:card" content="summary_large_image">']
        if datos:
            cab.append('<script type="application/ld+json">' + json.dumps(datos, ensure_ascii=False).replace('<', '\\u003c') + '</script>')
        r = self.r
        return (f'<!doctype html>\n<html lang="{self.l}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n' + '\n'.join(cab) +
                f'\n<link rel="icon" href="{r}icono.svg" type="image/svg+xml">\n<link rel="stylesheet" href="{r}sitio.css">\n<script src="{r}sitio.js" defer></script>\n</head>\n'
                f'<body class="p-{clase}">\n<a class="saltar" href="#contenido">{e(self.w("saltar"))}</a>\n{cuerpo}\n</body>\n</html>\n')

    def persona_ld(self):
        p = self.p
        x = {'@type': 'Person', 'name': self.t(p['nombre']), 'jobTitle': self.t(p.get('rol')), 'description': self.t(p.get('resumen')), 'url': self.url,
             'sameAs': [u['url'] for u in p.get('enlaces') or [] if str(u['url']).startswith('http')], 'knowsAbout': sorted({str(self.t(z)) for q in self.proyectos for z in q.get('tecnologias') or []} | {str(self.t(z)) for q in self.lista('habilidades') for z in q.get('lista') or []})}
        if p.get('foto') and self.url and not p['foto']['src'].startswith('http'):
            x['image'] = f'{self.url}/{p["foto"]["src"]}'
        x['makesOffer'] = [{'@type': 'Offer', 'itemOffered': {k: v for k, v in {'@type': 'Service', 'name': self.t(q['nombre']), 'description': self.t(q.get('texto'))}.items() if v}} for q in self.lista('servicios')]
        return {k: v for k, v in x.items() if v}

    def portada(self):
        p, ia, pl = self.p, self.d.get('ia') or {}, self.plantilla
        bloques = {k: getattr(self, 'b_' + k)() for k in self.orden}
        bloques = {k: v for k, v in bloques.items() if v}
        if pl in ORIGINALES:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import originales
            sys.path.pop(0)
            cuerpo = originales.cuerpo(self, bloques)
        nombre, rol, frase, resumen, disp = (self.x(p.get(k)) for k in ('nombre', 'rol', 'frase', 'resumen', 'disponible'))
        lugar = self.x(p.get('lugar'))
        sitio = ', '.join(x for x in (rol, lugar) if x)
        linea_rol = f'<p class="rol">{sitio}</p>' if sitio else ''
        quien = f'<p class="quien"><strong>{nombre}</strong>{", " + sitio[:1].lower() + sitio[1:] if rol else ", " + lugar if lugar else ""}</p>'
        foto = self.img(p.get('foto'), 'imagen foto', True)
        parr = lambda t, c='entradilla': f'<p class="{c}">{t}</p>' if t else ''
        idi = self.otros_idiomas('index.html')
        if pl in ORIGINALES:
            pass
        elif pl in ('ficha', 'una-hoja'):
            sec = ''.join(f'<section class="bloque" id="{k}">{v}</section>' for k, v in bloques.items())
            cab = f'<h1>{nombre}</h1>{linea_rol}{parr(frase)}'
            idiomas = f'<p class="enlaces">{idi}</p>' if idi else ''
            if pl == 'ficha':
                nav, disp_ficha = self.nav(bloques), parr(disp, 'disp')
                cuerpo = (f'<div class="contenedor marco"><header class="lateral"><div class="pila">{foto}{cab}</div>' + (f'<nav aria-label="{e(self.w("principal"))}">{nav}</nav>' if nav else '') +
                          f'<div class="pila">{self.contactar()}{self.redes()}{idiomas}</div></header><main id="contenido">{f"<section class=bloque>{parr(resumen)}{disp_ficha}</section>" if resumen or disp else ""}{sec}</main></div>')
            else:
                cuerpo = f'<main id="contenido" class="contenedor hoja"><header class="pila">{foto}{cab}{parr(resumen, "texto-2")}{parr(disp, "disp")}{self.contactar()}{self.redes()}{idiomas}</header>{sec}</main>'
        else:
            if pl == 'casos':
                titular = self.x(ia.get('postura')) or frase or nombre
                arriba = quien if titular != nombre else ''
                abajo = '' if arriba else linea_rol
                hero = f'<div class="pila">{arriba}<h1>{titular}</h1>{abajo}{parr(resumen)}{parr(disp, "disp")}{self.contactar()}</div>{foto}'
            elif pl == 'servicios':
                hero = f'<div class="pila">{quien}<h1>{frase or rol or nombre}</h1>{parr(resumen)}{parr(disp, "disp")}{self.contactar()}</div>{foto}'
            else:
                hero = f'<div class="pila"><h1>{nombre}</h1>{linea_rol}{parr(frase)}{self.contactar()}</div>{foto}'
            sec, n = '', 0
            for k, v in bloques.items():
                n += 1
                sec += f'<section class="seccion{" seccion--inversa" if k == "contacto" else ""}{" seccion--suave" if k != "contacto" and n % 2 == 0 else ""}" id="{k}"><div class="contenedor">{v}</div></section>'
            cuerpo = self.barra(bloques, 'index.html') + f'<main id="contenido"><section class="apertura{" con-foto" if foto else ""}"><div class="contenedor">{hero}</div></section>{sec}</main>'
        desc = self.t(self.s.get('descripcion')) or self.t(p.get('resumen')) or self.t(p.get('frase')) or self.t(p.get('rol')) or self.t(p['nombre'])
        ld = {'@context': 'https://schema.org', '@type': 'ProfilePage', 'mainEntity': self.persona_ld()}
        return self.pagina('index.html', ', '.join(x for x in (self.t(p['nombre']), self.t(p.get('rol'))) if x), recorta(desc), cuerpo, pl, ld)

    def proyecto(self, p):
        ruta = f'proyectos/{p["id"]}.html'
        partes = ''.join(f'<section class="bloque"><h2>{e(self.w(k))}</h2><p>{self.x(p[k])}</p></section>' for k in ('problema', 'papel', 'resultado') if self.t(p.get(k)))
        dec, titulo_ia = self.decisiones(p.get('ia')), e(self.w('con_ia'))
        cuerpo = (self.barra([], ruta) or f'<header class="barra"><div class="contenedor"><a class="marca" href="{self.r}{self.base}index.html">{self.x(self.p["nombre"])}</a></div></header>') + (
            f'<main id="contenido" class="contenedor detalle"><header class="pila"><h1>{self.x(p["nombre"])}</h1><p class="entradilla">{self.x(p.get("resumen"))}</p>{self.etiquetas(p)}{self.acciones(p, False)}</header>'
            f'{self.img(p.get("imagen"), "imagen imagen--ancha", True)}{partes}{f"<section class=bloque><h2>{titulo_ia}</h2>{dec}</section>" if dec else ""}'
            f'<p class="enlaces"><a href="{self.r}{self.base}index.html#proyectos">{e(self.w("volver"))}</a></p></main>')
        ld = {'@context': 'https://schema.org', '@type': 'CreativeWork', 'name': self.t(p['nombre']), 'description': self.t(p.get('resumen')), 'author': {'@type': 'Person', 'name': self.t(self.p['nombre'])}}
        return self.pagina(ruta, f'{self.t(p["nombre"])}, {self.t(self.p["nombre"])}', recorta(self.t(p.get('resumen')) or self.t(p['nombre'])), cuerpo, 'detalle', ld)

    def llms(self):
        """Resumen en texto para asistentes de IA. Solo repite lo que ya se ve en la web."""
        p, o = self.p, []
        o += [f'# {self.t(p["nombre"])}', '', '> ' + '. '.join(str(x) for x in (self.t(p.get('rol')), self.t(p.get('resumen'))) if x), '']
        if self.t(p.get('disponible')):
            o += [str(self.t(p['disponible'])), '']
        for k, fn in (('proyectos', lambda x: f'- {self.t(x["nombre"])}: {self.t(x.get("resumen"))}'),
                      ('servicios', lambda x: f'- {self.t(x["nombre"])}: {self.t(x.get("texto"))} ' + '; '.join(str(self.t(i)) for i in x.get('recibes') or [])),
                      ('skills', lambda x: f'- {self.t(x["nombre"])}: {self.t(x.get("que_hace"))} {x.get("enlace", "")}'),
                      ('experiencia', lambda x: f'- {self.t(x["puesto"])}, {self.t(x.get("empresa"))} ({html.unescape(self.cuando(x))})'),
                      ('habilidades', lambda x: f'- {self.t(x.get("grupo"))}: {", ".join(str(self.t(i)) for i in x.get("lista") or [])}'),
                      ('educacion', lambda x: f'- {self.t(x["titulo"])}, {self.t(x.get("entidad"))}'), ('idiomas', lambda x: f'- {self.t(x["idioma"])}: {self.t(x.get("nivel"))}'),
                      ('cursos', lambda x: f'- {self.t(x["nombre"])}, {self.t(x.get("entidad"))}')):
            if self.lista(k):
                o += [f'## {self.w(k)}', ''] + [fn(x).strip() for x in self.lista(k)] + ['']
        if p.get('correo') or p.get('enlaces'):
            o += [f'## {self.w("contacto")}', ''] + ([f'- {p["correo"]}'] if p.get('correo') else []) + [f'- {self.t(u["nombre"])}: {u["url"]}' for u in p.get('enlaces') or []] + ['']
        return '\n'.join(o)

    def css(self):
        web = self.raiz / 'web'
        base = (web / 'base.css').read_text(encoding='utf-8')
        est = (web / 'estilos' / f'{self.estilo}.css').read_text(encoding='utf-8')
        if self.plantilla in ORIGINALES:
            est += (web / 'originales.css').read_text(encoding='utf-8')
        caras = ''
        for f in sorted((web / 'fuentes').glob('*.css')):
            t = f.read_text(encoding='utf-8')
            m = re.search(r"font-family:\s*['\"]([^'\"]+)", t)
            if m and f'"{m.group(1)}"' in est:
                caras += t.replace('url(', 'url(fuentes/') + '\n'
                for a in set(re.findall(r'url\(([^)]+\.woff2)\)', t)):
                    self.salida['fuentes/' + a] = web / 'fuentes' / a
                lic = web / 'fuentes/licencias' / f'{f.stem}-OFL.txt'
                if lic.is_file():
                    self.salida['fuentes/' + lic.name] = lic
        osc = ''
        if self.s.get('oscuro'):
            if self.estilo in CON_OSCURO:
                osc = '@media(prefers-color-scheme:dark){:root{color-scheme:dark;' + ''.join(f'--{k}:var(--inv-{k});' for k in ('fondo', 'superficie', 'texto', 'texto-2', 'acento', 'sobre-acento', 'enlace', 'borde')) + '--fondo-2:var(--inv-superficie)}}\n'
            else:
                self.avisos.append(f'El estilo {self.estilo} no tiene versión oscura; sitio.oscuro no cambia nada. La tienen: {", ".join(sorted(CON_OSCURO))}')
        return caras + base + (web / 'portafolio.css').read_text(encoding='utf-8') + est + osc

    def generar(self):
        """Devuelve {ruta: texto o archivo de origen} sin escribir nada."""
        s = self.salida
        s['sitio.css'], s['sitio.js'] = self.css(), (self.raiz / 'web/sitio.js').read_text(encoding='utf-8')
        if self.plantilla in ORIGINALES:
            s['sitio.js'] += (self.raiz / 'web/originales.js').read_text(encoding='utf-8')
        letra = e(str(self.t(self.p['nombre'], self.idiomas[0]))[:1].upper())
        s['icono.svg'] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#1b1b19"/><text x="32" y="45" font-family="system-ui,sans-serif" font-size="38" font-weight="700" text-anchor="middle" fill="#fff">{letra}</text></svg>\n'
        rutas = []
        for l in self.idiomas:
            self.l, self.base = l, self.prefijo(l)
            nivel = 1 if self.base else 0
            self.r = '../' * nivel
            s[self.base + 'index.html'] = self.portada()
            rutas.append(self.direccion(l, 'index.html'))
            self.r = '../' * (nivel + 1)
            for p in self.proyectos:
                if self.tiene_pagina(p):
                    s[f'{self.base}proyectos/{p["id"]}.html'] = self.proyecto(p)
                    rutas.append(self.direccion(l, f'proyectos/{p["id"]}.html'))
        self.l, self.base = self.idiomas[0], ''
        self.r = (urlsplit(self.url).path.rstrip('/') + '/') if self.url else '/'
        s['404.html'] = self.pagina('404.html', self.w('no_esta'), self.w('no_esta'), f'<main id="contenido" class="contenedor detalle"><h1>{e(self.w("no_esta"))}</h1><p><a class="boton boton--principal" href="{self.r}">{e(self.w("inicio"))}</a></p></main>', 'detalle', indexar=False)
        self.r = ''
        s['llms.txt'], s['.nojekyll'] = self.llms(), ''
        s['robots.txt'] = 'User-agent: *\nAllow: /\n' + (f'Sitemap: {self.url}/sitemap.xml\n' if self.url else '')
        if self.url:
            s['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{e(u)}</loc></url>\n' for u in rutas) + '</urlset>\n'
        if (self.raiz / 'img').is_dir():
            # Solo se publica lo que alguna página usa: una captura de un proyecto oculto se queda fuera
            sobran = []
            for f in sorted((self.raiz / 'img').rglob('*')):
                if f.is_file() and not f.name.startswith('.'):
                    k = f.relative_to(self.raiz).as_posix()
                    if k in self.usadas or k == 'img/compartir.png':
                        s[k] = f
                    else:
                        sobran.append(k)
            if sobran:
                self.avisos.append('No publico estas imágenes porque ninguna página las usa: ' + ', '.join(sobran))
        cv = self.p.get('cv')
        if cv and not cv.startswith('http'):
            if not (self.raiz / enlace(cv)).is_file():
                raise ErrorDeContenido(f'No encuentro el CV {cv}')
            s[cv] = self.raiz / cv
        return s


def recorta(t, n=155):
    t = re.sub(r'\s+', ' ', str(t)).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',.;:') + '…'


def construir(raiz='.'):
    """Escribe docs/. Solo borra o reemplaza lo que generó antes; nunca archivos ajenos."""
    raiz = Path(raiz).resolve()
    s = Sitio(raiz)
    nuevo, dst = s.generar(), raiz / 'docs'
    marca = dst / '.generado.json'
    antes = set(json.loads(marca.read_text(encoding='utf-8'))) if marca.is_file() else set()
    ajenos = [k for k in nuevo if k not in antes and (dst / k).exists()]
    if ajenos:
        raise ErrorDeContenido('docs/ ya tiene archivos que no generé: ' + ', '.join(ajenos[:5]) + '. Muévelos antes de seguir.')
    for k in antes - set(nuevo):
        if (dst / k).resolve().is_relative_to(dst.resolve()):
            (dst / k).unlink(missing_ok=True)
    for k, v in nuevo.items():
        f = dst / k
        f.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(v, f) if isinstance(v, Path) else f.write_text(v, encoding='utf-8')
    marca.write_text(json.dumps(sorted(nuevo), ensure_ascii=False, indent=0), encoding='utf-8')
    return [dst / k for k in sorted(nuevo)], s.avisos


def imagen(raiz='.'):
    """Tarjeta de 1200 x 630 que se ve al compartir el enlace."""
    raiz = Path(raiz).resolve()
    chrome = next((c for c in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if shutil.which(c)), None)
    if not chrome:
        raise ErrorDeContenido('Para crear la imagen hace falta Chrome o Chromium. También puedes poner tu propia img/compartir.png de 1200 x 630.')
    construir(raiz)
    s = Sitio(raiz)
    s.l = s.idiomas[0]
    frase = s.x((s.d.get('ia') or {}).get('postura')) if s.plantilla == 'casos' else ''
    h = (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{(raiz / "docs/sitio.css").as_uri()}"><style>html,body{{min-height:0;overflow:hidden;background:var(--fondo)}}'
         f'main{{height:100vh;padding:64px 80px 24px;display:grid;align-content:space-between;border-top:28px solid var(--acento)}}h1{{font-size:{78 if len(frase or s.x(s.p.get("frase"))) < 70 else 58}px;max-width:960px}}p{{font-size:34px;line-height:1.3;color:var(--texto)}}</style>'
         f'<main><h1>{frase or s.x(s.p.get("frase")) or s.x(s.p.get("rol"))}</h1><p><strong>{s.x(s.p["nombre"])}</strong><br>{s.x(s.p.get("rol"))}</p></main>')
    (raiz / 'img').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / 'tarjeta.html'
        f.write_text(h, encoding='utf-8')
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--window-size=1200,630', f'--user-data-dir={tmp}/perfil', '--virtual-time-budget=3000', f'--screenshot={raiz / "img/compartir.png"}', f.as_uri()],
                       check=True, capture_output=True, timeout=60)


if __name__ == '__main__':
    try:
        aqui = Path(__file__).resolve().parent
        if sys.argv[1:] == ['imagen']:
            imagen(aqui)
        elif sys.argv[1:]:
            sys.exit(__doc__)
        hechos, avisos = construir(aqui)
        print(f'Listo: {len(hechos)} archivos en docs/. Abre docs/index.html para verlo.')
        for a in avisos:
            print('Aviso:', a)
    except ErrorDeContenido as x:
        sys.exit(f'No se pudo generar: {x}')
