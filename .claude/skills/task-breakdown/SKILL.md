---
name: task-breakdown
description: "Fragmenta un plan tecnico en tasks ejecutables agrupadas por user story (tasks.md). Usala despues de technical-planning. Cada tarea es pequena, verificable, trazable a un FR-XXX y a su historia, con criterio de aceptacion y marca de paralelizable. Ordena para entregar valor por historia, no por capa tecnica."
---

# Task Breakdown

Convierte `plan.md` en `tasks.md`: unidades de trabajo pequeñas y verificables.

## Requisito previo

`plan.md` completo y coherente con la spec.

## Cómo fragmentar

- **Agrupa por user story** (P1, P2, P3…), no por capa técnica. Cada grupo debe entregar
  valor de forma independiente y poder validarse solo.
- Dentro de cada historia, ordena por dependencia. Marca con `[P]` las tareas paralelizables.
- Cada tarea: id `T-NNN`, descripción accionable, `FR-XXX` que cubre, criterio de aceptación,
  archivos/áreas afectadas y cómo verificarla.
- Incluye tareas de validación (tests, smoke-check, quickstart) dentro de cada historia,
  no al final como un bloque separado.

## Formato (override `tasks-template.md`)

```
## US1 — <historia> (P1)
- [ ] T-001 [P] <accion> — cubre FR-001 — verif: <comando/criterio>
- [ ] T-002      <accion> — cubre FR-002 — verif: <comando/criterio>
```

## Reglas

- Ninguna tarea sin trazabilidad a un FR o historia.
- Primero la historia de mayor prioridad debe quedar completable end-to-end.
- La validación (`python -m compileall src`, tests, quickstart) es parte de la tarea, no opcional.

## Checklist

- [ ] Todas las historias del plan tienen tareas.
- [ ] Cada tarea es pequeña (idealmente < medio día) y verificable.
- [ ] Paralelizables marcadas con `[P]`.
- [ ] La P1 entrega valor por sí sola.
