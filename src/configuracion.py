"""Configuración centralizada de RetoLecturaAnual."""
import sys
import json
import ctypes
from uuid import UUID
from datetime import date
from pathlib import Path
from typing import Any

from src.metadata import VERSION

BASE = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parents[1]
)

DIR_ASSETS = BASE / "assets"
DIR_CONFIG = BASE / "config"
DIR_DATA = BASE / "data"
DIR_ESTILOS = DIR_CONFIG / "estilos"
DIR_OUTPUT = BASE / "output"

ARCHIVO_GENERAL = DIR_CONFIG / "general.json"
ARCHIVO_ESTILO = DIR_CONFIG / "estilo.json"
ARCHIVO_EXPORTACION = DIR_CONFIG / "exportacion.json"
ARCHIVO_BIBLIA = DIR_DATA / "estructura_biblica_rvr1960.json"

VERSION_ESQUEMA = 1


def cargar_json(ruta: str | Path) -> dict[str, Any]:
    """Carga un archivo JSON cuyo elemento raíz es un objeto."""
    ruta = Path(ruta)

    with ruta.open("r", encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)

    if not isinstance(datos, dict):
        raise ValueError(
            f"El archivo debe contener un objeto JSON: {ruta}"
        )

    return datos


def cargar_config_general(
    ruta: str | Path = ARCHIVO_GENERAL,
) -> dict[str, Any]:
    """Carga y comprueba la estructura de la configuración general."""
    config = cargar_json(ruta)

    if config.get("version_esquema") != VERSION_ESQUEMA:
        raise ValueError(
            "Versión de esquema de configuración no compatible."
        )

    predeterminados = config.get("predeterminados")

    if not isinstance(predeterminados, dict):
        raise ValueError(
            "La configuración debe contener 'predeterminados'."
        )

    requeridos = {
        "plan",
        "anio",
        "mes",
        "anio_lectura",
        "estilo",
        "formatos",
        "anual",
        "zip",
        "salida",
    }

    faltantes = requeridos - predeterminados.keys()

    if faltantes:
        raise ValueError(
            "Parámetros de configuración faltantes: "
            + ", ".join(sorted(faltantes))
        )

    desconocidos = predeterminados.keys() - requeridos
    if desconocidos:
        raise ValueError(
            "Parámetros de configuración desconocidos: "
            + ", ".join(sorted(desconocidos))
        )

    return config


def resolver_ruta(
    ruta: str | Path,
    *,
    base: Path = BASE,
) -> Path:
    """Resuelve una ruta absoluta o relativa a una base."""
    ruta = Path(ruta).expanduser()

    if not ruta.is_absolute():
        ruta = base / ruta

    return ruta.resolve()



def obtener_directorio_descargas() -> Path:
    """Consulta Descargas en Windows; usa ~/Downloads como alternativa."""
    if sys.platform == "win32":
        # FOLDERID_Downloads, representado como GUID de Windows.
        guid = (ctypes.c_ubyte * 16).from_buffer_copy(
            UUID("374DE290-123F-4565-9164-39C4925E467B").bytes_le
        )
        resultado = ctypes.c_void_p()
        try:
            consultar = ctypes.windll.shell32.SHGetKnownFolderPath
            liberar = ctypes.windll.ole32.CoTaskMemFree
            consultar.argtypes = [ctypes.c_void_p, ctypes.c_uint32,
                                   ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
            consultar.restype = ctypes.c_long
            liberar.argtypes = [ctypes.c_void_p]
            liberar.restype = None
            try:
                if consultar(ctypes.byref(guid), 0x4000, None,
                             ctypes.byref(resultado)) == 0 and resultado.value:
                    return Path(ctypes.wstring_at(resultado.value))
            finally:
                if resultado.value:
                    liberar(resultado)
        except (OSError, AttributeError):
            pass
    return Path.home() / "Downloads"


def obtener_predeterminados(
    ruta: str | Path = ARCHIVO_GENERAL,
    *,
    fecha: date | None = None,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Combina la configuración y resuelve los valores predeterminados."""

    config = cargar_config_general(ruta)
    valores = dict(config["predeterminados"])

    if overrides:
        desconocidos = overrides.keys() - valores.keys()

        if desconocidos:
            raise ValueError(
                "Parámetros desconocidos: "
                + ", ".join(sorted(desconocidos))
            )

        valores.update(overrides)

    fecha = fecha if fecha is not None else date.today()

    for clave in ("anual", "zip"):
        if type(valores[clave]) is not bool:
            raise TypeError(f"'{clave}' debe ser booleano.")

    if valores["anio"] is None:
        valores["anio"] = fecha.year

    if valores["anual"]:
        valores["mes"] = None

    elif valores["mes"] is None:
        valores["mes"] = fecha.month

    formatos = valores["formatos"]

    if isinstance(formatos, str):
        formatos = (formatos,)

    if not isinstance(formatos, (list, tuple)):
        raise TypeError("'formatos' debe ser una lista o tupla.")

    if not formatos or not all(
        isinstance(formato, str) for formato in formatos
    ):
        raise ValueError("Configuración de formatos inválida.")

    valores["formatos"] = tuple(formatos)
    valores["salida"] = resolver_ruta(
        obtener_directorio_descargas()
        if valores["salida"] is None else valores["salida"]
    )

    return valores

