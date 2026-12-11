# Prueba de diez predicciones con el asistente

El asistente Codex leyó `prompt_llm_proyecto.txt`, con 20 ejemplos de entrenamiento y diez viajes de prueba sin tarifa. Generó los diez valores de `respuestas_llm_proyecto.txt` antes de consultar las etiquetas de la muestra; no son salidas del modelo entrenado. El notebook calcula después el error sobre las diez etiquetas reservadas.

La muestra es pequeña y no representa un benchmark general de LLM. El presupuesto por tokens se presenta como escenario ilustrativo de API, no como facturación real ni identificación exacta del modelo de esta conversación. El esquema de producción elegido no depende de un LLM ni de llamadas pagadas.
