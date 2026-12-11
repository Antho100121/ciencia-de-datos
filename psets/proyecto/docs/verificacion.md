# Verificación del laboratorio integrador I

Verificado el 11 de diciembre de 2026. Fuente real: NYC Yellow Taxi, enero de 2025. Se descargó el archivo oficial de 3.475.226 filas y se procesaron sus primeras 20.000. Esta muestra de conveniencia permite verificar la integración, no estimar métricas mensuales representativas. El runner admite el mes completo mediante `--limit 0`.

## Evidencia y resultados

- [Ejecución Python local](evidencia_local.json).
- [Ejecución Docker con PostgreSQL](evidencia_docker.json).
- [Ejecución orquestada por Kestra](evidencia_kestra.json).
- [Diagnóstico ejecutado en orden](../calidad/diagnostico.ipynb).

| Control | Resultado sobre la muestra |
| --- | --- |
| Entrada real | 20.000 filas |
| Aceptadas | 19.021 |
| Cuarentena | 979 |
| Monto inválido, primer motivo | 528 |
| Distancia inválida, primer motivo | 410 |
| Duración inválida, primer motivo | 22 |
| Mes de recogida distinto al declarado | 19 |
| Duplicados exactos detectados | 0 |
| Filas en DuckDB | 19.021 |
| Modelos dbt construidos | 2 |
| Pruebas de datos dbt | 12, todas aprobadas |
| Agregado Spark frente a dbt | Coinciden las 19.021 filas y 50.105.881 centavos de importe total |
| Fechas presentes en esta muestra | 1; las primeras filas corresponden al comienzo del mes |

Python local se verificó en Windows con Python 3.10 y Java 17; la imagen se verificó con Python 3.11 y Java 17. Las 12 pruebas de `tests/` cubren rechazos, contrato, deduplicación, estabilidad del identificador frente a cambios de tipo, carga repetida, ingesta repetida, validación del periodo, discrepancias en agregados y reintento de conexión PostgreSQL. `pip check` local no encontró incompatibilidades.

Las ejecuciones local, Docker y Kestra produjeron los mismos conteos y montos. Repetir el pipeline conservó 19.021 filas; PostgreSQL conserva una fila de manifiesto para el periodo. Los datos y los archivos DuckDB no se versionan; sí se versionan los reportes de evidencia resumidos.

## Checklist y respuestas

### 1. Contenedor

- [x] `docker compose -f infra/docker-compose.yml build pipeline` terminó correctamente.
- [x] El contenedor y Python local produjeron los mismos conteos, rechazos y agregados.

**Respuesta:** coincidieron 19.021 viajes aceptados y 50.105.881 centavos de importe total. La primera prueba de Docker descubrió que dbt necesitaba `git` para `dbt debug`; se agregó a la imagen y se repitió la validación con éxito.

### 2. Infraestructura

- [x] Compose levantó PostgreSQL y la infraestructura de Kestra.
- [x] El pipeline contenedorizado registró la ingesta usando `PGHOST=postgres`.

**Respuesta:** no hubo error de conexión inicial en la ejecución real: Compose esperó al healthcheck de PostgreSQL. El cliente incorpora cinco intentos; una prueba automatizada verifica un fallo transitorio seguido de conexión exitosa. PostgreSQL guarda la trazabilidad operativa; el warehouse analítico requerido por el enunciado es DuckDB.

### 3. Orquestación

- [x] Kestra ejecutó la ingesta, limpieza, warehouse, dbt y Spark con `nyc-taxi-integrador:1.0.0`.
- [x] Se configuraron tres intentos e intervalo de 30 segundos; se definió un horario desactivado.

**Respuesta:** después de reconstruir la imagen manteniendo el mismo tag, el flow usó la imagen local nueva con `pullPolicy: NEVER`. Un cambio de tag requiere actualizar Compose y el flow. Las ejecuciones verificadas de Kestra terminaron en el primer intento; no se inyectó una falla para afirmar un reintento real de Kestra.

### 4. Calidad

- [x] El notebook diagnostica el crudo real y comparte `clean_frame` con `calidad/limpiar.py`.
- [x] El runner ejecuta la limpieza sin abrir el notebook.
- [x] DuckDB y Spark reciben `data/processed/viajes_limpios.parquet`.

**Respuesta:** se encontraron 0 duplicados exactos y 979 filas fuera de las reglas del proyecto. La fuente Parquet ya tiene columnas tipadas; no se detectaron fechas o códigos imposibles de convertir en esta muestra. Los motivos y conteos concretos están en la tabla anterior. No se borraron sin rastro: permanecen en cuarentena.

### 5. Warehouse

- [x] `warehouse/cargar.py` lee el archivo limpio.
- [x] Se verificó la igualdad entre filas del archivo y de `bronze.viajes_limpios`.

**Respuesta:** ambas cuentas fueron 19.021. La tabla se reemplaza desde el snapshot limpio, por lo que la repetición no duplica filas.

### 6. dbt

- [x] `dbt debug`, `dbt run` y `dbt test` terminaron correctamente.
- [x] Se probaron unicidad, nulos, dominios y conciliación entre Silver y Gold.

**Respuesta:** `warehouse/dbt/profiles.yml` lee `NYC_DUCKDB_PATH`. El runner la define con la ruta absoluta del archivo que acaba de cargar. Dentro de Docker es `/app/data/warehouse/nyc_taxi.duckdb`; no depende del directorio temporal desde el que Kestra lanza el proceso.

### 7. Spark

- [x] El job leyó el mismo Parquet limpio que DuckDB.
- [x] La comparación por fecha verificó conteos, tarifa e importe total en centavos.

**Respuesta:** coincidieron exactamente los agregados diarios. Se usan centavos enteros para evitar diferencias de suma en coma flotante. Una prueba automatizada modifica el conteo y verifica que la comparación rechace la discrepancia.

### 8. Streaming

- [x] Se documentó por qué no se justifica en este proyecto.

**Respuesta:** la fuente es mensual y el objetivo es planificación histórica diaria; no existe una señal en tiempo real que se pierda por procesar en batch. No se agrega un broker sin una necesidad del proyecto.

## Reproducir y revisar

Los comandos están en el [README del proyecto](../README.md). La evidencia verifica esta muestra y estas versiones; no afirma haber procesado todos los meses ni validado la alternativa anterior de Snowflake. El horario de Kestra permanece desactivado.

## Ampliación para el Integrador II: muestra sistemática

Se volvió a ejecutar el pipeline completo con `--sampling systematic --limit 20000`. Se conserva arriba la evidencia inicial de primeras filas como antecedente. Los nuevos informes son [local](evidencia_local_sistematico.json), [Docker](evidencia_docker_sistematico.json) y [Kestra](../../../entrega/evidencia/kestra_sistematico.json).

La fuente conserva el mismo SHA-256. La muestra nueva abarca los 31 días: 18.728 filas válidas, 1.272 en cuarentena, 2 modelos dbt, 12 tests aprobados y coincidencia con Spark de 18.728 viajes y 50.721.381 centavos. Kestra usa por defecto muestreo sistemático y mantiene el horario desactivado. Las métricas del modelo de auditoría corresponden a esta muestra.
