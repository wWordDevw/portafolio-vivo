# Portafolio vivo

Una skill para que tu portafolio de desarrollo no se quede viejo. Le dices «añade este curso» o «sube este proyecto» y ya sabe dónde va, qué preguntarte y cómo enseñarlo. Si no tienes portafolio, lo crea a partir de tu hoja de vida y tu GitHub.

![Tres de las ocho plantillas: el hilo, la galería y el plano](docs/img/plantillas.webp)

## Instalar en Claude Code

    git clone https://github.com/wWordDevw/portafolio-vivo.git ~/.claude/skills/portafolio-vivo

Abre una sesión nueva. Necesita Python 3.9 o más nuevo. Para leer hojas de vida en PDF hace falta además `pdftotext` (paquete `poppler-utils`) o `pypdf`; con Word y texto no hace falta nada.

## Cómo se usa

Se lo pides a Claude con tus palabras. No hay comandos que aprender.

### Crear tu portafolio desde tu hoja de vida

> Créame un portafolio con mi hoja de vida, está en ~/Documentos/cv.pdf. Busco trabajo remoto.

1. **Lee tu CV** (PDF, Word, ODT o texto) y quita teléfono, documento, dirección, nacimiento y referencias.
2. **Te propone los bloques** que tienen contenido: proyectos, experiencia, habilidades, educación, cursos, idiomas… Tú quitas, añades o cambias el orden. Solo el nombre es obligatorio.
3. **Te hace pocas preguntas** sobre tu mejor trabajo: qué hiciste y cómo sabes que funciona.
4. **Te enseña dos o tres diseños** con tus textos para que elijas.
5. **Lo monta y lo revisa.** Se publica cuando tú digas.

### Ofrecer tus servicios

> Quiero conseguir clientes. ¿Qué servicios podría ofrecer con mi experiencia?

Busca en tu hoja de vida lo que ya sabes hacer y te propone una lista. Cada servicio cuenta **qué problema resuelve, qué recibe el cliente y dónde ya lo hiciste**, con un enlace para preguntarte. Se ve en las ocho plantillas y es opcional.

![El bloque de servicios en las plantillas servicios y plano](docs/img/servicios.webp)

### Mantener el que ya tienes

Sirve con cualquier tecnología. Abre Claude Code en la carpeta de tu portafolio y dile:

> Añade el curso que acabo de terminar.

> Sube este proyecto a mi portafolio: ~/proyectos/rutas

> Pon experiencia antes que proyectos y quita los idiomas.

La primera vez lee el repositorio y guarda un mapa en `portafolio.md`, para no tener que estudiarlo de nuevo.

### Revisar que te encuentren

> ¿Qué le falta a mi portafolio para salir en Google? Es https://tu-sitio.dev

Mira buscadores, enlaces rotos, imágenes e idiomas, y dice qué corregir.

### Enseñar cómo trabajas con IA

Es opcional y te pregunta antes. Cada proyecto puede contar **qué decidiste, qué delegaste en la IA y cómo lo comprobaste**.

## Diseños

Hay ocho plantillas. Vera Solís, la persona de las imágenes, es ficticia.

### Las tres originales

**`hilo`**: una línea recorre tu trayectoria. Se divide entre lo que decidiste tú y lo que hizo la IA, y se une al comprobar.

![Plantilla hilo: una línea se divide en «Decidí» y «Delegué en la IA» y se une en «Comprobé»](docs/img/hilo.webp)

**`galeria`**: se recorre de lado, con un cartel gigante por proyecto.

![Plantilla galería: un cartel amarillo y naranja con el nombre del proyecto en letras enormes](docs/img/galeria.webp)

**`plano`**: cada proyecto se despieza en sus tecnologías, con notas a mano.

![Plantilla plano: las tecnologías de un proyecto en capas, con notas rojas escritas a mano](docs/img/plano.webp)

### Las cinco sobrias

![Las plantillas ficha, servicios, casos, taller y una hoja, cada una con un estilo distinto](docs/img/sobrias.webp)

| Plantilla | Para qué | En la imagen |
|---|---|---|
| `ficha` | Buscar empleo: experiencia primero y una luz que sigue el cursor | Arriba, izquierda (`dark-tech`) |
| `servicios` | Buscar clientes: qué resuelves y cómo contactarte | Arriba, centro (`organico`) |
| `casos` | Contar pocos proyectos a fondo | Arriba, derecha (`editorial`) |
| `taller` | Publicar herramientas o skills | Abajo, izquierda (`neobrutalismo`) |
| `una-hoja` | Solo texto, en una columna | Abajo, derecha (`minimalismo`) |

### Estilos

Cualquier plantilla se combina con seis estilos: `minimalismo`, `editorial`, `suizo`, `organico`, `dark-tech` y `neobrutalismo`. Cambias de diseño sin reescribir nada.

## Usarla desde la terminal

También funciona sin Claude:

    python3 portafolio.py leer cv.pdf                                  # texto del CV, sin datos personales
    python3 portafolio.py nuevo ../mi-portafolio                       # crea la carpeta
    # escribe tus datos en ../mi-portafolio/contenido.json
    python3 portafolio.py bloques ../mi-portafolio proyectos contacto  # elige qué se ve y en qué orden
    python3 portafolio.py opciones ../mi-portafolio ../opciones hilo:dark-tech galeria:suizo
    python3 ../mi-portafolio/construir.py                              # genera el sitio en docs/
    python3 portafolio.py revisar ../mi-portafolio/docs

Los campos de `contenido.json` están en [guias/contenido.md](guias/contenido.md). La carpeta `docs/` se publica tal cual en GitHub Pages o Vercel.

## Tus datos

Todo ocurre en tu equipo y la herramienta no envía tu CV a ningún servicio; lo lee Claude, como cualquier archivo que le pidas abrir. El filtro reconoce los formatos habituales, no todos: repasa el texto antes de publicar.

## Probar los cambios

    python3 -m unittest discover -s pruebas
    PLAYWRIGHT=/ruta/node_modules/playwright-core CANAL=chrome node pruebas/ver.mjs

## Licencias

El código es MIT. Las tipografías son OFL y sus licencias están en `base/web/fuentes/licencias/`. Para más estilos, mira [Estilo web](https://github.com/wWordDevw/estilo-web).
