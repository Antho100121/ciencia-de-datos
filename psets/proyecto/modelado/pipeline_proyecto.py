"""Features disponibles al cerrar el viaje, antes de auditar el cobro."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT=Path(__file__).resolve().parents[1]
RUTA_DATOS=ROOT/'data/processed/viajes_limpios.parquet'
OBJETIVO='fare_amount'
NUMERICAS=['trip_distance','passenger_count','hour_sin','hour_cos','weekend']
CATEGORICAS=['pickup_location_id','dropoff_location_id']
COLUMNAS=NUMERICAS+CATEGORICAS

def agregar_features(datos):
    result=datos.copy()
    fecha=pd.to_datetime(result['pickup_datetime'],errors='raise')
    result['hour_sin']=np.sin(2*np.pi*fecha.dt.hour/24)
    result['hour_cos']=np.cos(2*np.pi*fecha.dt.hour/24)
    result['weekend']=fecha.dt.dayofweek.ge(5).astype(int)
    for c in CATEGORICAS: result[c]=result[c].astype('string').fillna('desconocido').astype(str)
    for c in NUMERICAS: result[c]=pd.to_numeric(result[c],errors='coerce').astype(float)
    return result

def construir_preparacion():
    return ColumnTransformer([
        ('numericas',Pipeline([('imputar',SimpleImputer(strategy='median')),('escalar',StandardScaler())]),NUMERICAS),
        ('categoricas',Pipeline([('imputar',SimpleImputer(strategy='most_frequent')),('codificar',OneHotEncoder(handle_unknown='ignore',min_frequency=30,sparse_output=False))]),CATEGORICAS)])

def cargar_datos():
    datos=pd.read_parquet(RUTA_DATOS).sort_values(['pickup_datetime','trip_id']).reset_index(drop=True)
    if pd.to_datetime(datos.pickup_datetime).dt.date.nunique()<10:
        raise ValueError('Para validar el futuro, ejecuta pipeline.py --sampling systematic: se requieren al menos 10 días distintos')
    return agregar_features(datos)

def cargar_y_dividir():
    datos=cargar_datos()
    corte=int(len(datos)*.8)
    return datos.iloc[:corte][COLUMNAS],datos.iloc[corte:][COLUMNAS],datos.iloc[:corte][OBJETIVO],datos.iloc[corte:][OBJETIVO]

def huella_datos():
    return hashlib.sha256(RUTA_DATOS.read_bytes()).hexdigest()


if __name__ == '__main__':
    entrenamiento, prueba, y_entrenamiento, y_prueba = cargar_y_dividir()
    print({'filas_entrenamiento': len(entrenamiento), 'filas_prueba': len(prueba),
           'columnas': COLUMNAS, 'huella_datos': huella_datos()})

if __name__=='__main__':
    X_ent,X_prueba,y_ent,y_prueba=cargar_y_dividir()
    prep=construir_preparacion()
    print('Entrenamiento:',prep.fit_transform(X_ent).shape,'Prueba:',prep.transform(X_prueba).shape)
    print(prep.get_feature_names_out().tolist())
