---
description: Reglas para tests
globs:
  - "tests/**/*.py"
alwaysApply: false
---

# Reglas para tests

Aplica a `tests/**/*.py`. El proyecto aún no tiene suite formal: al crear la primera, sigue esto.

## Marco y ubicación

- Usa `pytest`. Coloca los tests en `tests/`, espejando la estructura de `src/`.
- Si introduces `pytest`, añádelo como dependencia opcional de dev en `pyproject.toml`
  (`[dependency-groups]` o `optional-dependencies`), no al runtime principal.

## Qué testear primero (bajo coste, sin red ni OCR pesado)

- Validación del esquema Pydantic `Albaran` (casos válidos, campos `null`, listas de items).
- Lógica de consolidación/normalización pura (fechas, números, moneda) si se extrae a funciones.
- Parsers y utilidades deterministas. Mockea OCR, Ollama y OpenAI: **no llames a servicios reales**.

## Reglas

- Tests rápidos y deterministas. Sin acceso a red ni a APIs de pago en CI.
- Cada test referencia el `FR-XXX` o user story que cubre (trazabilidad a la spec).
- Nombra `test_<unidad>_<comportamiento>`. Un assert conceptual por test cuando sea posible.
- No marques trabajo como "hecho" alegando tests si no se han ejecutado y mostrado su salida.
