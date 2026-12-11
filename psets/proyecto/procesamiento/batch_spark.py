import json
import subprocess
import sys

import duckdb
import pandas as pd


def compare(expected, actual):
    columns = ['pickup_date', 'viajes', 'tarifa_centavos', 'total_centavos']
    frames = []
    for frame in (expected.copy(), actual.copy()):
        frame['pickup_date'] = pd.to_datetime(frame.pickup_date).dt.strftime('%Y-%m-%d')
        for column in columns[1:]:
            frame[column] = frame[column].astype('int64')
        frames.append(frame[columns].sort_values('pickup_date').reset_index(drop=True))
    pd.testing.assert_frame_equal(frames[0], frames[1])
    return {'days': len(frames[0]), 'trips': int(frames[0].viajes.sum()),
            'total_cents': int(frames[0].total_centavos.sum()), 'match': True}


def run(root):
    # Proceso separado: el gateway Java/Spark se cierra antes de abrir DuckDB.
    subprocess.run([sys.executable, __file__, str(root)], check=True)
    actual = pd.read_csv(root / 'reports' / 'spark_diario.csv')
    with duckdb.connect(str(root / 'warehouse' / 'nyc_taxi.duckdb'), read_only=True) as db:
        expected = db.execute('SELECT * FROM main.gold_diario').df()
    return compare(expected, actual)


if __name__ == '__main__':
    from pathlib import Path
    from pyspark.sql import SparkSession, functions as F
    root = Path(sys.argv[1]).resolve()
    spark = SparkSession.builder.master('local[2]').appName('nyc-taxi-integrador').config('spark.ui.enabled', 'false').getOrCreate()
    try:
        source = spark.read.parquet(str(root / 'processed' / 'viajes_limpios.parquet'))
        daily = source.groupBy('pickup_date').agg(
            F.count('*').alias('viajes'), F.sum('fare_cents').alias('tarifa_centavos'),
            F.sum('total_cents').alias('total_centavos'))
        daily.orderBy('pickup_date').toPandas().to_csv(root / 'reports' / 'spark_diario.csv', index=False)
    finally:
        spark.stop()
