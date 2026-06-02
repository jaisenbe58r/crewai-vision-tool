# .specify — Memoria y plantillas SDD

Estructura compatible con [Spec Kit](https://github.com/github/spec-kit) que gobierna el
Spec-Driven Development de este repo.

```
.specify/
├── memory/
│   └── constitution.md          # Principios no negociables (P1…P8). Fuente de verdad.
├── templates/
│   └── overrides/               # Plantillas de ESTE repo (personalización local).
│       ├── spec-template.md
│       ├── plan-template.md
│       ├── tasks-template.md
│       ├── checklist-template.md
│       └── constitution-template.md
└── README.md
```

## Por qué overrides y no plantillas base vendorizadas

Personalizamos en `templates/overrides/` para no tocar plantillas base que pudiera instalar el
CLI oficial de Spec Kit. Así una futura `specify init` puede convivir sin sobrescribir nuestras
decisiones, y el hook `protect_paths.py` bloquea ediciones a `.specify/templates/*.md` fuera de
`overrides/`.

## Estado de Spec Kit en este repo

El CLI oficial **no está inicializado** (decisión deliberada: el entorno es Windows/PowerShell con
build pesado y queremos control determinista de la arquitectura `.claude`). La estructura aquí es
**equivalente y compatible**: `constitution.md` + plantillas listas para operar el ciclo
spec → plan → tasks.

### Cómo superponer el CLI oficial (opcional)

Si más adelante se quiere el CLI, desde la raíz del repo:

```bash
uvx --from git+https://github.com/github/spec-kit.git specify init --here --ai claude
```

Después: revisa qué comandos/plantillas reales quedan disponibles, mantén nuestras plantillas en
`overrides/` como fuente de personalización y documenta en `docs/sdd-workflow.md` los nombres
de comando reales que exponga la instalación (no los hardcodees sin comprobarlos).
