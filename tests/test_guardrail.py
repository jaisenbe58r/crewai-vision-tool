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
