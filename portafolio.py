#!/usr/bin/env python3
"""Herramientas de la skill Portafolio vivo.
  python3 portafolio.py nuevo ../mi-portafolio                          crea un portafolio vacío
  python3 portafolio.py leer hoja-de-vida.pdf                            saca el texto de un CV (pdf, docx, odt, txt, md) sin datos personales
  python3 portafolio.py bloques ../mi-portafolio [proyectos experiencia ...]  muestra los bloques, o elige cuáles se ven y en qué orden
  python3 portafolio.py opciones ../mi-portafolio ../opciones casos:suizo ficha:editorial
                                                                        compara diseños con el contenido real
  python3 portafolio.py mapa ../mi-portafolio                           comprueba portafolio.md y los datos reservados
  python3 portafolio.py revisar ../mi-portafolio/docs                   revisa SEO, enlaces e imágenes (carpeta o http://...)
  python3 portafolio.py mirar ../mi-portafolio/docs/index.html ../capturas  capturas de ordenador y móvil (necesita Chrome)"""
import argparse, html, json, re, shutil, subprocess, sys, tempfile, unicodedata, urllib.error, urllib.request, zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

AQUI = Path(__file__).resolve().parent
IMAGENES = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.ico', '.woff', '.woff2', '.ttf', '.otf'}
MAPA, PRIVADO = 'portafolio.md', 'portafolio.privado.md'


def vacia(d):
    d = Path(d).resolve()
    if d.exists() and (not d.is_dir() or any(x.name != '.git' for x in d.iterdir())):
        sys.exit(f'{d} ya tiene archivos; elige una carpeta nueva.')
    d.mkdir(parents=True, exist_ok=True)
    return d


def nuevo(destino):
    d = vacia(destino)
    shutil.copytree(AQUI / 'base', d, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    (d / 'img').mkdir(exist_ok=True)
    print(f'Listo en {d}\nEscribe contenido.json y ejecuta: python3 construir.py')


def opciones(origen, destino, pares):
    origen, d = Path(origen).resolve(), vacia(destino)
    if any(':' not in p for p in pares):
        sys.exit('Cada opción se escribe plantilla:estilo, por ejemplo casos:suizo')
    c, partes = json.loads((origen / 'contenido.json').read_text(encoding='utf-8')), []
    for i, par in enumerate(pares):
        letra, (pl, es) = chr(65 + i), par.split(':', 1)
        shutil.copytree(origen, d / letra, ignore=shutil.ignore_patterns('docs', '.git', 'node_modules', '__pycache__', PRIVADO))
        c.setdefault('sitio', {}).update(plantilla=pl, estilo=es)
        (d / letra / 'contenido.json').write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
        r = subprocess.run([sys.executable, str(d / letra / 'construir.py')], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'Opción {par}: {r.stderr.strip()}')
        n = html.escape(f'Opción {letra}: {pl}, {es}')
        partes.append(f'<section><h2>{n}</h2><div><iframe src="{letra}/docs/index.html" title="{n}"></iframe></div><p><a href="{letra}/docs/index.html" target="_blank">Verla completa</a></p></section>')
    (d / 'index.html').write_text('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Opciones</title><style>body{margin:0;padding:24px;font:16px/1.5 system-ui;background:#e4e7eb;color:#1b2430;display:grid;gap:24px;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}h1{grid-column:1/-1;margin:0;font-size:1.6rem}h2{font-size:1.1rem;margin:0 0 8px}section{min-width:0}div{aspect-ratio:4/3;overflow:hidden;background:#fff;border-radius:8px}iframe{width:1280px;height:960px;border:0;transform-origin:0 0;transform:scale(var(--e,.33))}a{color:#0b4fb0}</style></head><body><h1>¿Cuál se parece más a ti?</h1>' + ''.join(partes) + '<script>function e(){document.querySelectorAll("div").forEach(d=>d.style.setProperty("--e",d.clientWidth/1280))}e();addEventListener("resize",e)</script></body></html>', encoding='utf-8')
    print(f'Abre {d / "index.html"} para comparar.')


def mirar(pagina, destino):
    """Capturas a 1366 y 390 px. Sin movimiento, para que nada salga a medio aparecer. El móvil va en un marco porque Chrome no abre ventanas tan estrechas."""
    chrome = next((c for c in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if shutil.which(c)), None)
    if not chrome:
        sys.exit('Hace falta Chrome o Chromium. Abre la página y estrecha la ventana para ver el móvil.')
    u = pagina if re.match(r'https?://', pagina) else Path(pagina).resolve().as_uri()
    d = Path(destino).resolve()
    d.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        m = Path(tmp) / 'movil.html'
        m.write_text(f'<!doctype html><style>body{{margin:0;background:#888}}iframe{{display:block;width:390px;height:1900px;border:0;margin:auto;background:#fff}}</style><iframe src="{html.escape(u)}"></iframe>', encoding='utf-8')
        for n, dire, w, h in (('ordenador', u, 1366, 1900), ('movil', m.as_uri(), 520, 1900)):
            subprocess.run([chrome, '--headless=new', '--disable-gpu', '--force-prefers-reduced-motion', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={tmp}/{n}', '--virtual-time-budget=4000', f'--window-size={w},{h}', f'--screenshot={d / (n + ".png")}', dire], check=True, capture_output=True, timeout=90)
            print(d / (n + '.png'))


# Títulos de sección habituales en un CV y el bloque del portafolio al que van
# Casi nadie escribe sus servicios en el CV: están repartidos por sus trabajos
POSIBLES = {
    'desarrollo web': r'\b((sitios?|p[aá]ginas?|aplicaci[oó]n(es)?|desarrollo) web|web (development|apps?|sites?)|landing)\b',
    'aplicaciones móviles': r'\b(aplicaci[oó]n(es)? m[oó]vil(es)?|apps? m[oó]vil(es)?|mobile apps?|flutter|react native)\b',
    'tiendas en línea': r'\b(e-?commerce|tiendas? (virtual(es)?|en l[ií]nea|online)|shopify|woocommerce)\b',
    'integraciones y API': r'\b(integraci[oó]n(es)?|integrations?|APIs?)\b',
    'historias de usuario y requisitos': r'\b(historias? de usuario|user stor(y|ies)|levantamiento de \w+|requerimientos|requisitos|requirements)\b',
    'pruebas y QA': r'\b(QA|pruebas (unitarias|funcionales|automatizadas|automáticas|de software)|testing|quality assurance|unit tests?)\b',
    'despliegue': r'\b(despliegues?|deploy\w*|CI/CD|docker|kubernetes|puesta en (producci[oó]n|marcha))\b',
    'soporte y mantenimiento': r'\b(soporte|mantenimiento|support|maintenance)\b',
    'automatización e IA': r'\b(automatizaci[oó]n(es)?|automation|inteligencia artificial|chatbots?|n8n|RAG)\b',
    'capacitación': r'\b(capacitaci[oó]n(es)?|training)\b',
}
SECCIONES = {
    'resumen': r'(perfil|resumen|sobre mi|acerca de mi|profile|summary|about)( .*)?', 'experiencia': r'(experiencia|trayectoria|historial laboral|experience|work experience|employment)( .*)?',
    'proyectos': r'(proyectos|projects|selected projects)( .*)?', 'habilidades': r'(habilidades|competencias|tecnologias|conocimientos|stack|skills|technical skills|technologies)( .*)?',
    'educacion': r'(educacion|formacion|estudios|education)( .*)?', 'cursos': r'(cursos|certificaciones|certificados|diplomados|courses|certifications|certificates)( .*)?',
    'servicios': r'(servicios|services|que ofrezco|what i (do|offer))( .*)?', 'idiomas': r'(idiomas|lenguas|languages)', 'referencias': r'(referencias|references)( .*)?',
}
_MES = r'[a-záéíóú]{3,10}\.?'
PERSONALES = [
    # Con etiqueta. El número puede ir pegado (CC1020), con comas (1,020,304) o tras un lugar (nacida en Cali, 3 de abril de 1995)
    ('documento de identidad', r'(?i)\b(c[eé]dula|documento( de identidad)?|d\.?n\.?i|n\.?i\.?[ef]|curp|(?-i:RUT|RUN)|cpf|ssn|pasaporte|passport|c\.?c)(?![^\W\d_])\.?[^\n\d|·]{0,30}\d(?:[\w./]|[,-](?=\w)| (?=\d))*'),
    ('documento de identidad', r'(?i)\br\.?u\.?[tn]\b\.?[^\n\w|·]{0,10}(?:(?:n[uú]mero|nro|no|n)\b[^\w\n|·]{0,5})?\d{1,3}(?:[. ]?\d{3}){2,3}(?: *[-\u2010-\u2015\u2212]? *[\dk])?\b'),
    ('documento de identidad', r'(?i)\brfc\b[^\n\w|·]{0,10}[a-zñ&]{3,4}[ -]?\d{6}[ -]?[a-z0-9]{3}\b'),
    ('fecha de nacimiento', r'(?i)\b(fecha de nacimiento|f\. ?nac\w*|nacimiento|nacid[oa]|date of birth|birth ?date|d\.?o\.?b|born|edad|age)(?![^\W\d_])\.?[^\n\d|·]{0,40}\d(?:(?! {2})[^\n|·;]| {2,}(?=(?:del?|' + _MES + r') +(?:del? +)?(?:' + _MES + r' +)?(?:del? +)?\d|\d{4}\b))*'),
    ('estado civil', r'(?i)\b(estado civil|marital status)\s*:?\s*\w+( libre| de hecho)?'),
    ('dirección', r'(?i)(\b(direcci[oó]n|domicilio|address)\s*:\s*[^\n|·]+|\b(calle|carrera|cra|cll|avenida|av|transversal|diagonal|manzana)\b\.?\s*\d+[^\n,|·]*|\b(calle|avenida|av\.|c/)\s*[A-ZÁÉÍÓÚÑ][^\n,|·\d]{2,40},?\s*(n[.ºo°]*\s*)?\d+[^\n,|·]*)'),
    ('teléfono', r'(?i)\b(tel[eé]fonos?|tel|celular|cel|m[oó]vil|whatsapp|phone|mobile)(?![^\W\d_])(?:\s*[^\w\s+(|·]){0,6}\s*[+(\d][\d ().,+/-]{5,}\d'),
    # Sin etiqueta
    ('documento de identidad', r'\b[A-ZÑ&]{3,4}[ -]?\d{6}[ -]?[A-Z0-9]{3}\b|\b[A-Z]{4}\d{6}[HMX][A-Z]{5}[A-Z0-9]\d\b|\b[XYZ]?\d{7,8}-?[A-Z]\b'),
    ('teléfono', r'(?<![\w/.-])\+\d{1,3}[ .-]?(\(?\d{1,4}\)?[ .-]?){2,5}\d{2,4}(?![\w/-])'),
    ('teléfono', r'(?<![\w/.-])(\(?\d{1,3}\)?[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{2}[ .-]?\d{2}(?![\w/-])'),
    ('teléfono', r'(?<![\w/.-])[6-9]\d{2}[ .-]?(\d{3}[ .-]?\d{3}|\d{2}[ .-]?\d{2}[ .-]?\d{2})(?![\w/-])'),
]
# Red de seguridad: números largos que ningún patrón reconoció. Los rangos de años no cuentan
LARGOS = r'(?<![\w/@.-])(?!(?:19|20)\d\d\s*[-\u2010-\u2015/]\s*(?:19|20)\d\d(?!\d))[+(]?\d(?:[ .,/()\u2010-\u2015\u2212-]{0,3}\d){6,}'
HUECOS = r'\[(?!oculto)[^\]\n]{2,60}\]|(?i:lorem ipsum|\b(?:tu|your) (?:nombre|empresa|startup|name|company|cargo)\b|\bxx+\b)'


def texto_de(archivo):
    """Texto de un CV. Word y ODT son zip con XML; para el PDF hace falta pdftotext o pypdf."""
    a, x = Path(archivo), Path(archivo).suffix.lower()
    if not a.is_file():
        sys.exit(f'No encuentro {a}')
    if x == '.pdf':
        if shutil.which('pdftotext'):
            r = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(a.resolve()), '-'], capture_output=True, timeout=60)
            return r.stdout.decode('utf-8', 'replace')
        try:
            import pypdf
        except ImportError:
            sys.exit('Para leer un PDF hace falta pdftotext (paquete poppler) o pypdf. También puedes guardarlo como .docx o .txt.')
        return '\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(str(a)).pages)
    if x in ('.docx', '.odt'):
        try:
            with zipfile.ZipFile(a) as z:
                f = z.getinfo('word/document.xml' if x == '.docx' else 'content.xml')
                if f.file_size > 30_000_000:
                    sys.exit(f'{a.name} es demasiado grande para un CV.')
                t = z.read(f).decode('utf-8', 'replace')
        except (zipfile.BadZipFile, KeyError):
            sys.exit(f'{a.name} no parece un documento válido.')
        t = re.sub(r'<(?:w:tab|text:tab|text:s)\b[^>]*>', ' ', t)
        t = re.sub(r'<(?:w:br|text:line-break)\b[^>]*>|</(?:w:p|text:p|text:h)>', '\n', t)
        return html.unescape(re.sub(r'<[^>]+>', '', t))
    if x in ('.txt', '.md'):
        return a.read_text(encoding='utf-8', errors='replace')
    sys.exit(f'No sé leer {x or "ese archivo"}. Guárdalo como PDF, Word (.docx), ODT o texto.')


def leer(archivo):
    t = '\n'.join(x.rstrip() for x in texto_de(archivo).replace('\f', '\n').replace('\r', '').split('\n'))
    if len(re.findall(r'\w', t)) < 80:
        sys.exit('No hay texto que leer: puede ser un CV escaneado o en imagen. Ábrelo como imagen o pide una versión con texto.')
    quitados = []
    for nombre, patron in PERSONALES:
        t, n = re.subn(patron, f'[oculto: {nombre}]', t)
        if n:
            quitados.append(nombre)
    hay, salida, fuera = {}, [], False
    for linea in re.sub(r'\n{3,}', '\n\n', t).strip().split('\n'):
        plana = ''.join(c for c in unicodedata.normalize('NFD', linea.strip(' :•-#*_').casefold()) if not unicodedata.combining(c))
        k = next((k for k, p in SECCIONES.items() if len(plana) < 42 and not re.search(r'[.,;:|]', plana) and re.fullmatch(r'((professional|work|technical|selected|featured|key|relevant|core|principales|otros|mis|my) )*' + p, plana)), None) if linea.strip() else None
        if k:
            hay[k], fuera = hay.get(k, 0), k == 'referencias'
        elif linea.strip() and hay:
            hay[list(hay)[-1]] += 1
        if not fuera:
            salida.append(linea)
    if 'referencias' in hay:
        quitados.append('referencias')
    huecos = list(dict.fromkeys(re.findall(HUECOS, '\n'.join(salida))))  # solo de lo que ya pasó el filtro
    print('\n'.join(salida))
    print('\n--- Qué hay para el portafolio')
    print('Bloques con contenido:', ', '.join(k for k, n in hay.items() if n and k != 'referencias') or 'no reconocí los títulos; decide leyendo el texto')
    print('Sin nada en el CV:', ', '.join(k for k in SECCIONES if not hay.get(k) and k != 'referencias') or 'ninguno')
    if quitados:
        print('Datos personales que quité:', ', '.join(dict.fromkeys(quitados)))
    for n in dict.fromkeys(re.findall(LARGOS, '\n'.join(salida))):
        print(f'REVISA este número, puede ser un dato personal: {n}')
    for h in huecos:
        print(f'OJO, texto de plantilla sin rellenar en el CV: {h}')

    if not hay.get('servicios'):
        t = '\n'.join(salida)
        if v := [k for k, p in POSIBLES.items() if re.search(p, t, re.I)]:
            print('Servicios que podría ofrecer, por lo que menciona (son preguntas, no los publiques sin que lo confirme):', ', '.join(v))


def bloques(carpeta, elegidos):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(AQUI / 'base'))
    import construir as c
    f = Path(carpeta).resolve() / 'contenido.json'
    if not f.is_file():
        sys.exit(f'No encuentro {f}')
    try:
        d = json.loads(f.read_text(encoding='utf-8'))
    except json.JSONDecodeError as x:
        sys.exit(f'contenido.json tiene un error de escritura en la línea {x.lineno}: {x.msg}')
    s = d.setdefault('sitio', {})
    if elegidos:
        raros = [k for k in elegidos if k not in c.BLOQUES and elegidos != ['todos']]
        if raros:
            sys.exit(f'No existe el bloque {raros[0]!r}. Hay: {", ".join(c.BLOQUES)}, o «todos»')
        s.pop('bloques', None)
        if elegidos != ['todos']:
            s['bloques'] = list(dict.fromkeys(elegidos))
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    v = s.get('bloques')
    ia, p = d.get('ia') or {}, d.get('persona') or {}
    lleno = {k: len(d.get(k) or []) for k in c.BLOQUES if k not in ('ia', 'ia-proyectos', 'contacto')}
    lleno |= {'ia': int(bool(ia.get('postura') or ia.get('flujo'))), 'ia-proyectos': sum(bool(x.get('ia')) for x in d.get('proyectos') or []), 'contacto': int(bool(p.get('correo') or p.get('enlaces')))}
    orden = v if v is not None else c.PLANTILLAS.get(s.get('plantilla', 'ficha'), []) + ['ia-proyectos']
    for k in [x for x in orden if x in lleno] + [x for x in c.BLOQUES if x not in orden]:
        print(f'{"se ve    " if k in orden and lleno[k] else "vacío    " if not lleno[k] else "oculto   "} {k}' + (f' ({lleno[k]})' if lleno[k] > 1 else ''))


def git(d, *a):
    return subprocess.run(['git', '-C', str(d), *a], capture_output=True, text=True)


INVISIBLES = re.compile('[' + ''.join(re.escape(chr(i)) for i in range(sys.maxunicode + 1) if unicodedata.category(chr(i)) == 'Cf') + ']')


def descifra(t):
    """Quita entidades HTML, \\u00e9 y %20, y unifica tildes y mayúsculas."""
    t = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), html.unescape(t))
    if '%' in t:
        t = unquote(t)
    return unicodedata.normalize('NFKC', t).casefold()


def llano(t, invisible=''):
    """Texto comparable: sin caracteres invisibles (o cambiados por `invisible`) y con espacios simples."""
    t = descifra(t)
    if invisible is None:  # el espacio de ancho cero separa; los demás invisibles van dentro de una palabra
        t, invisible = t.replace('\u200b', ' '), ''
    t = INVISIBLES.sub(invisible, t)
    return re.sub(r'[\s_-]+', ' ', t)


def lecturas(t):
    """\\n escrito dentro de una cadena separa palabras; en una ruta de Windows no: se miran todas las lecturas."""
    return '\n'.join(llano(x, i) for x in dict.fromkeys((t, re.sub(r'\\[nrtbf]', ' ', t))) for i in ('', ' ', None))


def texto(crudo):
    """El texto de un archivo, o None si es binario y no se puede leer así."""
    try:
        t = crudo.decode('utf-16' if crudo[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8')
    except UnicodeDecodeError:
        return None
    return None if '\0' in t or t.startswith('%PDF') else t


def mapa(carpeta):
    """Lista de problemas: rutas del mapa que ya no existen y datos reservados al alcance de git."""
    d, mal = Path(carpeta).resolve(), []
    f = d / MAPA
    if not f.is_file():
        return [f'No hay {MAPA}: este portafolio todavía no está conectado.']
    m = re.search(r'^## Dónde está cada cosa\s*$(.*?)(?=^## |\Z)', f.read_text(encoding='utf-8'), re.M | re.S)
    if not m:
        mal.append(f'{MAPA} no tiene la sección «## Dónde está cada cosa».')
    for r in re.findall(r'`([^`\s]+)`', m.group(1) if m else ''):
        r = r.split('#')[0].split(':')[0]
        if re.match(r'(sitio|persona|ia)\.\w+$', r):  # un campo de contenido.json, no un archivo
            continue
        if ('/' in r or '.' in r) and not (d / r).exists():
            mal.append(f'El mapa habla de `{r}`, que ya no existe. Actualízalo.')
    p, hay_git = d / PRIVADO, git(d, 'rev-parse').returncode == 0
    if not p.is_file():
        return mal
    if hay_git and git(d, 'ls-files', '--error-unmatch', PRIVADO).returncode == 0:
        mal.append(f'GRAVE: git ya sigue {PRIVADO}. Quítalo con «git rm --cached» y revisa el historial antes de publicar.')
    elif hay_git and git(d, 'check-ignore', '-q', PRIVADO).returncode:
        mal.append(f'GRAVE: {PRIVADO} no está en .gitignore y podría publicarse.')
    terminos = [t.strip() for t in re.findall(r'^\s*[-*]\s+(.+)$', p.read_text(encoding='utf-8'), re.M) if len(t.strip()) > 2]
    if hay_git:
        archivos = [d / x for x in git(d, 'ls-files', '-co', '--exclude-standard', '-z').stdout.split('\0') if x]
    else:
        archivos = [x for x in d.rglob('*') if x.is_file() and not {'node_modules', '.git'} & set(x.parts)]
    for a in archivos:
        if a == p or not a.is_file():
            continue
        rel = a.relative_to(d)
        if a.name == PRIVADO:
            mal.append(f'GRAVE: hay otra copia de los datos reservados en {rel}')
            continue
        grande = a.stat().st_size > 20_000_000
        crudo = b'' if grande else a.read_bytes()
        t = texto(crudo)
        if terminos and (grande or (t is None and a.suffix.lower() not in IMAGENES)):
            mal.append(f'No pude leer {rel} por dentro: ábrelo y comprueba que no lleve datos reservados.')
        binario = t is None
        if binario:  # binario: se busca igual en lo que se deje leer, como los metadatos de una foto
            t = ' '.join(crudo.decode(c, 'ignore') for c in ('utf-8', 'latin-1', 'utf-16-le', 'utf-16-be'))
            t = llano(t + ' ' + crudo[1:].decode('utf-16-le', 'ignore'))
        else:
            t = lecturas(t)
        t += '\n' + lecturas(str(rel))
        for i, x in enumerate(terminos, 1):
            patron = r'\s*'.join(map(re.escape, llano(x).split()))
            if not patron:
                continue
            if re.search(r'(?<!\w)' + patron + r'(?!\w)', t):
                mal.append(f'GRAVE: el dato reservado n.º {i} ({x}) aparece en {rel}')
            elif binario and len(x) > 3 and re.search(patron, t):  # en un binario puede ir pegado a otros bytes
                mal.append(f'GRAVE: el dato reservado n.º {i} ({x}) parece estar dentro de {rel}: compruébalo')
    return mal


class Lector(HTMLParser):
    def __init__(self, texto):
        super().__init__(convert_charrefs=True)
        self.meta, self.enlaces, self.imagenes, self.ld, self.ids = {}, [], [], [], set()
        self.titulo, self.h1, self.lang, self.canonical, self._en, self.robots, self.palabras = '', [], '', '', '', '', 0
        self.feed(texto)

    def handle_starttag(self, t, a):
        a = {k: v or '' for k, v in a}
        if a.get('id'):
            self.ids.add(a['id'])
        if t == 'html':
            self.lang = a.get('lang', '')
        elif t == 'meta':
            self.meta.setdefault((a.get('name') or a.get('property') or '').lower(), a.get('content', ''))
        elif t == 'link' and 'canonical' in a.get('rel', ''):
            self.canonical = a.get('href', '')
        elif t == 'a' and 'href' in a:
            self.enlaces.append(a['href'])
        elif t == 'img':
            self.imagenes.append(a)
        if t in ('title', 'h1', 'style') or t == 'script':
            self._en = 'ld' if a.get('type') == 'application/ld+json' else t
            if t == 'h1':
                self.h1.append('')
            if self._en == 'ld':
                self.ld.append('')

    def handle_endtag(self, t):
        if t in ('title', 'h1', 'script', 'style'):
            self._en = ''

    def handle_data(self, x):
        if self._en == 'title':
            self.titulo += x
        elif self._en == 'ld':
            self.ld[-1] += x
        elif self._en not in ('script', 'style'):
            self.palabras += len(x.split())
            if self._en == 'h1':
                self.h1[-1] += x


def tipos(x):
    if isinstance(x, dict):
        t = x.get('@type', [])
        yield from ([t] if isinstance(t, str) else t)
        for v in x.values():
            yield from tipos(v)
    elif isinstance(x, list):
        for v in x:
            yield from tipos(v)


def traer(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; revisor-portafolio)'}), timeout=20) as r:
            return r.status, r.read(5_000_000).decode('utf-8', 'replace'), r.headers.get_content_type()
    except urllib.error.HTTPError as x:
        return x.code, '', ''
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return 0, '', ''


def revisar(donde, externos=False, tope=60):
    """Devuelve (páginas vistas, avisos). donde: carpeta con HTML o dirección http(s)."""
    remoto = re.match(r'https?://', str(donde))
    raiz = str(donde).rstrip('/') + '/' if remoto else Path(donde).resolve().as_uri() + '/'
    base = None if remoto else Path(donde).resolve()

    def leer(u):
        if remoto:
            return traer(u)
        f = Path(unquote(urlsplit(u).path))
        if f.is_dir():
            f = f / 'index.html'
        if not f.is_file() or base not in f.resolve().parents:
            return 404, '', ''
        esh = f.suffix == '.html'
        return 200, f.read_text(encoding='utf-8', errors='replace') if esh or f.suffix in ('.txt', '.xml') else '', 'text/html' if esh else ''
    mal, vistas, cola, fuera, anclas, propias = [], {}, [raiz], {}, [], ''
    st, t, tipo = leer(raiz)
    if st != 200:
        return 0, [f'No pude abrir {donde} (respuesta {st or "sin conexión"}).']
    propias = Lector(t).canonical
    prop = '{0.scheme}://{0.netloc}'.format(urlsplit(propias)) if propias.startswith('http') else ''
    titulos = {}
    while cola and len(vistas) < tope:
        u = cola.pop(0)
        if u in vistas:
            continue
        st, t, tipo = leer(u)
        vistas[u] = None
        n = u[len(raiz):] or 'inicio' if u.startswith(raiz) else u
        if st != 200:
            mal.append(f'Enlace roto: {n} ({st or "sin conexión"})')
            continue
        if tipo != 'text/html':
            continue
        p = vistas[u] = Lector(t)
        q = lambda m: mal.append(f'{n}: {m}')
        if 'noindex' in p.meta.get('robots', ''):
            if n == 'inicio':
                q('tiene «noindex»: los buscadores no la mostrarán')
        else:
            tit, desc = ' '.join(p.titulo.split()), p.meta.get('description', '').strip()
            if not tit:
                q('falta el título')
            elif tit in titulos:
                q(f'mismo título que {titulos[tit]}')
            titulos.setdefault(tit, n)
            if not desc:
                q('falta la descripción')
            elif len(desc) > 200:
                q(f'la descripción es larga ({len(desc)} caracteres); los buscadores suelen cortarla')
            if not p.canonical:
                q('falta el enlace canónico')
            for k, m in (('og:title', 'el título al compartir'), ('og:image', 'la imagen al compartir')):
                if not p.meta.get(k):
                    q(f'falta {m} ({k})')
            if p.meta.get('og:image') and not p.meta['og:image'].startswith('http'):
                q('og:image debe ser una dirección completa, con https://')
        if not p.lang:
            q('falta el idioma en <html lang>')
        if len([h for h in p.h1 if h.strip()]) != 1:
            q(f'debe haber un solo título principal (h1) y hay {len([h for h in p.h1 if h.strip()])}')
        if p.palabras < 30 and n == 'inicio':
            q('casi no hay texto en el HTML; puede depender de JavaScript y no leerse bien en buscadores')
        for i in p.imagenes:
            if 'alt' not in i:
                q(f'imagen sin alt: {i.get("src", "")[:60]}')
        lds = []
        for x in p.ld:
            try:
                lds.append(json.loads(x))
            except json.JSONDecodeError:
                q('los datos estructurados tienen un error de escritura')
        if n == 'inicio' and 'Person' not in tipos(lds):
            q('faltan datos estructurados de la persona (ProfilePage con Person)')
        for h in p.enlaces + [i.get('src', '') for i in p.imagenes]:
            h = h.strip()
            if not h or h.startswith(('mailto:', 'tel:', 'data:', 'javascript:')):
                if h.startswith('javascript:'):
                    q('hay un enlace javascript:')
                continue
            v, a = urldefrag(urljoin(u, h))
            if prop and v.startswith(prop) and not remoto:
                continue
            if v.startswith(raiz) or v + '/' == raiz:
                v = re.sub(r'(?<=/)index\.html$', '', raiz if v + '/' == raiz else v)
                cola.append(v)
                if a:
                    anclas.append((n, v, a))
            elif v.startswith('http') and not (remoto and urlsplit(v).netloc == urlsplit(raiz).netloc):
                fuera.setdefault(v, n)
    for n, v, a in anclas:
        if vistas.get(v) and unquote(a) not in vistas[v].ids:
            mal.append(f'{n}: el enlace #{a} no lleva a ninguna parte')
    for f, m in (('robots.txt', 'robots.txt'), ('sitemap.xml', 'el mapa del sitio (sitemap.xml)'), ('llms.txt', 'el resumen para asistentes (llms.txt), opcional')):
        origen = raiz if not remoto else '{0.scheme}://{0.netloc}/'.format(urlsplit(raiz))
        if leer(urljoin(origen, f))[0] != 200:
            mal.append(f'falta {m}')
    if externos:
        for v, n in fuera.items():
            st = traer(v)[0]
            if st in (0, 404, 410):
                mal.append(f'{n}: enlace externo roto: {v} ({st or "sin conexión"})')
    return sum(1 for x in vistas.values() if x), list(dict.fromkeys(mal))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='o', required=True)
    s.add_parser('nuevo').add_argument('destino')
    o = s.add_parser('opciones')
    o.add_argument('origen'), o.add_argument('destino'), o.add_argument('pares', nargs='+')
    s.add_parser('mapa').add_argument('carpeta')
    s.add_parser('leer').add_argument('archivo')
    b = s.add_parser('bloques')
    b.add_argument('carpeta'), b.add_argument('elegidos', nargs='*')
    v = s.add_parser('mirar')
    v.add_argument('pagina'), v.add_argument('destino')
    r = s.add_parser('revisar')
    r.add_argument('donde'), r.add_argument('--externos', action='store_true', help='prueba también los enlaces a otros sitios')
    a = p.parse_args()
    if a.o == 'nuevo':
        nuevo(a.destino)
    elif a.o == 'leer':
        leer(a.archivo)
    elif a.o == 'bloques':
        bloques(a.carpeta, a.elegidos)
    elif a.o == 'mirar':
        mirar(a.pagina, a.destino)
    elif a.o == 'opciones':
        opciones(a.origen, a.destino, a.pares)
    else:
        n, mal = (None, mapa(a.carpeta)) if a.o == 'mapa' else revisar(a.donde, a.externos)
        for m in mal:
            print('-', m)
        if a.o == 'mapa' and (Path(a.carpeta) / PRIVADO).is_file():
            print('De las imágenes solo se leen los metadatos sin comprimir: mira tú que no muestren datos reservados.')
        print(f'{len(mal)} avisos' + (f' en {n} páginas' if n is not None else '') + '.' if mal else 'Todo en orden' + (f' en {n} páginas' if n is not None else '') + '.')
        sys.exit(1 if mal else 0)


if __name__ == '__main__':
    main()
