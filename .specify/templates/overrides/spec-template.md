# Spec NNN — <Título>

> Override local de Spec Kit para crewai-vision-tool. Solo **WHAT/WHY**: prohibido detalle de
> implementación (eso va a `plan.md`). Marca lo desconocido con `[NEEDS CLARIFICATION: ...]`.

| Campo | Valor |
| --- | --- |
| ID | NNN |
| Estado | draft \| review \| ready \| done |
| Autor | <nombre> |
| Fecha | YYYY-MM-DD |
| Principios aplicables | P1…P8 (ver `.specify/memory/constitution.md`) |

## 1. Visión / problema
<Qué necesidad de dominio resuelve y por qué importa. 3-6 líneas.>

## 2. Actores / personas
- **<Actor>** — objetivo y contexto.

## 3. User stories
> Independientes, priorizadas y con valor propio. Cada una debe poder entregarse y validarse sola.

### US1 — <título> (P1)
Como **<actor>** quiero **<capacidad>** para **<beneficio>**.
- **Criterio de aceptación:** <observable y verificable>

### US2 — <título> (P2)
…

## 4. Requisitos funcionales
> Atómicos, numerados y verificables. Referencia trazable desde `tasks.md`.

- **FR-001** — <requisito>.
- **FR-002** — <requisito>.

## 5. Edge cases
| Caso | Entrada | Comportamiento esperado |
| --- | --- | --- |
| Imagen ilegible | … | … |
| Campo ausente | … | `null` (sin inventar) |
| Conflicto entre motores OCR | … | … |

## 6. Criterios de éxito (medibles)
- <métrica con umbral, p. ej. "≥ 95% de campos obligatorios correctos en el set de prueba">
- <p95 de latencia, tasa de error, cobertura de items…>

## 7. Entidades clave (resumen)
> Vista de dominio de alto nivel. El modelo detallado va en `data-model.md`.
- <Entidad> — <propósito>.

## 8. Supuestos y límites (out of scope)
- **Supuesto:** <…>
- **Fuera de alcance:** <…>

## 9. Clarificaciones pendientes
- `[NEEDS CLARIFICATION: ...]` (vaciar antes de pasar a `plan`).
