# Semana 10, Sesión 1: Entrenamiento y comparación de modelos I: línea base y ensamblajes

> Entrega individual asistida con código y salidas ejecutadas. No se simulan intervenciones de clase. Los números corresponden a la evidencia enlazada; las lecturas se distinguen de las conclusiones propias.


> Objetivo de la sesión: entrenar un modelo de línea base y un modelo de ensamblaje sobre los datos preparados de tu proyecto, y aplicar regularización cuando el modelo se sobreajusta, sin derivar la matemática del descenso de gradiente.

**Lectura previa de esta sesión:** ["Ensembles in Machine Learning"](https://towardsdatascience.com/ensembles-in-machine-learning-9128215629d1/), Towards Data Science.

**Referencia de esta sesión:** [Ensemble methods (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/ensemble.html).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn, que ya usaste la sesión pasada. Ten a mano el script `pipeline_proyecto.py` de tu proyecto, de la Semana 9, Sesión 2.

Los laboratorios de hoy son notebooks: entrenar y comparar modelos es experimentar, y en un notebook vuelves a correr solo el modelo que cambiaste, sin reentrenar los demás. La preparación no se copia en el notebook: se importa del script, para que todos los modelos usen exactamente la misma.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es un ensamblaje, y en qué se diferencian bagging y boosting en la forma de combinar sus modelos?**

Un ensamblaje combina modelos. Bagging promedia estimadores entrenados con variaciones de datos para reducir varianza; boosting agrega modelos secuencialmente para corregir errores.

**¿Por qué un promedio de muchos árboles puede equivocarse menos que el mejor de esos árboles por separado?**

Si los errores no están perfectamente correlacionados, al promediarlos se compensan parcialmente; no garantiza superar cualquier árbol en cualquier conjunto.

## Pregunta de apertura

Ya tienes los datos listos para entrenar. Si entrenas dos modelos sobre el mismo conjunto y uno da un error mucho menor en entrenamiento que en prueba, ¿qué le está pasando?

Está sobreajustando. Comparo la brecha y la variación en validación independiente.

## Ejercicio 1: línea base, un árbol y un bosque

Notebook: [`starter/ejercicio1_linea_base_y_ensamblaje.ipynb`](./starter/ejercicio1_linea_base_y_ensamblaje.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), el mismo de la sesión pasada. La preparación de la Semana 9 está en [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py) y el notebook la importa. Ya trae una función `evaluar` que entrena cada modelo, mide el error absoluto medio en entrenamiento y en prueba, y lo registra en una tabla. Los 4 `TODO` son los modelos, cada uno en su celda. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** la línea base predice siempre la mediana de la tarifa. ¿Cuánto esperas que se equivoque en promedio? ¿Para qué sirve un modelo que no usa ninguna columna?

En esta división da MAE 12,5308 USD. La mediana es una referencia honesta sin features: permite cuantificar si aprender aporta algo.

**Respuesta 2 (TODO 2):** un árbol sin límite puede seguir partiendo los datos hasta dejar un viaje por hoja. ¿Qué error esperas en entrenamiento, y qué esperas en prueba?

Casi cero en entrenamiento y mayor error en prueba, porque puede memorizar filas y sus ruidos.

**Respuesta 3 (TODO 3 y 4):** ¿qué esperas que pase con la brecha entre entrenamiento y prueba al limitar la profundidad? ¿Y con 200 árboles promediados?

Limitar profundidad reduce varianza y puede aumentar sesgo; promediar 200 árboles suele estabilizar, sin convertir la prueba en entrenamiento.

**Lo que confirmó la tabla, TODO por TODO:**

| modelo            |   mae_entrenamiento |   mae_prueba |   brecha |   segundos |
|:------------------|--------------------:|-------------:|---------:|-----------:|
| linea base        |             13.1998 |      12.5308 |  -0.669  |      0.008 |
| arbol sin limite  |              0.0029 |       1.7017 |   1.6988 |      0.019 |
| arbol max_depth=8 |              1.0098 |       1.2728 |   0.263  |      0.016 |
| bosque aleatorio  |              0.4739 |       1.3016 |   0.8276 |      0.85  |

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja durante esta ejecución. La conclusión es una revisión individual a partir del código y la evidencia guardada.

## Ejercicio 2: regularizar una regresión que se sobreajusta

Solo o en pareja. Notebook: [`starter/ejercicio2_regularizacion.ipynb`](./starter/ejercicio2_regularizacion.ipynb), sobre el mismo `viajes_features.csv` y con la misma preparación importada. Mismo esqueleto del Ejercicio 1; `evaluar` acepta además `grado_interacciones=3`, que agrega como columnas todos los productos entre columnas hasta grado 3. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿cuántas columnas recibe la regresión con interacciones de grado 3, y cuántas filas de entrenamiento hay? ¿Qué tiene que ver esa comparación con el error en prueba que obtuviste?

3.275 columnas frente a 2.380 filas. Hay muchas interacciones y colinealidad, lo que vuelve inestable el ajuste sin regularización; el error de prueba fue del orden de 1,7e9 en esta plataforma.

**Respuesta 2:** ¿qué cambió entre `lineal grado 3` y `ridge grado 3` en el error de entrenamiento, y qué cambió en el de prueba? ¿Por qué Ridge empeora un poco en entrenamiento?

Entrenamiento pasa de 0,8957 a 1,0272 y prueba de un error extremo a 1,3209. Ridge penaliza coeficientes grandes: renuncia a ajustar parte del ruido para generalizar.

**Respuesta 3:** ¿qué modelo quedó mejor en prueba? ¿Cuánto mejor que la línea base?

Gradient boosting: MAE 1,2754 frente a 12,5308, una reducción aproximada del 89,82%.

**Si terminas antes:** la brecha de la línea base es negativa (se equivoca menos en prueba que en entrenamiento). ¿Cómo puede pasar eso con un modelo que no aprende nada?

La prueba puede tener una distribución algo menos dispersa alrededor de la mediana aprendida. Una brecha negativa no significa fuga por sí sola.

## Ejercicio 3: los primeros modelos de tu proyecto

Usa tu pipeline de la Semana 9, Sesión 2, con la misma división de entrenamiento y prueba. Esta vez no hay plantilla: escribe el notebook tú.

### Entregable 1: `modelos_proyecto.ipynb`

Un notebook, en la misma carpeta que tu `pipeline_proyecto.py` (`psets/proyecto/modelado/`), que importe de ahí la preparación y la división (`from pipeline_proyecto import cargar_y_dividir, construir_preparacion`) en vez de copiarlas, y que entrene:

- Una línea base. Elige la que corresponde a tu problema y justifícala abajo: `DummyRegressor` o `DummyClassifier`, o una regla del dominio (por ejemplo, "mañana igual que hoy" si predices una serie en el tiempo).
- Un modelo lineal (`Ridge` si es regresión, `LogisticRegression` si es clasificación), con la regularización que haga falta.
- Un ensamblaje (`RandomForestRegressor`, `GradientBoostingRegressor` o sus versiones `Classifier`).

### Entregable 2: `resultados_proyecto.csv`

Una fila por modelo, con la métrica de tu proyecto en entrenamiento y en prueba, la brecha y los segundos de entrenamiento, escrita por el notebook. Antes de hacer commit, reinicia el kernel y corre todo: la tabla tiene que salir de una corrida completa, no de celdas corridas en momentos distintos.

### Entregable 3: respuestas

**¿Cuál es tu línea base, y por qué esa y no otra?**

La mediana de entrenamiento, porque el objetivo es continuo y evalúo MAE. En mi proyecto: gradient boosting, corrida `f4f711aae3d24ab69921f2d4dbf8ff4d`, MAE futuro 2.3217 USD, CV temporal 2.2638 ± 0.0706. [Decisión completa](../../psets/proyecto/docs/decision_modelo.md).

**¿Alguno de tus modelos se sobreajusta? Muestra la evidencia con números de tu tabla.**

El ensamblaje propio pasa de 2,1869 a 2,3217; la red de 2,2241 a 2,4439. Son brechas moderadas, no evidencia de memorizar perfectamente. La validación completa está en la tabla del proyecto.

**¿Qué regularización aplicaste (o por qué no hizo falta), y qué cambió en la tabla?**

Ridge alpha=10 limita coeficientes; boosting usa profundidad 3 y 100 árboles. La CV temporal del boosting fue 2,2638 frente a 2,6434 de Ridge.

**¿Cuánto mejora tu mejor modelo a la línea base?**

El candidato propio mejora MAE futuro de 9,4338 a 2,3217 USD, aproximadamente 75,39%. No se presenta como ahorro monetario realizado.

## Antes de la próxima sesión

**Lectura:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Latencia, costo de entrenamiento e inferencia, variabilidad de respuestas, disponibilidad, trazabilidad, privacidad y explicación; todos medidos sobre los mismos casos.
