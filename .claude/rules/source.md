---
description: Reglas para el código fuente Python / CrewAI
globs:
  - "src/**/*.py"
  - "examples/**/*.py"
alwaysApply: false
---

# Reglas para código fuente

Aplica a `src/**/*.py` y `examples/**/*.py`.

## Trazabilidad SDD

- Todo cambio funcional debe responder a una spec existente. Si no la hay, créala primero.
- En el mensaje de commit / PR referencia la spec (`specs/NNN-slug`).

## Estilo y seguridad

- Python `>=3.10,<3.14`. Type hints en funciones públicas. Docstrings en español, concisos.
- No introduzcas dependencias nuevas sin justificarlo en `plan.md` y actualizar `pyproject.toml`.
- Nunca hardcodees secretos ni rutas absolutas de la máquina. Usa `os.getenv` y `.env` (no lo leas tú).
- Salidas del crew siempre bajo `output/` (ya ignorado por git). No escribas fuera de `output/`.
- Maneja la ausencia de binarios externos (Tesseract, Ollama) con errores controlados, no excepciones
  que tumben el pipeline (convención ya presente en las tools).

## CrewAI

- No edites código de agentes/tareas sin leer `.claude/rules/crewai.md`.
- Mantén modelos Pydantic (`Albaran` y anidados) como contrato de salida; cambios de esquema
  requieren actualizar `data-model.md` y `contracts/`.

## Verificación local

- Tras editar, ejecuta mentalmente/realmente `python -m compileall src` (lo refuerza el hook post-edición).
- Evita ejecutar el crew completo solo para validar sintaxis (coste de tokens/OCR). Usa compileall.
