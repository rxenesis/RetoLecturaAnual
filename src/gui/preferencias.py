"""Preferencias locales de la interfaz, independientes de la CLI."""
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from src.configuracion import DIR_CONFIG

ARCHIVO = DIR_CONFIG / 'preferencias_gui.json'


def cargar(ruta=ARCHIVO):
    try:
        datos = json.loads(Path(ruta).read_text(encoding='utf-8'))
        if isinstance(datos, dict) and datos.get('version_esquema') == 1:
            return datos
    except (OSError, ValueError):
        pass
    return {}


def guardar(datos, ruta=ARCHIVO):
    ruta = Path(ruta)
    temporal = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=ruta.parent,
                                delete=False) as archivo:
            temporal = Path(archivo.name)
            json.dump(dict(datos, version_esquema=1), archivo, ensure_ascii=False, indent=2)
        temporal.replace(ruta)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)


def geometria_segura(valor, ancho, alto):
    if not isinstance(valor, str):
        return None
    m = re.fullmatch(r'(\d+)x(\d+)\+(\d+)\+(\d+)', valor)
    if m:
        w, h, x, y = map(int, m.groups())
        if 960 <= w <= ancho and 650 <= h <= alto and x+w <= ancho and y+h <= alto:
            return valor
    return None
