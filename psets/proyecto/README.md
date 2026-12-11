# NYC Yellow Taxi — Laboratorio integrador I

Pipeline batch de viajes pagados: descarga NYC TLC, registra la ingesta en PostgreSQL, limpia el histórico, carga DuckDB, construye modelos de dbt y concilia agregados diarios con Spark. Permite revisar volumen y recaudación para planificación operativa. Es la entrega de datos de la semana 7; no incluye un modelo predictivo entrenado.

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
