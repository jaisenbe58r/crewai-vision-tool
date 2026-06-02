"""Sincronía entre los modelos Pydantic y los contratos JSON (spec 004 FR-003).

Detecta deriva esquema↔contrato comparando nombres de propiedades e invariantes
(`required`). No valida nullabilidad por diseño: los modelos usan subobjetos
``default_factory`` (nunca ``None``) mientras el contrato admite ``null``; esa
divergencia es intencional y está fuera del alcance de este test.
"""

from crewai_vision_tool.models import (
    Albaran,
    AlbaranRaw,
    Client,
    Delivery,
    DocumentInfo,
    Item,
    ItemRaw,
    Totals,
)


def _props(schema: dict) -> set:
    return set(schema.get("properties", {}).keys())


def _fields(model) -> set:
    return set(model.model_fields.keys())


def test_albaran_top_level_coincide_con_contrato(contract_albaran):
    assert _fields(Albaran) == _props(contract_albaran)


def test_albaran_raw_top_level_coincide_con_contrato(contract_albaran_raw):
    assert _fields(AlbaranRaw) == _props(contract_albaran_raw)


def test_document_info_coincide_y_type_es_requerido(contract_albaran):
    di = contract_albaran["properties"]["document_info"]
    assert _fields(DocumentInfo) == _props(di)
    assert di["required"] == ["type"]


def test_item_consolidado_coincide_con_contrato(contract_albaran):
    item_schema = contract_albaran["properties"]["items"]["items"]
    assert _fields(Item) == _props(item_schema)
    assert "confidence" in _fields(Item)


def test_item_raw_sin_confidence_coincide_con_contrato(contract_albaran_raw):
    item_schema = contract_albaran_raw["properties"]["items"]["items"]
    assert _fields(ItemRaw) == _props(item_schema)
    assert "confidence" not in _fields(ItemRaw)


def test_subobjetos_client_totals_delivery_coinciden(contract_albaran):
    props = contract_albaran["properties"]
    assert _fields(Client) == _props(props["client"])
    assert _fields(Totals) == _props(props["totals"])
    assert _fields(Delivery) == _props(props["delivery"])


def test_albaran_requiere_document_info_e_items(contract_albaran):
    assert set(contract_albaran["required"]) == {"document_info", "items"}
