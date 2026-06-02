---
name: write-spec
description: "Redacta o refina el spec.md de una feature centrandote en WHAT/WHY (nunca HOW). Usala cuando tengas que escribir o mejorar la especificacion funcional de una spec en specs/NNN-slug/: vision, actores, user stories independientes, edge cases, requisitos funcionales con identificadores FR-XXX y criterios de exito medibles. No incluye detalle de implementacion (eso va a technical-planning)."
---

# Write Spec

Produce un `spec.md` claro, testeable y libre de detalle técnico.

## Principio rector

Separa estrictamente **WHAT/WHY** (la spec) de **HOW** (plan/data-model/contracts).
Si escribes nombres de clases, librerías o esquemas de BD, va al `plan.md`, no aquí.

## Estructura a rellenar (plantilla override `spec-template.md`)

1. **Visión / problema** — qué necesidad de dominio resuelve y por qué importa.
2. **Actores / personas** — quién usa o se beneficia; sus objetivos.
3. **User stories** — independientes, con valor propio, formato "Como X quiero Y para Z".
   Prioriza (P1/P2/P3). Cada una debe poder entregarse y validarse por separado.
4. **Requisitos funcionales** — lista numerada `FR-001…`, atómicos y verificables.
5. **Edge cases** — entradas vacías/ilegibles, datos faltantes, conflictos entre fuentes, límites.
6. **Criterios de éxito** — medibles (cobertura de campos, exactitud, latencia p95, tasa de error).
7. **Supuestos y límites (out of scope)** — explícitos.

## Reglas

- Marca cualquier hueco con `[NEEDS CLARIFICATION: pregunta concreta]`. No inventes.
- Cada FR debe ser comprobable por una persona ajena leyendo solo la spec.
- Lenguaje del dominio del negocio (albaranes, NIF, base imponible…), no jerga de implementación.

## Checklist antes de cerrar

- [ ] Cero referencias a implementación (clases, frameworks, tablas).
- [ ] User stories priorizadas e independientes.
- [ ] Cada FR tiene id y es verificable; cada edge case tiene comportamiento esperado.
- [ ] Criterios de éxito cuantificados.
- [ ] Sin `[NEEDS CLARIFICATION]` pendientes (o listados como bloqueantes).

Luego pasa `spec-quality-review`. Para el dominio profundo apóyate en `domain-modeling`.
