"""Fixtures y utilidades compartidas de la batería de tests (spec 004).

Diseño CI-safe (P4, `.claude/rules/tests.md`):
- Los tests de dominio solo dependen de ``pydantic``.
- Lo que requiere ``crewai``/OCR o claves se salta de forma explícita (FR-007).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONTRACTS_DIR = PROJECT_ROOT / "specs" / "003-esquema-null-honesto" / "contracts"
INPUT_DIR = PROJECT_ROOT / "input"


@pytest.fixture
def albaran_fixture() -> dict:
    """Albarán de ejemplo realista y determinista (consolidado, con ``confidence``)."""
    return {
        "document_info": {
            "type": "albarán",
            "number": "ALB-2026-0042",
            "date": "2026-06-02",
            "company": "Suministros ACME S.L.",
            "nif": "B12345678",
        },
        "client": {
            "name": "Cliente Demo S.A.",
            "nif": "A87654321",
            "address": "Calle Mayor 1, Madrid",
            "contact": "compras@clientedemo.es",
        },
        "items": [
            {
                "sku": "SKU-001",
                "description": "Caja de tornillos M6",
                "quantity": 10,
                "unit_price": 2.5,
                "base": 25.0,
                "total_price": 25.0,
                "confidence": "alto",
            },
            {
                "sku": None,
                "description": "Arandelas (bolsa 100u)",
                "quantity": 3,
                "unit_price": 5.0,
                "base": 15.0,
                "total_price": 15.0,
                "confidence": "medio",
            },
        ],
        "totals": {"subtotal": 40.0, "base_total": 40.0, "tax": 8.4, "total": 48.4},
        "delivery": {
            "date": "2026-06-03",
            "location": "Almacén central",
            "conditions": "Entrega en horario de mañana",
        },
        "notes": "Mercancía revisada en recepción.",
    }


@pytest.fixture
def albaran_raw_fixture(albaran_fixture: dict) -> dict:
    """Versión de análisis (sin ``confidence`` por ítem)."""
    raw = json.loads(json.dumps(albaran_fixture))
    for item in raw["items"]:
        item.pop("confidence", None)
    return raw


@pytest.fixture
def ocr_text_fixture() -> str:
    """Texto OCR simulado de un albarán, determinista."""
    return (
        "Suministros ACME S.L.  NIF: B12345678\n"
        "ALBARAN ALB-2026-0042   Fecha: 2026-06-02\n"
        "Cliente: Cliente Demo S.A.  NIF: A87654321\n"
        "10 x Caja de tornillos M6  2,50  25,00\n"
        "3 x Arandelas (bolsa 100u)  5,00  15,00\n"
        "Subtotal 40,00  IVA 8,40  TOTAL 48,40\n"
    )


@pytest.fixture
def contract_albaran() -> dict:
    return json.loads((CONTRACTS_DIR / "albaran.schema.json").read_text(encoding="utf-8"))


@pytest.fixture
def contract_albaran_raw() -> dict:
    return json.loads((CONTRACTS_DIR / "albaran_raw.schema.json").read_text(encoding="utf-8"))


def example_images() -> list[Path]:
    """Imágenes de ejemplo disponibles en ``input/`` (para el e2e real)."""
    if not INPUT_DIR.exists():
        return []
    return sorted(
        p for p in INPUT_DIR.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}
    )
