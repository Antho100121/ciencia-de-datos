import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

from common import ROOT, data_root, period, save_json
from ingesta.descargar import download, register_postgres
from calidad.limpiar import run as clean
from warehouse.cargar import run as load
from procesamiento.batch_spark import run as batch


def run(args):
    root = data_root(args.data_dir)
    os.environ['NYC_DUCKDB_PATH'] = str(root / 'warehouse' / 'nyc_taxi.duckdb')
    report = {'status': 'RUNNING', 'period': args.period, 'limit': args.limit, 'steps': {}}
    destination = root / 'reports' / 'execution.json'
    save_json(destination, report)
    try:
        report['steps']['ingestion'] = download(args.period, root, args.limit, args.sampling)
        if args.postgres:
            register_postgres(report['steps']['ingestion'])
            report['steps']['postgres'] = 'OK'
        report['steps']['quality'] = clean(root)
        report['steps']['warehouse_rows'] = load(root)
        dbt = shutil.which('dbt')
        if dbt is None:
            raise RuntimeError('Activa el entorno del proyecto para encontrar dbt')
        project = str(ROOT / 'warehouse' / 'dbt')
        for command in ('debug', 'run', 'test'):
            subprocess.run([dbt, command, '--project-dir', project, '--profiles-dir', project], check=True)
        report['steps']['dbt'] = 'debug, run y test: OK'
        if args.skip_spark:
            report['steps']['spark'] = 'OMITIDO explícitamente; ejecución parcial'
            report['status'] = 'PARTIAL'
        else:
            report['steps']['spark'] = batch(root)
            report['status'] = 'SUCCESS'
    except Exception as exc:
        report['status'] = 'FAILED'
        report['error'] = str(exc)
        raise
    finally:
        save_json(destination, report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report


def parser():
    result = argparse.ArgumentParser(description='Integrador I: NYC Taxi, pipeline batch reproducible')
    result.add_argument('--period', type=period, default='2025-01')
    result.add_argument('--limit', type=int, default=20000, help='N filas reales según --sampling; 0 procesa todo el mes')
    result.add_argument('--data-dir', type=Path)
    result.add_argument('--sampling', choices=['first', 'systematic'], default='first')
    result.add_argument('--postgres', action='store_true', help='Registrar ingesta en la base operativa')
    result.add_argument('--skip-spark', action='store_true', help='Solo diagnóstico: marca la ejecución PARTIAL')
    return result


if __name__ == '__main__':
    run(parser().parse_args())
