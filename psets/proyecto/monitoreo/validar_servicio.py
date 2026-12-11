import json
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from modelado.pipeline_proyecto import ROOT,cargar_datos,OBJETIVO
from servicio import api
from monitoreo.desempeno import evaluar

def run():
    api.registro=ROOT/'data/reports/predicciones_verificacion.jsonl'
    api.registro.unlink(missing_ok=True)
    datos=cargar_datos().tail(300)
    verdad=[]
    campos=['pickup_datetime','trip_distance','passenger_count','pickup_location_id','dropoff_location_id','trip_id']
    with TestClient(api.app) as client:
        for fila in datos.to_dict('records'):
            entrada={k:(None if pd.isna(fila[k]) else fila[k]) for k in campos}
            entrada['pickup_datetime']=str(entrada['pickup_datetime'])
            for k in ['pickup_location_id','dropoff_location_id']:
                entrada[k]=int(entrada[k])
            if entrada['passenger_count'] is not None:entrada['passenger_count']=int(entrada['passenger_count'])
            respuesta=client.post('/predecir',json=entrada)
            assert respuesta.status_code==200,respuesta.text
            verdad.append({'id_prediccion':respuesta.json()['id_prediccion'],'fare_amount':fila[OBJETIVO]})
        assert client.post('/predecir',json={'trip_distance':-5}).status_code==422
        evidencia={'salud':client.get('/salud').json(),'metricas':client.get('/metricas').json(),'deriva':client.get('/deriva').json(),'casos':len(verdad)}
    path=ROOT/'data/reports/verdad_verificacion.csv';pd.DataFrame(verdad).to_csv(path,index=False)
    reporte=evaluar(api.registro,path)
    reporte.to_csv(ROOT/'monitoreo/desempeno_servicio.csv',index=False)
    (ROOT/'docs/evidencia_servicio.json').write_text(json.dumps(evidencia,indent=2),encoding='utf-8')
    print(json.dumps(evidencia,indent=2))
    return evidencia

if __name__=='__main__':run()
