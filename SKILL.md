---
name: portafolio-vivo
description: Use when a developer wants to add something to their portfolio or personal site (a course, certificate, project, skill, job, technology), wants a portfolio created from their CV or GitHub, wants to show how they work with AI, or asks to check a portfolio's SEO. Also for "añade esto a mi portafolio", "sube este curso a mi porta", "créame un portafolio", "actualiza mi CV web", "¿qué me falta en el portafolio?".
---

# Portafolio vivo

Un portafolio convence cuando enseña qué decidió la persona y cómo se sabe que funciona. Tu trabajo es sacar eso con pocas preguntas, ponerlo en su sitio y dejar el portafolio más fácil de actualizar que antes.

`BASE` es la carpeta de este archivo. Necesita Python 3.9 o más nuevo.

## Qué camino seguir

| Situación | Camino |
|---|---|
| El portafolio no tiene `portafolio.md` | **Conectar**, y sigue con lo que pidió |
| Quiere sumar algo | **Añadir** |
| No tiene portafolio | **Crear** |
| Pregunta qué falta, por SEO o por Google | **Revisar** |

## Conectar (una vez)

Lee el repositorio y escribe `portafolio.md` como dice `BASE/guias/mapa.md`. Se escribe en el primer turno, aunque luego tengas que preguntar, y se lo dices en una frase. Lo que el repositorio no diga (para qué lo quiere, a quién le habla) se deja fuera.

Si ya existe, léelo y ejecuta `python3 BASE/portafolio.py mapa CARPETA`. Corrige lo que haya quedado viejo.

## Añadir

**1. Lee la fuente.** Repositorio, enlace, certificado o lo que haya escrito. Del código y la documentación salen los datos; lo que hizo la persona solo lo sabe ella.

**2. Pregunta lo que falta** en un solo mensaje, de una a tres preguntas, y espera la respuesta antes de escribir la ficha:

| Va a añadir | Pregunta |
|---|---|
| Un curso | «¿Qué construiste con lo que aprendiste?» y el enlace del certificado |
| Un proyecto | «¿Qué decidiste tú, qué hizo la IA y cómo comprobaste que funciona?» y qué cambió para quien lo usa |
| Una skill o herramienta | Qué problema suyo la hizo nacer |
| Un trabajo | Qué dejó funcionando que antes no existía |

Lleva una propuesta sacada de la fuente para que solo tenga que corregirla: «Por tu repositorio, parece que la IA escribió la interfaz y tú el algoritmo. ¿Es así?». Una regla en `CLAUDE.md` dice cómo se quería trabajar, no que se hiciera.

Si dice que no puede contestar o que lo hagas tú, añade solo lo comprobado, sin las líneas que faltan, y termina con las preguntas.

**Proyecto de un cliente que pide reserva:** cuéntalo por sector («una empresa de transporte»), sin nombre, cifras ni enlace al repositorio, guarda esos datos en `portafolio.privado.md` y pregunta si puede mostrarlo así.

**El sitio conserva datos de la plantilla** (nombre, empleos o textos de ejemplo): dilo antes que nada. No debe publicarse así.

**La documentación promete más de lo que hay en el código:** publica lo que hay y avísale de la diferencia.

**3. Colócalo donde se pueda encontrar.**

| Qué es | Dónde |
|---|---|
| Proyecto con decisiones y prueba | Ficha propia, con las tres líneas: **decidí, delegué, comprobé** |
| Curso con proyecto | Junto al proyecto: «Lo usé en…» |
| Curso sin proyecto | Una línea en la lista de cursos |
| Tecnología | En el proyecto donde se usó, no en una lista suelta |
| Algo mejor que lo que ya hay | Sustituye a lo más flojo. Propón cuál quitar |

Si no hay sección para ese tipo de contenido, créala con las piezas y el estilo del sitio. Un curso metido en medio de un párrafo no lo encuentra nadie, ni la próxima actualización.

Escribe en todos los idiomas del sitio y con su tono.

**4. Enséñalo.** Construye, mira la página (`python3 BASE/portafolio.py mirar PÁGINA CARPETA_CAPTURAS` la captura en ordenador y móvil), ejecuta `mapa` y muestra el texto exacto que se añadió. Publica cuando diga que sí.

## Crear

**1. Pide la hoja de vida y el GitHub** en el primer mensaje, y pregunta para qué quiere el portafolio: empleo, clientes o mostrar lo que hace. Todavía no se crea ningún archivo. Pide solo lo que no haya dado; si ya dio la hoja de vida y un proyecto, haz también las preguntas del paso 3.

**2. Saca de la hoja de vida solo lo que sirve en público.** Fuera documento de identidad, fecha de nacimiento, estado civil, dirección, teléfono y referencias. De una lista larga de tecnologías quedan las que aparecen en sus proyectos. «Encargado de» se convierte en qué dejó hecho; si no lo dice, pregúntalo.

**3. Elige con la persona 2 a 4 trabajos** y hazle las preguntas de «Añadir» sobre el primero. Una sola ficha bien contada vale más que seis nombres.

**4. Escribe `contenido.json`** (`BASE/guias/contenido.md`) y enseña opciones con sus textos reales:

```bash
python3 BASE/portafolio.py nuevo ../mi-portafolio
# escribe contenido.json, y después:
python3 BASE/portafolio.py opciones ../mi-portafolio ../opciones casos:suizo ficha:editorial taller:dark-tech
```

Dos o tres opciones que cambien de plantilla, no solo de color. Ábrelas en su navegador o manda capturas; una ruta a secas no basta. Recomienda una, di por qué en una línea y espera.

**5. Monta la elegida:** `sitio.plantilla` y `sitio.estilo`, `python3 construir.py`, y `python3 construir.py imagen` cuando ya haya dirección. Escribe `portafolio.md`.

**6. Revisa y publica** cuando lo pida, con GitHub Pages o Vercel.

Con «hazlo tú» o «sin preguntas»: sigue con lo que haya, enseña las opciones, monta ya la recomendada y deja las tres preguntas que más mejorarían el resultado para el final. `casos` necesita la postura de la persona: sin ella, recomienda otra.

## Cómo contar la IA

- **Postura:** una frase con lo que delega y de qué responde. «Construyo con agentes y respondo por cada línea» dice algo; «experto en IA» no.
- **Comprobé** es la línea que más pesa: una prueba, una comparación, un error que encontró. Si no hubo comprobación, deja la línea fuera y dile que es lo primero que conviene conseguir.
- Lo que hizo la IA se dice sin adornos y sin disculpas.
- Cifras solo con fuente. Nada de barras de porcentaje por habilidad.
- Las skills y flujos que otros pueden instalar valen más que la lista de herramientas que usa.

## Revisar

```bash
python3 BASE/portafolio.py revisar CARPETA_CON_HTML_O_https://...   # --externos prueba también los enlaces a otros sitios
```

Sirve para cualquier tecnología; con React o similar, pásale la dirección del sitio en marcha. Después mira tú lo que el programa no ve: en cinco segundos, ¿se sabe quién es, qué hace y qué ha hecho?; ¿los enlaces llevan a algo que funciona?; ¿lo más reciente es de este año?

Da tres mejoras como mucho, empezando por la que más cambia. El SEO ayuda a que lo encuentren por su nombre; no prometas posiciones.

## Errores frecuentes

| Idea | Realidad |
|---|---|
| «Es solo un curso, lo pongo y ya» | Sin «¿qué construiste con eso?» es un diploma más. Pregunta. |
| «El repositorio ya dice qué hizo la IA» | Dice qué había. Quién decidió lo sabe la persona. |
| «Lo dejo con "pendiente" y que lo rellene» | Un hueco publicado resta. Lo que falta no se muestra. |
| «Creo el sitio y luego ajusta» | Elige mejor viendo dos o tres opciones con sus textos. |
| «Rehago el portafolio con la plantilla nueva» | Si ya tiene uno, se respeta su tecnología y su aspecto. |
