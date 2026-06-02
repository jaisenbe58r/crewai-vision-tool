# Data Model 001 — Albarán

> Modelo de dominio que refleja los modelos Pydantic de `src/crewai_vision_tool/crew.py`.
> Cambios aquí ⇒ actualizar `crew.py` y `contracts/albaran.schema.json`.

## Entidad raíz: `Albaran`

| Campo | Tipo | Req | Notas |
| --- | --- | --- | --- |
| document_info | DocumentInfo | sí | metadatos del documento |
| client | Client | sí | datos del cliente |
| items | Item[] | sí | todas las líneas de producto (FR-006) |
| totals | Totals | sí | totales del albarán |
| delivery | Delivery | sí | datos de entrega |
| notes | string \| null | no | notas adicionales |

## `DocumentInfo`
| Campo | Tipo | Req | Normalización |
| --- | --- | --- | --- |
| type | string | sí | constante "albarán" |
| number | string | sí | número de albarán |
| date | string | sí | `YYYY-MM-DD` (FR-004) |
| company | string | sí | empresa emisora |
| nif | string | sí | NIF/CIF emisor |

## `Client`
| Campo | Tipo | Req |
| --- | --- | --- |
| name | string | sí |
| nif | string | sí |
| address | string | sí |
| contact | string | sí |

## `Item`
| Campo | Tipo | Req | Notas |
| --- | --- | --- | --- |
| sku | string \| null | no | `null` si no es inequívoco |
| description | string | sí | descripción completa |
| quantity | number | sí | cantidad (crítico) |
| unit_price | number \| null | no | precio unitario |
| base | number \| null | no | base imponible del ítem |
| total_price | number | sí | total del ítem |
| confidence | string | sí | `alto` \| `medio` \| `bajo` (FR-009) |

## `Totals`
| Campo | Tipo | Req |
| --- | --- | --- |
| subtotal | number | sí |
| base_total | number \| null | no |
| tax | number \| null | no |
| total | number | sí |

## `Delivery`
| Campo | Tipo | Req | Normalización |
| --- | --- | --- | --- |
| date | string \| null | no | `YYYY-MM-DD` |
| location | string \| null | no | |
| conditions | string \| null | no | |

## Invariantes

- **INV-1:** todo campo ausente o dudoso es `null`, nunca inventado (P3, FR-005).
- **INV-2:** `len(items)` = nº de líneas del documento (FR-006).
- **INV-3 (coherencia):** idealmente `Σ items.total_price ≈ totals.subtotal`; si no, se reporta (FR-008).
- **INV-4:** `item.confidence ∈ {alto, medio, bajo}` para todo item del resultado final (FR-009, CE-4).
- **INV-5:** `document_info.date` y `delivery.date` (si existen) en `YYYY-MM-DD` (FR-004).

## Relaciones

```
Albaran 1───1 DocumentInfo
        1───1 Client
        1───N Item
        1───1 Totals
        1───1 Delivery
```
