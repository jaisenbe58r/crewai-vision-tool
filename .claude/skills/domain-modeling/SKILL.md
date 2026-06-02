---
name: domain-modeling
description: "Modela el dominio de una feature: identifica bounded contexts/areas funcionales, entidades clave, atributos, invariantes y relaciones, y produce el data-model.md de la spec. Usala cuando necesites estructurar el dominio (p. ej. el modelo Albaran y sus entidades) o cuando un cambio afecte al esquema de datos. Traza cada entidad a los requisitos funcionales de la spec."
---

# Domain Modeling

Convierte el lenguaje del dominio en un modelo de datos riguroso (`data-model.md`).

## Cuándo usarla

Al diseñar o cambiar entidades del dominio. En este repo el núcleo es `Albaran`
(document_info, client, items, totals, delivery) modelado con Pydantic.

## Pasos

1. **Áreas funcionales / bounded contexts** — agrupa el dominio (p. ej. *Extracción OCR*,
   *Estructuración*, *Validación/Consolidación*). Define límites y responsabilidades.
2. **Entidades** — nombre, propósito, identidad. Distingue entidades de value objects.
3. **Atributos** — tipo, obligatorio/opcional, normalización (fechas `YYYY-MM-DD`, números con punto),
   y política de `null` (qué significa ausente vs ilegible).
4. **Invariantes y reglas** — p. ej. "suma de líneas ≈ total", "confianza ∈ {alto, medio, bajo}".
5. **Relaciones** — cardinalidad (un albarán tiene N items, 1 cliente, 1 totals).
6. **Trazabilidad** — cada entidad/atributo enlaza a uno o más `FR-XXX` de la spec.

## Salida (`data-model.md`)

Tabla por entidad (campo · tipo · req · normalización · notas) + lista de invariantes
+ diagrama textual de relaciones. Mantén coherencia con los modelos Pydantic de `crew.py`.

## Checklist

- [ ] Cada entidad mapea a FRs de la spec.
- [ ] Política de `null`/ilegible explícita por campo crítico.
- [ ] Invariantes verificables enumeradas.
- [ ] Si cambia el esquema `Albaran`, se anota el impacto en `contracts/` y en el código.
