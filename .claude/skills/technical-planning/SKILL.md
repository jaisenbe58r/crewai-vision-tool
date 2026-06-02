---
name: technical-planning
description: "Traduce una spec aprobada a un plan tecnico (plan.md): arquitectura, decisiones de diseno con alternativas, impacto en el pipeline CrewAI, riesgos, estrategia de pruebas y quickstart verificable. Usala despues de write-spec/spec-quality-review y antes de task-breakdown. Aqui SI va el HOW; consolida la investigacion en research.md."
---

# Technical Planning

Define el **cómo** de una feature ya especificada, sin empezar a implementar.

## Requisito previo

`spec.md` aprobado (sin `[NEEDS CLARIFICATION]`) y `spec-quality-review` superado.

## Estructura (`plan.md`, override `plan-template.md`)

1. **Resumen técnico** — enfoque elegido en 3-5 líneas.
2. **Arquitectura / componentes** — qué módulos de `src/crewai_vision_tool/` se tocan;
   impacto en agentes (`agents.yaml`), tareas (`tasks.yaml`), tools y orden del pipeline.
3. **Decisiones de diseño** — por cada decisión: contexto, alternativas, elección y porqué.
   Consolida hallazgos en `research.md` (p. ej. comparativa de motores OCR o LLMs).
4. **Modelo de datos** — referencia a `data-model.md` (usa `domain-modeling`).
5. **Contratos** — si hay IO/interfaces nuevas, define `contracts/` (esquemas JSON, firmas).
6. **Riesgos y mitigaciones** — dependencias externas (Tesseract/Ollama/OpenAI), coste, latencia.
7. **Estrategia de pruebas** — qué se valida sin red/OCR pesado (ver `.claude/rules/tests.md`).
8. **Quickstart verificable** — pasos exactos para probar la feature de punta a punta.

## Reglas de este repo

- Dependencias nuevas se justifican aquí y se reflejan en `pyproject.toml`.
- No cambies el `llm` por defecto ni el orden del pipeline sin registrarlo como decisión.
- Mantén el plan trazable: cada componente atiende a uno o más `FR-XXX`.

## Checklist

- [ ] Toda decisión relevante documentada con alternativas.
- [ ] Riesgos con mitigación.
- [ ] Estrategia de pruebas concreta y barata.
- [ ] Quickstart reproducible. Listo para `task-breakdown`.
