---
description: Reglas para artefactos SDD (specs y memoria de Spec Kit)
globs:
  - "specs/**/*.md"
  - ".specify/**/*.md"
alwaysApply: false
---

# Reglas para specs y memoria SDD

Aplica al editar `specs/**/*.md` y `.specify/**/*.md`.

## Separación WHAT/WHY vs HOW

- `spec.md` describe **qué** y **por qué**: dominio, actores, journeys, requisitos funcionales,
  criterios de éxito. **Prohibido** detalle de implementación (clases, librerías, esquemas de BD).
- El **cómo** vive en `plan.md`, `data-model.md`, `research.md` y `contracts/`.
- Si te ves escribiendo nombres de funciones o tecnología en un `spec.md`, muévelo al `plan.md`.

## Estructura mínima de una spec

Toda carpeta `specs/NNN-slug/` operable debe tener al menos `spec.md`, `plan.md` y `tasks.md`.
Usa SIEMPRE las plantillas de `.specify/templates/overrides/` como base, no improvises secciones.

## Calidad exigida

- User stories independientes y verificables (cada una aporta valor por sí sola).
- Edge cases explícitos (entradas vacías, OCR ilegible, datos faltantes, conflictos entre motores).
- Criterios de éxito **medibles** (no "rápido" sino "p95 < Xs"; no "preciso" sino "≥ N% campos").
- Trazabilidad: cada requisito funcional tiene un identificador (FR-001…) referenciado por las tasks.
- Marca lo desconocido como `[NEEDS CLARIFICATION: ...]`; no lo rellenes con suposiciones silenciosas.

## Numeración y trazabilidad

- Carpeta por spec con prefijo incremental de 3 dígitos. No reutilices números.
- `tasks.md` agrupa tareas por user story y cada tarea cita el `FR-XXX` o historia que cubre.

## Antes de cerrar

Pasa la skill `spec-quality-review` (checklist) antes de considerar una spec lista para `plan`.
No avances a implementación si quedan `[NEEDS CLARIFICATION]` sin resolver.
