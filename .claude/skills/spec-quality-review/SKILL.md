---
name: spec-quality-review
description: "Audita la calidad de una spec antes de pasar a plan o implementacion usando un checklist estricto. Usala cuando una spec parezca lista, o como gate de revision: comprueba separacion WHAT/WHY vs HOW, independencia de user stories, edge cases, criterios medibles, trazabilidad y ausencia de placeholders. Devuelve PASS/FAIL con hallazgos accionables."
---

# Spec Quality Review

Gate de calidad para `spec.md` (y coherencia con `plan.md`/`tasks.md` si existen).

## Cómo ejecutar

Recorre el checklist; por cada ítem marca PASS/FAIL con evidencia (cita línea o sección).
Si hay cualquier FAIL bloqueante, el veredicto global es **FAIL** y no se avanza.

## Checklist

### Alcance y claridad
- [ ] Visión y problema de dominio claros, sin jerga de implementación.
- [ ] Sin detalle de HOW (clases, librerías, esquemas) filtrado en `spec.md`.
- [ ] Out of scope y supuestos explícitos.

### User stories y requisitos
- [ ] Stories independientes, priorizadas y con valor propio.
- [ ] Requisitos `FR-XXX` atómicos, numerados y verificables.
- [ ] Edge cases con comportamiento esperado (vacío, ilegible, faltante, conflicto, límites).

### Medible y trazable
- [ ] Criterios de éxito cuantificados (no adjetivos vagos).
- [ ] Trazabilidad: FRs ↔ entidades del dominio ↔ (si existen) tasks.

### Higiene
- [ ] Cero `[NEEDS CLARIFICATION]` sin resolver (o listados como bloqueantes explícitos).
- [ ] Coherencia con la constitución `.specify/memory/constitution.md`.

## Salida

```
VEREDICTO: PASS | FAIL
Bloqueantes: <lista o "ninguno">
Recomendaciones: <mejoras no bloqueantes>
```

Solo con **PASS** se habilita `technical-planning`.
