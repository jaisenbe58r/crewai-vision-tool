# CLAUDE.md

Reglas persistentes y siempre activas para trabajar en este repositorio con Claude Code.
Los procedimientos largos NO van aquí: viven en `.claude/skills/`. Las reglas por ruta en `.claude/rules/`.

## Visión del repo

`crewai-vision-tool` extrae y estructura **albaranes** (notas de entrega) a partir de imágenes.
Pipeline CrewAI multiagente: 3 extractores OCR en paralelo (Ollama Vision, Tesseract, EasyOCR)
→ análisis a JSON `Albaran` (Pydantic) → validación/consolidación con reporte de confianza.

- Stack: Python `>=3.10,<3.14`, gestor `uv`, framework CrewAI (`@CrewBase`), config en YAML.
- Código en `src/crewai_vision_tool/`. Specs en `specs/`. Memoria de proyecto SDD en `.specify/`.

## Comandos importantes

| Acción | Comando |
| --- | --- |
| Instalar deps | `uv sync` |
| Ejecutar crew | `crewai run` · `uv run python -m crewai_vision_tool.main <imagen>` |
| Diagnóstico OCR | `uv run python examples/check_ocr_tools.py <imagen>` |
| Compilar (sin entorno pesado) | `python -m compileall src` |
| Validar JSON/specs | hooks de `.claude/` (automático tras editar) |

> Evita `uv run ruff`/`uv run pytest`: no están configurados y forzarían un build pesado (torch).
> Para validar edición usa los hooks y `python -m compileall`. No instales linters sin pedirlo.

## Estándares de edición

- Responde y documenta en **español** (el repo está en español).
- No inventes APIs de CrewAI: ante dudas usa la skill `ask-docs` o consulta `.claude/skills/`.
- Cambios mínimos y localizados. No reescribas módulos enteros sin justificar.
- No toques `output/`, `uv.lock` ni secretos. Nunca leas ni escribas `.env`.
- Mantén `agents.yaml`/`tasks.yaml` y `crew.py` sincronizados: los nombres de método deben
  coincidir con las claves YAML (regla detallada en `.claude/rules/crewai.md`).
- Comentarios solo para intención no obvia; nunca narres el código.

## Reglas de SDD (no negociables)

El flujo de trabajo es **spec → plan → tasks → implementación → validación**. No te saltes etapas.

1. **Spec primero.** Para cualquier cambio funcional crea/actualiza una spec en `specs/NNN-slug/spec.md`
   antes de tocar código. La spec define WHAT/WHY, nunca HOW.
2. **Plan después.** El `plan.md` traduce la spec a arquitectura, decisiones y riesgos (HOW).
3. **Tasks después.** El `tasks.md` fragmenta el plan en tareas agrupadas por user story.
4. **Implementación.** Solo tras tener spec+plan+tasks aprobados. Cada tarea referencia su spec.
5. **Validación.** Nada se da por "hecho" sin verificación real (ver Definición de hecho).
6. Sigue la **constitución** del proyecto: `.specify/memory/constitution.md`.
7. Usa las plantillas de `.specify/templates/overrides/` (no las base vendorizadas).

## Cómo trabajar con specs

- Numeración: si no hay specs, empieza en `001`; si existen, usa el siguiente entero disponible.
- Una carpeta por spec: `spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`,
  `tasks.md` y `contracts/` si aplica. Índice en `specs/README.md`.
- Para redactar/refinar usa las skills `write-spec`, `domain-modeling`, `technical-planning`,
  `task-breakdown` y revisa con `spec-quality-review`.

## Definición de hecho (Definition of Done)

Un trabajo está "hecho" solo si:

- [ ] Existe spec trazable y el cambio coincide con ella (sin scope creep no documentado).
- [ ] `plan.md` y `tasks.md` actualizados si cambió el alcance.
- [ ] `python -m compileall src` pasa sin errores de sintaxis.
- [ ] YAML y JSON tocados son válidos (lo verifican los hooks post-edición).
- [ ] La documentación afectada (`docs/`, `README.md`) está alineada con el cambio.
- [ ] Hay evidencia de verificación (salida de comando, no solo afirmaciones).

## Delegación a subagents

Para investigación amplia o revisiones, delega y reduce saturación de contexto:
`repo-researcher`, `spec-architect`, `qa-reviewer`, `security-reviewer` (ver `.claude/agents/`).
