# Semana 14, Sesión 2: Comunicación técnica y ejecutiva de los resultados

> Entrega individual asistida. Las salidas se ejecutaron y se conservan; no se simulan intervenciones o conversaciones de clase.


> Objetivo de la sesión: adaptar la presentación de los resultados y limitaciones de tu proyecto a una audiencia técnica y a una audiencia ejecutiva.

**Lectura previa de esta sesión:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Hoy se escribe más de lo que se programa: los dos scripts preparan los números y los gráficos, y el trabajo es decidir qué se dice a quién.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hay que saber de la audiencia antes de preparar la presentación? ¿Qué recomienda hacer con la jerga técnica?**

Qué decisión toma la audiencia, qué unidad le importa, qué contexto conoce y qué acción puede autorizar. La jerga se explica o se reemplaza por consecuencias del negocio.

**¿Qué lugar le da el artículo a las limitaciones y a la incertidumbre de los resultados?**

Las limitaciones forman parte de la conclusión, no una nota ocultada: delimitan lo que puede decidirse y qué evidencia adicional falta.

## Pregunta de apertura

¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

El candidato da MAE 2,32 USD en fechas reservadas y requiere monitoreo de grupos y de concepto.

Propongo probar una herramienta que priorice cobros para revisión humana; aún no demuestra resultados fuera de un mes.

## Ejercicio 1: noviembre, para dos audiencias

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) tiene los 1156 viajes de noviembre del monitoreo de la Semana 13: la tarifa estimada por la versión 1, la cobrada y si el viaje tenía tarifa fija. [`graficos_tarifa.py`](./starter/ejercicio1/graficos_tarifa.py) calcula el resumen por semana y dibuja dos gráficos con los mismos datos, `grafico_tecnico.png` y `grafico_ejecutivo.png`. Los 3 `TODO`: el resumen, el gráfico técnico y el gráfico ejecutivo.

```
python graficos_tarifa.py
```

**Respuesta 1 (TODO 1):** el MAE pasó de 1.18 a 4.29. Antes de calcularlo: ¿qué número de la tabla le dirías a la gerente de operaciones, que nunca oyó hablar del MAE?

Casi 47 de cada 100 pasajeros pagaron más de 20% sobre la estimación en la semana del cambio, frente a pocos casos antes.

**Respuesta 2 (TODO 2 y 3):** los dos gráficos usan los mismos viajes. Haz una lista de todo lo que cambia entre uno y otro: la métrica, el título, la cantidad de series, los colores.

Técnico: MAE por dos tipos de tarifa, línea de referencia, título diagnóstico. Ejecutivo: porcentaje afectado, una serie, últimas semanas destacadas y título que expresa el problema.

**Respuesta 3:** escribe las dos diapositivas. Cada una tiene un título que es una oración completa, el gráfico y como máximo cuatro líneas.

**Diapositiva técnica** (para el equipo de datos):

El error crece en los viajes con taxímetro después del cambio de precio

Se midió MAE semanal contra tarifa cobrada, separado por tipo. La tarifa fija se conserva estable; el taxímetro empeora. Son datos de noviembre simulado, no un experimento causal.

**Diapositiva ejecutiva** (para la gerente de operaciones):

Casi la mitad de pasajeros paga más de lo anunciado tras el aumento

El problema afecta confianza y reclamos. Recomiendo actualizar la versión, suspender afirmaciones de precisión y aprobar revisión humana; necesito acuerdo de operaciones y nuevas etiquetas.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Actividad individual asistida; no se inventa voto de una clase presencial ni opciones no incluidas en el README.

**Tu razonamiento:**

La evidencia debe corresponder a la decisión real y su costo, con datos independientes y pruebas que puedan fallar.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

No hubo discusión en pareja en esta ejecución. La reflexión corresponde a una revisión individual con evidencia de código.

## Ejercicio 2: el fraude, en dólares

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El reporte técnico de la Semana 13 decía que el recall de la semana del 16 cayó de 0.74 a 0.28. [`costos_fraude.py`](./starter/ejercicio2/costos_fraude.py) lo traduce a dólares con los costos de la Semana 11 (40 por fraude no detectado, 3 por revisar un pago legítimo). Los pasos 1 a 3 tienen `TODO`: los errores por semana, su costo y el costo de una semana normal. Los pasos 4 (la oración para la gerencia) y 5 (lo que cuesta un mes así) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python costos_fraude.py`.

**Respuesta 1:** ¿qué oración te dio el paso 4? ¿Qué le falta para que la gerente pueda decidir algo?

La semana del 16, fraude no detectado y revisiones costaron 2.359 USD, 2,7 veces una semana normal de 867. Falta acordar una acción, responsable y costo de corregir.

**Respuesta 2:** escribe el mensaje ejecutivo completo, en cinco oraciones como máximo: qué pasó, cuánto cuesta, qué recomiendan, qué necesitan y qué riesgo queda.

El costo semanal pasó a 2.359 USD bajo supuestos de 40 por fraude omitido y 3 por falsa alarma. Cuatro semanas así agregarían 5.968 USD frente a cuatro normales. Recomiendo revisar y ajustar, con decisión de operaciones. Solicito confirmar costos y capacidad de revisión. Sigue pendiente la maduración de la última semana.

**Respuesta 3:** el costo de 40 dólares por fraude no detectado es una suposición de la Semana 11. ¿Dónde lo dirías, en el mensaje ejecutivo o en el técnico? ¿Qué pasa con tu recomendación si el costo real fuera la mitad?

Lo diría en ambas: es un supuesto que afecta la decisión. Si el costo del fraude fuera 20, recalcularía la tabla y el umbral; no dividiría todo el costo por dos porque las falsas alarmas siguen costando 3.

## Ejercicio 3: los resultados de tu proyecto, dos veces

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable 1: `docs/resultados_tecnico.pdf`

Una diapositiva para otra persona del equipo de datos: el modelo y la línea base, la métrica de la Semana 11 con su esquema de validación, lo que mostró el monitoreo y las limitaciones, con los números.

### Entregable 2: `docs/resultados_ejecutivo.pdf`

La misma diapositiva para quien decide si se usa el modelo: un título que dice la conclusión, el resultado en la unidad de quien decide (dinero, tiempo, casos), qué recomiendan, qué necesitan y qué no hace el modelo. Sin el nombre del algoritmo ni de la métrica.

Puedes armar las dos diapositivas en lo que prefieras (Google Slides, PowerPoint, Markdown exportado) y guardarlas en PDF.

**¿Qué número de tu proyecto usaste en la versión ejecutiva que no aparece en la técnica? ¿De dónde salió?**

La lámina ejecutiva traduce el resultado a 2,32 USD de desvío medio por viaje frente a 9,43 de la referencia, una reducción descriptiva del 75%; sale del bloque temporal final. No se afirma ahorro real.

**¿Qué limitación dejaste en las dos versiones, y cómo la dijiste en cada una?**

Ambas dicen que un mes no demuestra generalización estacional. Técnica: tamaño de muestra y esquema temporal. Ejecutiva: el resultado puede no sostenerse en otros meses y requiere piloto.

## Antes de la próxima sesión

**Lectura:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

Hoy escribiste "qué no hace el modelo" en una diapositiva. Ahora imagina que sí lo hace mal: ¿bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse?

Suspendo si deja de aportar frente a la referencia bajo costo acordado durante dos períodos maduros, o hay un riesgo grave. Operaciones decide y se informa a auditoría y usuarios internos. Véase criterio_retirada.md.
