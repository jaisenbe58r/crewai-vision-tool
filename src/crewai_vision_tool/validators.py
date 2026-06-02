"""Guardrails deterministas para las tareas del crew (spec 003, FR-005).

Funciones puras y sin red para poder testarlas baratas (P4). No fabrican datos:
si no hay información suficiente para comparar, no bloquean.
"""

from typing import Tuple

TOLERANCIA_RELATIVA = 0.01  # 1 %
TOLERANCIA_ABSOLUTA = 0.01


def _extraer_albaran(output):
    """Obtiene el modelo ``Albaran`` de un ``TaskOutput`` o lo devuelve tal cual."""
    return getattr(output, "pydantic", output)


def coherencia_totales(output) -> Tuple[bool, object]:
    """Comprueba que Σ ``items.total_price`` ≈ ``totals.subtotal``/``total``.

    Devuelve ``(True, output)`` cuando cuadra o no hay datos suficientes para
    comparar, y ``(False, mensaje)`` cuando hay discrepancia, para que el agente
    la refleje sin inventar el total.
    """
    alb = _extraer_albaran(output)

    items = getattr(alb, "items", None)
    totals = getattr(alb, "totals", None)
    if not alb or not items or totals is None:
        return (True, output)

    suma = sum(i.total_price for i in items if getattr(i, "total_price", None) is not None)
    ref = totals.subtotal if totals.subtotal is not None else totals.total
    if ref is None:
        return (True, output)

    if abs(suma - ref) > max(TOLERANCIA_RELATIVA * abs(ref), TOLERANCIA_ABSOLUTA):
        return (
            False,
            f"Σitems={suma} no coincide con {ref}. Refleja la discrepancia en el reporte; no inventes el total.",
        )
    return (True, output)
