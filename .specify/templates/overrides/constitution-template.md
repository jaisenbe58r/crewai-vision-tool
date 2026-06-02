# Constitución — <proyecto>

> Plantilla override para enmendar o regenerar la constitución. Principios concretos y
> verificables, nunca placeholders. La versión sigue SemVer (ver Gobernanza).

- **Versión:** MAJOR.MINOR.PATCH
- **Ratificada:** YYYY-MM-DD
- **Última enmienda:** YYYY-MM-DD

## Principios
### P1 — <nombre>
<Regla imperativa y verificable. Evita adjetivos vagos; di qué se exige y cómo se comprueba.>

### P2 — <nombre>
<…>

## Gobernanza
- **Autoridad:** la constitución prevalece sobre prácticas ad hoc.
- **Enmiendas:** propuesta con justificación e impacto; al aceptarse se versiona.
  - MAJOR: elimina/redefine principio · MINOR: añade principio/sección · PATCH: aclaración.
- **Cumplimiento:** revisable con `spec-quality-review` y el subagent `qa-reviewer`; los hooks de
  `.claude/` refuerzan los principios automatizables.
