# Get Started

Guía de arranque para trabajar en `crewai-vision-tool` con Claude Code y SDD. Para detalle de
Claude Code ver `claude-code.md`; del flujo SDD, `sdd-workflow.md`; de specs, `specs-guide.md`.

## 1. Requisitos

- Python `>=3.10,<3.14` y [`uv`](https://github.com/astral-sh/uv).
- `OPENAI_API_KEY` (modelos por defecto: extractores `openai/gpt-5.4-mini` · analista/validador `openai/gpt-5.5`).
- Opcionales: Tesseract (binario del SO) y Ollama (`ollama pull llama3.2-vision`).

## 2. Instalación

```bash
uv sync
copy .env.example .env   # Windows  ·  cp .env.example .env (Linux/macOS)
# edita .env y añade OPENAI_API_KEY  (no edites .env con el agente)
```

## 3. Abrir el repo en Claude Code

1. Abre la carpeta del repo en Claude Code. Cargará automáticamente `CLAUDE.md` (memoria persistente)
   y `.claude/` (reglas, skills, agents, hooks, settings).
2. Comprueba el contexto activo:
   - `/memory` — ver y editar la memoria (`CLAUDE.md` y reglas).
   - `/permissions` — revisar permisos (`.claude/settings.json`).
   - `/agents` — listar subagents disponibles.
   - `/hooks` — ver hooks registrados.
   - `/context` — inspeccionar qué hay cargado en el contexto.

## 4. Ejecutar el proyecto

```bash
crewai run                                            # imagen por defecto
uv run python -m crewai_vision_tool.main input/x.png  # imagen concreta
uv run python examples/check_ocr_tools.py input/x.png # diagnóstico OCR
```

Verificación barata (sin coste de OCR/LLM ni red):

```bash
python -m compileall src   # sintaxis
uv run pytest              # tests de esquema y guardrail
```

## 5. Empezar una nueva spec (SDD)

1. Lanza la skill **`sdd-bootstrap`** → crea `specs/NNN-slug/` con el esqueleto.
2. Redacta `spec.md` con **`write-spec`**; modela datos con **`domain-modeling`**.
3. Revisa con **`spec-quality-review`** hasta obtener **PASS**.
4. Pasa a plan con **`technical-planning`** (`plan.md`).
5. Fragmenta con **`task-breakdown`** (`tasks.md`).
6. Implementa **por user story** y valida (ver §7).

## 6. De spec → plan → tasks

- La spec define **qué/por qué**; el plan, **cómo**; las tasks, **el trabajo verificable**.
- No saltes etapas (regla de `CLAUDE.md` y constitución P1). El subagent `spec-architect`
  puede redactar los artefactos por ti manteniendo la separación WHAT/WHY vs HOW.

## 7. Validar antes de cerrar

Cumple la **Definición de hecho** de `CLAUDE.md`. Como mínimo:

```bash
python -m compileall src
```

Y revisa con el subagent **`qa-reviewer`** (trazabilidad, docs, evidencia) y, si tocaste
secretos/entradas/dependencias, con **`security-reviewer`**. El **Stop hook** te impedirá
finalizar si `src/` no compila.

## 8. Retomar o limpiar contexto

- `/compact` — compacta la conversación conservando lo esencial.
- `/rewind` — deshace y vuelve a un punto anterior de la sesión.
- `/diff` — revisa los cambios hechos.
- Para retomar trabajo: relee `CLAUDE.md`, el `specs/README.md` y la spec activa.
