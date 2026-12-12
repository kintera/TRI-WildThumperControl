"""Portable sensor configuration, independent of Qt and live telemetry."""
import json
from pathlib import Path
from utils.sensor_layout import normalize_layout, MAX_SENSORS, TYPES, UNITS

SCHEMA = 'wild-thumper.sensor-layout'
VERSION = 1


def validate_layout(items):
    if not isinstance(items, list) or len(items) > MAX_SENSORS:
        raise ValueError(f'Expected a list of up to {MAX_SENSORS} sensors.')
    ids = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError('Every sensor must be an object.')
        channel = item.get('id')
        if type(channel) is not int or not 1 <= channel <= 255 or channel in ids:
            raise ValueError('Sensor channels must be unique integers from 1 to 255.')
        ids.add(channel)
        if item.get('type') not in TYPES or item.get('units') not in UNITS[item['type']]:
            raise ValueError(f'S{channel}: unsupported type or units.')
        for key, lo, hi in [('x',.02,.98),('y',.02,.98),('cone_x',.02,.98),('cone_y',.02,.98),('pill_angle',0,355),('cone_angle',0,355),('spread',5,180),('length',15,150)]:
            v = item.get(key)
            if type(v) not in (int,float) or not lo <= v <= hi:
                raise ValueError(f'S{channel}: invalid {key}.')
            if key in ('pill_angle','cone_angle','spread') and v % 5:
                raise ValueError(f'S{channel}: {key} must use 5-degree steps.')
        for key in ('linked','directional'):
            if type(item.get(key)) is not bool:
                raise ValueError(f'S{channel}: invalid {key}.')
        if not isinstance(item.get('name'),str):
            raise ValueError(f'S{channel}: invalid name.')
    return normalize_layout(items)


def load_profile(path):
    path = Path(path)
    if path.stat().st_size > 256 * 1024:
        raise ValueError('Sensor profile exceeds 256 KiB.')
    doc = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(doc,dict) or doc.get('schema') != SCHEMA or doc.get('version') != VERSION:
        raise ValueError('Not a supported Wild Thumper sensor configuration (version 1).')
    return validate_layout(doc.get('sensors'))


def save_profile(path, sensors):
    path = Path(path)
    doc = {'schema': SCHEMA, 'version': VERSION, 'sensors': validate_layout(sensors)}
    temp = path.with_name(path.name + '.tmp')
    temp.write_text(json.dumps(doc, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    temp.replace(path)
