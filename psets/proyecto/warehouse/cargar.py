import duckdb
import pandas as pd


def run(root):
    path = root / 'processed' / 'viajes_limpios.parquet'
    expected = len(pd.read_parquet(path, columns=['trip_id']))
    with duckdb.connect(str(root / 'warehouse' / 'nyc_taxi.duckdb')) as db:
        db.execute('CREATE SCHEMA IF NOT EXISTS bronze')
        # Reemplazo de snapshot: repetir el pipeline no vuelve a insertar filas.
        db.execute('CREATE OR REPLACE TABLE bronze.viajes_limpios AS SELECT * FROM read_parquet(?)', [str(path)])
        count = db.execute('SELECT count(*) FROM bronze.viajes_limpios').fetchone()[0]
        if count != expected:
            raise AssertionError(f'Warehouse={count}, archivo limpio={expected}')
    return count
