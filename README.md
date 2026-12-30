# Portafolio vivo

Una skill para que tu portafolio de desarrollo no se quede viejo. Le dices «añade este curso» o «sube este proyecto» y ya sabe dónde va, qué preguntarte y cómo enseñarlo. Si no tienes portafolio, lo crea a partir de tu hoja de vida y tu GitHub.

![Tres de las ocho plantillas: el hilo, la galería y el plano](docs/img/plantillas.webp)

## Instalar en Claude Code

    git clone https://github.com/wWordDevw/portafolio-vivo.git ~/.claude/skills/portafolio-vivo

Abre una sesión nueva y pídelo con tus palabras:

> Añade este proyecto a mi portafolio.

> Créame un portafolio, aquí está mi hoja de vida.

> ¿Qué le falta a mi portafolio para que me encuentren en Google?

Necesita Python 3.9 o más nuevo.

## Qué hace

- **Conecta:** lee tu portafolio una vez, con la tecnología que tenga, y guarda un mapa para las siguientes.
- **Añade:** saca los datos de la fuente y pregunta solo lo que no puede saber.
- **Lee tu hoja de vida** en PDF, Word o texto, quita los datos personales y propone los bloques que tienen contenido. Tú eliges cuáles se ven y en qué orden.
- **Crea:** ocho plantillas, tres de ellas con una idea propia, y seis estilos que leen el mismo archivo de contenido. Cambias de aspecto sin reescribir nada.
- **Revisa:** buscadores, enlaces rotos, imágenes e idiomas, en una carpeta o en una dirección publicada.

Si quieres enseñar cómo trabajas con IA, cada proyecto puede contar tres cosas: **qué decidiste, qué delegaste en la IA y cómo lo comprobaste**. Es opcional y ningún bloque es obligatorio.

## Usarla sin la skill

    python3 portafolio.py nuevo ../mi-portafolio
    python3 portafolio.py leer hoja-de-vida.pdf
    cd ../mi-portafolio && python3 construir.py

Los campos están en [guias/contenido.md](guias/contenido.md). El sitio sale en `docs/`, listo para GitHub Pages o Vercel.

## Probar los cambios

    python3 -m unittest discover -s pruebas
    PLAYWRIGHT=/ruta/node_modules/playwright-core CANAL=chrome node pruebas/ver.mjs

## Licencias

El código es MIT. Las tipografías son OFL y sus licencias están en `base/web/fuentes/licencias/`. Para más estilos, mira [Estilo web](https://github.com/wWordDevw/estilo-web).
