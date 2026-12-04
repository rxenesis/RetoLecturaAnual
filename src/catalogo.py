
"""Catálogo dinámico de planes de lectura y estilos gráficos."""

import re
from dataclasses import dataclass
from pathlib import Path

from src.calendario import cargar_plan
from src.configuracion import (
    DIR_DATA,
    DIR_ESTILOS,
    ARCHIVO_ESTILO,
    cargar_json,
)


@dataclass(frozen=True, slots=True)
class InfoPlan:
    id: str
    nombre: str
    duracion_anios: int
    modalidad: str
    ruta: Path


@dataclass(frozen=True, slots=True)
class InfoEstilo:
    id: str
    ruta: Path
    es_base: bool


ID_ESTILO_BASE = "azul"

# Orden de presentación compatible con V2.5.6.
ORDEN_PLANES = (
    "tradicional",
    "cronologico",
    "tematico",
    "seis_meses",
    "tradicional_2_anios",
)

ORDEN_ESTILOS = (
    "azul",
    "olivo",
    "pergamino",
    "minimalista",
    "impresion",
)


def validar_identificador(valor: str) -> None:
    """Comprueba que un identificador sea válido."""
    if not isinstance(valor, str) or not re.fullmatch(
        r"[a-z][a-z0-9_]*", valor
    ):
        raise ValueError(f"Identificador inválido: {valor!r}")


def ordenar_catalogo(elementos: dict, preferidos: tuple) -> tuple:
    """Conserva el orden histórico y añade nuevos elementos al final."""
    ids = [clave for clave in preferidos if clave in elementos]
    ids.extend(sorted(set(elementos) - set(ids)))

    return tuple(elementos[clave] for clave in ids)


def listar_planes(
    directorio: Path = DIR_DATA,
) -> tuple[InfoPlan, ...]:
    """Descubre los planes de lectura disponibles."""
    directorio = Path(directorio)

    if not directorio.is_dir():
        raise FileNotFoundError(directorio)

    planes = {}

    for ruta in sorted(directorio.glob("plan_*_bisiesto.json")):
        plan = cargar_plan(ruta)

        identificador = plan["id"]
        validar_identificador(identificador)

        if identificador in planes:
            raise ValueError(
                f"Identificador de plan duplicado: {identificador}"
            )

        nombre = plan["nombre"]
        duracion = plan["duracion_anios"]
        modalidad = plan["modalidad"]

        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError(f"Nombre de plan inválido: {ruta}")

        if type(duracion) is not int or duracion < 1:
            raise ValueError(f"Duración de plan inválida: {ruta}")

        if not isinstance(modalidad, str) or not modalidad.strip():
            raise ValueError(f"Modalidad de plan inválida: {ruta}")

        planes[identificador] = InfoPlan(
            id=identificador,
            nombre=nombre,
            duracion_anios=duracion,
            modalidad=modalidad,
            ruta=ruta.resolve(),
        )

    if not planes:
        raise ValueError(
            f"No se encontraron planes en: {directorio}"
        )

    return ordenar_catalogo(planes, ORDEN_PLANES)


def listar_estilos(
    directorio: Path = DIR_ESTILOS,
    *,
    archivo_base: Path = ARCHIVO_ESTILO,
) -> tuple[InfoEstilo, ...]:
    """Descubre el estilo base y sus variantes."""
    directorio = Path(directorio)
    archivo_base = Path(archivo_base)

    cargar_json(archivo_base)

    if not directorio.is_dir():
        raise FileNotFoundError(directorio)

    estilos = {
        ID_ESTILO_BASE: InfoEstilo(
            id=ID_ESTILO_BASE,
            ruta=archivo_base.resolve(),
            es_base=True,
        )
    }

    for ruta in sorted(directorio.glob("*.json")):
        identificador = ruta.stem
        validar_identificador(identificador)

        if identificador in estilos:
            raise ValueError(
                f"Identificador de estilo duplicado: {identificador}"
            )

        cargar_json(ruta)

        estilos[identificador] = InfoEstilo(
            id=identificador,
            ruta=ruta.resolve(),
            es_base=False,
        )

    return ordenar_catalogo(estilos, ORDEN_ESTILOS)


def obtener_plan(identificador: str) -> InfoPlan:
    """Obtiene los metadatos de un plan por su identificador."""
    for plan in listar_planes():
        if plan.id == identificador:
            return plan

    raise ValueError(f"Plan desconocido: {identificador}")


def obtener_estilo(identificador: str) -> InfoEstilo:
    """Obtiene los metadatos de un estilo por su identificador."""
    for estilo in listar_estilos():
        if estilo.id == identificador:
            return estilo

    raise ValueError(f"Estilo desconocido: {identificador}")

def cargar_config_estilo(
    identificador: str = ID_ESTILO_BASE,
    *,
    info: InfoEstilo | None = None,
) -> dict:
    """Carga el estilo base y aplica la variante seleccionada."""

    if info is None:
        info = obtener_estilo(identificador)
    elif info.id != identificador:
        raise ValueError("El estilo no coincide con sus metadatos.")
    cfg = cargar_json(info.ruta if info.es_base else ARCHIVO_ESTILO)

    if info.es_base:
        return cfg

    override = cargar_json(info.ruta)

    for clave, valor in override.items():
        if isinstance(valor, dict) and isinstance(cfg.get(clave), dict):
            cfg[clave].update(valor)
        else:
            cfg[clave] = valor

    return cfg