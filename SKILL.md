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
| Un proyecto | «¿Qué hiciste tú y cómo comprobaste que funciona?» y qué cambió para quien lo usa. Si enseña su uso de IA, también qué hizo la IA |
| Una skill o herramienta | Qué problema suyo la hizo nacer |
| Un trabajo | Qué dejó funcionando que antes no existía |
| Un servicio | «¿Quién te lo pide, qué se lleva al terminar y dónde ya lo hiciste?» |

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

**4. Enséñalo.** Construye, mira la página (`python3 BASE/portafolio.py mirar PÁGINA CARPETA_CAPTURAS` la captura quieta en ordenador y móvil; el movimiento de una plantilla original se ve en el navegador), ejecuta `mapa` y muestra el texto exacto que se añadió. Publica cuando diga que sí.

## Crear

**1. Pide la hoja de vida y el GitHub** en el primer mensaje, y pregunta para qué quiere el portafolio: empleo, clientes o mostrar lo que hace. Todavía no se crea ningún archivo. Pide solo lo que no haya dado; si ya dio la hoja de vida y un proyecto, haz también las preguntas del paso 3.

**2. Lee la hoja de vida con la herramienta:**

```bash
python3 BASE/portafolio.py leer hoja-de-vida.pdf    # también .docx, .odt, .txt, .md
```

Devuelve el texto sin documento, nacimiento, estado civil, dirección, teléfono ni referencias, dice qué bloques tienen contenido y avisa de textos de plantilla sin rellenar. Repasa que no quede ningún dato personal: reconoce los formatos habituales, no todos. Si señala un número con REVISA, no lo publiques sin saber qué es. Dile lo que se quitó y los huecos que haya que corregir en su CV. De una lista larga de tecnologías quedan las que aparecen en sus trabajos o proyectos. «Encargado de» se convierte en qué dejó hecho; si no lo dice, pregúntalo.

**Los bloques salen de lo que la persona tiene.** Propón la lista, en orden, y deja que quite, añada o mueva: «Con tu CV pondría proyectos, experiencia, habilidades e idiomas. No veo cursos. ¿Quitas o añades algo?». Un bloque sin contenido no se rellena ni se anuncia. Los servicios tienen su propio apartado, más abajo. Si las fechas no cuadran con lo que afirma («5 años», y empieza en 2024), avísale y no repitas la cifra. Se guarda con `portafolio.py bloques`.

**3. Elige con la persona 2 a 4 trabajos** y hazle las preguntas de «Añadir» sobre el primero. Una sola ficha bien contada vale más que seis nombres.

**4. Escribe `contenido.json`** (`BASE/guias/contenido.md`) y enseña opciones con sus textos reales:

```bash
python3 BASE/portafolio.py nuevo ../mi-portafolio
# escribe contenido.json, y después:
python3 BASE/portafolio.py opciones ../mi-portafolio ../opciones hilo:dark-tech galeria:suizo ficha:editorial
```

Dos o tres opciones que cambien de plantilla, no solo de color. Que al menos una sea original (`hilo`, `galeria` o `plano`) y otra sobria. Ábrelas en su navegador o manda capturas; una ruta a secas no basta. Recomienda una, di por qué en una línea y espera.

**5. Monta la elegida:** `sitio.plantilla` y `sitio.estilo`, `python3 construir.py`, y `python3 construir.py imagen` cuando ya haya dirección. Escribe `portafolio.md`.

**6. Revisa y publica** cuando lo pida, con GitHub Pages o Vercel.

Con «hazlo tú» o «sin preguntas»: sigue con lo que haya, enseña las opciones, monta ya la recomendada y deja las tres preguntas que más mejorarían el resultado para el final. `casos` es para quien quiere enseñar su uso de IA y ha dado su postura; en otro caso, recomienda otra.

## Servicios

Van si busca clientes o proyectos. Casi nadie los trae escritos en el CV: están repartidos por sus trabajos. `leer` propone los que se deducen; llévale de tres a cinco para que quite, cambie o añada, y publica solo los que confirme que quiere vender. Haberlo hecho una vez en un empleo no significa que lo ofrezca.

Cada servicio contesta cuatro cosas:

| Campo | Contesta | Bien | Mal |
|---|---|---|---|
| `nombre` | Qué contrato, con palabras del cliente | «Despliegue» | «Soluciones DevOps integrales» |
| `texto` | Qué problema me quita | «Llevo tu proyecto de tu computador a internet» | «Amplia experiencia en CI/CD» |
| `recibes` | Qué tengo al terminar; dos a cuatro cosas que se puedan entregar | «Lista de fallas con los pasos para repetirlas» | «Calidad y compromiso» |
| `prueba` o `proyecto` | Por qué te creo | «Ya lo hice en Rutas de reparto» | «Líder en el sector» |

- Si los servicios son pasos de un mismo proyecto (definir, construir, probar, publicar), ponlos en ese orden y di que se puede contratar uno solo.
- **Las cifras son de hoy y con fuente**, aunque el sitio aún no tenga visitas: un cliente puede preguntar por ellas en la primera llamada. Si pide poner «números alcanzables», busca con él los reales: proyectos entregados, pruebas, empresas, años. Sin cifra, vale un hecho.
- Precio, plazos, garantías y soporte son promesas: solo si las da la persona.
- Sin prueba todavía, se publica sin ella. Dile que conseguir una es lo primero.

## Cómo contar la IA

Es opcional. Va si la persona dice que quiere enseñarlo o ya lo cuenta en su sitio. Si se nota que trabaja con IA y no ha dicho nada, pregúntale una vez: «¿Quieres que se vea cómo trabajas con IA?». Sin un sí, no hay sección ni líneas de IA, y la respuesta se apunta en `portafolio.md`. Puede querer solo una de las dos: la sección general o las líneas de cada proyecto. Se eligen con los bloques `ia` e `ia-proyectos`.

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
| «Aún no lo visita nadie, pongo cifras de meta» | La primera persona que pregunte por ellas es un cliente. Solo las reales. |
| «Lo dejo con "pendiente" y que lo rellene» | Un hueco publicado resta. Lo que falta no se muestra. |
| «Creo el sitio y luego ajusta» | Elige mejor viendo dos o tres opciones con sus textos. |
| «Rehago el portafolio con la plantilla nueva» | Si ya tiene uno, se respeta su tecnología y su aspecto. |
