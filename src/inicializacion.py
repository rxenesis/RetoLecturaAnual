"""Instala recursos incluidos sin reemplazar archivos existentes."""
import sys
from pathlib import Path
from shutil import copyfileobj
from src.configuracion import BASE


def preparar_recursos(base=BASE, origen=None):
    base = Path(base)
    if origen is None:
        origen = getattr(sys, '_MEIPASS', None)
    if origen is not None:
        origen = Path(origen) / 'recursos'
        for carpeta in ('config', 'data', 'assets'):
            fuente = origen / carpeta
            if not fuente.is_dir():
                continue
            for archivo in fuente.rglob('*'):
                if not archivo.is_file() or archivo.name in ('preferencias_gui.json', '.gitkeep'):
                    continue
                destino = base / carpeta / archivo.relative_to(fuente)
                destino.parent.mkdir(parents=True, exist_ok=True)
                try:
                    with destino.open('xb') as salida:
                        try:
                            with archivo.open('rb') as entrada:
                                copyfileobj(entrada, salida)
                        except BaseException:
                            salida.close()
                            destino.unlink(missing_ok=True)
                            raise
                except FileExistsError:
                    pass
    for carpeta in ('config', 'data', 'assets', 'output'):
        (base / carpeta).mkdir(parents=True, exist_ok=True)
