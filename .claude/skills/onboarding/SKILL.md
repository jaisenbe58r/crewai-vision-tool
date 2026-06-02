---
name: onboarding
description: "Guia de arranque para una persona o agente nuevo en este repo. Usala cuando alguien pregunte como empezar, como esta organizado el proyecto, como ejecutar el crew, o como trabajar con el flujo SDD/Claude Code aqui. Resume comandos clave, estructura .claude y .specify, y enlaza la documentacion detallada en docs/."
---

# Onboarding

Pone a alguien productivo en este repo en minutos. Para el detalle completo, ver `docs/`.

## Qué es esto

`crewai-vision-tool`: pipeline CrewAI que extrae **albaranes** desde imágenes (multi-OCR →
JSON `Albaran` validado). Stack: Python + `uv` + CrewAI. Trabajamos con **SDD**
(spec → plan → tasks → implementación → validación).

## Primeros pasos

1. `uv sync` para instalar dependencias.
2. Copia `.env.example` a `.env` y añade `OPENAI_API_KEY` (no lo edites con el agente).
3. Ejecuta: `crewai run` o `uv run python -m crewai_vision_tool.main input/<imagen>`.
4. Diagnóstico OCR: `uv run python examples/check_ocr_tools.py input/<imagen>`.

## Cómo trabajamos con Claude Code

- **Memoria persistente:** `CLAUDE.md` (reglas siempre activas) + `.claude/rules/` (por ruta).
- **Workflows:** `.claude/skills/` — usa `sdd-bootstrap`, `write-spec`, `domain-modeling`,
  `technical-planning`, `task-breakdown`, `spec-quality-review`.
- **Asistentes:** `.claude/agents/` — `repo-researcher`, `spec-architect`, `qa-reviewer`, `security-reviewer`.
- **Automatización:** hooks en `.claude/settings.json` (bloqueo de acciones destructivas,
  validación post-edición, gate de finalización).

## Flujo SDD en 1 minuto

1. Nueva feature → skill `sdd-bootstrap` (crea `specs/NNN-slug/`).
2. Redacta con `write-spec` y modela con `domain-modeling`.
3. Revisa con `spec-quality-review` (debe dar PASS).
4. Planifica con `technical-planning`, fragmenta con `task-breakdown`.
5. Implementa por user story y **valida** (Definición de hecho en `CLAUDE.md`).

## Comandos Claude Code útiles

`/memory`, `/permissions`, `/agents`, `/hooks`, `/context`, `/compact`, `/rewind`, `/diff`.
Detalle en `docs/claude-code.md`.

## Documentación

`docs/get-started.md` · `docs/claude-code.md` · `docs/sdd-workflow.md` · `docs/specs-guide.md` · `specs/README.md`.
