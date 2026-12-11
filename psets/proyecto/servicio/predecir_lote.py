"""Auditoría nocturna de viajes terminados, sin depender del servidor MLflow."""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from modelado.pipeline_proyecto import ROOT, COLUMNAS, agregar_features


def puntuar(entrada, salida):
    viajes = pd.read_csv(entrada)
    if viajes.empty:
        raise ValueError('El lote no contiene viajes')
    modelo = joblib.load(ROOT / 'servicio/modelo.joblib')
    metadata = json.loads((ROOT / 'servicio/modelo_metadata.json').read_text())
    pred = modelo.predict(agregar_features(viajes)[COLUMNAS])
    if not np.isfinite(pred).all():
        raise ValueError('El modelo produjo estimaciones no finitas')
    resultado = pd.DataFrame({
        'fila_entrada': np.arange(1, len(viajes) + 1),
        'tarifa_estimada': np.round(pred, 2),
        'version_modelo': metadata['version_modelo'],
        'run_id': metadata['run_id'],
    })
    if 'trip_id' in viajes:
        resultado['trip_id'] = viajes.trip_id.values
    resultado.to_csv(salida, index=False)
    return resultado


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('entrada', type=Path)
    parser.add_argument('salida', type=Path)
    args = parser.parse_args()
    print(puntuar(args.entrada, args.salida).to_string(index=False))
