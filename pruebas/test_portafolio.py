"""python3 -m unittest discover -s pruebas"""
import copy, importlib.util, json, re, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True


def carga(n, f):
    s = importlib.util.spec_from_file_location(n, f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


C, P = carga('construir', R / 'base/construir.py'), carga('portafolio', R / 'portafolio.py')
EJEMPLO = json.loads((R / 'pruebas/ejemplo/contenido.json').read_text(encoding='utf-8'))


class Caso(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.d = Path(self.t.name) / 'p'
        shutil.copytree(R / 'base', self.d)
        shutil.copytree(R / 'pruebas/ejemplo/img', self.d / 'img', dirs_exist_ok=True)
        self.c = copy.deepcopy(EJEMPLO)

    def haz(self):
        (self.d / 'contenido.json').write_text(json.dumps(self.c), encoding='utf-8')
        return C.construir(self.d)[1]

    def lee(self, f='index.html'):
        return (self.d / 'docs' / f).read_text(encoding='utf-8')


class Generador(Caso):
    def test_escapa_html(self):
        self.c['proyectos'][0]['nombre'] = '<script>alert(1)</script>"x'
        self.haz()
        for f in ('index.html', 'proyectos/rutas-reparto.html'):
            self.assertNotIn('<script>alert', self.lee(f))

    def test_rechaza_enlaces_peligrosos(self):
        for u in ('javascript:alert(1)', 'data:text/html,x', '//otro.com', '../secreto', 'JaVaScRiPt:x'):
            self.c['proyectos'][0]['enlaces'] = [{'nombre': 'x', 'url': u}]
            with self.assertRaises(C.ErrorDeContenido, msg=u):
                self.haz()

    def test_minimo_sin_bloques_vacios(self):
        for pl in C.PLANTILLAS:
            self.c = {'sitio': {'plantilla': pl}, 'persona': {'nombre': 'Ana', 'rol': 'Desarrolladora'}}
            avisos = self.haz()
            h = self.lee()
            self.assertEqual(h.count('<h1'), 1, pl)
            self.assertNotIn('<h2', h, pl)
            self.assertNotIn('None', h)
            self.assertTrue(any('sitio.url' in a for a in avisos))

    def test_todas_las_plantillas_muestran_las_decisiones_o_enlazan(self):
        for pl in C.PLANTILLAS:
            self.c['sitio']['plantilla'] = pl
            self.haz()
            self.assertIn('proyectos/rutas-reparto.html', self.lee())
        self.assertIn('Delegué en la IA', self.lee('proyectos/rutas-reparto.html'))

    def test_no_promete_un_como_que_no_cuenta(self):
        self.c['proyectos'] = [{'id': 'a', 'nombre': 'A', 'problema': 'x'}, {'id': 'b', 'nombre': 'B', 'ia': {'decidi': 'y'}}]
        self.c['cursos'], self.c['servicios'], self.c['ia'], self.c['persona']['frase'] = [], [], {}, ''
        self.haz()
        h = self.lee()
        self.assertEqual((h.count('Leer cómo lo hice'), h.count('Más detalles')), (1, 1))
        self.assertEqual(h.count('<strong>Vera Solís'), 0)

    def test_la_ia_es_opcional(self):
        for pl in C.PLANTILLAS:
            self.c['sitio'].update(plantilla=pl, bloques=[b for b in C.BLOQUES if not b.startswith('ia')])
            self.haz()
            todo = ''.join(f.read_text(encoding='utf-8') for f in (self.d / 'docs').rglob('*') if f.suffix in ('.html', '.txt'))
            for x in ('Cómo trabajo con IA', 'Delegué en la IA', 'Qué hice yo', 'respondo por cada línea', 'href="#ia"'):
                self.assertNotIn(x, todo, pl)
        self.c['sitio']['bloques'] = ['persona']
        with self.assertRaises(C.ErrorDeContenido):
            self.haz()

    def test_solo_el_nombre_es_obligatorio(self):
        for pl in C.PLANTILLAS:
            for bl in (None, []):
                self.c = {'sitio': {'plantilla': pl}, 'persona': {'nombre': 'Ana'}} | ({} if bl is None else {'sitio': {'plantilla': pl, 'bloques': bl}})
                self.haz()
                self.assertIn('Ana</h1>' if pl != 'hilo' else '<h1>Ana', self.lee(), pl)
                self.assertNotIn('None', self.lee(), pl)

    def test_bloques_en_el_orden_elegido(self):
        self.c['habilidades'], self.c['idiomas'] = [{'grupo': 'Datos', 'lista': ['SQL']}], [{'idioma': 'Inglés', 'nivel': 'B1'}]
        for pl in C.PLANTILLAS:
            self.c['sitio'].update(plantilla=pl, bloques=['idiomas', 'experiencia', 'habilidades'])
            self.haz()
            h = self.lee()
            self.assertTrue(h.index('id="idiomas"') < h.index('id="experiencia"') < h.index('id="habilidades"'), pl)
            for x in ('Rutas de reparto', 'id="cursos"', 'id="skills"'):
                self.assertNotIn(x, h + self.lee('llms.txt'), pl)
            self.assertFalse(list((self.d / 'docs').glob('proyectos/*.html')))

    def test_datos_estructurados(self):
        self.c['persona']['resumen'] = 'a </script><b>'
        self.haz()
        x = json.loads(re.search(r'ld\+json">(.*?)</script>', self.lee(), re.S).group(1))
        self.assertEqual((x['@type'], x['mainEntity']['@type'], x['mainEntity']['name']), ('ProfilePage', 'Person', 'Vera Solís'))
        self.assertEqual(len(x['mainEntity']['sameAs']), 2)

    def test_idiomas_y_traduccion_que_falta(self):
        self.c['persona']['rol'] = {'es': 'Desarrolladora'}
        self.assertTrue(any('traducción a en' in a for a in self.haz()))
        self.assertIn('<html lang="en">', self.lee('en/index.html'))
        self.assertIn('hreflang="en" href="https://ejemplo.dev/portafolio/en/"', self.lee())

    def test_repetible_y_respeta_lo_ajeno(self):
        self.haz()
        a = {f: f.read_bytes() for f in (self.d / 'docs').rglob('*') if f.is_file()}
        (self.d / 'docs/CNAME').write_text('ejemplo.dev')
        self.haz()
        self.assertTrue(all(f.read_bytes() == b for f, b in a.items()))
        self.c['proyectos'] = self.c['proyectos'][1:]
        self.c['cursos'] = self.c['servicios'] = []
        self.haz()
        self.assertFalse((self.d / 'docs/proyectos/rutas-reparto.html').exists())
        self.assertTrue((self.d / 'docs/CNAME').exists())

    def test_no_pisa_un_docs_ajeno(self):
        (self.d / 'docs').mkdir()
        (self.d / 'docs/index.html').write_text('mío')
        with self.assertRaises(C.ErrorDeContenido):
            self.haz()
        self.assertEqual(self.lee(), 'mío')

    def test_errores_claros(self):
        for cambia in (lambda c: c['proyectos'][1].update(id='rutas-reparto'), lambda c: c['proyectos'][0].update(id='Mal Id'), lambda c: c['cursos'][0].update(proyecto='nada'),
                       lambda c: c['persona'].update(foto={'src': 'img/no.png', 'alt': 'x'}), lambda c: c['persona'].update(foto={'src': 'img/vera.svg'}), lambda c: c['sitio'].update(plantilla='x'), lambda c: c['sitio'].update(estilo='../x')):
            self.c = copy.deepcopy(EJEMPLO)
            cambia(self.c)
            with self.assertRaises(C.ErrorDeContenido):
                self.haz()

    def test_oscuro_solo_donde_funciona(self):
        self.c['sitio'].update(oscuro=True, estilo='suizo')
        self.haz()
        self.assertIn('prefers-color-scheme:dark', self.lee('sitio.css'))
        self.c['sitio']['estilo'] = 'neobrutalismo'
        self.assertTrue(any('oscura' in a for a in self.haz()))

    def test_404_en_subcarpeta(self):
        self.haz()
        self.assertIn('href="/portafolio/sitio.css"', self.lee('404.html'))


class Mapa(Caso):
    def setUp(self):
        super().setUp()
        subprocess.run(['git', 'init', '-q', str(self.d)], check=True)
        (self.d / 'portafolio.md').write_text('# Mapa\n\n## Dónde está cada cosa\n- Todo: `contenido.json`, bloques en `sitio.bloques`\n\n## Publicar\n`no/cuenta.txt`\n', encoding='utf-8')

    def test_en_orden(self):
        self.assertEqual(P.mapa(self.d), [])

    def test_ruta_que_ya_no_existe(self):
        (self.d / 'contenido.json').unlink()
        self.assertIn('contenido.json', P.mapa(self.d)[0])

    def test_privado(self):
        f = self.d / P.PRIVADO
        f.write_text('- Transportes Quintero\n- Ana\n', encoding='utf-8')
        self.assertEqual(P.mapa(self.d), [])
        (self.d / 'nota.md').write_text('para TRANSPORTES quintero; Banana no cuenta')
        self.assertEqual(len([m for m in P.mapa(self.d) if 'nota.md' in m]), 1)
        (self.d / '.gitignore').write_text('')
        self.assertTrue(any('.gitignore' in m for m in P.mapa(self.d)))
        subprocess.run(['git', '-C', str(self.d), 'add', P.PRIVADO], check=True)
        self.assertTrue(any('git ya sigue' in m for m in P.mapa(self.d)))


    def test_privado_disfrazado(self):
        (self.d / P.PRIVADO).write_text('- Café Ñandú\n', encoding='utf-8')
        for n, t in (('a.html', 'Caf&eacute; &Ntilde;and&uacute;'), ('b.json', json.dumps('Café Ñandú')), ('c.txt', 'Cafe\u0301\n  N\u0303andu\u0301'), ('d.md', '[x](https://x.co/caf%C3%A9%20%C3%B1and%C3%BA)'), ('café-ñandú.svg', 'x'), ('e.json', r'"a\ncafé\nñandú\nb"'), ('f.html', 'Ca&shy;fé Ñan\u200bdú'), ('g.txt', 'café\u200bñandú'), ('h.html', 'café&#8203;ñandú'), ('i.html', 'café&ZeroWidthSpace;ñandú'), ('j.json', r'"café\u200bñandú"'), ('k.md', 'café%E2%80%8Bñandú'), ('l.html', 'el&#8203;ca&shy;fé&#8203;ñan&shy;dú&#8203;va')):
            (self.d / n).write_text(t, encoding='utf-8')
            self.assertEqual(len([m for m in P.mapa(self.d) if 'GRAVE' in m]), 1, n)
            (self.d / n).unlink()
        for n, cod in (('foto.jpg', 'utf-8'), ('foto2.jpg', 'latin-1'), ('foto3.jpg', 'utf-16-le')):
            for relleno in (b'\xff\xd8\x00\x00', b'\xff\xd8\x00\x00\x00'):
                (self.d / n).write_bytes(relleno + ' Café Ñandú '.encode(cod) + b'\x00\xff')
                self.assertIn('GRAVE', ' '.join(P.mapa(self.d)), (n, relleno))
            (self.d / n).unlink()
        (self.d / 'foto.png').write_bytes(b'\x89PNG\x00tEXtAuthor\x00' + 'Café Ñandú'.encode() + b'Zk9\xff')
        self.assertIn('foto.png', ' '.join(P.mapa(self.d)))
        (self.d / 'foto.png').unlink()
        (self.d / 'cv.pdf').write_bytes(b'%PDF-1.4')
        (self.d / 'x.dat').write_bytes(b'PK\x03\x04\xff\x00')
        (self.d / 'copia').mkdir()
        (self.d / 'copia' / P.PRIVADO).write_text('- x')
        (self.d / '.gitignore').write_text('/' + P.PRIVADO)
        t = '\n'.join(P.mapa(self.d))
        self.assertIn('No pude leer cv.pdf', t)
        self.assertIn('No pude leer x.dat', t)
        self.assertIn('otra copia', t)


class Leer(Caso):
    CV = """Ana Ruiz
Cédula: 1.020.304.050 | Fecha de nacimiento: 3/4/1995 | Estado civil: soltera
Calle 10 # 20-30, Bogotá | +57 324 000 1122 | ana@ejemplo.dev | github.com/ana

PERFIL PROFESIONAL
Desarrolladora backend con experiencia en datos.

EXPERIENCIA
Desarrolladora, [Tu startup / empresa], 2022 a 2024. Reduje 350 000 consultas.

HABILIDADES TÉCNICAS
Python, SQL

REFERENCIAS
Carlos Gómez, 310 000 0000
"""

    def corre(self, *a):
        return subprocess.run([sys.executable, '-B', str(R / 'portafolio.py'), *map(str, a)], capture_output=True, text=True)

    def test_leer(self):
        (self.d / 'cv.txt').write_text(self.CV, encoding='utf-8')
        x = ''.join(f'<w:p><w:r><w:t>{C.e(z)}</w:t></w:r></w:p>' for z in self.CV.split('\n'))
        with zipfile.ZipFile(self.d / 'cv.docx', 'w') as z:
            z.writestr('word/document.xml', f'<w:document><w:body>{x}</w:body></w:document>')
        for f in ('cv.txt', 'cv.docx'):
            t = self.corre('leer', self.d / f).stdout
            for malo in ('1.020', '1995', 'soltera', 'Calle 10', '324 000', 'Carlos', '310 000'):
                self.assertNotIn(malo, t, f)
            for bueno in ('ana@ejemplo.dev', 'github.com/ana', '2022 a 2024', '350 000 consultas', 'sin rellenar en el CV: [Tu startup / empresa]'):
                self.assertIn(bueno, t, f)
            self.assertIn('Bloques con contenido: resumen, experiencia, habilidades\n', t)

    def test_otros_formatos_de_datos_personales(self):
        malos = {'612 345 678': 'Madrid | 612 345 678 | a@b.es', '612 34 56 78': 'Madrid · 612 34 56 78', '5512345678': 'Cel. 5512345678', '91 1234': 'x | +54 9 11 5555 1234 | y', '4567 8901': 'x | +56 9 4567 8901', '12345678Z': 'DNI: 12345678Z', 'X1234567L': 'NIE X1234567L',
                 'GOMC900514HDFLRR09': 'GOMC900514HDFLRR09', '1990': 'Date of birth: May 14, 1990', '14 de mayo': 'Nacido el 14 de mayo de 1990', '1995-04-03': 'DOB: 1995-04-03', 'Alcalá': 'Calle Alcalá 45, Madrid', '10203040': 'C.C. No. 10203040', '3 de abril': 'F. nacimiento: 3 de abril de 1991', '304': 'CC1020304050', '5678Z': 'DNI12345678Z', '050': 'Cédula: 1,020,304,050', '1992': 'Nacida en Cali, Colombia, el 3 de abril de 1992', '2001': 'Born: March 5, 2001', '1122': 'Tel3240001122', '3333': 'Tel: 324,000,3333', 'GOMC900514AB1': 'GOMC900514AB1', '678.901': 'Rut: 12.678.901-k', '345 678': 'r.u.n. 12 345 678-9', '900514': 'rfc: gomc-900514-ab1', 'AB2': 'GOMC 900514 AB2', '05 / 1993': 'DOB: 14 / 05 / 1993', '1994': 'Born 14th-May-1994', "'88": "Edad y fecha: nacimiento 3/abr/'88", '7654321': 'Tel:               7654321', '7654322': 'Teléfono\n7654322', '7654323': 'Tel. : 7654323', '5555 1234': 'Tel. # 5555 1234', '1996': 'Nacimiento: 14  de  mayo  de  1996', '1997': 'Born: May  14,  1997', '901.234': 'RUT N° 8.901.234-5', '902.345': 'RUN número 18.902.345–6'}
        for malo, linea in malos.items():
            (self.d / 'x.txt').write_text(linea + '\nEXPERIENCIA\nDesarrolladora en Faro de 2019 a 2023, con 250 000 usuarios y 1.200.000 consultas diarias en producción.\nREFERENCIAS\n[Pedro Gil 77]\n', encoding='utf-8')
            t = self.corre('leer', self.d / 'x.txt').stdout
            self.assertNotIn(malo, t, linea)
            self.assertNotIn('Pedro', t)
            self.assertIn('de 2019 a 2023, con 250 000 usuarios y 1.200.000 consultas', t)

    def test_no_se_lleva_lo_que_no_es_personal(self):
        t = 'Implementé RFC 7231 y RFC 9110. We run 5 teams. Python 3.12, 99,95 % de disponibilidad. Reduje de 1200 a 300 ms en 2023-2024. ISO 27001. v2.10.3'
        (self.d / 'x.txt').write_text('EXPERIENCIA\n' + t + '\n', encoding='utf-8')
        self.assertIn(t, self.corre('leer', self.d / 'x.txt').stdout)

    def test_avisa_de_numeros_largos_que_quedan(self):
        (self.d / 'x.txt').write_text('EXPERIENCIA\nDesarrolladora de 2019 - 2023 en Faro, con equipos de varios países.\nExpediente 77-4411-90-2\n', encoding='utf-8')
        t = self.corre('leer', self.d / 'x.txt').stdout
        self.assertIn('REVISA este número, puede ser un dato personal: 77-4411-90-2', t)
        self.assertEqual(t.count('REVISA'), 1)

    def test_lo_oculto_no_se_publica(self):
        for pl in C.PLANTILLAS:
            self.c['sitio'].update(plantilla=pl, bloques=['experiencia'])
            avisos = self.haz()
            todo = ''.join(f.read_text(encoding='utf-8') for f in (self.d / 'docs').rglob('*') if f.suffix in ('.html', '.txt'))
            for x in ('vera@ejemplo.dev', 'github.com/ejemplo', 'linkedin'):
                self.assertNotIn(x, todo, pl)
            self.assertFalse((self.d / 'docs/img/rutas.svg').exists(), pl)
            self.assertIn('rutas.svg', ' '.join(avisos))
            self.assertTrue((self.d / 'docs/img/vera.svg').exists(), pl)

    def test_leer_lo_que_no_se_puede(self):
        (self.d / 'a.txt').write_text('hola')
        (self.d / 'b.docx').write_text('no es un zip')
        (self.d / 'c.xyz').write_text('x')
        for f in ('a.txt', 'b.docx', 'c.xyz', 'nada.pdf'):
            r = self.corre('leer', self.d / f)
            self.assertEqual((r.returncode, 'Traceback' in r.stderr), (1, False), f)

    def test_elegir_bloques(self):
        self.haz()
        self.assertEqual(self.corre('bloques', self.d, 'experiencia', 'proyectos').returncode, 0)
        d = json.loads((self.d / 'contenido.json').read_text(encoding='utf-8'))
        self.assertEqual((d['sitio']['bloques'], len(d['cursos'])), (['experiencia', 'proyectos'], 2))
        self.assertIn('oculto    cursos (2)', self.corre('bloques', self.d).stdout)
        self.assertEqual(self.corre('bloques', self.d, 'inventado').returncode, 1)
        self.corre('bloques', self.d, 'todos')
        self.assertNotIn('bloques', json.loads((self.d / 'contenido.json').read_text(encoding='utf-8'))['sitio'])


class Revisar(Caso):
    def test_ejemplo_solo_pide_la_imagen(self):
        self.haz()
        n, mal = P.revisar(self.d / 'docs')
        self.assertGreater(n, 5)
        self.assertEqual({m.split(': ')[-1] for m in mal}, {'falta la imagen al compartir (og:image)'})

    def test_detecta_roturas(self):
        self.haz()
        f = self.d / 'docs/index.html'
        f.write_text(f.read_text().replace('</main>', '<a href="nada.html">x</a><a href="#nada">x</a><img src="img/vera.svg"><h1>otro</h1></main>').replace('<link rel="canonical"', '<link rel="x"'))
        (self.d / 'docs/robots.txt').unlink()
        t = '\n'.join(P.revisar(self.d / 'docs')[1])
        for x in ('Enlace roto: nada.html', '#nada', 'sin alt', 'hay 2', 'canónico', 'robots.txt'):
            self.assertIn(x, t)


class Servicios(Caso):
    def test_se_ven_en_todas_las_plantillas(self):
        for p in C.PLANTILLAS:
            self.c['sitio'].update(plantilla=p, estilo='suizo')
            self.haz()
            t = self.lee()
            for x in ('id="servicios"', 'Rescate de código', 'API documentada', 'Ya lo hice en', '?subject=Rescate%20de%20c%C3%B3digo'):
                self.assertIn(x, t, p)
        self.assertIn('makesOffer', t)
        self.assertIn('API documentada', self.lee('llms.txt'))

    def test_solo_el_nombre_es_obligatorio(self):
        self.c['servicios'], self.c['sitio'] = [{'nombre': 'Uno & dos'}], {'idiomas': ['es']}
        self.c['persona'].pop('correo')
        for p in C.PLANTILLAS:
            self.c['sitio']['plantilla'] = p
            self.haz()
            t = self.lee()
            self.assertIn('Uno &amp; dos', t)
            for x in ('Qué recibes', 'Ya lo hice', 'mailto:', 'class="prueba"'):
                self.assertNotIn(x, t, p)

    def test_proyecto_que_no_existe(self):
        self.c['servicios'][0]['proyecto'] = 'nada'
        with self.assertRaisesRegex(C.ErrorDeContenido, 'nada'):
            self.haz()

    def test_leer_propone_servicios(self):
        f = self.d / 'cv.txt'
        f.write_text('EXPERIENCIA\nDesarrolladora en Faro. Levantamiento de requisitos y despliegue con Docker en tres clientes distintos del sector.\n', encoding='utf-8')
        t = subprocess.run([sys.executable, str(R / 'portafolio.py'), 'leer', str(f)], capture_output=True, text=True).stdout
        self.assertRegex(t, r'podría ofrecer.*historias de usuario y requisitos, despliegue\n')
        f.write_text('SERVICIOS\nDespliegue con Docker para empresas pequeñas y medianas, con copias de seguridad y guía de uso.\n', encoding='utf-8')
        t = subprocess.run([sys.executable, str(R / 'portafolio.py'), 'leer', str(f)], capture_output=True, text=True).stdout
        self.assertNotIn('podría ofrecer', t)


class Crear(Caso):
    def test_nuevo_y_opciones(self):
        n, o = Path(self.t.name) / 'n', Path(self.t.name) / 'o'
        P.nuevo(n)
        self.assertTrue((n / 'construir.py').is_file())
        with self.assertRaises(SystemExit):
            P.nuevo(n)
        self.haz()
        (self.d / P.PRIVADO).write_text('- x')
        P.opciones(self.d, o, ['casos:suizo', 'ficha:editorial'])
        self.assertTrue((o / 'B/docs/index.html').is_file())
        self.assertFalse(list(o.rglob(P.PRIVADO)))


if __name__ == '__main__':
    unittest.main()
