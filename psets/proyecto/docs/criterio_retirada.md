# Criterio de ajuste o retirada

## Sustitución

Al retirar el modelo se suspende la priorización automática y se usa revisión humana con reglas y muestreo, o la mediana histórica como referencia claramente rotulada. Se pierde capacidad de priorización; no se transforma esa mediana en un cobro obligatorio.

| Respuesta | Condición, ventana y mínimo | Riesgo |
|---|---|---|
| Revisar | PSI > 0.5321, 300 entradas; una ventana | Cambio de población; no prueba error ni daño |
| Ajustar | MAE > 3.482 USD en dos períodos diarios con >=30 etiquetas cada uno | Cobros mal priorizados de forma persistente |
| Retirar | Costo asimétrico >= línea base en dos períodos maduros, >=30 casos cada uno | El modelo deja de aportar bajo el supuesto de costos |
| Retirar provisionalmente | 5xx >1% en dos ventanas de 300 o ausencia persistente de modelo | No existe servicio confiable; se pasa al proceso manual |
| Revisar grupo y restringir automatización | Aeropuerto u otros con >=30 etiquetas y MAE >1,5 veces el total por dos períodos | Carga desigual de errores sobre rutas y usuarios |

Dos períodos evitan reaccionar a una oscilación aislada, pero un daño grave verificado permite retirada inmediata por operaciones. El mínimo de 30 es una regla operativa inicial, no una garantía estadística.

En el bloque final, aeropuerto tiene 260 casos y MAE 4,3116 USD frente a 2,3217 USD global: supera el umbral de revisión por grupo, pero no demuestra dos días consecutivos. Las simulaciones activan revisión por cambio de distancias y proponen ajuste por aumento de tarifa; no se afirman incidentes reales.

## Responsables y retorno

El responsable de datos investiga; operaciones decide ajustar o suspender la priorización. Se informa a auditoría y a quienes reciben las alertas. No se sanciona automáticamente a un conductor por pertenecer a una zona. Para retornar: corregir causa, repetir validación temporal, comparar costo y grupos con mínimo de casos, pasar CI y revisión humana, registrar versión y decisión, exportar y reiniciar con posibilidad de rollback.

## Lo que no ve

Cambios en una feature no vigilada, manipulación de etiquetas, retraso de cobros, daño en grupos pequeños o cambio de tarifa con distribución de entradas estable. Hace falta muestreo humano, comparación estacional y trazabilidad; PSI y disponibilidad por sí solos no cubren esos riesgos.
