import pandas as pd
import numpy as np
from modelado.pipeline_proyecto import agregar_features,construir_preparacion,COLUMNAS,OBJETIVO

def ejemplo():
    return pd.DataFrame({'pickup_datetime':['2025-01-04 06:00','2025-01-06 12:00'],
        'trip_distance':[2.,5.], 'passenger_count':[1.,None], 'pickup_location_id':[1,2],'dropoff_location_id':[2,3]})

def test_no_hay_fuga_del_cobro():
    assert OBJETIVO not in COLUMNAS
    assert not {'total_amount','fare_cents','total_cents','tip_amount'} & set(COLUMNAS)

def test_features_de_tiempo_conocidas():
    frame=agregar_features(ejemplo())
    assert abs(frame.hour_sin.iloc[0]-1)<1e-9
    assert frame.weekend.tolist()==[1,0]

def test_categoria_nueva_y_nulo_sin_perder_filas():
    frame=agregar_features(ejemplo())
    prep=construir_preparacion().fit(frame)
    nuevo=agregar_features(ejemplo().assign(pickup_location_id=999))
    resultado=prep.transform(nuevo)
    assert resultado.shape[0]==2
    assert np.isfinite(resultado).all()
