# contenido.json

Es el único archivo que se edita. Lo que quede vacío no aparece en la web. Todo texto puede ser una cadena o, con varios idiomas, `{"es": "...", "en": "..."}`.

| Bloque | Campos |
|---|---|
| `sitio` | `url` (dirección final), `plantilla`, `estilo`, `idiomas` (`es`, `en`; el primero es el principal), `oscuro`, `descripcion` (para buscadores), `bloques` (cuáles se ven y en qué orden; sin él, todo lo que tenga contenido) |
| `persona` | `nombre` (lo único obligatorio), `rol`, `frase`, `resumen`, `lugar`, `disponible`, `foto` `{src, alt}`, `correo`, `cv`, `enlaces` `[{nombre, url}]` |
| `ia` | `postura` (una frase), `flujo` `[{titulo, texto}]` |
| `proyectos` | `id` (como `mi-proyecto`), `nombre`, `resumen`, `tecnologias`, `imagen` `{src, alt}`, `problema`, `papel`, `resultado`, `ia` `{decidi, delegue, comprobe}`, `enlaces` |
| `skills` | `nombre`, `que_hace`, `instalar`, `pide`, `enlace` |
| `experiencia` | `puesto`, `empresa`, `desde`, `hasta` (vacío = actualidad), `texto`, `puntos` (lista de logros) |
| `habilidades` | `grupo`, `lista` |
| `educacion` | `titulo`, `entidad`, `desde`, `hasta`, `texto` |
| `idiomas` | `idioma`, `nivel` |
| `cursos` | `nombre`, `entidad`, `fecha`, `enlace`, `proyecto` (id del proyecto donde lo usó) |
| `servicios` | `nombre`, `texto` (qué problema resuelve), `para` (a quién le sirve), `recibes` (lista de lo que se lleva), `prueba` (un hecho comprobable), `proyecto` (id donde ya lo hizo). Solo `nombre` es obligatorio. Con `persona.correo`, cada uno lleva un enlace para preguntar |
| `notas` | `titulo`, `enlace`, `fecha` |

## Elegir bloques

Ningún bloque es obligatorio. Se ven los que tienen contenido, en el orden de la plantilla. Para elegir otros o cambiar el orden:

```bash
python3 BASE/portafolio.py bloques ../mi-portafolio                                   # qué hay, qué se ve
python3 BASE/portafolio.py bloques ../mi-portafolio proyectos experiencia contacto    # solo estos, así
python3 BASE/portafolio.py bloques ../mi-portafolio todos                             # vuelve a lo normal
```

Lo que no se elige sigue guardado en `contenido.json` y no llega a ninguna página. `ia` es la sección «Cómo trabajo con IA»; `ia-proyectos`, las líneas decidí, delegué y comprobé de cada proyecto. Sin `contacto` desaparecen de todo el sitio el correo, los enlaces y el CV. De `img/` solo se publican las imágenes que alguna página usa.

El orden del archivo es el orden en la web. Un proyecto con `problema`, `papel`, `resultado` o `ia` tiene página propia. Las imágenes van en `img/`.

## Plantillas

| Plantilla | Para quien |
|---|---|
| `ficha` | Busca empleo: experiencia primero, identidad siempre a la vista |
| `servicios` | Busca clientes: qué resuelve y cómo contactar |
| `casos` | Construye con IA: la postura es el titular y cada proyecto enseña decidí, delegué y comprobé |
| `taller` | Publica herramientas o skills: catálogo con el comando para instalar |
| `una-hoja` | Empieza o prefiere solo texto |

Con una idea propia, para quien quiere que lo recuerden:

| Plantilla | Idea | Va bien con |
|---|---|---|
| `hilo` | Una línea recorre la página de punto en punto. Si un proyecto cuenta su uso de IA, se divide en dos ramas, tú y la IA, y se une al comprobar | `dark-tech`, `suizo`; historias con varias etapas |
| `galeria` | Se recorre de lado. Cada proyecto es un cartel enorme con su color y su forma | `suizo`, `minimalismo`; de 2 a 6 proyectos con nombre corto |
| `plano` | Cada proyecto se despieza en sus tecnologías, y las decisiones van como notas a mano | `suizo`, `minimalismo`; proyectos con 3 a 8 tecnologías |

En móvil, `galeria` se lee en vertical. Con «reducir movimiento» las tres se ven completas y quietas. `ficha` tiene una luz que sigue el cursor; se nota más en `dark-tech`.

## Estilos

`minimalismo`, `editorial`, `suizo`, `organico` (los cuatro admiten `"oscuro": true`), `dark-tech` y `neobrutalismo`. Para otro, copia a `web/estilos/` el `.css` de la skill Estilo web y a `web/fuentes/` sus tipografías (`.css`, `.woff2` y, en `licencias/`, su licencia). Míralo en ordenador y móvil: esos estilos no se han probado con estas plantillas.

## Generar y publicar

    python3 construir.py           escribe docs/
    python3 construir.py imagen    crea la imagen que se ve al compartir (necesita Chrome)

- **GitHub Pages:** en el repositorio, Settings, Pages, rama `main`, carpeta `/docs`.
- **Vercel:** sin framework ni comando de construcción, carpeta de salida `docs`.
- **Dominio propio en GitHub Pages:** crea `docs/CNAME`; el generador no lo toca.
