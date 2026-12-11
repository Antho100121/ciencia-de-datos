import json
import joblib
import mlflow.sklearn
from mlflow import MlflowClient
from modelado.pipeline_proyecto import ROOT
from modelado.entrenar import NOMBRE

def exportar():
    version=MlflowClient().get_model_version_by_alias(NOMBRE,'produccion')
    modelo=mlflow.sklearn.load_model(f'models:/{NOMBRE}/{version.version}')
    joblib.dump(modelo,ROOT/'servicio/modelo.joblib')
    metadata={'nombre':NOMBRE,'version_modelo':str(version.version),'run_id':version.run_id}
    (ROOT/'servicio/modelo_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    print(json.dumps(metadata))
    return metadata

if __name__=='__main__':exportar()
