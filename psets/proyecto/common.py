import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE_URL = 'https://d37ci6vzurychx.cloudfront.net/trip-data'


def period(value):
    if not re.fullmatch(r'20\d{2}-(0[1-9]|1[0-2])', value):
        raise ValueError('El periodo debe tener formato AAAA-MM')
    return value


def data_root(value=None):
    root = Path(value or os.getenv('DATA_DIR', ROOT / 'data')).resolve()
    for name in ('raw', 'processed', 'downloads', 'quarantine', 'reports', 'warehouse'):
        (root / name).mkdir(parents=True, exist_ok=True)
    return root


def save_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding='utf-8')
    temp.replace(path)
