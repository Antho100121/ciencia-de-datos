# Semana 9, Sesión 1: Ingeniería de características: principios aplicados

> Entrega individual asistida con código y salidas ejecutadas. No se simulan intervenciones de clase. Los números corresponden a la evidencia enlazada; las lecturas se distinguen de las conclusiones propias.


> Objetivo de la sesión: explicar por qué una misma variable cruda puede necesitar codificaciones distintas según el modelo que la consuma, y diseñar al menos dos features derivadas para el dataset de tu proyecto.

**Lectura previa de esta sesión:** ["Feature Engineering that Makes Business Sense"](https://towardsdatascience.com/feature-engineering-that-makes-business-sense-419b9403236e/), Towards Data Science.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen (O'Reilly, 2022), Capítulo 5: Feature Engineering.

## Requisitos antes de esta sesión

pandas y matplotlib, de la sesión pasada. numpy se instala junto con pandas; verifica con:

```
python3 -c "import numpy; print(numpy.__version__)"
```

Ten a mano tu notebook de exploración de la Semana 8, Sesión 2: las features de hoy salen de tus 3 hallazgos.

Los laboratorios de hoy siguen siendo notebooks: diseñar una feature es probar varias ideas y mirar cuál aporta. La próxima sesión, las features que se queden pasan a un script, que es lo que corre en producción.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué diferencia a una feature que tiene sentido de negocio de una que solo mejora una métrica?**

Una feature útil representa un mecanismo o una decisión del negocio, está disponible al predecir y generaliza; una mejora espuria puede ser fuga o una coincidencia del conjunto de prueba.

**Elige uno de los ejemplos del artículo: ¿qué conocimiento del negocio traduce a una columna, y cómo?**

Como aplicación al caso del curso, JFK-Manhattan se traduce a un indicador binario de tarifa fija. Es conocimiento de la regla del servicio; no atribuyo este ejemplo como cita literal de una lectura externa.

## Pregunta de apertura

La exploración encontró dos patrones que no existen como columnas: la tarifa fija entre JFK y Manhattan, y viajes que cuestan más por kilómetro a ciertas horas. El modelo solo ve columnas. ¿Cómo le das esa información?

Construyo es_tarifa_fija, hora cíclica y hora pico en día hábil. El modelo recibe columnas derivadas, no una explicación verbal.

## Ejercicio 1: features de fecha y hora

Notebook: [`starter/ejercicio1_features_tiempo.ipynb`](./starter/ejercicio1_features_tiempo.ipynb), sobre [`starter/viajes_taxi.csv`](./starter/viajes_taxi.csv), el mismo dataset de la sesión pasada. Ya quita los errores confirmados, convierte `fecha_hora_inicio` y compara la tarifa por kilómetro según la hora pico; faltan 4 `TODO`: hora, día de la semana, fin de semana, hora pico y la hora como ciclo. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 4), antes de ver la solución:** si dejas la hora como un número del 0 al 23, ¿qué tan lejos queda la hora 23 de la hora 0 para un modelo que mide distancias entre números? ¿Y en el reloj?

La distancia numérica es 23, pero en el reloj solo una hora. Seno y coseno dejan una distancia aproximada de 0,2611 para 23-0 y para 11-12.

**Respuesta 2 (TODO 3):** sin el TODO 3, el Paso 4 muestra un solo grupo. Con la hora pico construida, ¿esperas que la tarifa por kilómetro sea más alta o más baja en hora pico? ¿Por qué, si la tarifa depende de la distancia y de la duración?

Espero mayor tarifa por km en hora pico por el componente de tiempo y tráfico. Medianas observadas: 3,52 USD/km en pico y 3,22 fuera de pico.

**Respuesta 3:** la duración del viaje no existe al pedir el taxi, pero la hora sí. ¿Qué parte de lo que la duración le diría al modelo puede traer `es_hora_pico`?

Aporta una expectativa de congestión conocida de antemano, sin usar la duración efectivamente realizada.

**Lo que confirmó la salida, TODO por TODO:**

No pico: 3,22; pico: 3,52 USD/km. Distancias cíclicas 23-0 y 11-12: 0,26 y 0,26; las distancias numéricas son 23 y 1.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja durante esta ejecución. La conclusión es una revisión individual a partir del código y la evidencia guardada.

## Ejercicio 2: zona, codificación y disponibilidad

Solo o en pareja. Notebook: [`starter/ejercicio2_features_zona.ipynb`](./starter/ejercicio2_features_zona.ipynb), sobre el mismo `viajes_taxi.csv`. Completa los 4 `TODO`. La última celda imprime una comprobación por TODO: complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿cuántos viajes tienen `es_tarifa_fija` en 1, y qué tarifa mínima y máxima tienen? ¿Qué te dice eso sobre lo que un modelo lineal puede aprender con esta columna?

300 viajes, mínimo y máximo 70,00. El indicador permite separar un régimen fijo del régimen que aumenta con distancia; puede requerir interacción o un modelo no lineal.

**Respuesta 2:** ¿cuántas columnas crea one-hot para la zona de origen, y cuántas la codificación ordinal? Si el modelo es una regresión lineal, ¿cuál de las dos usarías, y por qué la otra le da información falsa?

One-hot crea ocho columnas; ordinal crea una. En una regresión uso one-hot porque el orden alfabético no representa cercanía ni una relación monotónica entre zonas.

**Respuesta 3:** ¿qué columnas del dataset no existen al pedir el taxi? ¿Qué pasaría con el modelo si las usaras para entrenar?

No existen todavía tarifa final, propina y duración real. Entrenar con ellas daría evaluación optimista y una interfaz imposible de alimentar en producción.

## Ejercicio 3: dos features para tu proyecto

Usa el mismo archivo de tu exploración de la Semana 8 y copia la plantilla [`plantilla-features/features_proyecto.ipynb`](./plantilla-features/features_proyecto.ipynb) a `psets/proyecto/modelado/`, al lado de tu notebook de exploración. Todo lo que pide este ejercicio queda en el notebook: el código de cada feature, la evidencia y la justificación en las celdas de texto.

### Paso 1: el momento de la predicción (5 minutos)

En la primera celda de texto, escribe qué predice tu modelo y en qué momento: qué información existe en ese instante y cuál todavía no.

### Paso 2: construye las 2 features (15 minutos)

Crea 2 columnas nuevas, derivadas de las existentes, cada una en su celda y con su evidencia (una correlación, una diferencia de promedios). Al menos una tiene que salir de uno de tus hallazgos de la exploración. Si pruebas una idea que no aporta, deja la celda y escribe por qué la descartas: también es evidencia.

### Paso 3: justifica cada feature (5 minutos)

Debajo de cada feature: de qué hallazgo o conocimiento del dominio sale, qué evidencia muestra que aporta, y por qué existe en el momento de predecir. Si alguna es categórica, di qué codificación usarías según el modelo que planeas entrenar. Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de features en tu fork:**

[Features de mi proyecto](../../psets/proyecto/modelado/features_proyecto.ipynb). Define la auditoría al cierre del viaje y comparte las transformaciones con el servicio.

## Antes de la próxima sesión

**Lectura:** ["The Dreaded Antagonist: Data Leakage in Machine Learning"](https://towardsdatascience.com/the-dreaded-antagonist-data-leakage-in-machine-learning-5f08679852cc/), Towards Data Science.

Para escalar la distancia antes de entrenar, le restas la media y la divides por la desviación estándar. ¿Con qué viajes calculas esa media: con todos, o solo con los de entrenamiento? ¿Cambia algo?

Solo con entrenamiento. El conjunto de prueba no debe influir ni en medianas ni en escalas, aunque una diferencia pequeña de error no revele el problema.
