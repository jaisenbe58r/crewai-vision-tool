# Constitución — crewai-vision-tool

Principios no negociables que gobiernan cualquier cambio en este repositorio.
Las specs, planes, tareas y código deben cumplirlos. Si un cambio los contradice,
no se hace o requiere una enmienda explícita a esta constitución.

- **Versión:** 1.0.0
- **Ratificada:** 2026-06-02
- **Última enmienda:** 2026-06-02

## Principios

### P1 — Spec primero y trazabilidad
Ningún cambio funcional entra sin una spec en `specs/NNN-slug/`. Cada requisito tiene un
identificador `FR-XXX` que las tareas y los commits referencian. El flujo
**spec → plan → tasks → implementación → validación** no se salta.

### P2 — WHAT/WHY antes que HOW
`spec.md` describe el problema, los actores y los resultados esperados, nunca la
implementación. El detalle técnico vive en `plan.md`, `data-model.md` y `contracts/`.

### P3 — Honestidad de datos (sin alucinación)
El dominio es la extracción fiel de albaranes. Lo ausente o ilegible es `null`, nunca inventado.
Los criterios de éxito se miden sobre fidelidad (campos correctos, items completos, coherencia
de totales), no sobre fluidez del texto. Toda discrepancia entre motores se registra, no se oculta.

### P4 — Verificación real con evidencia
"Hecho" exige evidencia ejecutada (salida de comandos), no afirmaciones. Como mínimo
`python -m compileall src` y validez de los JSON/YAML tocados. Las pruebas no usan red ni
servicios de pago; mockean OCR/LLM.

### P5 — Cambios mínimos y reversibles
Se prefieren cambios pequeños, localizados y trazables. No se reescriben módulos sin justificación
en `plan.md`. No se añaden dependencias sin documentarlas y fijarlas en `pyproject.toml`.

### P6 — Seguridad de secretos y datos
Las credenciales solo viven en `.env`/entorno y jamás se commitean, loguean ni escriben a `output/`.
Las entradas externas (imágenes, texto OCR) se tratan como no confiables. La escritura de
artefactos se confina a `output/`.

### P7 — Coste y determinismo
No se quema presupuesto de tokens ni de OCR para validar sintaxis: usa `compileall` y tests
deterministas. No se sube `max_iter` ni se cambia el `llm` por defecto sin registrarlo como decisión.

### P8 — Documentación viva
`CLAUDE.md`, `docs/` y `README.md` se mantienen alineados con el código y las specs. Toda
decisión importante queda documentada en el `plan.md` correspondiente o en esta constitución.

## Gobernanza

- **Autoridad:** esta constitución prevalece sobre prácticas ad hoc. `.claude/rules/` y las skills
  la operacionalizan; si hay conflicto, gana la constitución.
- **Enmiendas:** se proponen en un `plan.md` o PR dedicado, con justificación e impacto. Al aceptarse,
  se actualiza la versión semántica y la fecha de enmienda.
  - *MAJOR*: se elimina/redefine un principio. *MINOR*: se añade un principio o sección.
  - *PATCH*: aclaraciones que no cambian el significado.
- **Cumplimiento:** revisable con la skill `spec-quality-review` y el subagent `qa-reviewer`.
  Los hooks de `.claude/` refuerzan P4 y P6 de forma automática.
