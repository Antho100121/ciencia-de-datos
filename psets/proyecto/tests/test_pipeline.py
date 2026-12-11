import pandas as pd
import pytest

from calidad.limpiar import clean_frame
from common import data_root, period
from warehouse.cargar import run as load
from procesamiento.batch_spark import compare


def rows():
    return pd.DataFrame([dict(VendorID=1, tpep_pickup_datetime='2025-01-01 12:00',
        tpep_dropoff_datetime='2025-01-01 12:20', passenger_count=1, trip_distance=3.0,
        PULocationID=100, DOLocationID=101, payment_type=1, fare_amount=10.01,
        total_amount=13.05, source_period='2025-01', source_file='test.parquet', source_row_number=1)])


def test_quality_audit_and_idempotent_warehouse(tmp_path):
    original = rows()
    bad = rows().assign(trip_distance=-1)
    wrong_month = rows().assign(tpep_pickup_datetime='2024-12-01')
    raw = pd.concat([original, original, bad, wrong_month], ignore_index=True)
    clean, rejected, report = clean_frame(raw)
    assert report['raw_rows'] == 4
    assert report['clean_rows'] == 1
    assert report['rejected_rows'] == 3
    assert report['reasons']['duplicado'] == 1
    assert clean.fare_cents.iloc[0] == 1001
    root = data_root(tmp_path)
    clean.to_parquet(root / 'processed' / 'viajes_limpios.parquet', index=False)
    assert load(root) == load(root) == 1


def test_missing_columns_fail():
    with pytest.raises(ValueError, match='Faltan columnas'):
        clean_frame(rows().drop(columns='fare_amount'))


def test_no_valid_rows_fail_instead_of_publishing_empty_warehouse():
    with pytest.raises(ValueError, match='Ninguna fila'):
        clean_frame(rows().assign(trip_distance=-1))


def test_ingestion_replaces_period_snapshot(tmp_path):
    from ingesta.descargar import download
    root = data_root(tmp_path)
    source = rows().drop(columns=['source_file', 'source_period', 'source_row_number'])
    source = pd.concat([source, source], ignore_index=True)
    source.to_parquet(root / 'downloads' / 'yellow_tripdata_2025-01.parquet', index=False)
    first = download('2025-01', root, limit=1)
    second = download('2025-01', root, limit=0)
    third = download('2025-01', root, limit=0)
    assert first['sample'] and first['selected_rows'] == 1
    assert not second['sample'] and second['selected_rows'] == 2
    assert second == third
    assert len(pd.read_parquet(root / 'raw' / 'yellow_tripdata_2025-01.parquet')) == 2


def test_postgres_retries_transient_connection(monkeypatch):
    from unittest.mock import MagicMock
    import psycopg2
    from ingesta import descargar
    connection = MagicMock()
    connect = MagicMock(side_effect=[psycopg2.OperationalError('starting'), connection])
    monkeypatch.setenv('PGPASSWORD', 'test')
    monkeypatch.setattr(psycopg2, 'connect', connect)
    monkeypatch.setattr(descargar.time, 'sleep', lambda seconds: None)
    descargar.register_postgres(dict(period='2025-01', source_sha256='x', selected_rows=1, source_rows=1))
    assert connect.call_count == 2
    assert connect.call_args.kwargs['host'] == 'postgres'
    connection.close.assert_called_once()


def test_invalid_types_are_quarantined():
    raw = pd.concat([rows(), rows().assign(tpep_pickup_datetime='no es fecha'),
                     rows().assign(PULocationID=100.5)], ignore_index=True)
    clean, rejected, report = clean_frame(raw)
    assert len(clean) == 1 and len(rejected) == 2


def test_identity_survives_numeric_dtype_changes():
    integer_source = rows()
    float_source = rows()
    for name in ('VendorID', 'PULocationID', 'DOLocationID', 'passenger_count', 'payment_type'):
        float_source[name] = float_source[name].astype(float)
    first, _, _ = clean_frame(integer_source)
    second, _, _ = clean_frame(float_source)
    assert first.trip_id.tolist() == second.trip_id.tolist()


def test_reconciliation_detects_changed_output():
    expected = pd.DataFrame([dict(pickup_date='2025-01-01', viajes=1, tarifa_centavos=1001, total_centavos=1305)])
    assert compare(expected, expected)['match']
    with pytest.raises(AssertionError):
        compare(expected, expected.assign(viajes=2))


@pytest.mark.parametrize('value', ['2025-00', '2025-13', "2025-01'; DROP TABLE x", '2025-1'])
def test_period_validation(value):
    with pytest.raises(ValueError):
        period(value)


def test_systematic_sample_spans_source_instead_of_first_rows(tmp_path):
    from ingesta.descargar import download
    root = data_root(tmp_path)
    source = pd.concat([rows()] * 11, ignore_index=True).drop(
        columns=['source_period', 'source_file', 'source_row_number'])
    source.to_parquet(root / 'downloads' / 'yellow_tripdata_2025-01.parquet', index=False)
    result = download('2025-01', root, limit=3, sampling='systematic')
    selected = pd.read_parquet(root / 'raw' / 'yellow_tripdata_2025-01.parquet')
    assert selected.source_row_number.tolist() == [1, 6, 11]
    assert result['selected_rows'] == 3 and result['source_rows'] == 11
    assert result['sampling'] == 'systematic'
