"""Sincronización explícita de datos; ejecutar sin generación concurrente."""
import hashlib
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from urllib.parse import urlsplit
from dataclasses import dataclass
from src.configuracion import DIR_DATA, DIR_CONFIG, ARCHIVO_BIBLIA
from src.catalogo import listar_planes
from src.validador import Biblia, validar_plan, cargar_json
from src.referencias import indice

MAX_BYTES = 5 * 1024 * 1024

@dataclass(frozen=True)
class ResultadoActualizacion:
    version_datos: str
    actualizados: tuple[str, ...]
    sin_cambios: tuple[str, ...]


def descargar(url, timeout):
    with urlopen(url, timeout=timeout) as respuesta:
        if urlsplit(respuesta.geturl()).scheme != 'https':
            raise ValueError('Redirección no HTTPS')
        contenido = respuesta.read(MAX_BYTES + 1)
    if len(contenido) > MAX_BYTES:
        raise ValueError('Archivo remoto demasiado grande')
    return contenido


def sincronizar(directorio=DIR_DATA, config=DIR_CONFIG / 'actualizacion.json', *, obtener=descargar, aplicar=True):
    """Valida el conjunto candidato antes de instalarlo. No borra planes locales."""
    directorio = Path(directorio)
    cfg = cargar_json(config)
    base = cfg['url_base'].rstrip('/') + '/'
    timeout = cfg['timeout_segundos']
    if cfg['version_esquema'] != 1 or urlsplit(base).scheme != 'https' or not urlsplit(base).hostname or type(timeout) is not int or not 1 <= timeout <= 60:
        raise ValueError('Configuración de actualización inválida')
    manifiesto = json.loads(obtener(base + 'manifest.json', timeout))
    version = manifiesto['version_datos']
    if manifiesto['version_esquema'] != 1 or not isinstance(version, str) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Manifiesto incompatible')
    archivos = manifiesto['archivos']
    if not isinstance(archivos, list) or not 1 <= len(archivos) <= 100:
        raise ValueError('Catálogo remoto inválido')
    nombres = set()
    for a in archivos:
        n = a['nombre']
        if not isinstance(n, str) or not (n == ARCHIVO_BIBLIA.name or re.fullmatch(r'plan_[a-z0-9_]+_bisiesto\.json', n)) or n in nombres or a['ruta'] != 'data/' + n or type(a['bytes']) is not int or not 0 < a['bytes'] <= MAX_BYTES or not re.fullmatch(r'[0-9a-f]{64}', a['sha256']):
            raise ValueError('Entrada de manifiesto inválida')
        nombres.add(n)
    if ARCHIVO_BIBLIA.name not in nombres:
        raise ValueError('Falta estructura bíblica remota')
    directorio.mkdir(parents=True, exist_ok=True)
    cambios, iguales = [], []
    with TemporaryDirectory(prefix='.actualizacion-', dir=directorio.parent) as tmp:
        candidato = Path(tmp) / 'data'
        respaldo = Path(tmp) / 'respaldo'
        candidato.mkdir(); respaldo.mkdir()
        for p in directorio.glob('*.json'):
            shutil.copy2(p, candidato / p.name)
        for a in archivos:
            n = a['nombre']; p = candidato / n
            def coincide(b):
                return len(b) == a['bytes'] and hashlib.sha256(b).hexdigest() == a['sha256']
            if p.is_file() and coincide(p.read_bytes()):
                iguales.append(n); continue
            contenido = obtener(base + a['ruta'], timeout)
            if not coincide(contenido):
                raise ValueError(f'Integridad incorrecta: {n}')
            p.write_bytes(contenido); cambios.append(n)
        biblia = Biblia(candidato / ARCHIVO_BIBLIA.name)
        for plan in listar_planes(candidato):
            errores = validar_plan(cargar_json(plan.ruta), biblia)['errores']
            if errores:
                raise ValueError(f'{plan.id}: ' + '; '.join(errores))
        if not aplicar:
            return ResultadoActualizacion(version, tuple(cambios), tuple(iguales))
        instalados = []
        try:
            for n in cambios:
                destino = directorio / n
                if destino.exists():
                    shutil.copy2(destino, respaldo / n)
                (candidato / n).replace(destino)
                instalados.append(n)
        except OSError:
            for n in reversed(instalados):
                anterior = respaldo / n
                if anterior.exists():
                    anterior.replace(directorio / n)
                else:
                    (directorio / n).unlink()
            raise
    if ARCHIVO_BIBLIA.name in cambios:
        indice.cache_clear()
    return ResultadoActualizacion(version, tuple(cambios), tuple(iguales))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Consultar o sincronizar datos')
    parser.add_argument('--aplicar', action='store_true')
    args = parser.parse_args()
    try:
        r = sincronizar(aplicar=args.aplicar)
        print(f'Datos remotos: {r.version_datos}')
        print(f'{"Actualizados" if args.aplicar else "Cambios disponibles"}: {len(r.actualizados)}; sin cambios: {len(r.sin_cambios)}')
        for n in r.actualizados:
            print(n)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise SystemExit(f'Actualización fallida: {e}')
