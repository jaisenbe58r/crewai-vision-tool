# Data Model 003 — Esquema null-honesto

> Esquema revisado para honestidad de datos (P3). Cambios respecto a `001/data-model.md`:
> casi todos los campos pasan a **opcionales con default `null`**; se separa `AlbaranRaw` (análisis,
> sin `confidence`) de `Albaran` (final, con `confidence`).

## Reglas generales

- **Obligatorio (invariante estructural):** `items` (lista, puede ser `[]`) y `document_info.type`.
- **Opcional con default `null`:** todo lo demás. `null` = "ausente o ilegible", **nunca inventado**.
- Normalización cuando el valor existe: fechas `YYYY-MM-DD`, números con punto decimal.

## `AlbaranRaw` (salida de la fase de análisis)

Igual que `Albaran` pero con `ItemRaw` **sin `confidence`**.

| Entidad | Campo | Tipo | Req |
| --- | --- | --- | --- |
| DocumentInfo | type | str | sí (const "albarán") |
| | number, date, company, nif | str \| null | no |
| Client | name, nif, address, contact | str \| null | no |
| ItemRaw | sku, description | str \| null | no |
| | quantity, unit_price, base, total_price | number \| null | no |
| Totals | subtotal, base_total, tax, total | number \| null | no |
| Delivery | date, location, conditions | str \| null | no |
| AlbaranRaw | items | ItemRaw[] | sí (puede ser []) |
| | notes | str \| null | no |

## `Albaran` (documento final consolidado)

Idéntico a `AlbaranRaw` salvo que `Item` añade `confidence`.

| Entidad | Campo | Tipo | Req | Notas |
| --- | --- | --- | --- | --- |
| Item | …campos de ItemRaw… | | | |
| | confidence | str \| null | no | `{alto, medio, bajo}`; asignado en consolidación (CE-2) |

## Invariantes (revisadas)

- **INV-1 (honestidad):** todo campo ausente/ilegible es `null`, nunca inventado (P3, FR-002).
- **INV-2:** `items` siempre presente (lista; puede estar vacía) — FR-004.
- **INV-3 (coherencia):** si hay datos suficientes, `Σ items.total_price ≈ totals.subtotal` dentro de
  tolerancia; si no, se refleja la discrepancia (guardrail, FR-005). No se fabrica el total.
- **INV-4:** `confidence` solo en el documento final (no en `AlbaranRaw`) — FR-003.
- **INV-5:** valores presentes normalizados (fechas `YYYY-MM-DD`, números con punto).

## Esbozo Pydantic (referencia para implementación)

```python
class ItemRaw(BaseModel):
    sku: Optional[str] = None
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    base: Optional[float] = None
    total_price: Optional[float] = None

class Item(ItemRaw):
    confidence: Optional[str] = Field(None, description="alto | medio | bajo (solo en consolidado)")

class AlbaranRaw(BaseModel):
    document_info: DocumentInfo
    client: Client
    items: List[ItemRaw] = Field(default_factory=list)
    totals: Totals
    delivery: Delivery
    notes: Optional[str] = None

class Albaran(AlbaranRaw):
    items: List[Item] = Field(default_factory=list)
```

> `DocumentInfo`, `Client`, `Totals`, `Delivery` con todos sus campos `Optional[...] = None`
> excepto `DocumentInfo.type` (default "albarán").
