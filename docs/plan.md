# Portafolio vivo: plan

**Objetivo:** skill que conecta, amplía, crea y revisa portafolios de desarrolladores.
**Diseño:** `docs/diseno.md`. **Ejecución:** en línea, en esta sesión.

## Reglas comunes
- Python 3.9 o más nuevo, sin dependencias. Todo texto se escapa; las URL solo pueden ser http(s), mailto o relativas.
- Nada se publica sin un sí. Nada se inventa: el dato que falta se pregunta o se omite.
- Un nombre reservado nunca se escribe en un archivo que git siga.

## Archivos
- `SKILL.md`: los cuatro caminos. `guias/contenido.md`: campos. `guias/mapa.md`: formato del mapa.
- `portafolio.py`: `nuevo DESTINO`, `opciones DIR DESTINO plantilla:estilo...`, `mapa DIR`, `revisar DIR|URL`.
- `base/`: lo que se copia al crear. `construir.py` (genera `docs/`), `contenido.json`, `web/`.
- `pruebas/`: `test_portafolio.py` (unittest) y `ver.mjs` (navegador).

## Tareas
1. **Línea base:** agentes sin skill ante curso sin datos, proyecto con cliente confidencial y creación.
2. **Generador:** `construir(dir) -> list[Path]`. Pruebas: escapa HTML, rechaza `javascript:`, omite bloques vacíos, idiomas, JSON-LD válido, salida repetible, id duplicado.
3. **Plantillas:** cinco por seis estilos, claro y oscuro, 390 y 1366 px, sin avisos.
4. **`mapa` y `revisar`:** ruta que ya no existe, privado sin ignorar, término reservado en un archivo, enlace roto, imagen sin alt.
5. **SKILL.md** y repetir los escenarios con ella.

## Qué vigilar
- Texto muy largo o sin foto. Un solo proyecto, o ninguno. Sitio en subcarpeta (`usuario.github.io/repo`). Portafolio que no es React. Volver a construir no borra archivos ajenos en `docs/`.
