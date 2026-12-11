import argparse
import json
import mlflow
from modelado.pipeline_proyecto import ROOT
from modelado.entrenar import NOMBRE

def promover(version):
    cliente=mlflow.MlflowClient()
    registro=cliente.get_model_version(NOMBRE,str(version))
    expected=json.loads((ROOT/'docs/modelo.json').read_text())['ganador']['run_id']
    if registro.run_id!=expected:raise ValueError('La versión no corresponde a la corrida final documentada; revisa la decisión antes de promover')
    cliente.set_registered_model_alias(NOMBRE,'produccion',str(version))
    cliente.set_model_version_tag(NOMBRE,str(version),'decision','aprobada: corrida final con CV temporal y pruebas de servicio')
    print(f'{NOMBRE}@produccion = {version}')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('version');promover(parser.parse_args().version)
