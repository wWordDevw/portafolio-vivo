# contenido.json

Es el único archivo que se edita. Lo que quede vacío no aparece en la web. Todo texto puede ser una cadena o, con varios idiomas, `{"es": "...", "en": "..."}`.

| Bloque | Campos |
|---|---|
| `sitio` | `url` (dirección final), `plantilla`, `estilo`, `idiomas` (`es`, `en`; el primero es el principal), `oscuro`, `descripcion` (para buscadores) |
| `persona` | `nombre`, `rol` (obligatorios), `frase`, `resumen`, `lugar`, `disponible`, `foto` `{src, alt}`, `correo`, `cv`, `enlaces` `[{nombre, url}]` |
| `ia` | `postura` (una frase), `flujo` `[{titulo, texto}]` |
| `proyectos` | `id` (como `mi-proyecto`), `nombre`, `resumen`, `tecnologias`, `imagen` `{src, alt}`, `problema`, `papel`, `resultado`, `ia` `{decidi, delegue, comprobe}`, `enlaces` |
| `skills` | `nombre`, `que_hace`, `instalar`, `pide`, `enlace` |
| `experiencia` | `puesto`, `empresa`, `desde`, `hasta` (vacío = actualidad), `texto` |
| `cursos` | `nombre`, `entidad`, `fecha`, `enlace`, `proyecto` (id del proyecto donde lo usó) |
| `servicios` | `nombre`, `texto` |
| `notas` | `titulo`, `enlace`, `fecha` |

El orden del archivo es el orden en la web. Un proyecto con `problema`, `papel`, `resultado` o `ia` tiene página propia. Las imágenes van en `img/`.

## Plantillas

| Plantilla | Para quien |
|---|---|
| `ficha` | Busca empleo: experiencia primero, identidad siempre a la vista |
| `servicios` | Busca clientes: qué resuelve y cómo contactar |
| `casos` | Construye con IA: la postura es el titular y cada proyecto enseña decidí, delegué y comprobé |
| `taller` | Publica herramientas o skills: catálogo con el comando para instalar |
| `una-hoja` | Empieza o prefiere solo texto |

## Estilos

`minimalismo`, `editorial`, `suizo`, `organico` (los cuatro admiten `"oscuro": true`), `dark-tech` y `neobrutalismo`. Para otro, copia a `web/estilos/` el `.css` de la skill Estilo web y a `web/fuentes/` sus tipografías (`.css`, `.woff2` y, en `licencias/`, su licencia). Míralo en ordenador y móvil: esos estilos no se han probado con estas plantillas.

## Generar y publicar

    python3 construir.py           escribe docs/
    python3 construir.py imagen    crea la imagen que se ve al compartir (necesita Chrome)

- **GitHub Pages:** en el repositorio, Settings, Pages, rama `main`, carpeta `/docs`.
- **Vercel:** sin framework ni comando de construcción, carpeta de salida `docs`.
- **Dominio propio en GitHub Pages:** crea `docs/CNAME`; el generador no lo toca.
