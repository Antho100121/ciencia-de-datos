# Decisión del modelo de auditoría NYC Taxi

Se elige **gradient boosting**, corrida `f4f711aae3d24ab69921f2d4dbf8ff4d`, para un piloto de auditoría nocturna con revisión humana. La selección usa la menor media de CV temporal en el bloque de entrenamiento; el bloque final se reserva para informe, sin ajustar hiperparámetros contra él.

## Evidencia comparable

| modelo            |   mae_entrenamiento |   mae_prueba |   cv_media |   cv_desviacion |   costo_asimetrico |   segundos |
|:------------------|--------------------:|-------------:|-----------:|----------------:|-------------------:|-----------:|
| linea base        |              9.2731 |       9.4338 |     8.7922 |          0.2371 |            17.0091 |     0.1407 |
| ridge             |              2.6778 |       2.7196 |     2.6434 |          0.0884 |             4.2043 |     0.1787 |
| gradient boosting |              2.1869 |       2.3217 |     2.2638 |          0.0706 |             3.5902 |     5.5336 |
| red neuronal      |              2.2241 |       2.4439 |     2.4576 |          0.0634 |             3.7519 |    10.46   |

Archivo limpio SHA-256: `8e3092ae46476795b2e44f7737dca057fa44eb317e312557654d1e3202b34ca8`. 18728 viajes válidos, 14982 de entrenamiento y 3746 del bloque final. Fechas 2025-01-01 00:01:44 a 2025-01-31 23:56:42; corte 2025-01-26 00:00:28. La muestra sistemática de 20.000 filas fuente cubre enero de 2025, no varios años ni un muestreo probabilístico de pasajeros.

El MAE final es 2.3217 USD frente a 9.4338 USD de la mediana: mejora descriptiva de 75.39%. El costo asimétrico es 3.5902, con el supuesto explícito de ponderar doble una subestimación; no es ahorro financiero observado.

## Validación y elección

|                                    |   mean |    std |
|:-----------------------------------|-------:|-------:|
| ('gradient boosting', 'aleatorio') | 2.3482 | 0.0734 |
| ('gradient boosting', 'temporal')  | 2.2638 | 0.0865 |
| ('red neuronal', 'aleatorio')      | 2.4588 | 0.0684 |
| ('red neuronal', 'temporal')       | 2.4576 | 0.0777 |

La CV temporal impide aprender del futuro y ejecuta la preparación dentro de cada pliegue. El segundo candidato es la red neuronal; las distribuciones de error de los pliegues y los resultados al azar se conservan en `modelado/validacion_proyecto.csv`. Tres pliegues de un solo mes no prueban estabilidad estacional. No se interpreta la diferencia como significación estadística demostrada.

El ensamblaje cuesta 5.53 s para el entrenamiento más la CV en la máquina de verificación. Tiene importancias globales y reglas locales inspeccionables, sin equivaler a explicación causal. La red incorpora 8.385 parámetros en esta preparación y no ganó la selección temporal. La prueba del asistente sobre diez filas es ilustrativa, no un criterio para reemplazar la validación.

## Reproducción y límites

La corrida guarda columnas, hiperparámetros, semilla, corte temporal, huella, métricas y el pipeline como `modelo`. El notebook carga ese artefacto y reproduce su MAE. Git conserva el código; `requirements.txt` fija versiones directas. Los tiempos y pequeñas diferencias numéricas pueden cambiar entre máquinas. MLflow y los datos locales se regeneran siguiendo el README; no se suben al fork.

Se usan distancia observada y zonas para auditar al cierre del viaje: **no es una cotización antes de viajar**. No se usan tarifa, total, propina ni componentes derivados del objetivo como entradas. La tarifa esperada no autoriza sanciones automáticas a conductores o pasajeros.
