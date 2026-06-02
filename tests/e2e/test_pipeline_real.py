"""E2E real gated (spec 004 FR-006). Ejecuta el crew sobre las imágenes de ejemplo.

Solo corre si ``RUN_E2E=1`` y ``OPENAI_API_KEY`` están presentes; en su ausencia se
salta (FR-007), para no usar red ni gastar tokens en CI (P4, P7). No comprueba la
exactitud de los campos (fuera de alcance), solo la integridad de los artefactos.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_DIR = PROJECT_ROOT / "input"


def example_images() -> list[Path]:
    if not INPUT_DIR.exists():
        return []
    return sorted(
        p for p in INPUT_DIR.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}
    )


_RUN = os.getenv("RUN_E2E") == "1" and bool(os.getenv("OPENAI_API_KEY"))

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not _RUN, reason="requiere RUN_E2E=1 y OPENAI_API_KEY"),
]

_IMAGES = example_images()


@pytest.mark.skipif(not _IMAGES, reason="no hay imágenes en input/")
@pytest.mark.parametrize("image", _IMAGES, ids=lambda p: p.name)
def test_crew_real_genera_artefactos_validos(image: Path):
    pytest.importorskip("crewai", reason="crewai no instalado")
    from crewai_vision_tool.crew import CrewaiVisionToolCrew
    from crewai_vision_tool.models import Albaran

    CrewaiVisionToolCrew().crew().kickoff(inputs={"image_url": str(image)})

    final = PROJECT_ROOT / "output" / "document_final.json"
    report = PROJECT_ROOT / "output" / "validation_report.md"

    assert final.exists(), "no se generó output/document_final.json"
    data = json.loads(final.read_text(encoding="utf-8"))
    Albaran(**data)  # debe validar como Albaran (lanza si no)

    assert report.exists(), "no se generó output/validation_report.md"
    assert report.read_text(encoding="utf-8").strip(), "el reporte está vacío"
