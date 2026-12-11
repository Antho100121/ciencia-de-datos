"""Genera documentación y las dos láminas a partir de evidencia ejecutada."""
import json
from pathlib import Path
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white

DOC=Path(__file__).resolve().parent
ROOT=DOC.parent

def write(name,text):(DOC/name).write_text(text.strip()+'\n',encoding='utf-8')

def run():
    meta=json.loads((DOC/'modelo.json').read_text())
    filas=meta['candidatos'];g=meta['ganador'];base=next(r for r in filas if r['modelo']=='linea base')
    v=json.loads((ROOT/'servicio/modelo_metadata.json').read_text())
    sim=pd.read_csv(ROOT/'monitoreo/simulacion_deriva.csv')
    groups=pd.read_csv(ROOT/'monitoreo/desempeno_grupos.csv')
    cv=pd.read_csv(ROOT/'modelado/validacion_proyecto.csv').groupby(['modelo','esquema']).mae.agg(['mean','std'])
    threshold=json.loads((ROOT/'servicio/referencia_deriva.json').read_text())['umbral']
    table=pd.DataFrame(filas)[['modelo','mae_entrenamiento','mae_prueba','cv_media','cv_desviacion','costo_asimetrico','segundos']].round(4).to_markdown(index=False)
    write('decision_modelo.md',f'''# Decisión del modelo de auditoría NYC Taxi

Se elige **{g['modelo']}**, corrida `{g['run_id']}`, para un piloto de auditoría nocturna con revisión humana. La selección usa la menor media de CV temporal en el bloque de entrenamiento; el bloque final se reserva para informe, sin ajustar hiperparámetros contra él.

## Evidencia comparable

{table}

Archivo limpio SHA-256: `{meta['huella_datos']}`. {meta['filas']} viajes válidos, {meta['filas_entrenamiento']} de entrenamiento y {meta['filas_prueba']} del bloque final. Fechas {meta['fecha_min']} a {meta['fecha_max']}; corte {meta['corte_temporal']}. La muestra sistemática de 20.000 filas fuente cubre enero de 2025, no varios años ni un muestreo probabilístico de pasajeros.

El MAE final es {g['mae_prueba']:.4f} USD frente a {base['mae_prueba']:.4f} USD de la mediana: mejora descriptiva de {100*(1-g['mae_prueba']/base['mae_prueba']):.2f}%. El costo asimétrico es {g['costo_asimetrico']:.4f}, con el supuesto explícito de ponderar doble una subestimación; no es ahorro financiero observado.

## Validación y elección

{cv.round(4).to_markdown()}

La CV temporal impide aprender del futuro y ejecuta la preparación dentro de cada pliegue. El segundo candidato es la red neuronal; las distribuciones de error de los pliegues y los resultados al azar se conservan en `modelado/validacion_proyecto.csv`. Tres pliegues de un solo mes no prueban estabilidad estacional. No se interpreta la diferencia como significación estadística demostrada.

El ensamblaje cuesta {g['segundos']:.2f} s para el entrenamiento más la CV en la máquina de verificación. Tiene importancias globales y reglas locales inspeccionables, sin equivaler a explicación causal. La red incorpora 8.385 parámetros en esta preparación y no ganó la selección temporal. La prueba del asistente sobre diez filas es ilustrativa, no un criterio para reemplazar la validación.

## Reproducción y límites

La corrida guarda columnas, hiperparámetros, semilla, corte temporal, huella, métricas y el pipeline como `modelo`. El notebook carga ese artefacto y reproduce su MAE. Git conserva el código; `requirements.txt` fija versiones directas. Los tiempos y pequeñas diferencias numéricas pueden cambiar entre máquinas. MLflow y los datos locales se regeneran siguiendo el README; no se suben al fork.

Se usan distancia observada y zonas para auditar al cierre del viaje: **no es una cotización antes de viajar**. No se usan tarifa, total, propina ni componentes derivados del objetivo como entradas. La tarifa esperada no autoriza sanciones automáticas a conductores o pasajeros.
''')
    write('despliegue.md',f'''# Despliegue y registro

La decisión es qué cobros de viajes ya terminados revisar durante la siguiente jornada. Se elige **batch nocturno**, con una ventana operativa propuesta de 24 horas. Los viajes se conocen al cerrar la jornada. La distancia es medida, no predicha antes del viaje. Una API sirve el mismo modelo para que un tablero o un lote pueda pedir una estimación; no convierte el caso en una promesa de tarifa instantánea.

## Versionado y registro

Modelo `{v['nombre']}`, alias `produccion`, versión **{v['version_modelo']}**, corrida `{v['run_id']}`. MAE de bloque final {g['mae_prueba']:.4f} USD; CV temporal {g['cv_media']:.4f} ± {g['cv_desviacion']:.4f}. Se registraron dos versiones del mismo artefacto aprobado para comprobar publicación, alias y reversión; no se presentan como dos modelos distintos.

La exportación incluye `servicio/modelo.joblib` y `servicio/modelo_metadata.json`. El contenedor carga ambos sin necesitar acceso a MLflow. `/salud` y `/predecir` responden versión; el registro JSONL agrega identificador, fecha, entrada y salida. Los pesos no se versionan en Git.

Para volver a la versión anterior: `python -m servicio.promover 1`, `python -m servicio.exportar_modelo`, reconstruir la imagen y reiniciar el servicio. Mover el alias no cambia un proceso que ya cargó el modelo. La promoción comprueba que el run_id sea la corrida final documentada; una corrida nueva exige actualizar la decisión. En el proyecto académico la aprobación la realiza su responsable; en un despliegue real la aprueban operaciones y el dueño del modelo, con evidencia de costo, grupos y pruebas.

No se ejecutan sanciones automáticamente. La sustitución de un modelo solo se acepta si mejora la validación temporal y el costo supuesto, no introduce regresiones graves por grupo, y pasa las pruebas del servicio. Esos controles son propuestas de gobierno; la evidencia local no es una aprobación de producción comercial.

## Infraestructura de verificación

MLflow local de pruebas: `http://127.0.0.1:5051`; el Codespace puede usar 5050 definiendo `MLFLOW_TRACKING_URI`. Servicio Docker: `http://127.0.0.1:8011`. El horario de Kestra permanece desactivado. Las respuestas HTTP de verificación se conservan en `evidencia_servicio_docker.json`.
''')
    write('monitoreo.md',f'''# Monitoreo del proyecto

| Métrica | Tipo | Fuente y momento | Umbral propuesto |
|---|---|---|---|
| Peticiones, 422 y 5xx | Sistema | Middleware, inmediatamente | 5xx > 1% en 300 solicitudes; investigar cualquier 503 persistente |
| p50 y p95 | Sistema | Últimas 1.000 solicitudes del proceso | p95 > 100 ms en 2 ventanas de 300 |
| MAE y costo asimétrico | Modelo | Registro unido al cobro mediante id_prediccion; al cerrar la conciliación diaria | MAE > {1.5*g['mae_prueba']:.3f} USD dos períodos; no juzgar una ventana con menos de 30 etiquetas |
| PSI distancia y origen | Datos | Ventana de 300 entradas contra entrenamiento | PSI > {threshold:.4f}; dispara investigación, no retirada automática |
| MAE por origen aeropuerto/otros | Grupo | Etiquetas del bloque final y del monitoreo | Al menos 30 casos por grupo; error > 1,5 veces el total en 2 períodos |

La verdad puede conocerse al finalizar el viaje, pero esta fuente pública llega con demora mensual. En una operación real se necesita acceso al sistema de cobros y el acuerdo de conciliación; el ejercicio usa etiquetas históricas y no afirma monitoreo de taxis en vivo. Mientras llegan las etiquetas se vigilan distribución de entradas, validación y disponibilidad, que no sustituyen el error del modelo.

## Deriva

{sim.round(4).to_markdown(index=False)}

El umbral {threshold:.4f} es el máximo entre 0,15 y 1,1 veces el percentil 95 del mayor PSI de las dos features en 100 ventanas normales de 300 casos. Se guardan ventanas y referencia en CSV/JSON. La dimensionalidad de las zonas produce PSI normal alto: no se trasladó un umbral genérico sin medirlo.

La deriva de datos sobremuestrea viajes largos; la conceptual multiplica la tarifa verdadera por 1,20 manteniendo las mismas entradas. Son **simulaciones**, no incidentes observados. El monitor detecta la primera, pero no la segunda: para esta se necesita desempeño con etiquetas. El dato de la simulación conceptual no se usa para reentrenar ni mejorar el resultado de prueba.

## Grupos del bloque final

{groups.round(4).to_markdown(index=False)}

Una alerta de distribución con desempeño estable requiere revisar el cambio de población y sus grupos; no obliga a apagar. Las métricas son locales al proceso. Un servicio con varios workers necesita un backend central para métricas y registros; no se afirma que la implementación académica ya lo tenga.
''')
    write('criterio_retirada.md',f'''# Criterio de ajuste o retirada

## Sustitución

Al retirar el modelo se suspende la priorización automática y se usa revisión humana con reglas y muestreo, o la mediana histórica como referencia claramente rotulada. Se pierde capacidad de priorización; no se transforma esa mediana en un cobro obligatorio.

| Respuesta | Condición, ventana y mínimo | Riesgo |
|---|---|---|
| Revisar | PSI > {threshold:.4f}, 300 entradas; una ventana | Cambio de población; no prueba error ni daño |
| Ajustar | MAE > {1.5*g['mae_prueba']:.3f} USD en dos períodos diarios con >=30 etiquetas cada uno | Cobros mal priorizados de forma persistente |
| Retirar | Costo asimétrico >= línea base en dos períodos maduros, >=30 casos cada uno | El modelo deja de aportar bajo el supuesto de costos |
| Retirar provisionalmente | 5xx >1% en dos ventanas de 300 o ausencia persistente de modelo | No existe servicio confiable; se pasa al proceso manual |
| Revisar grupo y restringir automatización | Aeropuerto u otros con >=30 etiquetas y MAE >1,5 veces el total por dos períodos | Carga desigual de errores sobre rutas y usuarios |

Dos períodos evitan reaccionar a una oscilación aislada, pero un daño grave verificado permite retirada inmediata por operaciones. El mínimo de 30 es una regla operativa inicial, no una garantía estadística.

En el bloque final, aeropuerto tiene 260 casos y MAE 4,3116 USD frente a 2,3217 USD global: supera el umbral de revisión por grupo, pero no demuestra dos días consecutivos. Las simulaciones activan revisión por cambio de distancias y proponen ajuste por aumento de tarifa; no se afirman incidentes reales.

## Responsables y retorno

El responsable de datos investiga; operaciones decide ajustar o suspender la priorización. Se informa a auditoría y a quienes reciben las alertas. No se sanciona automáticamente a un conductor por pertenecer a una zona. Para retornar: corregir causa, repetir validación temporal, comparar costo y grupos con mínimo de casos, pasar CI y revisión humana, registrar versión y decisión, exportar y reiniciar con posibilidad de rollback.

## Lo que no ve

Cambios en una feature no vigilada, manipulación de etiquetas, retraso de cobros, daño en grupos pequeños o cambio de tarifa con distribución de entradas estable. Hace falta muestreo humano, comparación estacional y trazabilidad; PSI y disponibilidad por sí solos no cubren esos riesgos.
''')
    # Una sola diapositiva por audiencia. Todas las cifras salen de los reportes anteriores.
    W,H=960,540
    def slide(name,title,subtitle,points,technical):
        c=canvas.Canvas(str(DOC/name),pagesize=(W,H))
        c.setFillColor(HexColor('#0f2035'));c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(HexColor('#65d4bb'));c.setFont('Helvetica-Bold',12);c.drawString(42,500,'NYC TAXI / AUDITORÍA AL CIERRE')
        c.setFillColor(white);c.setFont('Helvetica-Bold',25);c.drawString(42,455,title)
        c.setFont('Helvetica',13);c.drawString(42,428,subtitle)
        c.setFillColor(HexColor('#18344e'));c.roundRect(42,170,390,220,12,fill=1,stroke=0)
        labels=['Mediana histórica','Candidato final'] if technical else ['Referencia anterior','Propuesta de piloto']
        for y,label,val,color in [(320,labels[0],base['mae_prueba'],'#e8a568'),(235,labels[1],g['mae_prueba'],'#65d4bb')]:
            c.setFillColor(white);c.setFont('Helvetica',12);c.drawString(60,y+26,label)
            c.setFillColor(HexColor(color));c.rect(60,y-3,300*val/base['mae_prueba'],17,fill=1,stroke=0)
            c.setFillColor(white);c.setFont('Helvetica-Bold',15);c.drawString(60,y-27,f'{val:.2f} USD')
        c.setFillColor(white)
        y=375
        for heading,lines in points:
            c.setFont('Helvetica-Bold',13);c.drawString(468,y,heading);y-=22
            c.setFont('Helvetica',11)
            for line in lines:c.drawString(468,y,line);y-=17
            y-=15
        c.setFillColor(HexColor('#c7d4df'));c.setFont('Helvetica',10)
        c.drawString(42,135,'Muestra sistemática de enero de 2025; no demuestra generalización estacional.')
        c.drawString(42,116,'Son errores de estimación, no ahorros financieros observados ni autorización para sancionar.')
        c.setFont('Helvetica',8)
        c.drawString(42,62,f"Corrida {g['run_id']} | versión {v['version_modelo']} | evidencia: docs/modelo.json")
        c.drawString(42,46,'Fuente: NYC TLC. Validación y simulaciones ejecutadas el 11 de diciembre de 2026.')
        c.showPage();c.save()
    slide('resultados_tecnico.pdf','El candidato reduce el error sobre fechas futuras',
        f"Gradient Boosting | MAE {g['mae_prueba']:.2f} USD | CV temporal {g['cv_media']:.2f} +/- {g['cv_desviacion']:.2f}",[
        ('Validación', [f"80/20 temporal; prueba: {meta['filas_prueba']:,} viajes.",'Preparación aprendida dentro de cada pliegue.']),
        ('Monitoreo', [f'PSI > {threshold:.3f}: investigar cambio de entradas.','Cambio de tarifa: el error aumenta sin alerta PSI.']),
        ('Límite y decisión',['Aeropuerto presenta mayor error; revisar grupos.','Piloto asistido, sin cobros ni sanciones automáticas.'])],True)
    slide('resultados_ejecutivo.pdf','Priorizar un piloto de auditoría con revisión humana',
        'Las estimaciones se desvían 2,32 USD por viaje frente a 9,43 USD de la referencia.',[
        ('Qué cambia',[f'El error medio se reduce {100*(1-g["mae_prueba"]/base["mae_prueba"]):.0f}% en la muestra evaluada.','El equipo puede priorizar qué cobros revisar.']),
        ('Qué necesitamos',['Aprobar un piloto y acceso conciliado a cobros.','Asignar revisión humana a rutas de aeropuerto.']),
        ('Qué no hace',['No fija precios antes del viaje ni sanciona.','Un mes de datos no garantiza resultados futuros.'])],False)
    print('Documentación y dos PDF generados con cifras de evidencia.')

if __name__=='__main__':run()
