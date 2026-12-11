# Semana 8, Sesión 2: Exploración y visualización de datos

> Entrega individual asistida con código y salidas ejecutadas. No se simulan intervenciones de clase. Los números corresponden a la evidencia enlazada; las lecturas se distinguen de las conclusiones propias.


> Objetivo de la sesión: explorar el dataset de tu proyecto con estadística descriptiva y visualizaciones para identificar patrones, outliers y supuestos que romperían un modelo antes de entrenarlo.

**Lectura previa de esta sesión:** ["A Data Scientist's Essential Guide to Exploratory Data Analysis"](https://towardsdatascience.com/a-data-scientists-essential-guide-to-exploratory-data-analysis-25637eee0cf6/), Towards Data Science.

**Referencia de esta sesión:** [Machine Learning Zoomcamp, Módulo 1 (DataTalksClub)](https://github.com/DataTalksClub/machine-learning-zoomcamp).

## Requisitos antes de esta sesión

pandas y matplotlib ya vienen en el Codespace. En tu laptop, instálalos con `pip install -r requirements.txt` desde la raíz del repositorio. Verifica con:

```
python3 -c "import matplotlib; print(matplotlib.__version__)"
```

Los laboratorios de hoy son notebooks de Jupyter, como el diagnóstico de la Semana 4: cada gráfico aparece debajo de la celda que lo dibuja. Una exploración se lee para decidir qué hacer con los datos; por eso va en un notebook y no en un script.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué preguntas responde la exploración de datos antes de entrenar cualquier modelo?**

La EDA responde qué representa una fila, cómo se distribuye el objetivo, qué falta, qué valores son imposibles y qué relaciones o grupos condicionan el modelado. Permite formular y comprobar hipótesis antes de optimizar un algoritmo.

**El artículo distingue la exploración de una sola variable de la exploración de la relación entre dos. ¿Qué herramienta propone para cada una?**

Una variable: resumen, histograma y boxplot. Dos variables: dispersión para numéricas, resúmenes por categoría y correlación con sus limitaciones. Una correlación no demuestra causalidad.

## Pregunta de apertura

Entrenas un modelo que predice la tarifa de un viaje en taxi. Sin que lo sepas, 15 de los 3000 viajes tienen una tarifa de 999.99 por un error de captura. ¿Qué le pasa al modelo? ¿Lo notarías mirando solo su resultado final?

Los 999,99 deforman el promedio, la escala del gráfico y el ajuste, especialmente con pérdida cuadrática. Un único error final puede ocultarlos; hay que revisar distribución y residuos.

## Ejercicio 1: resumen, distribución y atípicos

Notebook: [`starter/ejercicio1_explorar.ipynb`](./starter/ejercicio1_explorar.ipynb), sobre [`starter/viajes_taxi.csv`](./starter/viajes_taxi.csv): 3000 viajes en taxi de Nueva York, con fecha y hora de inicio, zona de origen y de destino, distancia, duración, pasajeros, método de pago, tarifa y propina. Ya lee el archivo y arma los gráficos; faltan 4 `TODO`. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1), antes de ver la solución:** en `describe()`, ¿qué dos valores de la tabla te harían sospechar de un error sin necesidad de graficar nada?

El máximo 999,99 y la desviación 70,99 frente a mediana 22,60 hacen sospechar; la duración mínima -74 también viola el dominio.

**Respuesta 2 (TODO 2):** mira el histograma después del TODO 2. ¿Por qué casi todo el histograma queda comprimido a la izquierda?

Quince registros en 999,99 extienden el eje horizontal hasta casi 1.000 mientras la mayoría está alrededor de 14 a 33 USD.

**Respuesta 3 (TODO 3 y 4):** la regla del IQR marca más de 300 viajes con tarifa atípica. ¿Esperas que todos sean errores? ¿Cómo lo averiguarías?

No: una tarifa fija de 70 puede ser válida. Verifico dominio y reglas del servicio, no borro por IQR automáticamente.

**Lo que confirmó la salida, TODO por TODO:**

Q1=13,99; Q3=32,5525; IQR=18,5625; límite=60,39625. Hay 15 errores de 999,99 y 302 tarifas exactas de 70 entre los atípicos; las demás tarifas altas requieren interpretación, no eliminación automática. Hay 10 duraciones negativas.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa un voto de una clase presencial ni opciones que el README no reproduce.

**Tu razonamiento:**

La decisión debe apoyarse en una prueba independiente y en el costo del error; una métrica aislada o una salida sin asserts no alcanza.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja durante esta ejecución. La conclusión es una revisión individual a partir del código y la evidencia guardada.

## Ejercicio 2: relaciones entre variables

Solo o en pareja. Notebook: [`starter/ejercicio2_relaciones.ipynb`](./starter/ejercicio2_relaciones.ipynb), sobre el mismo `viajes_taxi.csv`. Quita solo los errores que el Ejercicio 1 ya confirmó y completa los 5 `TODO`: dispersión de distancia contra tarifa, propina por método de pago, correlaciones con la tarifa, y pasajeros vacíos o en 0. La última celda imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

**Hallazgo 1: qué muestra el gráfico de distancia contra tarifa, además de la tendencia general.**

La correlación distancia-tarifa es 0,9602 y hay un tramo horizontal de tarifa fija. La feature de JFK-Manhattan identifica 300 viajes válidos con esa regla; no son errores de captura.

**Hallazgo 2: qué pasa con la propina según el método de pago, y si crees que describe a los pasajeros o al sistema que registra los datos.**

Efectivo: 888 viajes y propina registrada 0 en todos. Tarjeta: 2.027 viajes y media 4,7288 USD. Esto describe el mecanismo de registro; no permite concluir que quienes pagan en efectivo nunca dejan propina.

**Hallazgo 3: la duración tiene una correlación con la tarifa tan alta como la distancia. Si el modelo tiene que estimar la tarifa en el momento en que alguien pide el taxi, ¿puede usar la duración?**

No. La duración real termina de conocerse al finalizar el viaje: usarla para cotizar antes sería fuga, aunque su correlación sea 0,9559.

## Ejercicio 3: explora el dataset de tu proyecto

Usa el archivo que tu pipeline de la Semana 7 deja listo para modelar. Copia la plantilla [`plantilla-eda/explorar_proyecto.ipynb`](./plantilla-eda/explorar_proyecto.ipynb) a `psets/proyecto/modelado/`: el notebook es tu entregable, con el código, lo que mostró y lo que concluyes en el mismo lugar.

### Paso 1: resumen y variable objetivo (5 minutos)

Reemplaza la ruta del archivo y el nombre de la columna que tu modelo va a predecir. Corre los pasos 1 a 3: filas, columnas, faltantes por columna, la distribución del objetivo y cuántos atípicos marca el IQR.

### Paso 2: relaciones (10 minutos)

Completa el paso 4: la relación entre tu objetivo y la variable que esperas que más influya.

### Paso 3: tres hallazgos que afectarían el modelado (10 minutos)

En el paso 5 del notebook, para cada hallazgo: una celda de código con el número o el gráfico que lo confirma, y debajo, en la celda de texto, qué encontraste y qué cambia en el modelo por su causa (una fila que quitas, una columna que no puedes usar, una variable que hay que transformar). Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de exploración en tu fork:**

[Exploración de mi proyecto](../../psets/proyecto/modelado/explorar_proyecto.ipynb). Usa el Parquet limpio del pipeline y tres hallazgos con evidencia.

## Antes de la próxima sesión

**Lectura:** ["Feature Engineering that Makes Business Sense"](https://towardsdatascience.com/feature-engineering-that-makes-business-sense-419b9403236e/), Towards Data Science.

La tarifa fija de JFK y la hora del día no existen como columnas del dataset de taxis. ¿Cómo le darías esa información a un modelo?

Creo es_tarifa_fija desde origen/destino JFK-Manhattan y hora, seno/coseno de hora y fin de semana desde la fecha. Solo uso información disponible en el momento definido.
