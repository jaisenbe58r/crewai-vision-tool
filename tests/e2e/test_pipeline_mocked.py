"""E2E mockeado del pipeline (spec 004 FR-005). Determinista y sin red.

No invoca al LLM: verifica el *cableado* que controlamos en ``crew.py`` (ensamblado
de agentes/tareas, proceso, salidas estructuradas) y el entrypoint ``main.run``.
Si ``crewai`` no está instalado, el módulo se salta (FR-007).
"""

from __future__ import annotations

import sys

import pytest

pytest.importorskip("crewai", reason="crewai no instalado; crew no importable")

from crewai import Process  # noqa: E402

from crewai_vision_tool import main as main_module  # noqa: E402
from crewai_vision_tool.crew import CrewaiVisionToolCrew  # noqa: E402
from crewai_vision_tool.models import Albaran, AlbaranRaw  # noqa: E402

pytestmark = pytest.mark.e2e_mock


def _build_crew():
    return CrewaiVisionToolCrew().crew()


def test_crew_ensambla_5_agentes_8_tareas():
    crew = _build_crew()
    assert len(crew.agents) == 5
    assert len(crew.tasks) == 8
    assert crew.process == Process.sequential


def test_tareas_de_analisis_emiten_albaran_raw():
    crew = _build_crew()
    raw_tasks = [t for t in crew.tasks if getattr(t, "output_pydantic", None) is AlbaranRaw]
    final_tasks = [t for t in crew.tasks if getattr(t, "output_pydantic", None) is Albaran]
    assert len(raw_tasks) == 3
    assert len(final_tasks) == 1


def test_tarea_de_validacion_tiene_guardrail():
    crew = _build_crew()
    final = next(t for t in crew.tasks if getattr(t, "output_pydantic", None) is Albaran)
    assert getattr(final, "guardrail", None) is not None


def test_main_run_pasa_image_url_a_kickoff(monkeypatch, albaran_fixture):
    captured = {}

    class _FakeResult:
        raw = "salida-mock"
        pydantic = Albaran(**albaran_fixture)

    class _FakeCrew:
        def kickoff(self, inputs=None):
            captured["inputs"] = inputs
            return _FakeResult()

    class _FakeCrewBase:
        def crew(self):
            return _FakeCrew()

    monkeypatch.setattr(main_module, "CrewaiVisionToolCrew", _FakeCrewBase)
    monkeypatch.setattr(sys, "argv", ["prog", "input/image_test_1.png"])

    result = main_module.run()
    assert captured["inputs"] == {"image_url": "input/image_test_1.png"}
    assert result.raw == "salida-mock"
    assert result.pydantic.totals.total == albaran_fixture["totals"]["total"]
