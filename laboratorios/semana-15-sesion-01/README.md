# Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Entrega individual asistida. Las salidas se ejecutaron y se conservan; no se simulan intervenciones o conversaciones de clase.


> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

La gestión abarca definición, datos, desarrollo/validación, despliegue, monitoreo, mantenimiento y retirada. Al retirar hay que sustituir el proceso, registrar la decisión y comunicarla; no basta borrar el archivo. Respuesta conceptual aplicada al ciclo del curso; la página externa no estuvo accesible en la verificación.

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

No. Se requieren métricas, umbrales, ventanas, madurez de etiquetas, responsables y alternativa operativa definidos antes del incidente.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

En mi proyecto: retiro si el costo ponderado deja de mejorar la referencia en dos períodos maduros; reviso además el daño por rutas. Operaciones y auditoría deben conocerlo.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

La regla escrita ajusta el 16 y retira tras dos semanas de daño el 23. Esperar reduce falsas alarmas pero prolonga daño; un incidente grave puede justificar suspensión inmediata por una política de seguridad documentada.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

No vale igual: Harlem tiene 39 casos y daño 0,103 frente a 0,044 global, más del doble. Hay que revisar grupos aun con promedio aceptable.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

Cambiar al proceso alternativo, registrar versión y motivo y avisar a operaciones. La app no debe seguir mostrando una cifra atribuida al modelo retirado como si siguiera vigente.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa voto de una clase presencial ni opciones no incluidas en el README.

**Tu razonamiento:**

La evidencia debe corresponder a la decisión real y su costo, con datos independientes y pruebas que puedan fallar.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja en esta ejecución. La reflexión corresponde a una revisión individual con evidencia de código.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

El 23/11 dice esperar al 14/12: faltan días para completar los contracargos. Tener algunos casos confirmados no vuelve definitivo el recall.

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Tarjeta extranjera: 9,8 revisiones por cada 100 compras legítimas, frente a 3,5 globales; hay 244 pagos del grupo, por encima del mínimo de 200.

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

Revisar y ajustar con responsable de pagos, operaciones y control de riesgos. El buen recall global no justifica una carga desproporcionada de falsas alarmas; hay que medir costo y proceso de reclamación.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Al 21/12 la semana del 23 madura: 82 fraudes, recall 0,402 y costo 2.056. Con la semana anterior a 2.359 supera dos veces 867 en dos períodos y la decisión cambia a retirar.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

El bloque final de mi proyecto muestra mayor error en aeropuerto; alcanza para revisar el grupo, no para afirmar dos períodos consecutivos. Las simulaciones activan investigación por distancia y ajuste por tarifa.

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

Origen aeropuerto: 260 casos y MAE 4,3116 frente a 2,3217 global. Puede perjudicar esa priorización; requiere revisión por ruta y no una sanción por zona.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II: el recorrido de las Semanas 8 a 15 (warehouse en DuckDB, entrenamiento, registro, predicción por lotes, monitoreo y criterio de retirada) en un solo proyecto, sobre reservas de hotel. Llega con MLflow respondiendo en tu Codespace (`bash .devcontainer/mlflow-server.sh` desde la raíz si no responde). El PSet 4 vence ese día.
