"""Modelos Pydantic del dominio albarán (esquema null-honesto, spec 003).

Separados de ``crew.py`` para poder testarlos sin importar ``crewai`` ni sus
dependencias pesadas (P4, ``.claude/rules/tests.md``).

Regla de honestidad (P3): salvo los invariantes estructurales (``items`` y
``document_info.type``), todo campo es ``Optional[...] = None``. ``null`` significa
"ausente o ilegible", nunca un valor inventado.
"""

from typing import List, Optional

from pydantic import BaseModel, Field


class DocumentInfo(BaseModel):
    type: str = Field("albarán", description="Tipo de documento, siempre 'albarán'.")
    number: Optional[str] = Field(None, description="Número de albarán.")
    date: Optional[str] = Field(None, description="Fecha del albarán (YYYY-MM-DD si es posible).")
    company: Optional[str] = Field(None, description="Nombre de la empresa emisora.")
    nif: Optional[str] = Field(None, description="NIF/CIF de la empresa emisora.")


class Client(BaseModel):
    name: Optional[str] = Field(None, description="Nombre del cliente.")
    nif: Optional[str] = Field(None, description="NIF/CIF del cliente.")
    address: Optional[str] = Field(None, description="Dirección del cliente.")
    contact: Optional[str] = Field(None, description="Datos de contacto del cliente.")


class Totals(BaseModel):
    subtotal: Optional[float] = Field(None, description="Suma de precios antes de impuestos.")
    base_total: Optional[float] = Field(None, description="Base imponible total.")
    tax: Optional[float] = Field(None, description="IVA total aplicado.")
    total: Optional[float] = Field(None, description="Importe total final.")


class Delivery(BaseModel):
    date: Optional[str] = Field(None, description="Fecha de entrega (YYYY-MM-DD si es posible).")
    location: Optional[str] = Field(None, description="Ubicación de entrega.")
    conditions: Optional[str] = Field(None, description="Condiciones especiales de entrega.")


class ItemRaw(BaseModel):
    """Línea de producto en la fase de análisis (sin ``confidence``)."""

    sku: Optional[str] = Field(None, description="Código SKU del producto, si está disponible.")
    description: Optional[str] = Field(None, description="Descripción del producto.")
    quantity: Optional[float] = Field(None, description="Cantidad del producto.")
    unit_price: Optional[float] = Field(None, description="Precio unitario del producto.")
    base: Optional[float] = Field(None, description="Base imponible del ítem.")
    total_price: Optional[float] = Field(None, description="Precio total del ítem según la cantidad.")


class Item(ItemRaw):
    """Línea de producto en el documento final consolidado."""

    confidence: Optional[str] = Field(
        None, description="Nivel de confianza de la extracción: alto, medio o bajo (solo en consolidado)."
    )


class AlbaranRaw(BaseModel):
    """Salida de la fase de análisis: sin ``confidence`` por ítem."""

    document_info: DocumentInfo = Field(default_factory=DocumentInfo)
    client: Client = Field(default_factory=Client)
    items: List[ItemRaw] = Field(default_factory=list)
    totals: Totals = Field(default_factory=Totals)
    delivery: Delivery = Field(default_factory=Delivery)
    notes: Optional[str] = Field(None, description="Notas adicionales del albarán.")


class Albaran(AlbaranRaw):
    """Documento final consolidado: añade ``confidence`` por ítem."""

    items: List[Item] = Field(default_factory=list)
