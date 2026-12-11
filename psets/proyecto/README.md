# NYC Yellow Taxi — Laboratorio integrador I

Pipeline batch de viajes pagados: descarga NYC TLC, registra la ingesta en PostgreSQL, limpia el histórico, carga DuckDB, construye modelos de dbt y concilia agregados diarios con Spark. Permite revisar volumen y recaudación para planificación operativa. Incluye la entrega de datos de la semana 7 y su ampliación con modelo de auditoría, servicio versionado y monitoreo de las semanas 8 a 15.

Sigue el [enunciado del integrador](../../laboratorios/semana-07-sesion-01/README.md). El avance anterior de Snowflake se conserva en [`labs/semana-07/laboratorio-integrador-i`](../../labs/semana-07/laboratorio-integrador-i/); no es una dependencia de esta entrega.

## Datos y alcance

Fuente: [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), archivos mensuales `yellow_tripdata_AAAA-MM.parquet`. Por defecto se procesan **las primeras 20.000 filas reales de enero de 2025**. Es una muestra de conveniencia, no aleatoria ni representativa. Se descarga el archivo completo para verificarlo y obtener su hash; `--limit 0` procesa todas sus filas. Los datos no se suben a Git.

| Etapa | Archivo o tabla |
| --- | --- |
| Descarga original | `data/downloads/yellow_tripdata_AAAA-MM.parquet` |
| Entrada acumulada | `data/raw/yellow_tripdata_*.parquet`, con periodo, archivo y fila original |
| Salida limpia, común a DuckDB y Spark | `data/processed/viajes_limpios.parquet` |
| Rechazos y primer motivo por fila | `data/quarantine/rechazados.parquet` |
| Manifiestos y auditoría | `data/reports/ingestion_AAAA-MM.json`, `calidad.json`, `execution.json` |
| Warehouse | `data/warehouse/nyc_taxi.duckdb` |
| Modelos | `bronze.viajes_limpios`, `main.silver_viajes`, `main.gold_diario` |
| Resultado Spark | `data/reports/spark_diario.csv` |

El [contrato de datos](docs/contrato.md) describe unidades y reglas. El [notebook de diagnóstico](calidad/diagnostico.ipynb) usa el mismo crudo y función de limpieza del script. Consulta [verificación y respuestas de la rúbrica](docs/verificacion.md).

## Ejecutar con Docker

Desde `psets/proyecto/`, con Docker Desktop encendido y al menos 4 núcleos disponibles:

```bash
docker compose -f infra/docker-compose.yml build pipeline
docker compose -f infra/docker-compose.yml up -d postgres kestra
docker compose -f infra/docker-compose.yml run --rm pipeline
```

La imagen es `nyc-taxi-integrador:1.0.0`. PostgreSQL usa el nombre de servicio `postgres` y guarda un manifiesto idempotente por periodo. La base de Kestra está separada. DuckDB y los archivos viven en el volumen `nyc-taxi-integrador-data`.

Para otro mes y para el mes completo:

```bash
docker compose -f infra/docker-compose.yml run --rm pipeline python /app/pipeline.py --period 2025-02 --limit 0 --postgres
```

Cada mes reemplaza su snapshot crudo; la limpieza acumula todos los meses en `data/raw/` y el warehouse se reconstruye desde el histórico limpio. Repetir un periodo no inserta duplicados. Cambiar `--limit` reemplaza la muestra de ese mes: revisa los manifiestos antes de comparar ejecuciones.

Las credenciales incluidas son de desarrollo local. PostgreSQL no expone puerto al host. Kestra está en `http://localhost:9091`, con usuario `admin@kestra.io` y contraseña local `Admin1234`.

Consultar evidencia y detener servicios conservando los datos:

```bash
docker compose -f infra/docker-compose.yml run --rm --no-deps pipeline cat /app/data/reports/execution.json
docker compose -f infra/docker-compose.yml down
```

## Kestra

Importa [`orquestacion/nyc_taxi.yml`](orquestacion/nyc_taxi.yml) en Kestra y ejecuta `ciencia.datos / nyc_taxi_integrador`. Usa el mismo comando y tag de Docker, el volumen de datos y la red de PostgreSQL. Limita la concurrencia a una ejecución, con tres intentos separados por 30 segundos. El horario de las 08:00 de Bogotá está definido y **desactivado**.

También puedes importar y ejecutar desde PowerShell:

```powershell
$auth = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes('admin@kestra.io:Admin1234'))
$headers = @{ Authorization = "Basic $auth" }
Invoke-RestMethod -Uri 'http://localhost:9091/api/v1/flows' -Method Post -Headers $headers -ContentType 'application/x-yaml' -InFile 'orquestacion/nyc_taxi.yml'
Invoke-RestMethod -Uri 'http://localhost:9091/api/v1/executions/trigger/ciencia.datos/nyc_taxi_integrador' -Method Post -Headers $headers
```

La importación es para la primera creación; si ya existe, actualiza el YAML en el editor de Kestra. Si cambias código, reconstruye la imagen; si cambias el tag, actualízalo tanto en Compose como en el flow.

## Python local

Con Python 3.11 y Java 17, desde esta carpeta:

```bash
python -m venv .venv
# Linux/Codespaces: source .venv/bin/activate
# PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python pipeline.py --period 2025-01 --limit 20000
python -m pytest tests -q
```

En Windows, define `JAVA_HOME` con Java 17, `SPARK_LOCAL_IP=127.0.0.1` y `PYSPARK_PYTHON` con el Python del entorno. El registro de PostgreSQL es opcional en la corrida local; las etapas analíticas son idénticas. `--skip-spark` sirve para diagnóstico y marca la ejecución **PARTIAL**, nunca completa.

El runner define `NYC_DUCKDB_PATH` con la ruta absoluta del mismo archivo que carga `warehouse/cargar.py`. Para correr dbt manualmente, define esa variable y ejecuta desde esta carpeta:

```bash
dbt debug --project-dir warehouse/dbt --profiles-dir warehouse/dbt
dbt run --project-dir warehouse/dbt --profiles-dir warehouse/dbt
dbt test --project-dir warehouse/dbt --profiles-dir warehouse/dbt
```

## Streaming

No se implementa: la fuente publica archivos mensuales y la decisión es planificación histórica diaria. Un broker no haría más recientes esos datos. Spark y DuckDB leen el mismo histórico limpio y comparan exactamente conteos y centavos por fecha.

## Integrador II: modelado, servicio y monitoreo

Entrega completa y evidencia: [índice](../../entrega/README.md). Se conserva la versión Snowflake histórica en `labs/`; esta entrega usa DuckDB según el enunciado.

Para modelar se usa una muestra sistemática de 20.000 filas a lo largo de enero de 2025, no solo los primeros viajes del mes. El manifiesto registra posiciones originales, método y SHA-256. Es una muestra histórica, no representa todos los meses. El objetivo es auditar la tarifa **al cerrar el viaje**: la distancia observada está disponible en ese momento.

Desde la raíz instala `pip install -r entrega/requirements.txt`. Desde `psets/proyecto`, con Java 17 y MLflow en ejecución:

```bash
python pipeline.py --period 2025-01 --limit 20000 --sampling systematic
# En otra terminal: mlflow server --host 127.0.0.1 --port 5050
# Define MLFLOW_TRACKING_URI=http://127.0.0.1:5050
python -m modelado.entrenar
python -m servicio.registrar_modelo
# Usa la versión devuelta por el comando anterior (un registro nuevo empieza en 1):
python -m servicio.promover 1
python -m servicio.exportar_modelo
python -m monitoreo.simular
python -m monitoreo.validar_servicio
python -m pytest -q
uvicorn servicio.api:app --port 8011
```

Los seis notebooks de `modelado/` contienen exploración, features, comparación de cuatro familias, red neuronal frente a LLM, MLflow y validación temporal. Al repetir `experimentos_proyecto.ipynb` se crean nuevas corridas: vuelve a registrar, promover y exportar antes de servirlas. No se suben los pesos ni el registro MLflow: se regeneran con estos comandos.

```bash
docker build -f servicio/Dockerfile -t nyc-taxi-auditoria:1.0.0 .
docker run --rm -p 8011:8000 nyc-taxi-auditoria:1.0.0
python docs/generar_reportes.py
```

Resultados y decisiones: [modelo](docs/decision_modelo.md), [despliegue](docs/despliegue.md), [monitoreo](docs/monitoreo.md), [retirada](docs/criterio_retirada.md), [presentación técnica](docs/resultados_tecnico.pdf), [presentación ejecutiva](docs/resultados_ejecutivo.pdf). Los números del Integrador I en `docs/verificacion.md` corresponden a la muestra inicial; el modelo y los nuevos informes corresponden a la muestra sistemática. Los escenarios de deriva y de costo son simulaciones explícitas.

## Cómo entrenar y evaluar el modelo

`modelado/pipeline_proyecto.py` lee `data/processed/viajes_limpios.parquet`. Ordena por fecha y trip_id; reserva el 20% final (3.746 filas) y aprende la preparación en las 14.982 filas anteriores. Las tres particiones de CV solo usan entrenamiento. Orden de notebooks: explorar, features, modelos, comparar, experimentos, validación. Los notebooks importan la preparación común. Desde `modelado/`, `python pipeline_proyecto.py` imprime el contrato, la huella y los tamaños.

## Modelo final

Gradient boosting, corrida `f4f711aae3d24ab69921f2d4dbf8ff4d`; MAE final 2,3217 USD frente a 9,4338 de la mediana. CV temporal 2,2638 ± 0,0706. La selección usa CV y el bloque final se conserva para evaluación. La muestra y los parámetros están en `docs/modelo.json`.

## Cómo correr el servicio

Sigue primero el entrenamiento, registro, promoción y exportación descritos arriba. La imagen verificada carga la versión 2 de la corrida final; un registro nuevo tendrá sus propios números. Con el contenedor en el puerto 8011:

```bash
curl -X POST http://localhost:8011/predecir -H "Content-Type: application/json" -d '{"pickup_datetime":"2025-01-20T12:00:00","trip_distance":3.5,"passenger_count":1,"pickup_location_id":100,"dropoff_location_id":101}'
```

Respuesta verificada: `{"id_prediccion":"<id generado>","tarifa_estimada":22.26,"version_modelo":"2"}`. El identificador cambia en cada petición.

El patrón operativo es batch nocturno de viajes terminados, con ventana propuesta de 24 horas. Para un CSV con `pickup_datetime`, `trip_distance` (millas), `passenger_count`, `pickup_location_id` y `dropoff_location_id`:

```bash
python -m servicio.predecir_lote viajes_terminados.csv tarifas_auditadas.csv
```

La salida conserva trip_id si existe, fila de entrada, versión y run_id. El batch y la API usan la misma preparación y el mismo artefacto exportado. [Evidencia batch](docs/evidencia_batch.json).
