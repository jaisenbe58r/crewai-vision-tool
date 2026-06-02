"""Tests del esquema null-honesto (spec 003). Sin red ni crewai."""

from crewai_vision_tool.models import Albaran, AlbaranRaw, Item, ItemRaw


def test_albaran_completo_valido():
    alb = Albaran(
        document_info={"type": "albarán", "number": "A-1", "date": "2026-06-02",
                       "company": "ACME", "nif": "B123"},
        client={"name": "Cliente", "nif": "X999", "address": "Calle 1", "contact": "a@b.c"},
        items=[{"description": "Producto", "quantity": 2, "unit_price": 5.0,
                "total_price": 10.0, "confidence": "alto"}],
        totals={"subtotal": 10.0, "total": 12.1, "tax": 2.1},
        delivery={"date": "2026-06-03", "location": "Almacén"},
        notes="ok",
    )
    assert alb.items[0].confidence == "alto"
    assert alb.totals.total == 12.1


def test_albaran_todo_null_items_vacios():
    alb = Albaran()
    assert alb.items == []
    assert alb.document_info.type == "albarán"
    assert alb.document_info.number is None
    assert alb.client.nif is None
    assert alb.totals.total is None


def test_item_quantity_none_valido():
    raw = ItemRaw(description="Producto sin cantidad")
    assert raw.quantity is None
    assert not hasattr(raw, "confidence")

    item = Item(description="Producto", quantity=None)
    assert item.quantity is None
    assert item.confidence is None


def test_albaran_raw_sin_confidence():
    raw = AlbaranRaw(items=[{"description": "X", "quantity": 1}])
    assert isinstance(raw.items[0], ItemRaw)
    assert not hasattr(raw.items[0], "confidence")
