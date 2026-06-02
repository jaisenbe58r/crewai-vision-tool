# Guía de specs

Cómo se estructuran y mantienen las especificaciones en `specs/`.

## Anatomía de una spec

```
specs/NNN-slug/
├── spec.md         # WHAT/WHY: dominio, actores, user stories, FR-XXX, edge cases, éxito
├── plan.md         # HOW: arquitectura, decisiones, riesgos, pruebas, quickstart
├── research.md     # Investigación que respalda las decisiones del plan
├── data-model.md   # Entidades, atributos, invariantes, relaciones
├── quickstart.md   # Pasos reproducibles para verificar end-to-end
├── tasks.md        # Trabajo verificable agrupado por user story
└── contracts/      # Esquemas/IO (p. ej. albaran.schema.json) — si aplica
```

Mínimo operable: `spec.md`, `plan.md`, `tasks.md`. El resto según la feature.

## Numeración

- Prefijo incremental de 3 dígitos (`001`, `002`, …). No se reutilizan números.
- El siguiente disponible está indicado en `specs/README.md` (hoy: **002**).
- La skill `sdd-bootstrap` calcula el `NNN` automáticamente.

## Convenciones de contenido

- **Trazabilidad:** cada requisito es `FR-XXX`; tasks, plan y commits lo referencian.
- **Medible:** criterios de éxito con umbrales (`CE-X`), no "rápido"/"preciso".
- **Honestidad:** lo desconocido es `[NEEDS CLARIFICATION: ...]`, no una suposición silenciosa.
- **Estados:** `draft` → `review` → `ready` → `done` (en el encabezado del `spec.md` y en el índice).

## Plantillas

Se generan desde `.specify/templates/overrides/`. No edites las plantillas base que pudiera
instalar Spec Kit; personaliza solo en `overrides/` (lo refuerza el hook `protect_paths.py`).

## Ejemplo de referencia

`specs/001-extraccion-albaranes/` es la spec fundacional del dominio. Úsala como modelo de
estilo y nivel de detalle al crear nuevas specs.

## Checklist rápido antes de pasar a plan

Ejecuta la skill `spec-quality-review`. Veredicto **PASS** y cero `[NEEDS CLARIFICATION]`
bloqueantes son condición para avanzar.
