import json
import os
import threading
import time
import uuid
from collections import deque
from datetime import datetime,timezone
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field,ConfigDict
from modelado.pipeline_proyecto import agregar_features,COLUMNAS,ROOT
from monitoreo.deriva import Monitor

modelo=None
version_modelo='sin-modelo'
metadata={}
model_path=Path(os.getenv('MODEL_PATH',ROOT/'servicio/modelo.joblib'))
if model_path.exists():
    modelo=joblib.load(model_path)
    meta=model_path.with_name('modelo_metadata.json')
    if meta.exists():
        metadata=json.loads(meta.read_text(encoding='utf-8'))
        version_modelo=metadata['version_modelo']
ref_path=ROOT/'servicio/referencia_deriva.json'
referencia=json.loads(ref_path.read_text(encoding='utf-8')) if ref_path.exists() else {}
monitor=Monitor(referencia)
registro=Path(os.getenv('PREDICTION_LOG',ROOT/'monitoreo/predicciones.jsonl'))
lock=threading.Lock()
latencias=deque(maxlen=1000)
codigos={'peticiones':0,'errores_validacion':0,'errores_servidor':0}
app=FastAPI(title='Auditoría de tarifa NYC Taxi',version='1.0.0')

class Viaje(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    pickup_datetime:datetime
    trip_distance:float=Field(gt=0,le=300)
    passenger_count:int|None=Field(default=None,ge=0,le=9)
    pickup_location_id:int=Field(ge=1,le=265)
    dropoff_location_id:int=Field(ge=1,le=265)
    trip_id:str|None=None

@app.middleware('http')
async def medir(request:Request,call_next):
    if request.url.path!='/predecir':return await call_next(request)
    inicio=time.perf_counter()
    codigo=500
    try:
        response=await call_next(request)
        codigo=response.status_code
        return response
    finally:
        with lock:
            codigos['peticiones']+=1
            codigos['errores_validacion']+=int(codigo==422)
            codigos['errores_servidor']+=int(codigo>=500)
            latencias.append((time.perf_counter()-inicio)*1000)

@app.get('/salud')
def salud():return {'estado':'ok' if modelo is not None else 'no disponible','modelo_cargado':modelo is not None,'version_modelo':version_modelo,'run_id':metadata.get('run_id')}

@app.get('/metricas')
def metricas():
    with lock:
        return {**codigos,'ventana_latencia':len(latencias),'latencia_p50_ms':round(float(np.percentile(latencias,50)),3) if latencias else None,
            'latencia_p95_ms':round(float(np.percentile(latencias,95)),3) if latencias else None}

@app.get('/deriva')
def deriva():
    with lock:return monitor.estado()

@app.post('/predecir')
def predecir(viaje:Viaje):
    if modelo is None:raise HTTPException(status_code=503,detail='Exporta el modelo desde el registro antes de servirlo')
    entrada=viaje.model_dump(mode='json')
    datos=agregar_features(pd.DataFrame([entrada]))
    try:valor=max(0.,float(modelo.predict(datos[COLUMNAS])[0]))
    except Exception as exc:raise HTTPException(status_code=503,detail='El modelo no pudo procesar la entrada') from exc
    salida={'id_prediccion':uuid.uuid4().hex,'tarifa_estimada':round(valor,2),'version_modelo':version_modelo}
    linea={'momento':datetime.now(timezone.utc).isoformat(),**entrada,**salida}
    with lock:
        registro.parent.mkdir(parents=True,exist_ok=True)
        with registro.open('a',encoding='utf-8') as stream:stream.write(json.dumps(linea,ensure_ascii=False)+'\n')
        monitor.registrar(entrada)
    return salida
