# Specs — Índice

Catálogo de especificaciones (Spec-Driven Development). Cada feature vive en `NNN-slug/`
con `spec.md`, `plan.md`, `tasks.md` y, según aplique, `research.md`, `data-model.md`,
`quickstart.md` y `contracts/`. Lee la guía en `docs/specs-guide.md`.

## Cómo crear una nueva spec

1. Usa la skill `sdd-bootstrap` (calcula el siguiente `NNN` y crea el esqueleto desde
   `.specify/templates/overrides/`).
2. Redacta con `write-spec` y `domain-modeling`; revisa con `spec-quality-review` (PASS).
3. Planifica con `technical-planning` y fragmenta con `task-breakdown`.

Numeración: incremental de 3 dígitos, sin reutilizar. El siguiente disponible es **005**.

## Catálogo

| ID | Slug | Título | Estado | Artefactos |
| --- | --- | --- | --- | --- |
| 001 | extraccion-albaranes | Extracción y estructuración de albaranes desde imágenes | ready | spec, plan, research, data-model, quickstart, tasks, contracts |
| 002 | fix-crew-config | Corrección de configuración del crew (parámetros ignorados y tarea multiobjetivo) | done | spec, plan, tasks |
| 003 | esquema-null-honesto | Esquema `Albaran` null-honesto y coherencia en consolidación | done | spec, plan, data-model, tasks, contracts |
| 004 | bateria-de-tests | Batería de tests unitarios + e2e (mockeado CI y real gated) | ready | spec, plan, tasks |

## Estados

`draft` → `review` → `ready` → `done`. Una spec no pasa a `ready` sin PASS en `spec-quality-review`,
ni a implementación con `[NEEDS CLARIFICATION]` bloqueantes sin resolver.
