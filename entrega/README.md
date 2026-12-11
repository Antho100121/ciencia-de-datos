# Entrega: segunda mitad del semestre

Repositorio fork de `Yarit012/data-science-end-to-end`, con la semana 15 incorporada desde el curso `ErickNaunay/data-science-end-to-end`. Conserva la atribución y los enunciados originales.

Los quince laboratorios desde semana 8 sesión 2 hasta semana 15 sesión 2 están resueltos en `starter/`, con respuestas en cada README. Los notebooks guardan sus salidas; `templates/` conserva las plantillas didácticas. Las reflexiones grupales se identifican como trabajo individual asistido; no se inventan participaciones de clase.

| Laboratorio | Solución y respuestas |
|---|---|
| semana-08-sesion-02 | [README](../laboratorios/semana-08-sesion-02/README.md) · [código](../laboratorios/semana-08-sesion-02/starter/) |
| semana-09-sesion-01 | [README](../laboratorios/semana-09-sesion-01/README.md) · [código](../laboratorios/semana-09-sesion-01/starter/) |
| semana-09-sesion-02 | [README](../laboratorios/semana-09-sesion-02/README.md) · [código](../laboratorios/semana-09-sesion-02/starter/) |
| semana-10-sesion-01 | [README](../laboratorios/semana-10-sesion-01/README.md) · [código](../laboratorios/semana-10-sesion-01/starter/) |
| semana-10-sesion-02 | [README](../laboratorios/semana-10-sesion-02/README.md) · [código](../laboratorios/semana-10-sesion-02/starter/) |
| semana-11-sesion-01 | [README](../laboratorios/semana-11-sesion-01/README.md) · [código](../laboratorios/semana-11-sesion-01/starter/) |
| semana-11-sesion-02 | [README](../laboratorios/semana-11-sesion-02/README.md) · [código](../laboratorios/semana-11-sesion-02/starter/) |
| semana-12-sesion-01 | [README](../laboratorios/semana-12-sesion-01/README.md) · [código](../laboratorios/semana-12-sesion-01/starter/) |
| semana-12-sesion-02 | [README](../laboratorios/semana-12-sesion-02/README.md) · [código](../laboratorios/semana-12-sesion-02/starter/) |
| semana-13-sesion-01 | [README](../laboratorios/semana-13-sesion-01/README.md) · [código](../laboratorios/semana-13-sesion-01/starter/) |
| semana-13-sesion-02 | [README](../laboratorios/semana-13-sesion-02/README.md) · [código](../laboratorios/semana-13-sesion-02/starter/) |
| semana-14-sesion-01 | [README](../laboratorios/semana-14-sesion-01/README.md) · [código](../laboratorios/semana-14-sesion-01/starter/) |
| semana-14-sesion-02 | [README](../laboratorios/semana-14-sesion-02/README.md) · [código](../laboratorios/semana-14-sesion-02/starter/) |
| semana-15-sesion-01 | [README](../laboratorios/semana-15-sesion-01/README.md) · [código](../laboratorios/semana-15-sesion-01/starter/) |
| semana-15-sesion-02 | [README](../laboratorios/semana-15-sesion-02/README.md) · [código](../laboratorios/semana-15-sesion-02/starter/) |

## Proyecto propio e integradores

- [Integrador I y proyecto completo](../psets/proyecto/README.md): TLC real, calidad, DuckDB, dbt, Spark y Kestra; se conserva el avance Snowflake histórico.
- [Seis notebooks del proyecto](../psets/proyecto/modelado/): exploración, features, modelos, comparación con LLM, experimentos y validación.
- [Servicio versionado](../psets/proyecto/docs/despliegue.md) y [monitoreo](../psets/proyecto/docs/monitoreo.md), con [criterio de retirada](../psets/proyecto/docs/criterio_retirada.md).
- [Integrador II: hoteles](../laboratorios/semana-15-sesion-02/README.md), con cinco etapas oficiales aprobadas, tres tests y decisión ejecutiva.
- Presentaciones [técnica](../psets/proyecto/docs/resultados_tecnico.pdf) y [ejecutiva](../psets/proyecto/docs/resultados_ejecutivo.pdf).

## Verificación ejecutada

| Verificación | Resultado | Evidencia |
|---|---|---|
| Comandos de laboratorios | 36/36 ejecuciones correctas | [JSON](evidencia/verificacion_scripts.json) |
| Notebooks del curso | 13/13 ejecuciones correctas | [JSON](evidencia/verificacion_notebooks.json) |
| Notebooks del proyecto | 6/6 ejecuciones correctas | [JSON](evidencia/verificacion_proyecto_notebooks.json) |
| Etapas, ejecución y tests del hotel | 7/7 ejecuciones correctas | [JSON](evidencia/verificacion_hotel.json) |
| Tests del proyecto | 23 aprobados | `python -m pytest psets/proyecto -q` |
| Pipeline completo Docker y Kestra | SUCCESS; 12 tests dbt y Spark coinciden | [Docker](../psets/proyecto/docs/evidencia_docker_sistematico.json) · [Kestra](evidencia/kestra_sistematico.json) |
| APIs Docker de tarifa y fraude | HTTP real, casos válidos y 422 inválido | [JSON](evidencia/servicios_laboratorio.json) |
| API Docker del proyecto | Modelo cargado, versión y predicción | [JSON](../psets/proyecto/docs/evidencia_servicio_docker.json) |

[CI y prueba de fallo/corrección](CI.md). Los comprobadores oficiales `comprobar.py` no se modificaron. Los JSON describen ejecuciones reales; no sustituyen volver a ejecutar los scripts.

## Reproducir

Usa Python 3.11 y Java 17. Desde la raíz:

```bash
python -m pip install -r entrega/requirements.txt
python -m ipykernel install --user --name python3
# En otra terminal: mlflow server --host 127.0.0.1 --port 5050
# Define MLFLOW_TRACKING_URI=http://127.0.0.1:5050
python entrega/verificar.py notebooks
python entrega/verificar.py scripts
python entrega/verificar.py hotel
python -m pytest psets/proyecto -q
```

El verificador ejecuta cada script en su propia carpeta y cada notebook con kernel nuevo. Si usas otro kernel define `LAB_KERNEL`. El registro MLflow, modelos `.joblib`, DuckDB y datos TLC descargados se regeneran; no están en Git. Las versiones del registro pueden ser diferentes al repetir. Para ejecutar todo desde un registro vacío, sigue el orden anterior y el README del proyecto. Las APIs de la semana 12 deben entrenarse antes de construir sus imágenes.

Los números de ahorro usan los costos del caso o supuestos explícitos; no son ahorros observados en producción. El resultado del proyecto es sobre enero de 2025, con evaluación temporal dentro del mes. Las respuestas LLM guardan prompt, números y procedencia; los precios usados en el curso son escenarios ilustrativos, no una factura real.
