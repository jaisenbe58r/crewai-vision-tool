# Research 001 — Decisiones de motores y modelos

> Investigación que respalda las decisiones del `plan.md`. Hallazgos, no implementación.

## Motores OCR evaluados

| Motor | Fortalezas | Límites | Rol en el pipeline |
| --- | --- | --- | --- |
| **Ollama Vision** (LLM visión) | Entiende layout/tablas, lectura contextual | Requiere Ollama local + modelo de visión | Extractor (paralelo) |
| **Tesseract** | Maduro, rápido, offline | Sensible a contraste/ruido; sin contexto | Extractor (paralelo) |
| **EasyOCR** | Multilingüe, buena con tipografías variadas | Pesa (torch); descarga pesos | Extractor (paralelo) |
| **PaddleOCR** | Buen rendimiento en tablas | Versionado frágil | Opcional, desactivado |
| **OpenAI Vision** | Alta calidad | Coste por imagen | Opcional, desactivado |

**Conclusión:** combinar 3 motores heterogéneos (1 LLM-visión + 2 OCR clásicos) maximiza cobertura
y habilita consolidación por consenso → soporta CE-1/CE-2.

## Modelos LLM para análisis/validación

- Por defecto `openai/gpt-4o-mini`: buen coste/calidad para estructuración a JSON.
- Alternativas locales (Ollama `qwen2.5`, `mixtral`) quedan comentadas en `agents.yaml` para
  despliegues sin coste por token; pendiente medir su fidelidad frente a CE-1.

## Preguntas abiertas (alimentan las clarificaciones de la spec)

- Definir y versionar un **set de prueba** de albaranes para medir CE-1/CE-2 de forma repetible.
- Política de **moneda** cuando no es explícita en el documento.
- ¿Conviene un score numérico de confianza además de alto/medio/bajo?
