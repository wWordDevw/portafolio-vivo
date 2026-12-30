# Portafolio vivo: diseño (2026-12-29, pendiente de aprobación)

## Para qué
Que un desarrollador le diga a su agente «añade este curso / proyecto / skill» y el agente ya sepa cómo es su portafolio, dónde va y cómo publicarlo. Si no tiene portafolio, lo crea. Lo que lo distingue: muestra cómo trabaja con IA, con pruebas.

**Público:** desarrolladores con GitHub. **Más adelante:** otros oficios, recuento mensual, LinkedIn.
**No hace:** publicar sin permiso, inventar cifras, copiar portafolios ajenos, inflar («experto en IA», barras de porcentaje).

## Caminos
1. **Conectar.** Lee el repo y guarda `portafolio.md` en su raíz: dónde está cada contenido, campos, idiomas, tono, orden de construir y publicar, y lo que no se puede contar. En cada uso comprueba que las rutas del mapa sigan existiendo; si no, lo corrige. Lo que no se puede contar va en `portafolio.privado.md`, fuera de git: escribir nombres reservados en un repo público sería filtrarlos.
2. **Añadir.** Saca los datos de la fuente (repo, enlace, certificado) y pregunta solo lo que falte. Decide si es ficha, línea o sustitución. Revisa datos privados. Enseña el resultado, y publica con el sí.
3. **Crear.** Objetivo, 3 o 4 trabajos y sus pruebas; después plantilla y estilo, vistos con su contenido real.
4. **Revisar.** Título, descripción, canonical, imagen al compartir, sitemap, datos estructurados ProfilePage/Person, llms.txt, enlaces rotos, móvil, teclado y contraste.

## Perfil de IA
- Postura: una frase sobre cómo usa la IA y de qué responde.
- Por proyecto: **qué decidí, qué delegué, cómo lo comprobé**. Se pregunta; nunca se deduce ni se rellena.
- Skills y flujos instalables.
- Cursos: unidos a lo que se construyó con ellos; sin eso, una línea.
- Cifras solo si tienen fuente.

## Plantillas
Todas leen el mismo `contenido.json`. Cambiar de plantilla no obliga a reescribir nada.

| Plantilla | Para quién | Primera pantalla |
|---|---|---|
| `ficha` | Busca empleo | Nombre y menú fijos; experiencia y proyectos al lado |
| `servicios` | Busca clientes | Qué resuelve, disponibilidad y contacto |
| `casos` | Construye con IA | Postura y proyectos con decidí / delegué / comprobé |
| `taller` | Publica herramientas o skills | Catálogo con instalación a la vista |
| `una-hoja` | Está empezando | Texto breve y 2 o 3 trabajos bien contados |

Piezas comunes: página de proyecto, perfil de IA, cursos, trayectoria, contacto, 404, claro/oscuro e idiomas opcionales. Los bloques sin contenido no se muestran.

## Cómo se construye: opciones
- **A. Generador propio (elegida como propuesta).** Un script de Python sin dependencias convierte `contenido.json` en HTML estático. Va en GitHub Pages o Vercel, el SEO sale completo y no hay paquetes que actualizar. Contra: menos familiar que React.
- **B. Next.js.** Familiar y flexible, pero cada portafolio carga con dependencias que mantener.
- **C. Astro.** Buen punto medio; añade Node y una herramienta que aprender.

Solo afecta a los portafolios nuevos. «Conectar» y «añadir» respetan la tecnología que ya tenga cada uno.

## Aspecto
Las plantillas usan las mismas variables que Estilo web y traen 6 estilos incluidos, para funcionar sin instalar nada más. Con Estilo web instalada, se pueden usar los demás.

## Orden de trabajo
1. Conectar y añadir. 2. `contenido.json`, generador y plantillas. 3. Crear. 4. Revisar.

## Cómo sabremos que funciona
- Añadir un curso y un proyecto a portafolio-v2 (Next.js) y a otro portafolio abierto con otra tecnología, en copias.
- Comparar agentes con y sin la skill.
- Cinco plantillas por seis estilos, a 390 y 1366 px, sin desbordes, errores ni fallos de contraste.
- Casos trampa: nombre de cliente privado, curso sin proyecto, dato que falta, mapa desactualizado.

## Referencias
Estructura: brittanychiang.com, robinwieruch.de, mldangelo.com, delba.dev. IA: marcuss.pro, santifer.io, waqas01cp.github.io, rubenmarcus.dev, hultberg.org/use-of-ai. Sirven para aprender el planteamiento; no se copia su código, texto ni aspecto.
