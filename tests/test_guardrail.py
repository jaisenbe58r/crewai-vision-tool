"""Tests del guardrail de coherencia de totales (spec 003, FR-005)."""

from crewai_vision_tool.models import Albaran
from crewai_vision_tool.validators import coherencia_totales


def _albaran(items, subtotal=None, total=None):
    return Albaran(
        items=[{"description": "x", "total_price": tp} for tp in items],
        totals={"subtotal": subtotal, "total": total},
    )


def test_suma_coincide_pasa():
    alb = _albaran([10.0, 5.0], subtotal=15.0)
    ok, _ = coherencia_totales(alb)
    assert ok is True


def test_suma_coincide_dentro_de_tolerancia():
    alb = _albaran([10.0, 5.05], subtotal=15.0)  # 0.33 % < 1 %
    ok, _ = coherencia_totales(alb)
    assert ok is True


def test_suma_discrepante_falla():
    alb = _albaran([10.0, 5.0], subtotal=100.0)
    ok, msg = coherencia_totales(alb)
    assert ok is False
    assert "no coincide" in msg


def test_usa_total_si_no_hay_subtotal():
    alb = _albaran([10.0, 5.0], subtotal=None, total=15.0)
    ok, _ = coherencia_totales(alb)
    assert ok is True


def test_datos_insuficientes_no_bloquea():
    sin_items = _albaran([], subtotal=50.0)
    ok, _ = coherencia_totales(sin_items)
    assert ok is True

    sin_ref = _albaran([10.0], subtotal=None, total=None)
    ok2, _ = coherencia_totales(sin_ref)
    assert ok2 is True


def test_subtotal_tiene_prioridad_sobre_total():
    # subtotal cuadra, total no: debe usar subtotal y pasar.
    alb = _albaran([10.0, 5.0], subtotal=15.0, total=999.0)
    ok, _ = coherencia_totales(alb)
    assert ok is True


def test_total_price_none_se_ignora_en_la_suma():
    alb = Albaran(
        items=[
            {"description": "a", "total_price": 10.0},
            {"description": "b", "total_price": None},
        ],
        totals={"subtotal": 10.0},
    )
    ok, _ = coherencia_totales(alb)
    assert ok is True


def test_tolerancia_absoluta_en_valores_pequenos():
    # ref pequeño: domina la tolerancia absoluta (0.01). 0.011 de desvío -> falla.
    alb = _albaran([0.5, 0.511], subtotal=1.0)
    ok, _ = coherencia_totales(alb)
    assert ok is False


def test_extrae_albaran_desde_taskoutput_like():
    # El guardrail acepta un objeto con atributo .pydantic (TaskOutput-like).
    class _TaskOutput:
        def __init__(self, alb):
            self.pydantic = alb

    alb = _albaran([10.0, 5.0], subtotal=100.0)
    ok, msg = coherencia_totales(_TaskOutput(alb))
    assert ok is False
    assert "no coincide" in msg
