import argparse
from pathlib import Path
import pandas as pd
from modelado.pipeline_proyecto import ROOT

def evaluar(registro,verdad):
    pred=pd.read_json(registro,lines=True)
    truth=pd.read_csv(verdad)
    unidos=pred.merge(truth,on='id_prediccion',validate='one_to_one')
    if unidos.empty:raise ValueError('No hay etiquetas conciliadas por id_prediccion')
    unidos['error']=(unidos.fare_amount-unidos.tarifa_estimada).abs()
    unidos['subestimacion']=(unidos.fare_amount-unidos.tarifa_estimada).clip(lower=0)
    unidos['sobreestimacion']=(unidos.tarifa_estimada-unidos.fare_amount).clip(lower=0)
    unidos['costo_asimetrico']=2*unidos.subestimacion+unidos.sobreestimacion
    unidos['dia']=pd.to_datetime(unidos.pickup_datetime).dt.strftime('%Y-%m-%d')
    return unidos.groupby(['dia','version_modelo']).agg(casos=('error','size'),mae=('error','mean'),costo_asimetrico=('costo_asimetrico','mean')).reset_index()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--registro',type=Path,default=ROOT/'monitoreo/predicciones.jsonl');p.add_argument('--verdad',type=Path,required=True)
    args=p.parse_args();resultado=evaluar(args.registro,args.verdad);resultado.to_csv(ROOT/'monitoreo/desempeno.csv',index=False);print(resultado.to_string(index=False))
