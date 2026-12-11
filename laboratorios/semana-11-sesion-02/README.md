# Semana 11, Sesión 2: Esquemas de validación y evaluación de modelos

> Entrega individual asistida con código y salidas ejecutadas. No se simulan intervenciones de clase. Los números corresponden a la evidencia enlazada; las lecturas se distinguen de las conclusiones propias.


> Objetivo de la sesión: seleccionar un esquema de validación adecuado al contexto de los datos de tu proyecto (aleatorio, temporal, por grupo) y elegir la métrica de evaluación correcta según el costo relativo de cada tipo de error.

**Lectura previa de esta sesión:** ["How Metrics (and LLMs) Can Trick You: A Field Guide to Paradoxes"](https://towardsdatascience.com/how-metrics-and-llms-can-trick-you-a-field-guide-to-paradoxes/), Towards Data Science.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen, capítulo 6 (desarrollo y evaluación de modelos offline).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn. Ten a mano tu `pipeline_proyecto.py` y el modelo final que elegiste la sesión pasada. Los laboratorios de hoy son notebooks, como los de la Semana 10 y la sesión pasada.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la paradoja de la exactitud (accuracy paradox)? ¿Qué métricas recomienda en su lugar?**

Una exactitud alta puede esconder que la clase minoritaria nunca se detecta. Conviene revisar recall, precisión, matriz de confusión, PR y costo de errores según la acción.

**El artículo cita la ley de Goodhart: "cuando una medida se convierte en objetivo, deja de ser una buena medida". ¿Qué ejemplo da, y qué tiene que ver con elegir un modelo por una sola métrica?**

Aplicado al caso: clasificar todo como legítimo optimiza una exactitud de 95% mientras deja pasar todos los fraudes. Optimizar un solo indicador puede alejar el sistema del objetivo real.

## Pregunta de apertura

La sesión pasada elegiste el modelo con menor error sobre los 595 viajes de prueba. ¿Cuánto cambiaría ese error si la división hubiera sido otra? ¿Lo viste en algún lado del registro?

Puede variar con las filas y con el esquema. El registro de semillas ayuda; la validación cruzada muestra esa variación.

## Ejercicio 1: tres formas de validar el mismo modelo

Notebook: [`starter/ejercicio1_validacion.ipynb`](./starter/ejercicio1_validacion.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), con la preparación de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Ya trae una función `evaluar` que corre una validación cruzada con el esquema que le pases y guarda el error de cada pliegue. Los 4 `TODO` son tres esquemas de validación y dos métricas. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** con una sola división, el gradient boosting dio 1.2754 y el bosque 1.3016. Con 5 pliegues al azar, ¿esperas que los cinco errores del gradient boosting sean parecidos entre sí? ¿Cuánto esperas que varíen?

No idénticos: el boosting aleatorio dio media 1,2288 y desviación 0,0361; una única división no muestra toda la incertidumbre.

**Respuesta 2 (TODO 2):** en la validación temporal, cada pliegue entrena con los viajes anteriores y valida con los siguientes. ¿Esperas un error mayor o menor que con pliegues al azar? ¿Por qué?

En esta corrida fue mayor: 1,3099 ± 0,0693, porque entrenar pasado y validar futuro exige generalizar en el tiempo.

**Respuesta 3 (TODO 3):** en la validación por zona, ninguna zona de origen aparece a la vez en entrenamiento y en validación. ¿Qué pliegue crees que va a tener el peor error?

El peor fue el que dejó fuera una zona problemática: el error por zona llegó a 6,43, frente a aproximadamente 1,2-1,3 en otros pliegues.

**Respuesta 4 (TODO 4):** la app muestra una tarifa estimada antes del viaje, y el pasajero reclama si la real sale más de 20% por encima. ¿Qué métrica dice mejor cuántos reclamos va a haber: el MAE, el RMSE, o el porcentaje de viajes subestimados en más de 20%?

La fracción subestimada en más de 20% está más cerca del mecanismo de reclamo; MAE y RMSE no cuentan directamente esos casos.

**Lo que confirmó la tabla, esquema por esquema:**

Aleatorio boosting: 1,2288 ± 0,0361; aleatorio bosque: 1,2880 ± 0,0291; temporal boosting: 1,3099 ± 0,0693; por zona: 2,2996 ± 2,0648, peor pliegue 6,43.

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja durante esta ejecución. La conclusión es una revisión individual a partir del código y la evidencia guardada.

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

## Ejercicio 2: el 95% que no detecta nada

Solo o en pareja. Notebook: [`starter/ejercicio2_fraude_y_umbral.ipynb`](./starter/ejercicio2_fraude_y_umbral.ipynb), sobre [`starter/pagos_taxi.csv`](./starter/pagos_taxi.csv): 6000 pagos de la app de taxis, de los que unos 300 resultaron fraudulentos. Mismo esqueleto del Ejercicio 1, con un problema de clasificación. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿qué accuracy tiene la línea base que nunca predice fraude? ¿Y qué recall?

Accuracy 0,9508 y recall 0: acierta mayorías sin detectar fraudes.

**Respuesta 2:** ¿cuánto mejora la accuracy del gradient boosting sobre la línea base, y cuánto mejora el recall? ¿Cuál de los dos números describe mejor lo que gana la empresa?

Boosting llega a 0,9712, mejora 0,0204 puntos absolutos, y recall 0,4610 frente a cero. El recall y el costo describen mejor la captura de fraude que la accuracy sola.

**Respuesta 3:** con el umbral 0.5, ¿cuántos fraudes deja pasar el gradient boosting? ¿Qué umbral eligió el paso 5, y cuántos fraudes y falsas alarmas tiene con ese umbral?

Con 0,5 deja pasar 159 fraudes. El mínimo de costo fue umbral 0,10: 122 fraudes no detectados y 222 falsas alarmas, costo 5.546 USD con supuestos de 40 y 3 USD.

**Si terminas antes:** si la revisión manual de una falsa alarma costara 20 dólares en vez de 3, ¿el umbral elegido sube o baja? Cambia la constante y comprueba.

Sube: con falsas alarmas a 20 USD su costo pesa más y conviene revisar menos. El análisis adicional recalcula los umbrales sin cambiar las probabilidades.

## Ejercicio 3: la validación y la métrica de tu proyecto

Usa tu `pipeline_proyecto.py` y el modelo final de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `validacion_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que evalúe tu modelo final (y el segundo mejor) con validación cruzada, con dos esquemas: el que corresponde a tus datos (temporal si predices el futuro, por grupo si la misma entidad aparece muchas veces, estratificado si clasificas una clase poco frecuente) y uno al azar, para comparar. El notebook guarda una tabla con el promedio, la desviación y cada pliegue.

### Entregable 2: la métrica del negocio

Escribe qué error es más caro en tu proyecto (sobreestimar o subestimar, un falso positivo o un falso negativo) y cuánto, aunque sea aproximado. Calcula en el mismo notebook una métrica que refleje ese costo, además de la métrica que venías usando.

### Entregable 3: respuestas

**¿Qué esquema de validación corresponde a tu proyecto, y por qué?**

Temporal: se auditan viajes posteriores con features observables al cierre, no una población mezclada aleatoriamente.

**¿Cambió la conclusión entre el esquema al azar y el tuyo? Muestra los números.**

|                                    |   mean |    std |
|:-----------------------------------|-------:|-------:|
| ('gradient boosting', 'aleatorio') | 2.3482 | 0.0734 |
| ('gradient boosting', 'temporal')  | 2.2638 | 0.0865 |
| ('red neuronal', 'aleatorio')      | 2.4588 | 0.0684 |
| ('red neuronal', 'temporal')       | 2.4576 | 0.0777 |

**¿La diferencia entre tu modelo final y el segundo es mayor que la variación entre pliegues? ¿Sigues eligiendo el mismo?**

El boosting sigue primero. La diferencia temporal media frente a la red es aproximadamente 0,194 USD; las desviaciones están en la tabla. Con tres pliegues de un mes no afirmo significación estadística general.

**¿Qué métrica del negocio elegiste, y qué dice que no decía la anterior?**

Costo asimétrico: 2×subestimación + sobreestimación por viaje, con ponderación explícita de negocio. El candidato da 3,5902 frente a 17,0091 de la referencia; es una unidad ponderada, no ahorro observado.

## Antes de la próxima sesión

**Lectura:** ["MLOps: Batch vs Online ML Systems"](https://medium.com/mlops-republic/mlops-batch-vs-online-ml-system-cbacee834837), MLOps Republic.

La app de taxis usa dos modelos: uno estima la tarifa antes de pedir el viaje, otro decide si un pago es fraude. ¿Alguno de los dos se podría calcular una vez por noche para todos los casos posibles? ¿Cuál tiene que responder en el momento, y en cuánto tiempo?

Reservas conocidas pueden puntuarse de noche; destinos nuevos y pagos que requieren bloquear una operación deben evaluarse online. La latencia depende del proceso: propuesta <100 ms para interacción, frente a horas para lote.
