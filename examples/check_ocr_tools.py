#!/usr/bin/env python
"""Diagnóstico de las herramientas OCR locales.

Ejecuta cada motor OCR sobre una imagen de ejemplo y muestra un resumen del
texto extraído y del tiempo empleado. Útil para verificar que las dependencias
están correctamente instaladas antes de lanzar el crew completo.

Uso:
    python examples/check_ocr_tools.py [ruta_imagen]
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crewai_vision_tool.tools.tools_local_ocr import (  # noqa: E402
    EasyOCRTool,
    PaddleOCRTool,
    TesseractOCRTool,
)
from crewai_vision_tool.tools.tool_ollama_vision import OllamaVisionTool  # noqa: E402


def _preview(text: str, limit: int = 400) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[:limit] + " ..."


def run_tool(name: str, func) -> bool:
    print(f"\n[*] Probando {name} ...")
    start = time.time()
    try:
        result = func()
        elapsed = time.time() - start
        print(f"[OK] {name} completado en {elapsed:.2f}s ({len(result)} caracteres)")
        print("-" * 60)
        print(_preview(result))
        print("-" * 60)
        return True
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] {name}: {exc}")
        return False


def main() -> None:
    image_path = sys.argv[1] if len(sys.argv) > 1 else "input/image_test_1.png"

    if not Path(image_path).exists():
        print(f"[ERROR] No se encontró la imagen: {image_path}")
        sys.exit(1)

    print("Diagnóstico de herramientas OCR")
    print("=" * 60)
    print(f"Imagen: {image_path}")

    results = {
        "EasyOCR": run_tool(
            "EasyOCR",
            lambda: EasyOCRTool()._run(
                image_path=image_path,
                languages=["es", "en"],
                detail=0,
                paragraph=False,
                gpu=False,
            ),
        ),
        "PaddleOCR": run_tool(
            "PaddleOCR",
            lambda: PaddleOCRTool()._run(
                image_path=image_path, lang="es", use_angle_cls=True
            ),
        ),
        "Tesseract": run_tool(
            "Tesseract",
            lambda: TesseractOCRTool()._run(
                image_path=image_path, lang="eng+spa", psm=6
            ),
        ),
        "Ollama Vision": run_tool(
            "Ollama Vision",
            lambda: OllamaVisionTool()._run(
                prompt="Extrae todo el texto visible de esta imagen",
                image_paths=[image_path],
                model="llama3.2-vision",
            ),
        ),
    }

    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    for tool_name, ok in results.items():
        print(f"{tool_name:15} : {'OK' if ok else 'FALLIDO'}")


if __name__ == "__main__":
    main()
