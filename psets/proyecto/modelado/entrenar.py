import json
import time
import uuid
from pathlib import Path
import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import TimeSeriesSplit,KFold,cross_val_score
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from modelado.pipeline_proyecto import ROOT,COLUMNAS,OBJETIVO,cargar_datos,cargar_y_dividir,construir_preparacion,huella_datos

EXPERIMENTO='nyc-taxi-auditoria'
NOMBRE='nyc-taxi-auditoria'

def candidatos():
    return {'linea base':DummyRegressor(strategy='median'),'ridge':Ridge(alpha=10),
        'gradient boosting':GradientBoostingRegressor(random_state=42,n_estimators=100,max_depth=3),
        'red neuronal':MLPRegressor(hidden_layer_sizes=(64,),max_iter=500,early_stopping=True,random_state=42)}

def costo(y,p):
    # Supuesto de auditoría: subestimar cuesta dos veces sobreestimar.
    diferencia=np.asarray(y)-np.asarray(p)
    return float(np.mean(np.where(diferencia>0,2*diferencia,-diferencia)))

def run():
    X_ent,X_prueba,y_ent,y_prueba=cargar_y_dividir()
    datos=cargar_datos()
    huella=huella_datos()
    batch=uuid.uuid4().hex
    mlflow.set_experiment(EXPERIMENTO)
    filas=[]
    entrenados={}
    cv=TimeSeriesSplit(n_splits=3)
    for nombre,estimador in candidatos().items():
        pipeline=Pipeline([('preparar',construir_preparacion()),('modelo',estimador)])
        inicio=time.perf_counter()
        errores=-cross_val_score(pipeline,X_ent,y_ent,cv=cv,scoring='neg_mean_absolute_error',n_jobs=1)
        pipeline.fit(X_ent,y_ent)
        segundos=time.perf_counter()-inicio
        pred=pipeline.predict(X_prueba)
        fila={'modelo':nombre,'mae_entrenamiento':mean_absolute_error(y_ent,pipeline.predict(X_ent)),
            'mae_prueba':mean_absolute_error(y_prueba,pred),'cv_media':float(errores.mean()),
            'cv_desviacion':float(errores.std()),'cv_pliegues':errores.tolist(),
            'rmse_prueba':float(np.sqrt(mean_squared_error(y_prueba,pred))),
            'costo_asimetrico':costo(y_prueba,pred),'segundos':segundos}
        fila['brecha']=fila['mae_prueba']-fila['mae_entrenamiento']
        with mlflow.start_run(run_name=nombre) as corrida:
            mlflow.set_tag('lote',batch)
            mlflow.log_params({**estimador.get_params(),'semilla':42,'division':'temporal 80/20',
                'huella_datos':huella,'corte_temporal':str(datos.iloc[len(X_ent)].pickup_datetime),
                'columnas':','.join(COLUMNAS)})
            mlflow.log_metrics({k:v for k,v in fila.items() if isinstance(v,(float,int))})
            mlflow.sklearn.log_model(pipeline,'modelo',input_example=X_ent.head(2))
            fila['run_id']=corrida.info.run_id
        filas.append(fila)
        entrenados[nombre]=pipeline
        print(nombre, fila['mae_prueba'],fila['cv_media'],flush=True)
    # Selección sobre CV en entrenamiento; el bloque final nunca se usa para ajustar.
    ganador=min(filas,key=lambda f:f['cv_media'])
    mlflow.MlflowClient().set_tag(ganador['run_id'],'candidato','final')
    recuperado=mlflow.sklearn.load_model(f"runs:/{ganador['run_id']}/modelo")
    assert abs(mean_absolute_error(y_prueba,recuperado.predict(X_prueba))-ganador['mae_prueba'])<1e-9
    destino=ROOT/'modelado'
    pd.DataFrame(filas).to_csv(destino/'resultados_proyecto.csv',index=False)
    mlflow.search_runs(experiment_names=[EXPERIMENTO],filter_string=f"tags.lote = '{batch}'").to_csv(destino/'corridas_proyecto.csv',index=False)
    cv_filas=[]
    for fila in sorted(filas,key=lambda f:f['cv_media'])[:2]:
        pipeline=entrenados[fila['modelo']]
        for nombre,esquema in [('temporal',TimeSeriesSplit(n_splits=3)),('aleatorio',KFold(n_splits=3,shuffle=True,random_state=42))]:
            scores=-cross_val_score(clone(pipeline),X_ent,y_ent,cv=esquema,scoring='neg_mean_absolute_error')
            for i,valor in enumerate(scores): cv_filas.append({'modelo':fila['modelo'],'esquema':nombre,'pliegue':i+1,'mae':float(valor)})
    pd.DataFrame(cv_filas).to_csv(destino/'validacion_proyecto.csv',index=False)
    metadata={'ganador':ganador,'candidatos':filas,'huella_datos':huella,'lote':batch,
        'filas':len(datos),'filas_entrenamiento':len(X_ent),'filas_prueba':len(X_prueba),
        'fecha_min':str(datos.pickup_datetime.min()),'fecha_max':str(datos.pickup_datetime.max()),
        'corte_temporal':str(datos.iloc[len(X_ent)].pickup_datetime),
        'columnas':COLUMNAS,'disponibilidad':'al cierre del viaje, para auditoría del cobro; distancia observada, no estimada antes de viajar'}
    (ROOT/'docs/modelo.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf-8')
    joblib.dump(recuperado,destino/'modelo_final.joblib')
    # Prompt sin las etiquetas del bloque final. La respuesta del LLM se guarda por separado.
    ejemplos=datos.iloc[:len(X_ent)].sample(20,random_state=7)
    muestra=datos.iloc[len(X_ent):].sample(10,random_state=7)
    campos=['trip_distance','passenger_count','pickup_location_id','dropoff_location_id','pickup_datetime']
    prompt='Estima la tarifa base en USD de 10 viajes. Distancia en millas. Responde 10 números, uno por línea. No incluyas propinas ni total. Ejemplos:\n'+ejemplos[campos+[OBJETIVO]].to_csv(index=False)+'\nViajes sin tarifa:\n'+muestra[campos].to_csv(index=False)
    (destino/'prompt_llm_proyecto.txt').write_text(prompt,encoding='utf-8')
    muestra[campos+[OBJETIVO]].to_csv(destino/'muestra_llm_proyecto.csv',index=False)
    return metadata

if __name__=='__main__': run()
