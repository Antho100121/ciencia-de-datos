# Despliegue y registro

La decisión es qué cobros de viajes ya terminados revisar durante la siguiente jornada. Se elige **batch nocturno**, con una ventana operativa propuesta de 24 horas. Los viajes se conocen al cerrar la jornada. La distancia es medida, no predicha antes del viaje. Una API sirve el mismo modelo para que un tablero o un lote pueda pedir una estimación; no convierte el caso en una promesa de tarifa instantánea.

## Versionado y registro

Modelo `nyc-taxi-auditoria`, alias `produccion`, versión **2**, corrida `f4f711aae3d24ab69921f2d4dbf8ff4d`. MAE de bloque final 2.3217 USD; CV temporal 2.2638 ± 0.0706. Se registraron dos versiones del mismo artefacto aprobado para comprobar publicación, alias y reversión; no se presentan como dos modelos distintos.

La exportación incluye `servicio/modelo.joblib` y `servicio/modelo_metadata.json`. El contenedor carga ambos sin necesitar acceso a MLflow. `/salud` y `/predecir` responden versión; el registro JSONL agrega identificador, fecha, entrada y salida. Los pesos no se versionan en Git.

Para volver a la versión anterior: `python -m servicio.promover 1`, `python -m servicio.exportar_modelo`, reconstruir la imagen y reiniciar el servicio. Mover el alias no cambia un proceso que ya cargó el modelo. La promoción comprueba que el run_id sea la corrida final documentada; una corrida nueva exige actualizar la decisión. En el proyecto académico la aprobación la realiza su responsable; en un despliegue real la aprueban operaciones y el dueño del modelo, con evidencia de costo, grupos y pruebas.

No se ejecutan sanciones automáticamente. La sustitución de un modelo solo se acepta si mejora la validación temporal y el costo supuesto, no introduce regresiones graves por grupo, y pasa las pruebas del servicio. Esos controles son propuestas de gobierno; la evidencia local no es una aprobación de producción comercial.

## Infraestructura de verificación

MLflow local de pruebas: `http://127.0.0.1:5051`; el Codespace puede usar 5050 definiendo `MLFLOW_TRACKING_URI`. Servicio Docker: `http://127.0.0.1:8011`. El horario de Kestra permanece desactivado. Las respuestas HTTP de verificación se conservan en `evidencia_servicio_docker.json`.
