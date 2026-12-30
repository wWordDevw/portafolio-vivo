# portafolio.md

Va en la raíz del repositorio del portafolio. Lo lee el próximo agente en lugar de volver a estudiar todo el código. Menos de una página.

```markdown
# Mapa del portafolio

Para: conseguir trabajo remoto como backend. Público: responsables de equipo.
Tono: directo, primera persona. Idiomas: español e inglés; cada texto va en los dos.

## Dónde está cada cosa
- Proyectos: `lib/content.ts`, lista `projects` (campos: name, summary, tech, url)
- Cursos: `lib/content.ts`, lista `courses`. Se pinta en `components/path.tsx`
- Skills: `lib/content.ts`, lista `skills`; el icono va en `components/icons.tsx`
- Perfil de IA: no existe todavía

## Cómo se cambia
1. Editar `lib/content.ts`. 2. `npm run build`. 3. Mirar a 390 y 1366 px.

## Publicar
`vercel deploy --prod` desde `main`. Dirección: https://...

## Decisiones
- 2026-05-02: los cursos sin proyecto van en una línea, sin tarjeta.
```

Las rutas de «Dónde está cada cosa» van entre comillas invertidas y desde la raíz: `portafolio.py mapa` comprueba que existan.

## portafolio.privado.md

Nombres y datos que no pueden publicarse, uno por línea con guion. Antes de crearlo, añádelo a `.gitignore`. En `portafolio.md` no se menciona ningún dato reservado, ni siquiera para decir que lo es.

```markdown
- Nombre del cliente
- Nombre interno del producto
```

`portafolio.py mapa` avisa si uno de esos datos aparece en un archivo del repositorio.
