# Claude Code en este repo

Cómo está configurado Claude Code y cómo aprovecharlo. La arquitectura sigue las buenas prácticas
de Claude Code y de Agent Skills: memoria mínima persistente, workflows como skills, enforcement
determinista en hooks y reglas por ruta.

## Mapa de la carpeta `.claude/`

```
.claude/
├── settings.json     # Permisos + registro de hooks
├── rules/            # Reglas path-scoped (se activan según el archivo tocado)
│   ├── specs.md      #   specs/**/*.md, .specify/**/*.md
│   ├── source.md     #   src/**/*.py, examples/**/*.py
│   ├── tests.md      #   tests/**/*.py
│   └── crewai.md     #   config/*.yaml, crew.py
├── skills/           # Workflows invocables (procedimientos reutilizables)
│   ├── sdd-bootstrap/        (efectos laterales → disable-model-invocation: true)
│   ├── write-spec/
│   ├── domain-modeling/
│   ├── technical-planning/
│   ├── task-breakdown/
│   ├── spec-quality-review/
│   └── onboarding/
├── agents/           # Subagents especializados con herramientas limitadas
│   ├── repo-researcher.md    (solo lectura)
│   ├── spec-architect.md     (edita specs/.specify)
│   ├── qa-reviewer.md        (solo lectura + verif. no destructiva)
│   └── security-reviewer.md  (solo lectura)
└── hooks/            # Scripts de enforcement (Python stdlib)
    ├── block_destructive.py  (PreToolUse / Bash)
    ├── protect_paths.py      (PreToolUse / Write|Edit|MultiEdit)
    ├── post_edit_validate.py (PostToolUse / Write|Edit|MultiEdit)
    └── stop_gate.py          (Stop)
```

## Reparto de responsabilidades

| Necesidad | Dónde vive | Por qué |
| --- | --- | --- |
| Reglas siempre activas | `CLAUDE.md` | Mínimas, persistentes, sin procedimientos largos |
| Reglas según el archivo | `.claude/rules/` | Se cargan solo cuando son relevantes (menos ruido) |
| Workflows / checklists / dominio | `.claude/skills/` | Reutilizables e invocables como comandos |
| Enforcement determinista | `.claude/hooks/` | No depende del criterio del modelo |
| Asistentes especializados | `.claude/agents/` | Aíslan contexto y limitan herramientas |

## Comandos útiles

| Comando | Para qué |
| --- | --- |
| `/memory` | Ver/editar memoria (`CLAUDE.md`, reglas) |
| `/permissions` | Revisar permisos de `settings.json` |
| `/agents` | Listar e invocar subagents |
| `/hooks` | Ver hooks registrados y su estado |
| `/context` | Inspeccionar el contexto cargado |
| `/compact` | Compactar la conversación |
| `/rewind` | Volver a un punto anterior |
| `/diff` | Revisar cambios |
| `/code-review`, `/review` | Revisión de código (si tu versión los expone) |

> Los nombres de slash commands pueden variar según la versión de Claude Code. Verifica con la
> ayuda de tu cliente; no asumas comandos que no existan.

## Hooks: qué hacen

- **`block_destructive.py`** (PreToolUse/Bash): bloquea `rm -rf`, `git push --force`, `reset --hard`,
  borrados recursivos y comandos que toquen `.env`/`.git`/`uv.lock`.
- **`protect_paths.py`** (PreToolUse/Write|Edit): impide escribir `.env`, `uv.lock`, `output/`, `.git/`
  y plantillas **base** de Spec Kit (sí permite `.specify/templates/overrides/`).
- **`post_edit_validate.py`** (PostToolUse/Write|Edit): valida sintaxis de `.py` (compile),
  `.json`, `.yaml` (si hay PyYAML) y avisa de placeholders sin resolver en specs.
- **`stop_gate.py`** (Stop): impide finalizar si `python -m compileall src` falla.

Todos los scripts son *fail-open* ante errores internos (no rompen la sesión) y solo bloquean
en las condiciones explícitas. Requieren `python` en el `PATH`.

## Skills con efectos laterales

`sdd-bootstrap` crea archivos, por eso lleva `disable-model-invocation: true`: se invoca
manualmente, no de forma automática por el modelo. El resto de skills son de conocimiento/checklist
y pueden sugerirse automáticamente.
