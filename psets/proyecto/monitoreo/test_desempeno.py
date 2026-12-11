import json
import pandas as pd
from monitoreo.desempeno import evaluar
from monitoreo.deriva import psi,Monitor

def test_union_por_identificador_y_metrica(tmp_path):
    p=tmp_path/'p.jsonl';v=tmp_path/'v.csv'
    filas=[dict(id_prediccion='a',pickup_datetime='2025-01-01',version_modelo='1',tarifa_estimada=10),dict(id_prediccion='b',pickup_datetime='2025-01-01',version_modelo='1',tarifa_estimada=20)]
    p.write_text('\n'.join(json.dumps(f) for f in filas))
    pd.DataFrame([dict(id_prediccion='b',fare_amount=21),dict(id_prediccion='a',fare_amount=13)]).to_csv(v,index=False)
    r=evaluar(p,v)
    assert r.mae.iloc[0]==2
    assert r.costo_asimetrico.iloc[0]==4

def test_psi_y_ventana_sin_alerta_prematura():
    assert abs(psi([.5,.5],[.25,.75])-.274653)<1e-5
    monitor=Monitor({'features':{'trip_distance':{'cortes':[5],'proporciones':[.99,.01]}},'umbral':.2},ventana=2)
    monitor.registrar({'trip_distance':100})
    assert not monitor.estado()['alerta']
    monitor.registrar({'trip_distance':100})
    assert monitor.estado()['alerta']
