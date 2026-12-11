# Semana 14, Sesión 1: Monitoreo en producción II: deriva de datos y deriva conceptual

> Entrega individual asistida. Las salidas se ejecutaron y se conservan; no se simulan intervenciones o conversaciones de clase.


> Objetivo de la sesión: distinguir deriva de datos de deriva conceptual en el modelo de tu proyecto, y diseñar una alerta que detecte cuál de las dos lo está degradando.

**Lectura previa de esta sesión:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 9: Continual Learning and Test in Production.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El Ejercicio 1 es un notebook (simula la deriva y elige el umbral); el Ejercicio 2, un script del servicio (la alerta queda ahí, corriendo con cada predicción).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la deriva de datos y qué es la deriva conceptual? Da un ejemplo de cada una.**

Deriva de datos: cambia P(X), por ejemplo más viajes al aeropuerto. Conceptual: cambia P(y|X), por ejemplo una nueva tarifa para viajes iguales.

**¿Por qué el artículo dice que hay que monitorear las dos, y no solo el desempeño del modelo?**

Las entradas avisan antes de tener etiquetas; el desempeño confirma daño. Una puede cambiar sin la otra, por eso hay que interpretarlas juntas.

## Pregunta de apertura

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Una subida del precio cambia el objetivo condicionado a las mismas features. PSI no tendría por qué detectarla.

## Ejercicio 1: ¿deriva de datos o deriva conceptual?

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`ejercicio1_deriva.ipynb`](./starter/ejercicio1/ejercicio1_deriva.ipynb) entrena la versión 1 del modelo de la tarifa y simula semanas de 300 viajes: semanas normales, semanas de feriado con más viajes al aeropuerto (deriva de datos) y semanas con un aumento de la tarifa por taxímetro (deriva conceptual). Para cada una mide el PSI de dos features contra los viajes de entrenamiento y el MAE del modelo. Los 4 `TODO`: la fórmula del PSI, medir 200 semanas normales, y las dos derivas simuladas.

Corre todas las celdas antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1 y 2):** antes de medir las semanas normales, ¿qué PSI esperas para una semana en la que nada cambió? Después de medirlas: ¿cuál fue el máximo en 200 semanas?

No es exactamente cero por muestreo. Máximos en 200 semanas normales: PSI distancia 0,1214 y zona 0,1091.

**Respuesta 2 (TODO 3 y 4):** antes de correr, ¿qué esperas que pase con el PSI y con el MAE en la semana de feriado? ¿Y en la semana del aumento?

Feriado cambia mezcla y sube PSI, pero no necesariamente error. Aumento cambia el objetivo y puede elevar MAE con el mismo PSI.

**Respuesta 3 (Paso 4):** en la semana de feriado con peso 8, el PSI es más de diez veces el de una semana normal. ¿Empeoró el modelo? ¿Por qué?

No: con aeropuerto x8 el MAE fue 0,9440. La regla de tarifa fija es fácil de predecir; cambio de población no equivale automáticamente a deterioro.

**Respuesta 4 (Paso 5):** ¿qué umbral de PSI elegirías para la alerta, y con qué dos números de la tabla lo justificas?

0,15: en la simulación hubo 0 falsas alarmas normales y detección de feriado x4 de 0,975. No traslado ese número sin medirlo a un proyecto con otra dimensionalidad.

**Lo que mostró la simulación:**

| Escenario | PSI de distancia | PSI de zona | MAE |
|---|---|---|---|
| Semanas normales (máximo de 200) | 0,1214 | 0,1091 | 1,3164 |
| Feriado, aeropuerto ×4 | 0,1887 | 0,1964 | 0,9694 |
| Aumento de 20% | 0,0767 | 0,0615 | 4,1638 |

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa voto de una clase presencial ni opciones no incluidas en el README.

**Tu razonamiento:**

La evidencia debe corresponder a la decisión real y su costo, con datos independientes y pruebas que puedan fallar.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja en esta ejecución. La reflexión corresponde a una revisión individual con evidencia de código.

## Ejercicio 2: la alerta, en el servicio

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de la tarifa de la sesión pasada tiene ahora una ruta `/deriva`. [`deriva.py`](./starter/ejercicio2/deriva.py) trae `MonitorDeDeriva`: guarda los últimos 300 viajes que recibió el servicio y calcula el PSI de `distancia_km` y de `zona_origen` contra la referencia que guarda `entrenar.py` (`referencia_deriva.json`), con el umbral de 0.15. Los pasos 1 a 3 tienen `TODO` (las proporciones numéricas, las categóricas y el PSI); los pasos 4 (guardar solo los últimos viajes) y 5 (el estado, con la alerta) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`. Después:

```
python entrenar.py
python simular_semanas.py
```

[`simular_semanas.py`](./starter/ejercicio2/simular_semanas.py) manda al servicio una semana normal, una de feriado y una del aumento, y muestra `/deriva` después de cada una (no lo modifiques).

**Respuesta 1:** ¿qué dijo `/deriva` después de cada semana? ¿Alguna alerta te sorprendió, o te faltó?

Normal no alerta, feriado sí y aumento no. La ausencia de alerta en el aumento es esperable porque se vigilan X, no su relación con y.

**Respuesta 2:** la alerta del monitor no dijo nada en la semana del aumento, que es la que más empeora el modelo. ¿Qué alerta de la sesión pasada sí la habría visto, y por qué tarda más?

La alerta de error conciliado por semana; necesita cobros y madurez de etiquetas. Un ping o un PSI de entrada no la sustituye.

**Respuesta 3:** escribe la regla que usaría el equipo para decidir, con las dos alertas (la de deriva de este ejercicio y la del MAE de la sesión pasada), si lo que pasa es deriva de datos, deriva conceptual o nada. ¿Qué haría en cada caso?

PSI alto con error estable: revisar población. Error alto con PSI estable: investigar cambio conceptual o etiquetas. Ambos altos: revisar los dos mecanismos. Ninguno alto: seguir vigilando sin asumir ausencia de todo riesgo.

**Si terminas antes:** el monitor mira solo dos features. Inventa una semana con deriva de datos que este monitor no vería. ¿Empeoraría el modelo?

Cambiar hora del día o método de pago manteniendo zonas y distancia. Puede afectar el error si son relevantes; el monitor de dos features no lo cubre.

## Ejercicio 3: la deriva de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio instrumentado de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: la simulación, en `monitoreo/`

Un notebook o un script que, con tus datos de prueba:

- mida el PSI de al menos dos de tus features en ventanas normales (del tamaño de lo que recibe tu servicio en un período), para saber cuánto se mueve sin que nada cambie;
- simule una deriva de datos y una deriva conceptual que tengan sentido en tu problema, y mida el PSI y tu métrica de la Semana 11 en cada una;
- elija el umbral de la alerta con esos números, y guarde la referencia que necesita el servicio.

### Entregable 2: la alerta, en el servicio

Un monitor de deriva en tu servicio (puedes adaptar `deriva.py`) con una ruta que diga el PSI de la ventana actual y si hay alerta, y una prueba en `servicio/test_api.py` que compruebe que la alerta se enciende con una ventana alejada de la referencia.

### Entregable 3: `docs/monitoreo.md`

Agrega la sección **Deriva**: la tabla de la simulación, el umbral elegido y por qué, y qué deriva no detecta tu alerta.

**En tu proyecto, ¿qué deriva de datos es la más probable, y empeoraría tu modelo? ¿Y qué deriva conceptual?**

En mi proyecto podría aumentar la proporción de trayectos largos. La simulación eleva PSI y algo el error; un aumento de tarifa de 20% eleva MAE sin cambiar PSI. Véase docs/monitoreo.md.

**Si tu alerta de deriva se enciende y tu métrica de desempeño no cambia, ¿qué haces?**

Investigo la composición, los grupos y la relevancia operativa; no retiro por PSI solo. Mantengo revisión y espero etiquetas maduras.

## Antes de la próxima sesión

**Lectura:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

En las últimas cuatro sesiones construiste un servicio, un registro, métricas y alertas, con PSI, MAE, p95 y recall. ¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

Técnica: la CV temporal y las simulaciones separan cambio de entradas y de concepto. Ejecutiva: propongo un piloto de auditoría con revisión humana y criterios explícitos de suspensión.
