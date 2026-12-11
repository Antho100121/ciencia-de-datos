import hashlib

import pandas as pd

from common import save_json

FIELDS = {
    'VendorID': 'vendor_id', 'tpep_pickup_datetime': 'pickup_datetime',
    'tpep_dropoff_datetime': 'dropoff_datetime', 'passenger_count': 'passenger_count',
    'trip_distance': 'trip_distance', 'PULocationID': 'pickup_location_id',
    'DOLocationID': 'dropoff_location_id', 'payment_type': 'payment_type',
    'fare_amount': 'fare_amount', 'total_amount': 'total_amount',
}


def clean_frame(raw):
    missing = set(FIELDS) - set(raw)
    if missing:
        raise ValueError(f'Faltan columnas del contrato: {sorted(missing)}')
    frame = raw[list(FIELDS) + ['source_period', 'source_file', 'source_row_number']].rename(columns=FIELDS).copy()
    for field in ('pickup_datetime', 'dropoff_datetime'):
        frame[field] = pd.to_datetime(frame[field], errors='coerce')
    for field in set(FIELDS.values()) - {'pickup_datetime', 'dropoff_datetime'}:
        frame[field] = pd.to_numeric(frame[field], errors='coerce')
    duration = (frame.dropoff_datetime - frame.pickup_datetime).dt.total_seconds() / 60
    rules = {
        'fecha_invalida': frame.pickup_datetime.isna() | frame.dropoff_datetime.isna(),
        'periodo_distinto': frame.pickup_datetime.dt.strftime('%Y-%m').ne(frame.source_period),
        'duracion_fuera_de_rango': ~duration.between(0, 360, inclusive='right'),
        'distancia_fuera_de_rango': ~frame.trip_distance.between(0, 300, inclusive='right'),
        'monto_invalido': ~frame.fare_amount.between(0, 10000, inclusive='right') | ~frame.total_amount.between(0, 20000, inclusive='right'),
        'zona_invalida': ~frame.pickup_location_id.between(1, 265) | ~frame.dropoff_location_id.between(1, 265),
    }
    for field in ('vendor_id', 'pickup_location_id', 'dropoff_location_id', 'payment_type'):
        rules[f'{field}_invalido'] = frame[field].isna() | frame[field].mod(1).ne(0)
    # Los nulos de pasajeros se conservan; no inventamos un número observado.
    rules['pasajeros_invalidos'] = frame.passenger_count.notna() & (~frame.passenger_count.between(0, 9) | frame.passenger_count.mod(1).ne(0))
    reasons = pd.Series('', index=frame.index, dtype='string')
    for name, mask in rules.items():
        reasons.loc[mask & reasons.eq('')] = name
    valid = frame.loc[reasons.eq('')].copy()
    if valid.empty:
        raise ValueError('Ninguna fila cumple el contrato de calidad')
    for field in ('vendor_id', 'pickup_location_id', 'dropoff_location_id', 'payment_type', 'passenger_count'):
        valid[field] = valid[field].astype('Int64')
    for field in ('trip_distance', 'fare_amount', 'total_amount'):
        valid[field] = valid[field].astype('float64')
    # Identidad de negocio, sin metadata de ingesta, estable entre reejecuciones.
    payload = valid[list(FIELDS.values())].astype('string').fillna('<NULL>').agg('|'.join, axis=1)
    valid['trip_id'] = payload.map(lambda value: hashlib.sha256(value.encode()).hexdigest())
    duplicate = valid.trip_id.duplicated()
    reasons.loc[valid.index[duplicate]] = 'duplicado'
    valid = valid.loc[~duplicate].copy()
    valid['fare_cents'] = (valid.fare_amount * 100).round().astype('int64')
    valid['total_cents'] = (valid.total_amount * 100).round().astype('int64')
    valid['duration_minutes'] = duration.loc[valid.index]
    valid['pickup_date'] = valid.pickup_datetime.dt.date
    rejected = raw.loc[reasons.ne('')].copy()
    rejected['rejection_reason'] = reasons.loc[rejected.index]
    report = {'raw_rows': len(raw), 'clean_rows': len(valid), 'rejected_rows': len(rejected),
              'reasons': reasons.loc[reasons.ne('')].value_counts().to_dict(),
              'missing_passenger_count_retained': int(valid.passenger_count.isna().sum())}
    assert report['raw_rows'] == report['clean_rows'] + report['rejected_rows']
    return valid.reset_index(drop=True), rejected.reset_index(drop=True), report


def run(root):
    files = sorted((root / 'raw').glob('yellow_tripdata_*.parquet'))
    if not files:
        raise FileNotFoundError('Ejecuta la ingesta antes de limpiar')
    raw = pd.concat([pd.read_parquet(path) for path in files], ignore_index=True)
    clean, rejected, report = clean_frame(raw)
    clean.to_parquet(root / 'processed' / 'viajes_limpios.parquet', index=False)
    rejected.to_parquet(root / 'quarantine' / 'rechazados.parquet', index=False)
    save_json(root / 'reports' / 'calidad.json', report)
    return report


if __name__ == '__main__':
    from common import data_root
    print(run(data_root()))
