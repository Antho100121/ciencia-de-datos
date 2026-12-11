# Procedencia de las predicciones

Los veinte valores de `respuestas_llm.txt` fueron generados por el asistente Codex de esta conversación al leer únicamente los 30 ejemplos etiquetados y los 20 viajes sin tarifa de `prompt_llm.txt`. No son predicciones del ensamblaje ni se copiaron las etiquetas de prueba. Se usaron la relación distancia-tarifa de los ejemplos y la regla ilustrada de tarifa fija JFK-Manhattan.

El cálculo de costo del notebook es un **escenario hipotético de API GPT-5** a 1,25 USD por millón de tokens de entrada, según https://developers.openai.com/api/docs/models/gpt-5 (consulta: 11 de diciembre de 2026). No mide el costo real ni identifica el modelo subyacente de esta conversación. Se omiten tokens de salida porque así lo indica el enunciado. La comparación de error usa estas respuestas reales del asistente; la comparación económica es solo una aproximación presupuestaria, no un benchmark de facturación.
