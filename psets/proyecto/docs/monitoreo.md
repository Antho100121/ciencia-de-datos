# Monitoreo del proyecto

| Métrica | Tipo | Fuente y momento | Umbral propuesto |
|---|---|---|---|
| Peticiones, 422 y 5xx | Sistema | Middleware, inmediatamente | 5xx > 1% en 300 solicitudes; investigar cualquier 503 persistente |
| p50 y p95 | Sistema | Últimas 1.000 solicitudes del proceso | p95 > 100 ms en 2 ventanas de 300 |
| MAE y costo asimétrico | Modelo | Registro unido al cobro mediante id_prediccion; al cerrar la conciliación diaria | MAE > 3.482 USD dos períodos; no juzgar una ventana con menos de 30 etiquetas |
| PSI distancia y origen | Datos | Ventana de 300 entradas contra entrenamiento | PSI > 0.5321; dispara investigación, no retirada automática |
| MAE por origen aeropuerto/otros | Grupo | Etiquetas del bloque final y del monitoreo | Al menos 30 casos por grupo; error > 1,5 veces el total en 2 períodos |

La verdad puede conocerse al finalizar el viaje, pero esta fuente pública llega con demora mensual. En una operación real se necesita acceso al sistema de cobros y el acuerdo de conciliación; el ejercicio usa etiquetas históricas y no afirma monitoreo de taxis en vivo. Mientras llegan las etiquetas se vigilan distribución de entradas, validación y disponibilidad, que no sustituyen el error del modelo.

## Deriva

| escenario                          |    mae |   costo_asimetrico |   psi_trip_distance |   psi_pickup_location_id | alerta_psi   |
|:-----------------------------------|-------:|-------------------:|--------------------:|-------------------------:|:-------------|
| normal                             | 3.0695 |             5.06   |              0.0076 |                   0.4348 | False        |
| deriva_datos_distancias_largas     | 3.4973 |             5.3235 |              1.5223 |                   0.8987 | True         |
| deriva_conceptual_tarifa_mas_20pct | 5.1929 |            10.1278 |              0.0076 |                   0.4348 | False        |

El umbral 0.5321 es el máximo entre 0,15 y 1,1 veces el percentil 95 del mayor PSI de las dos features en 100 ventanas normales de 300 casos. Se guardan ventanas y referencia en CSV/JSON. La dimensionalidad de las zonas produce PSI normal alto: no se trasladó un umbral genérico sin medirlo.

La deriva de datos sobremuestrea viajes largos; la conceptual multiplica la tarifa verdadera por 1,20 manteniendo las mismas entradas. Son **simulaciones**, no incidentes observados. El monitor detecta la primera, pero no la segunda: para esta se necesita desempeño con etiquetas. El dato de la simulación conceptual no se usa para reentrenar ni mejorar el resultado de prueba.

## Grupos del bloque final

| grupo             |   casos |    mae |
|:------------------|--------:|-------:|
| origen_aeropuerto |     260 | 4.3116 |
| otros             |    3486 | 2.1732 |

Una alerta de distribución con desempeño estable requiere revisar el cambio de población y sus grupos; no obliga a apagar. Las métricas son locales al proceso. Un servicio con varios workers necesita un backend central para métricas y registros; no se afirma que la implementación académica ya lo tenga.
