import json,os,subprocess,sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
def caso(folder,code):
    run=subprocess.run([sys.executable,'-c',code],cwd=ROOT/'laboratorios'/folder,env=os.environ,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',timeout=90)
    if run.returncode:raise RuntimeError(folder+'\n'+run.stderr)
    return json.loads(run.stdout.split('JSON_RESULT=')[-1])

def run():
    result={}
    result['eda']=caso('semana-08-sesion-02/starter',"import pandas as pd,json;d=pd.read_csv('viajes_taxi.csv');q1,q3=d.tarifa.quantile([.25,.75]);print('JSON_RESULT='+json.dumps({'atipicos':int(d.tarifa.gt(q3+1.5*(q3-q1)).sum())}))")
    result['llm_20']=caso('semana-10-sesion-02/starter',"import pandas as pd,numpy as np,json;from preparacion_taxis import dividir;d=pd.read_csv('viajes_features.csv');d['hora']=pd.to_datetime(d.fecha_hora_inicio).dt.hour;x,z,y,w=dividir(d,columnas_extra=['hora']);s=z.sample(20,random_state=7);p=np.loadtxt('respuestas_llm.txt');e=np.abs(w.loc[s.index].to_numpy()-p);i=int(e.argmax());print('JSON_RESULT='+json.dumps({'peor_posicion':i+1,'error_absoluto':float(e[i]),'prediccion':float(p[i]),'real':float(w.loc[s.index].iloc[i]),'viaje':s.iloc[i].to_dict()}))")
    result['lote_tarifa']=caso('semana-12-sesion-01/starter/ejercicio1',"import pandas as pd,json;d=pd.read_csv('viajes_programados.csv');p=pd.read_csv('tarifas_estimadas.csv');m=d.merge(p,on='id_viaje');print('JSON_RESULT='+json.dumps({'filas':len(p),'version':str(p.version_modelo.iloc[0]),'minimo':float(p.tarifa_estimada.min()),'maximo':float(p.tarifa_estimada.max()),'sin_pasajeros':m.loc[m.pasajeros.isna(),['id_viaje','tarifa_estimada']].to_dict('records')}))")
    result['cola_fraude']=caso('semana-12-sesion-01/starter/ejercicio2',"import pandas as pd,json;d=pd.read_csv('pagos_puntuados.csv');print('JSON_RESULT='+json.dumps({'umbral_010':int(d.probabilidad_fraude.ge(.1).sum()),'umbral_050':int(d.probabilidad_fraude.ge(.5).sum())}))")
    result['api_fraude']=caso('semana-12-sesion-02/starter/ejercicio2',"import json;from fastapi.testclient import TestClient;import servicio_fraude as s;import ast;tree=ast.parse(open('comprobar.py',encoding='utf-8').read());vals={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ['RIESGOSO','TRANQUILO']};RIESGOSO=vals['RIESGOSO'];TRANQUILO=vals['TRANQUILO'];c=TestClient(s.app);print('JSON_RESULT='+json.dumps({'riesgoso':c.post('/evaluar_pago',json=RIESGOSO).json(),'tranquilo':c.post('/evaluar_pago',json=TRANQUILO).json(),'monto_invalido':c.post('/evaluar_pago',json={**TRANQUILO,'monto':'cuarenta'}).status_code}))")
    result['fraude_costo_20']={'costos':{str(u):int(fn*40+fp*20) for u,fn,fp in [(.05,100,588),(.1,122,222),(.15,135,121),(.2,145,75),(.3,150,39),(.5,159,14)]},'umbral_minimo':.5,'fuente':'Matriz y conteos fuera de pliegue del notebook de semana 11; solo se cambia costo de revisión.'}
    result['fraude_al_21_dic']=caso('semana-15-sesion-01/starter/ejercicio2',"import json,pandas as pd;import criterio_fraude as c;d=c.leer_pagos(pd.read_csv('predicciones_fraude.csv'),pd.read_csv('contracargos.csv'),pd.read_csv('tarjetas.csv'),'2026-12-21');r=c.con_espera(c.con_decision(c.con_retiro(c.con_ajuste(c.resumen_semanal(d)))));print('JSON_RESULT='+r.reset_index().to_json(orient='records'))")
    result['hotel_provisional']=caso('semana-15-sesion-02/starter',"import duckdb,json;c=duckdb.connect('hotel.duckdb');r=c.execute(\"SELECT min(arrival_date)::varchar,max(arrival_date)::varchar FROM reservas WHERE arrival_date < DATE '2017-05-01' AND id_reserva % 5 = 0\").fetchone();print('JSON_RESULT='+json.dumps({'fecha_validacion_min':r[0],'fecha_validacion_max':r[1]}))")
    (ROOT/'entrega/evidencia/analisis_adicional.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

if __name__=='__main__':run()
