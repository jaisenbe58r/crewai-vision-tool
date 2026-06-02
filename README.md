# CrewAI Vision Tool

Pipeline multiagente construido con [CrewAI](https://github.com/crewAIInc/crewAI) para **extraer y estructurar albaranes (notas de entrega) a partir de imágenes**. Combina varios motores OCR (EasyOCR, Tesseract y Ollama Vision), convierte el texto en JSON validado con Pydantic y consolida los resultados con un agente validador.

## Características

- **Múltiples motores OCR** ejecutados en paralelo: EasyOCR, Tesseract y Ollama Vision (con soporte opcional para PaddleOCR y OpenAI Vision).
- **Salida estructurada con Pydantic**: el modelo `Albaran` garantiza un JSON consistente (documento, cliente, líneas de producto, totales y entrega).
- **Agente validador**: compara los tres análisis, resuelve discrepancias y produce un documento final consolidado con nivel de confianza.
- **Configuración por YAML**: agentes y tareas definidos en `config/agents.yaml` y `config/tasks.yaml`.

## Arquitectura

```
                 ┌─────────────────────────────────────────────┐
   image_url ──▶ │  Extracción (en paralelo)                   │
                 │   • Ollama Vision   • Tesseract   • EasyOCR  │
                 └───────────────┬─────────────────────────────┘
                                 ▼
                 ┌─────────────────────────────────────────────┐
                 │  Análisis → JSON `Albaran` (uno por motor)   │
                 └───────────────┬─────────────────────────────┘
                                 ▼
                 ┌─────────────────────────────────────────────┐
                 │  Validación y consolidación → documento final│
                 └─────────────────────────────────────────────┘
```

## Estructura del proyecto

```
crewai_vision_tool/
├── src/crewai_vision_tool/
│   ├── config/
│   │   ├── agents.yaml          # Definición de agentes
│   │   ├── tasks.yaml           # Definición de tareas
│   │   └── crew_config.yaml     # Metadatos de referencia
│   ├── tools/
│   │   ├── tools_local_ocr.py   # EasyOCR, PaddleOCR, Tesseract
│   │   ├── tool_ollama_vision.py# Ollama Vision (local)
│   │   ├── tool_openai_vision.py# OpenAI Vision (opcional)
│   │   ├── vision_tool.py       # Wrapper multi-OCR de conveniencia
│   │   └── custom_tool.py       # Plantilla de herramienta
│   ├── crew.py                  # Definición del crew (agentes/tareas)
│   └── main.py                  # Punto de entrada
├── examples/
│   └── check_ocr_tools.py       # Diagnóstico de los motores OCR
├── input/                       # Imágenes de ejemplo
├── output/                      # Salidas generadas (ignoradas por git)
├── .env.example
├── pyproject.toml
└── README.md
```

## Requisitos

- Python `>=3.10,<3.14`
- Una clave de **OpenAI** (`OPENAI_API_KEY`): los agentes usan `openai/gpt-4o-mini` por defecto.
- Dependencias del sistema según el motor OCR:
  - **Tesseract** (binario del SO): [Windows](https://github.com/UB-Mannheim/tesseract/wiki) · `sudo apt-get install tesseract-ocr tesseract-ocr-spa` (Linux) · `brew install tesseract tesseract-lang` (macOS).
  - **Ollama** (opcional): instala [Ollama](https://ollama.ai/) y descarga un modelo de visión: `ollama pull llama3.2-vision`.
  - **EasyOCR / PaddleOCR**: descargan sus pesos automáticamente en la primera ejecución.

> Si Tesseract u Ollama no están instalados, esos motores devuelven un mensaje de error controlado y el resto del pipeline continúa.

## Instalación

Con [uv](https://github.com/astral-sh/uv) (recomendado):

```bash
uv sync
```

O con pip:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -e .
```

Configura tus credenciales:

```bash
cp .env.example .env   # en Windows: copy .env.example .env
# edita .env y añade tu OPENAI_API_KEY
```

## Uso

Ejecutar el crew sobre la imagen por defecto:

```bash
crewai run
# o
python -m crewai_vision_tool.main
```

Procesar una imagen concreta:

```bash
python -m crewai_vision_tool.main input/image_test_1.png
```

También puedes fijar la imagen con la variable de entorno `IMAGE_URL` en tu `.env`.

### Uso programático

```python
from crewai_vision_tool.crew import CrewaiVisionToolCrew

result = CrewaiVisionToolCrew().crew().kickoff(
    inputs={"image_url": "input/image_test_1.png"}
)
print(result.raw)
```

### Diagnóstico de los motores OCR

```bash
python examples/check_ocr_tools.py input/image_test_1.png
```

## Salidas

Todas las salidas se escriben en `output/`:

| Archivo | Contenido |
| --- | --- |
| `extracted_text_{ollama,tesseract,easyocr}.txt` | Texto crudo extraído por cada motor |
| `albaran_analysis_{ollama,tesseract,easyocr}.json` | JSON estructurado por motor |
| `document_final.json` | Albarán consolidado y validado |

Esquema del JSON (`Albaran`): información del documento (número, fecha, empresa, NIF), cliente, lista de `items` (descripción, cantidad, precio unitario, total, confianza), totales (subtotal, base, IVA, total) y datos de entrega.

## Solución de problemas

- **`OPENAI_API_KEY` no configurada**: copia `.env.example` a `.env` y añade tu clave.
- **Tesseract no encontrado**: instala el binario del sistema y asegúrate de que está en el `PATH`.
- **Ollama no responde**: inicia el servicio (`ollama serve`) y descarga el modelo (`ollama pull llama3.2-vision`).
- **PaddleOCR**: es opcional y puede requerir versiones específicas; el crew no lo usa por defecto.

## Desarrollo con CrewAI Skills

Este repositorio incluye el pack oficial de [CrewAI Skills](https://docs.crewai.com/en/skills) en `.agents/skills/`, que aporta a los agentes de código (Cursor, Codex, etc.) el contexto y las convenciones de CrewAI (diseño de agentes/tareas, scaffolding y consulta de docs). Para reinstalarlo o actualizarlo:

```bash
npx skills add crewaiinc/skills
```

Las decisiones de diseño de `agents.yaml`/`tasks.yaml` siguen las guías `design-agent` y `design-task` (p. ej. `expected_output` descriptivo + `output_pydantic` para la salida tipada).

## Licencia

Distribuido bajo licencia [MIT](LICENSE).
