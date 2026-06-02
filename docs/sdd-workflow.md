# Flujo Spec-Driven Development (SDD)

Cómo evolucionamos el producto: **spec → plan → tasks → implementación → validación**.
Inspirado en [Spec Kit](https://github.com/github/spec-kit), adaptado a este repo vía `.specify/`.

## Principio

La especificación es la fuente de verdad: define **qué** y **por qué** antes de decidir **cómo**.
Ningún cambio funcional entra sin spec (constitución P1).

## Etapas

```
┌──────────┐   ┌────────┐   ┌────────┐   ┌──────────────┐   ┌────────────┐
│  spec.md │──▶│ plan.md│──▶│tasks.md│──▶│implementación│──▶│ validación │
│ WHAT/WHY │   │  HOW   │   │ trabajo│   │  por historia │   │  evidencia │
└──────────┘   └────────┘   └────────┘   └──────────────┘   └────────────┘
   write-spec    technical-   task-          rules/source     qa-reviewer
   domain-mod.   planning     breakdown      rules/crewai     stop_gate hook
        │
        ▼
 spec-quality-review (PASS obligatorio)
```

1. **Spec** (`write-spec`, `domain-modeling`): dominio, actores, user stories, FRs, edge cases,
   criterios de éxito medibles. Sin HOW. Marca dudas con `[NEEDS CLARIFICATION]`.
2. **Gate de calidad** (`spec-quality-review`): debe dar **PASS**. Sin clarificaciones bloqueantes.
3. **Plan** (`technical-planning`): arquitectura, decisiones con alternativas, riesgos, pruebas,
   quickstart. Investigación en `research.md`, datos en `data-model.md`, IO en `contracts/`.
4. **Tasks** (`task-breakdown`): trabajo verificable agrupado por user story; `[P]` paralelizables.
5. **Implementación**: por historia, empezando por la P1 hasta dejarla completable end-to-end.
   Cumple `.claude/rules/source.md` y `.claude/rules/crewai.md`.
6. **Validación**: Definición de hecho de `CLAUDE.md` + evidencia real. Revisa con `qa-reviewer`
   (y `security-reviewer` si aplica). El Stop hook exige que `src/` compile.

## Cómo arrancar una feature

Usa la skill `sdd-bootstrap` (crea `specs/NNN-slug/` desde `.specify/templates/overrides/` y
actualiza `specs/README.md`). Numeración incremental de 3 dígitos; el siguiente disponible es **002**.

## Relación con Spec Kit

`.specify/memory/constitution.md` (principios) + `.specify/templates/overrides/` (plantillas de este
repo) son compatibles con el CLI oficial. Si se instala (`uvx ... specify init --here --ai claude`),
mantén nuestras plantillas en `overrides/` y documenta aquí los **nombres reales** de los comandos
que exponga la instalación; no los hardcodees sin comprobarlos. Ver `.specify/README.md`.

## Reglas de oro

- WHAT/WHY y HOW separados siempre.
- Trazabilidad FR-XXX en plan, tasks, código y commits.
- Criterios de éxito medibles, no adjetivos.
- Nada "hecho" sin evidencia ejecutada.
