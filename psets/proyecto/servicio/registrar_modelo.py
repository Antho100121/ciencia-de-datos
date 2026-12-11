import argparse
import json
import mlflow
from modelado.pipeline_proyecto import ROOT
from modelado.entrenar import NOMBRE,run

def registrar(entrenar=False):
    metadata=run() if entrenar else json.loads((ROOT/'docs/modelo.json').read_text(encoding='utf-8'))
    ganador=metadata['ganador']
    version=mlflow.register_model(f"runs:/{ganador['run_id']}/modelo",NOMBRE)
    cliente=mlflow.MlflowClient()
    cliente.set_model_version_tag(NOMBRE,version.version,'cv_media',str(ganador['cv_media']))
    cliente.set_model_version_tag(NOMBRE,version.version,'huella_datos',metadata['huella_datos'])
    info={'nombre':NOMBRE,'version_modelo':version.version,'run_id':version.run_id,'cv_media':ganador['cv_media'],'mae_prueba':ganador['mae_prueba']}
    path=ROOT/'docs/versiones_modelo.json'
    anteriores=json.loads(path.read_text()) if path.exists() else []
    anteriores.append(info)
    path.write_text(json.dumps(anteriores,indent=2),encoding='utf-8')
    print(json.dumps(info))
    return info

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--entrenar',action='store_true')
    registrar(parser.parse_args().entrenar)
