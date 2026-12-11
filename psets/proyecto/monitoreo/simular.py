"""Escenarios controlados sobre filas reales; no son incidentes observados."""
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import mean_absolute_error
from modelado.pipeline_proyecto import ROOT,COLUMNAS,OBJETIVO,cargar_datos,cargar_y_dividir
from modelado.entrenar import costo
from monitoreo.deriva import psi,proporciones

def run():
    datos=cargar_datos()
    X_ent,X_prueba,y_ent,y_prueba=cargar_y_dividir()
    train=datos.iloc[:len(X_ent)]
    test=datos.iloc[len(X_ent):]
    modelo=joblib.load(ROOT/'modelado/modelo_final.joblib')
    referencia={'features':{}}
    for nombre in ['trip_distance','pickup_location_id']:
        ref={'cortes':np.unique(np.quantile(train[nombre].dropna(),np.linspace(.1,.9,9))).tolist()} if nombre=='trip_distance' else {'categorias':sorted(train[nombre].astype(str).unique().tolist())}
        ref['proporciones']=proporciones(train.to_dict('records'),ref,nombre).tolist()
        referencia['features'][nombre]=ref
    def medir(muestra,verdad):
        salida={'mae':mean_absolute_error(verdad,modelo.predict(muestra[COLUMNAS])),
            'costo_asimetrico':costo(verdad,modelo.predict(muestra[COLUMNAS]))}
        for n,r in referencia['features'].items():salida['psi_'+n]=psi(r['proporciones'],proporciones(muestra.to_dict('records'),r,n))
        return salida
    normales=[]
    for i in range(100):
        ventana=test.sample(300,replace=True,random_state=i)
        normales.append(medir(ventana,ventana[OBJETIVO]))
    normales=pd.DataFrame(normales)
    referencia['umbral']=float(max(.15,normales[['psi_trip_distance','psi_pickup_location_id']].max(axis=1).quantile(.95)*1.1))
    normal=test.sample(300,replace=True,random_state=42)
    larga=test.sample(300,replace=True,weights=np.where(test.trip_distance>test.trip_distance.quantile(.8),15,1),random_state=42)
    filas=[{'escenario':'normal',**medir(normal,normal[OBJETIVO])},
        {'escenario':'deriva_datos_distancias_largas',**medir(larga,larga[OBJETIVO])},
        {'escenario':'deriva_conceptual_tarifa_mas_20pct',**medir(normal,normal[OBJETIVO]*1.2)}]
    tabla=pd.DataFrame(filas)
    tabla['alerta_psi']=tabla[['psi_trip_distance','psi_pickup_location_id']].max(axis=1)>referencia['umbral']
    tabla.to_csv(ROOT/'monitoreo/simulacion_deriva.csv',index=False)
    normales.to_csv(ROOT/'monitoreo/ventanas_normales.csv',index=False)
    (ROOT/'servicio/referencia_deriva.json').write_text(json.dumps(referencia,indent=2),encoding='utf-8')
    # Métrica por grupo sobre etiquetas reales del bloque final, no sobre verdad inventada.
    evaluados=test.copy()
    evaluados['prediccion']=modelo.predict(test[COLUMNAS])
    evaluados['grupo']=np.where(evaluados.pickup_location_id.astype(str).isin(['132','138']),'origen_aeropuerto','otros')
    evaluados['error']=(evaluados[OBJETIVO]-evaluados.prediccion).abs()
    evaluados.groupby('grupo').agg(casos=('error','size'),mae=('error','mean')).to_csv(ROOT/'monitoreo/desempeno_grupos.csv')
    print(tabla.to_string(index=False))
    print('Umbral PSI:',referencia['umbral'])
    return tabla

if __name__=='__main__':run()
