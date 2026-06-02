---
description: Convenciones CrewAI para agents.yaml, tasks.yaml y crew.py
globs:
  - "src/crewai_vision_tool/config/*.yaml"
  - "src/crewai_vision_tool/crew.py"
alwaysApply: false
---

# Convenciones CrewAI

Aplica a la configuración del crew. Conocimiento de dominio reusable está en `.claude/skills/`
(`design-agent`, `design-task`, `getting-started`, `ask-docs`); consúltalo ante dudas de API.

## Sincronización nombre↔clave

- El nombre del método `@agent`/`@task` en `crew.py` DEBE coincidir con la clave en el YAML.
  Romper esto provoca `KeyError` en `self.agents_config[...]`.
- `agent:` dentro de una tarea debe referenciar una clave existente en `agents.yaml`.

## Tareas y salida estructurada

- `expected_output` es siempre **texto descriptivo**, nunca el nombre de una clase Pydantic.
- La salida tipada se fija en `crew.py` con `output_pydantic=Albaran` (no en el YAML).
- Dependencias entre tareas vía `context:` (lista de tareas previas).
- Las extracciones OCR son `async_execution: true`; el proceso es `Process.sequential`.

## Modelos y prompts

- `{image_url}` y demás `{variables}` se interpolan desde `kickoff(inputs={...})`. Usa una sola llave.
- No subas `max_iter` sin necesidad (coste). No cambies el `llm` por defecto sin documentarlo en `plan.md`.
- Cambios en el esquema `Albaran` ⇒ actualiza `data-model.md` y `contracts/` de la spec asociada.

## Cambios sensibles

Modificar el orden del pipeline, añadir motores OCR o cambiar el modelo de validación
son cambios funcionales: requieren spec → plan → tasks antes de tocar el código.
