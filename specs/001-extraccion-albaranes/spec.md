# Spec 001 — Extracción y estructuración de albaranes desde imágenes

> Solo WHAT/WHY. El HOW vive en `plan.md`, `data-model.md` y `contracts/`.
> Spec fundacional: captura el dominio actual del repo y fija la base para evolucionarlo.

| Campo | Valor |
| --- | --- |
| ID | 001 |
| Estado | ready |
| Autor | Equipo crewai-vision-tool |
| Fecha | 2026-06-02 |
| Principios aplicables | P1, P2, P3, P4, P6, P7 (`.specify/memory/constitution.md`) |

## 1. Visión / problema

Las empresas reciben **albaranes** (notas de entrega) en papel o como imágenes escaneadas/fotografiadas.
Procesarlos a mano es lento y propenso a errores. Necesitamos convertir una imagen de albarán en un
documento **estructurado, validado y fiable** (JSON `Albaran`) que pueda integrarse en sistemas
posteriores (ERP, conciliación, contabilidad), **sin inventar datos** y dejando constancia del nivel
de confianza de cada dato.

## 2. Actores / personas

- **Operador administrativo** — sube una imagen de albarán y necesita su contenido estructurado y
  fiable para registrarlo o conciliarlo. No es técnico.
- **Sistema integrador (ERP)** — consume el JSON `Albaran` final; exige esquema estable y valores
  normalizados (fechas, números, moneda).
- **Revisor de calidad** — audita los casos de baja confianza o con discrepancias entre motores.

## 3. User stories

### US1 — Extraer texto de un albarán (P1)
Como **operador** quiero que el sistema lea **todo** el texto legible de la imagen de un albarán
para no transcribirlo a mano.
- **Criterio de aceptación:** dada una imagen legible, se obtiene el texto completo (encabezados,
  líneas de producto, totales, notas) preservando el orden lógico de lectura.

### US2 — Estructurar el albarán a JSON (P1)
Como **sistema integrador** quiero el contenido como JSON `Albaran` normalizado
para integrarlo sin postprocesado manual.
- **Criterio de aceptación:** se produce un JSON conforme al esquema con fechas `YYYY-MM-DD`,
  números con punto decimal y `null` en campos ausentes o dudosos.

### US3 — Validar y consolidar entre motores (P2)
Como **revisor de calidad** quiero un único albarán consolidado a partir de varios motores OCR,
con un reporte de discrepancias y confianza, para confiar en el resultado y auditar lo dudoso.
- **Criterio de aceptación:** se emite `document_final.json` consolidado y un `validation_report.md`
  con decisiones, discrepancias por sección y nivel de confianza (alto/medio/bajo).

### US4 — Procesar una imagen indicada por el usuario (P2)
Como **operador** quiero indicar qué imagen procesar (argumento, variable de entorno o por defecto)
para no depender de una ruta fija.
- **Criterio de aceptación:** el sistema acepta la imagen por CLI, por `IMAGE_URL` o usa la de ejemplo.

## 4. Requisitos funcionales

- **FR-001** — El sistema extrae texto legible de una imagen de albarán preservando el orden de lectura.
- **FR-002** — La extracción se realiza con varios motores OCR de forma independiente.
- **FR-003** — Cada extracción se transforma en un objeto JSON conforme al esquema `Albaran`.
- **FR-004** — Las fechas se normalizan a `YYYY-MM-DD` y los números usan punto decimal.
- **FR-005** — Cualquier campo ausente o dudoso se representa como `null`; nunca se inventan datos.
- **FR-006** — La lista de `items` incluye todos los productos del documento, ni más ni menos.
- **FR-007** — Un paso de validación compara los JSON por motor y produce un albarán consolidado.
- **FR-008** — La consolidación verifica coherencia matemática (suma de líneas vs totales) y la reporta.
- **FR-009** — Cada `item` y sección del resultado final lleva un nivel de confianza (alto/medio/bajo).
- **FR-010** — La imagen a procesar es configurable por argumento CLI, `IMAGE_URL` o valor por defecto.
- **FR-011** — Si un motor/binario externo no está disponible, el pipeline continúa con el resto.
- **FR-012** — Las salidas se escriben bajo `output/` (texto por motor, JSON por motor y final, reporte).

## 5. Edge cases

| Caso | Entrada | Comportamiento esperado |
| --- | --- | --- |
| Imagen ilegible / vacía | foto borrosa o en blanco | JSON con `null` en todos los campos; confianza baja |
| Campo no presente | albarán sin NIF de cliente | campo `null`, sin inventar |
| Conflicto entre motores | distinto total por motor | se elige el de mayor soporte/claridad y se registra la discrepancia |
| Sumas que no cuadran | Σitems ≠ total | se reporta la incoherencia en `validation_report.md` |
| Binario ausente | Tesseract/Ollama no instalado | mensaje controlado; los demás motores siguen |
| Ruta de imagen inexistente | argumento erróneo | error claro al usuario, sin traza no controlada |

## 6. Criterios de éxito (medibles)

- **CE-1 (fidelidad):** en el set de prueba interno, ≥ 90% de los campos obligatorios del documento
  (número, fecha, empresa, total) correctos en `document_final.json`.
- **CE-2 (items):** la cantidad de líneas de producto detectadas coincide con el documento en ≥ 90%
  de los casos del set de prueba (sin items inventados).
- **CE-3 (robustez):** la ausencia de un motor OCR no aborta el pipeline en el 100% de los casos.
- **CE-4 (trazabilidad de confianza):** el 100% de los `items` del resultado final llevan `confidence`.
- **CE-5 (honestidad):** 0 campos inventados detectados en revisión manual del set de prueba.

## 7. Entidades clave (resumen)

- **Albarán** — documento raíz. Detalle en `data-model.md`.
- **DocumentInfo, Client, Item, Totals, Delivery** — secciones del albarán.
- **Reporte de validación** — discrepancias, decisiones y confianza.

## 8. Supuestos y límites (out of scope)

- **Supuesto:** las imágenes representan albaranes (no facturas ni otros documentos).
- **Supuesto:** existe `OPENAI_API_KEY`; el modelo por defecto es `openai/gpt-4o-mini`.
- **Fuera de alcance:** UI/web, persistencia en base de datos, multi-página/lotes masivos,
  idiomas más allá de español/inglés, firma o sellado legal del documento.

## 9. Clarificaciones pendientes

- `[NEEDS CLARIFICATION: definir el "set de prueba interno" y su ubicación para medir CE-1/CE-2]`
- `[NEEDS CLARIFICATION: política de moneda cuando no es explícita — asumir EUR o dejar null]`

> Estas clarificaciones son bloqueantes para validar los criterios de éxito, no para describir el
> dominio actual. Resuélvelas antes de planificar mejoras que dependan de métricas.
