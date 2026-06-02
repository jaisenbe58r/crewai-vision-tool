# Quickstart 001 — Probar la extracción de albaranes

> Pasos reproducibles para verificar la feature de punta a punta.

## Requisitos

- Python `>=3.10,<3.14` y `uv` instalados.
- `OPENAI_API_KEY` en `.env` (copia de `.env.example`).
- Opcional: Tesseract y/o Ollama (`ollama pull llama3.2-vision`). Sin ellos, esos motores se omiten.

## 1. Instalar y configurar

```bash
uv sync
copy .env.example .env   # Windows  (Linux/macOS: cp .env.example .env)
# edita .env y añade OPENAI_API_KEY
```

## 2. Verificación barata (sin coste de OCR/LLM)

```bash
python -m compileall src           # sintaxis OK
python -m json.tool specs/001-extraccion-albaranes/contracts/albaran.schema.json > NUL
```

## 3. Diagnóstico de motores OCR

```bash
uv run python examples/check_ocr_tools.py input/image_test_1.png
```

## 4. Ejecución end-to-end

```bash
crewai run
# o una imagen concreta:
uv run python -m crewai_vision_tool.main input/image_test_1.png
```

## 5. Resultado esperado

En `output/`:
- `extracted_text_{ollama,tesseract,easyocr}.txt` — texto por motor (FR-001).
- `albaran_analysis_{ollama,tesseract,easyocr}.json` — JSON por motor (FR-003).
- `document_final.json` — albarán consolidado conforme al esquema (FR-007, FR-009).
- `validation_report.md` — discrepancias, decisiones y confianza (FR-008).

## 6. Criterios de aceptación rápidos

- [ ] `document_final.json` valida contra `contracts/albaran.schema.json`.
- [ ] No hay campos inventados (los ausentes son `null`).
- [ ] Todos los `items` llevan `confidence`.
- [ ] Quitar un motor (p. ej. no tener Ollama) no aborta el pipeline.
