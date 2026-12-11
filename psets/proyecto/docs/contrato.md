# Contrato de datos

Fuente: [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Productor: ingesta mensual. Consumidores: DuckDB/dbt y Spark. Grano: un viaje válido pagado, con distancia positiva. No es una copia sin filtros de toda la fuente ni un cálculo de ingresos oficiales.

| Campo | Significado y validación |
| --- | --- |
| `trip_id` | SHA-256 de columnas analíticas normalizadas; único y no nulo. Detecta duplicados exactos del contrato, no identifica una persona. |
| `pickup_datetime`, `dropoff_datetime` | Hora local de Nueva York sin zona incluida; no se convierte a UTC. Recogida dentro de `source_period`, duración > 0 y <= 360 minutos. |
| `trip_distance` | Millas, > 0 y <= 300. |
| `passenger_count` | Entero de 0 a 9 cuando existe; nulos permitidos y conservados. |
| `pickup_location_id`, `dropoff_location_id` | Zonas TLC enteras de 1 a 265. |
| `vendor_id`, `payment_type` | Códigos enteros no nulos; no se inventan categorías. |
| `fare_amount` | USD, > 0 y <= 10.000. |
| `total_amount` | USD según la fuente, > 0 y <= 20.000; no se interpreta como beneficio del conductor. |
| `fare_cents`, `total_cents` | Importes redondeados a centavos enteros para conciliación exacta. |
| `source_file`, `source_period`, `source_row_number` | Archivo mensual, mes declarado y fila original. Se conservan al limpiar. |

Los umbrales son decisiones del proyecto, no garantías del proveedor. Se excluyen devoluciones/montos negativos, viajes sin movimiento y registros inválidos; no se imputan fechas, zonas ni montos. Cada rechazo conserva el primer motivo. Aceptadas + rechazadas debe coincidir con la entrada.

Una columna requerida ausente o una fuente no disponible hace fallar la ejecución; no se registra un éxito ficticio. El manifiesto guarda URL, SHA-256 del archivo fuente, filas disponibles, seleccionadas y si es muestra.

Un cambio de significado, columnas o reglas debe actualizar este contrato, las pruebas, el diagnóstico y los consumidores en el mismo commit. Revisar `execution.json`: `SUCCESS` incluye Spark y conciliación; `PARTIAL` es diagnóstico incompleto. La fuente mensual no tiene un compromiso de actualización diaria.
