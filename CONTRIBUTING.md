# Guía de contribución

Gracias por contribuir a **CrewAI Vision Tool**. Este repositorio sigue **Spec-Driven Development
(SDD)** con Claude Code: el trabajo se diseña como especificación antes de tocar código.

## Principios

Las reglas no negociables viven en [`.specify/memory/constitution.md`](.specify/memory/constitution.md)
y las convenciones de trabajo en [`CLAUDE.md`](CLAUDE.md). En resumen:

- **Spec antes que código** (P1/P2): primero el *qué/por qué* (`spec.md`), luego el *cómo* (`plan.md`)
  y el trabajo verificable (`tasks.md`).
- **Honestidad de datos** (P3): si un dato no existe, es `null`; nunca se inventa.
- **Verificación con evidencia** (P4): no se afirma "hecho" sin ejecutar las comprobaciones.
- **Cambios mínimos y reversibles** (P5).

## Flujo de trabajo

1. **Abre el repo en Claude Code** (carga `CLAUDE.md` y `.claude/`).
2. **Crea o elige una spec** en `specs/NNN-slug/` (ver [`specs/README.md`](specs/README.md) y
   [`docs/sdd-workflow.md`](docs/sdd-workflow.md)).
3. **Implementa por user story**, manteniendo el código y la spec sincronizados.
4. **Verifica** antes de cerrar (ver abajo).

## Configuración del entorno

```bash
uv sync                 # instala dependencias + grupo de desarrollo (pytest)
cp .env.example .env     # añade tu OPENAI_API_KEY (no la subas)
```

## Verificación local

Ejecuta siempre antes de proponer cambios:

```bash
python -m compileall src   # la sintaxis compila
uv run pytest              # tests de esquema (models.py) y guardrail (validators.py)
```

- Los tests **no usan red ni claves**: el esquema y el guardrail están desacoplados de CrewAI.
- El *smoke* real (`crewai run` sobre una imagen) es manual y requiere `OPENAI_API_KEY`.

## Estilo

- Python con anotaciones de tipo y `docstrings` donde aporten contexto.
- No añadas comentarios que solo narren el código; explica intención o restricciones.
- Configuración del crew en YAML; parámetros que el YAML no soporta (p. ej. `temperature`,
  `reasoning_effort`) se fijan en [`crew.py`](src/crewai_vision_tool/crew.py).
- Mantén el nombre del método de tarea/agente igual a su clave en los YAML (ver
  [`.claude/rules/crewai.md`](.claude/rules/crewai.md)).

## Commits y ramas

- Mensajes en imperativo y descriptivos del *porqué* (p. ej. `fix(crew): ...`, `feat(models): ...`).
- No subas `.env`, `uv.lock` regenerado sin querer, ni el contenido de `output/`.
