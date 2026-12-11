import json
import numpy as np
import pytest
from fastapi.testclient import TestClient
from servicio import api
from monitoreo.deriva import Monitor

class Modelo:
    def predict(self,x):return np.repeat(12.34,len(x))

@pytest.fixture
def cliente(monkeypatch,tmp_path):
    monkeypatch.setattr(api,'modelo',Modelo())
    monkeypatch.setattr(api,'version_modelo','prueba-7')
    monkeypatch.setattr(api,'registro',tmp_path/'predicciones.jsonl')
    monkeypatch.setattr(api,'monitor',Monitor({'features':{'trip_distance':{'cortes':[5.], 'proporciones':[.99,.01]}},'umbral':.2},ventana=3))
    api.latencias.clear()
    api.codigos.update(peticiones=0,errores_validacion=0,errores_servidor=0)
    with TestClient(api.app) as client:yield client

def entrada():return {'pickup_datetime':'2025-01-20T12:00:00','trip_distance':3.,'passenger_count':1,'pickup_location_id':100,'dropoff_location_id':101}

def test_salud(cliente):
    assert cliente.get('/salud').json()['version_modelo']=='prueba-7'

def test_prediccion_version_y_registro(cliente):
    result=cliente.post('/predecir',json=entrada())
    assert result.status_code==200
    assert result.json()['tarifa_estimada']==12.34
    assert result.json()['version_modelo']=='prueba-7'
    registro=json.loads(api.registro.read_text())
    assert registro['id_prediccion']==result.json()['id_prediccion']
    assert registro['pickup_location_id']==100

def test_entrada_invalida_y_metricas(cliente,monkeypatch):
    assert cliente.post('/predecir',json={'trip_distance':-1}).status_code==422
    monkeypatch.setattr(api,'modelo',None)
    assert cliente.post('/predecir',json=entrada()).status_code==503
    m=cliente.get('/metricas').json()
    assert m['errores_validacion']==1 and m['errores_servidor']==1
    assert m['peticiones']==2 and m['latencia_p95_ms']>=0

def test_deriva_se_enciende_con_ventana_distante(cliente):
    for _ in range(3):assert cliente.post('/predecir',json={**entrada(),'trip_distance':100}).status_code==200
    assert cliente.get('/deriva').json()['alerta']

def test_campos_del_cobro_no_se_aceptan(cliente):
    assert cliente.post('/predecir',json={**entrada(),'fare_amount':20}).status_code==422
