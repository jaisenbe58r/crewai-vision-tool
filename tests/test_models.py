"""Tests del esquema null-honesto (spec 003/004 FR-001). Sin red ni crewai."""

from crewai_vision_tool.models import (
    Albaran,
    AlbaranRaw,
    Client,
    DocumentInfo,
    Delivery,
    Item,
    ItemRaw,
    Totals,
)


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


# --- FR-001: coerción de tipos ---

def test_item_quantity_coerce_desde_string():
    item = Item(description="P", quantity="2", unit_price="2.5", total_price="5.0")
    assert item.quantity == 2.0
    assert item.unit_price == 2.5
    assert item.total_price == 5.0


def test_document_info_acepta_dict_anidado():
    alb = Albaran(document_info={"number": "A-9"})
    assert isinstance(alb.document_info, DocumentInfo)
    assert alb.document_info.number == "A-9"
    assert alb.document_info.type == "albarán"


# --- FR-001: serialización (model_dump) ---

def test_albaran_serializa_y_reparsea_identico(albaran_fixture):
    alb = Albaran(**albaran_fixture)
    dumped = alb.model_dump()
    assert dumped["items"][0]["confidence"] == "alto"
    assert dumped["totals"]["total"] == 48.4
    assert Albaran(**dumped) == alb


def test_albaran_raw_dump_no_incluye_confidence(albaran_raw_fixture):
    raw = AlbaranRaw(**albaran_raw_fixture)
    dumped = raw.model_dump()
    assert all("confidence" not in item for item in dumped["items"])


# --- FR-001: herencia e invariantes estructurales ---

def test_item_hereda_de_itemraw():
    assert issubclass(Item, ItemRaw)
    assert issubclass(Albaran, AlbaranRaw)


def test_subobjetos_por_defecto_no_son_none():
    alb = Albaran()
    assert isinstance(alb.client, Client)
    assert isinstance(alb.totals, Totals)
    assert isinstance(alb.delivery, Delivery)
