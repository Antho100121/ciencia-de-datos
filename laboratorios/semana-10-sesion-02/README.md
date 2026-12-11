# Semana 10, Sesión 2: Entrenamiento y comparación de modelos II: ¿ensamblaje, red neuronal simple o un LLM?

> Entrega individual asistida con código y salidas ejecutadas. No se simulan intervenciones de clase. Los números corresponden a la evidencia enlazada; las lecturas se distinguen de las conclusiones propias.


> Objetivo de la sesión: comparar, sobre el problema de tu proyecto, un modelo de ensamblaje, una red neuronal simple entrenada con una librería de alto nivel y un LLM usado vía prompting, y decidir cuál conviene según desempeño, costo y explicabilidad.

**Lectura previa de esta sesión:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

**Referencia de esta sesión:** [Neural network models, supervised (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html).

## Requisitos antes de esta sesión

- Nada nuevo que instalar: la red neuronal es `MLPRegressor`, de scikit-learn.
- Acceso a un LLM de chat (ChatGPT, Claude, Gemini u otro; la versión gratuita alcanza), para el Ejercicio 2.
- La tabla de resultados de tu proyecto de la sesión pasada, y tu `pipeline_proyecto.py`.

Como la sesión pasada, los laboratorios son notebooks que importan la preparación de un script (`preparacion_taxis.py` en los Ejercicios 1 y 2, tu `pipeline_proyecto.py` en el 3).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿para qué tipo de datos y de problema conviene el aprendizaje automático clásico, y para cuál un LLM?**

Modelos clásicos son adecuados para predicción supervisada tabular con etiquetas. Un LLM aporta lenguaje y contexto no estructurado, con costo y modos de error distintos; los LLM también son aprendizaje automático.

**El artículo compara las dos opciones en datos, costo y explicabilidad. ¿Cuál de esas tres diferencias pesa más para tu proyecto?**

Pesa la reproducibilidad de una estimación numérica auditable y el costo operativo de muchas consultas; el problema no exige comprender documentos libres.

## Pregunta de apertura

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Además de error: costo, latencia, estabilidad, explicabilidad y comportamiento con datos nuevos; no elegir por una muestra favorable.

## Ejercicio 1: una red neuronal frente al ensamblaje

Notebook: [`starter/ejercicio1_red_neuronal.ipynb`](./starter/ejercicio1_red_neuronal.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv). Ya entrena el gradient boosting de la sesión pasada con la misma preparación y la misma división, importadas de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Los 3 `TODO` son la red neuronal, cuántos parámetros aprendió y qué columnas usa más el ensamblaje. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** sin resolver, la red sale peor que el ensamblaje y aparece una advertencia `ConvergenceWarning`. ¿Qué crees que significa? ¿Qué esperas al dejarla entrenar hasta 1000 iteraciones?

No alcanzó el criterio de convergencia dentro del límite. Más iteraciones puede mejorar, pero se debe controlar validación y no asumir que entrenar más siempre ayuda.

**Respuesta 2 (TODO 2):** una capa oculta de 64 neuronas recibe las 25 columnas preparadas y entrega una tarifa. ¿Cuántos números tiene que aprender?

25×64 + 64 sesgos + 64×1 + 1 sesgo = 1.729 parámetros.

**Respuesta 3 (TODO 3):** ¿qué columna esperas que el ensamblaje use más? Si la app le muestra al conductor por qué la tarifa estimada es 70 dólares, ¿cuál de los dos modelos te permite responder?

Distancia domina, junto con la regla de tarifa fija y hora pico. El ensamblaje permite inspeccionar importancias y reglas, aunque importancia no significa causalidad ni explicación única.

**Lo que confirmó la salida, TODO por TODO:**

En el ejercicio 1: boosting MAE 1,2754 y 0,208 s; red MAE 1,1695 y 3,10 s, con 1.729 parámetros. Las importancias y tiempos exactos se conservan en la salida ejecutada.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja durante esta ejecución. La conclusión es una revisión individual a partir del código y la evidencia guardada.

## Ejercicio 2: tres soluciones sobre los mismos 20 viajes

Solo o en pareja. Notebook: [`starter/ejercicio2_tres_soluciones.ipynb`](./starter/ejercicio2_tres_soluciones.ipynb), sobre el mismo `viajes_features.csv`. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación.

1. Completa los `TODO` 1 a 3 y corre las celdas hasta la que escribe `prompt_llm.txt`: 30 viajes con su tarifa como ejemplos y 20 viajes sin tarifa.
2. Copia `prompt_llm.txt` completo en un LLM de chat. Guarda los 20 números que responda, uno por línea, en `respuestas_llm.txt`, en la carpeta `starter`.
3. Completa los pasos 4 y 5 y corre sus celdas y la de la comprobación hasta que todas digan `OK`. Los modelos ya están entrenados en el kernel: no hace falta volver a correr las celdas de arriba. Para el paso 5, busca el precio por millón de tokens de entrada del modelo que usaste en la página de precios de su proveedor.

**Respuesta 1:** ¿qué LLM usaste? Completa la tabla con los números de tu corrida.

| | Error en los 20 viajes | Costo de entrenar | Costo de 10 000 viajes al mes | ¿Puedes explicar una predicción? |
|---|---|---|---|---|
| Gradient boosting | 0,8957 USD | 0,246 s aprox.; depende de máquina | inferencia local, sin tarifa por llamada | importancias y reglas inspeccionables |
| Red neuronal | 0,9278 USD | véase tiempo de entrenamiento en el notebook | inferencia local, sin tarifa por llamada | explicación menos directa |
| LLM | 1,2660 USD | sin entrenamiento local | 0,4616 USD de entrada, escenario ilustrativo GPT-5 | justificación verbal no garantiza mecanismo aprendido |

**Respuesta 2:** corre el mismo prompt otra vez, en una conversación nueva. ¿Te dio los mismos 20 números? ¿Qué problema le trae eso a una app que le cobra al pasajero?

Se conserva una respuesta real del asistente y su procedencia. No afirmo haber abierto una segunda conversación independiente ni observar una repetición que no se ejecutó. En una app de cobro, la reproducibilidad debe comprobarse y fijarse; no se debe asumir a partir de una sola respuesta.

**Respuesta 3:** busca en tus 20 respuestas la peor predicción del LLM. ¿Qué tiene de particular ese viaje? ¿Lo habría aprendido el ensamblaje con las 2380 filas de entrenamiento?

El notebook conserva los mismos veinte casos y el cálculo del error; los viajes JFK-Manhattan siguen una regla fija. La peor fila y su error se documentan en el análisis adicional guardado en entrega/evidencia/analisis_adicional.json, sin usar esa etiqueta para generar la respuesta.

**Si terminas antes:** el error en los 20 viajes de muestra no es el mismo que en los 595 de prueba. ¿Por qué no se mide el LLM sobre los 595, y qué tan confiable es una comparación sobre 20?

Por costo de interacción y tiempo se usaron veinte. Es una muestra pequeña, con alta variación; no permite ordenar universalmente modelos ni reemplaza evaluar los 595.

## Ejercicio 3: ¿qué solución conviene para tu proyecto?

Usa tu pipeline y la tabla de resultados de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `comparar_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que importe de ahí tu preparación y tu división, y entrene el mejor ensamblaje de la sesión pasada y una red neuronal simple (`MLPRegressor` o `MLPClassifier`), y registre para cada uno la métrica de prueba, los segundos de entrenamiento y, para la red, la cantidad de parámetros.

### Entregable 2: la prueba del LLM

Elige 10 filas de tu conjunto de prueba y escribe un prompt con algunas filas de entrenamiento como ejemplos, como el de `prompt_llm.txt`. Pásalo a un LLM y registra su métrica sobre esas 10 filas, junto con la de tus dos modelos sobre las mismas 10. Si tu problema no se puede plantear así (por ejemplo, porque cada predicción necesita una historia larga), explica por qué; eso también es una respuesta.

### Entregable 3: la decisión

Una tabla con las tres opciones (métrica, costo, explicabilidad) y un párrafo que diga cuál usarías en tu proyecto y por qué, con los números de tu tabla.

| opcion            |   mae_prueba |   mae_10 |   segundos |   parametros |
|:------------------|-------------:|---------:|-----------:|-------------:|
| gradient boosting |       2.3217 |   1.64   |     2.4525 |          nan |
| red neuronal      |       2.4439 |   2.0264 |     3.9792 |         8385 |
| asistente de chat |     nan      |   2.12   |   nan      |          nan |

Elijo el ensamblaje del proyecto por su CV temporal, costo local y trazabilidad; la prueba del asistente sobre diez casos es solo ilustrativa. En mi proyecto: gradient boosting, corrida `f4f711aae3d24ab69921f2d4dbf8ff4d`, MAE futuro 2.3217 USD, CV temporal 2.2638 ± 0.0706. [Decisión completa](../../psets/proyecto/docs/decision_modelo.md).

## Antes de la próxima sesión

**Lectura:** ["Version Controlling in Practice: Data, ML Model, and Code"](https://towardsdatascience.com/version-controlling-in-practice-data-ml-model-and-code-e13c518067dc/), Towards Data Science.

Dos compañeros reportan errores distintos para "el mismo" gradient boosting sobre los mismos datos de taxis. ¿Qué tendrías que saber de cada corrida para descubrir por qué no coinciden?

Versión de datos y código, huella, features, división y semilla, hiperparámetros, dependencias y entorno numérico. El registro permite distinguir una corrida de otra.
