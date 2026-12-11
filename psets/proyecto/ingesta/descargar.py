import hashlib
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from common import BASE_URL, period, save_json


def download(month, root, limit=20000, sampling='first'):
    period(month)
    if limit < 0:
        raise ValueError('limit debe ser >= 0; 0 procesa el mes completo')
    name = f'yellow_tripdata_{month}.parquet'
    source = root / 'downloads' / name
    url = f'{BASE_URL}/{name}'
    if not source.exists():
        session = requests.Session()
        session.mount('https://', HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
        temp = source.with_suffix('.part')
        try:
            with session.get(url, stream=True, timeout=(30, 180)) as response:
                response.raise_for_status()
                with temp.open('wb') as out:
                    for chunk in response.iter_content(1024 * 1024):
                        out.write(chunk)
            pq.ParquetFile(temp)  # No se publica una descarga incompleta.
            temp.replace(source)
        finally:
            temp.unlink(missing_ok=True)
            session.close()
    parquet = pq.ParquetFile(source)
    available = parquet.metadata.num_rows
    target = available if limit == 0 else min(limit, available)
    if sampling not in ('first', 'systematic'):
        raise ValueError('sampling debe ser first o systematic')
    import numpy as np
    selected = np.linspace(0, available - 1, target, dtype=int) if sampling == 'systematic' else np.arange(target)
    destination = root / 'raw' / name
    temp = destination.with_suffix('.tmp')
    writer = None
    offset = 0
    try:
        for batch in parquet.iter_batches(batch_size=50000):
            original_size = len(batch)
            indices = selected[(selected >= offset) & (selected < offset + original_size)]
            if len(indices) == 0:
                offset += original_size
                if offset >= available: break
                continue
            batch = batch.take(pa.array(indices - offset))
            table = pa.Table.from_batches([batch])
            table = table.append_column('source_period', pa.array([month] * len(table)))
            table = table.append_column('source_file', pa.array([name] * len(table)))
            table = table.append_column('source_row_number', pa.array(indices + 1))
            if writer is None:
                writer = pq.ParquetWriter(temp, table.schema)
            writer.write_table(table)
            offset += original_size
            if sampling == 'first' and offset >= target:
                break
    finally:
        if writer is not None:
            writer.close()
    if offset == 0:
        raise ValueError('La fuente no contiene filas')
    temp.replace(destination)
    digest = hashlib.sha256()
    with source.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    manifest = dict(period=month, url=url, source_sha256=digest.hexdigest(),
                    source_rows=available, selected_rows=target, limit=limit,
                    sample=target < available, sampling=sampling)
    save_json(root / 'reports' / f'ingestion_{month}.json', manifest)
    return manifest


def register_postgres(manifest):
    """Registro operativo idempotente; el warehouse analítico es DuckDB."""
    import psycopg2
    connection = None
    for attempt in range(5):
        try:
            connection = psycopg2.connect(
                host=os.getenv('PGHOST', 'postgres'), port=os.getenv('PGPORT', '5432'),
                dbname=os.getenv('PGDATABASE', 'taxi'), user=os.getenv('PGUSER', 'taxi'),
                password=os.environ['PGPASSWORD'], connect_timeout=5)
            break
        except psycopg2.OperationalError:
            if attempt == 4:
                raise
            time.sleep(min(2 ** attempt, 8))
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute('''CREATE TABLE IF NOT EXISTS ingestion_files (
                    period TEXT PRIMARY KEY, source_sha256 TEXT NOT NULL,
                    selected_rows BIGINT NOT NULL, source_rows BIGINT NOT NULL,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
                cursor.execute('''INSERT INTO ingestion_files
                    (period, source_sha256, selected_rows, source_rows)
                    VALUES (%s, %s, %s, %s) ON CONFLICT (period) DO UPDATE SET
                    source_sha256=EXCLUDED.source_sha256,
                    selected_rows=EXCLUDED.selected_rows, source_rows=EXCLUDED.source_rows,
                    updated_at=CURRENT_TIMESTAMP''',
                    (manifest['period'], manifest['source_sha256'],
                     manifest['selected_rows'], manifest['source_rows']))
    finally:
        connection.close()
