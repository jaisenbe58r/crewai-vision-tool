# Checklist NNN — <propósito>

> Lista de verificación reutilizable (calidad de spec, pre-merge, release…). Marca PASS/FAIL
> con evidencia. Cualquier FAIL bloqueante ⇒ veredicto global FAIL.

## Contexto
- **Spec:** specs/NNN-slug/
- **Tipo:** spec-quality \| pre-merge \| release
- **Fecha:** YYYY-MM-DD

## Ítems
### Spec / alcance
- [ ] WHAT/WHY sin HOW filtrado.
- [ ] User stories independientes y priorizadas.
- [ ] `FR-XXX` atómicos y verificables.
- [ ] Edge cases con comportamiento esperado.
- [ ] Criterios de éxito medibles.
- [ ] Sin `[NEEDS CLARIFICATION]` pendientes.

### Implementación / calidad
- [ ] Cambios trazables a `FR-XXX`.
- [ ] `python -m compileall src` pasa.
- [ ] JSON/YAML tocados válidos.
- [ ] Docs/README alineados.
- [ ] Evidencia de verificación adjunta.

### Constitución
- [ ] Cumple P1…P8 (`.specify/memory/constitution.md`).

## Veredicto
```
VEREDICTO: PASS | FAIL
BLOQUEANTES: <lista o "ninguno">
EVIDENCIA: <salidas/citas>
```
