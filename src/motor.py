
"""API interna y coordinación del motor de RetoLecturaAnual."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from src.calendario import cargar_plan, obtener_bloque
from src.catalogo import (
    InfoPlan,
    InfoEstilo,
    listar_planes,
    listar_estilos,
    obtener_plan,
    obtener_estilo,
    cargar_config_estilo,
)
from src.configuracion import (
    ARCHIVO_EXPORTACION,
    obtener_predeterminados,
    resolver_ruta,
)
from src.render import renderizar_calendario
from src.exportar import (
    nombre_calendario,
    exportar_png,
    exportar_webp,
    exportar_pdf,
    exportar_zip,
    cargar_config_exportacion,
)


EXPORTADORES_IMAGEN = {
    "png": exportar_png,
    "webp": exportar_webp,
}

FORMATOS = (*EXPORTADORES_IMAGEN, "pdf")


@dataclass(frozen=True, slots=True)
class SolicitudGeneracion:
    plan: str
    anio: int
    mes: int | None
    anio_lectura: int
    estilo: str
    formatos: tuple[str, ...]
    anual: bool
    zip: bool
    salida: Path


@dataclass(frozen=True, slots=True)
class ResultadoGeneracion:
    solicitud: SolicitudGeneracion
    archivos: tuple[Path, ...]
    paquete_zip: Path | None
    meses_generados: tuple[int, ...]
    duracion_segundos: float


@dataclass(frozen=True, slots=True)
class EventoGeneracion:
    etapa: str
    completados: int
    total: int
    mes: int | None = None
    archivo: Path | None = None


def listar_formatos() -> tuple[str, ...]:
    """Devuelve los formatos de exportación implementados."""
    return FORMATOS


def normalizar_formatos(formatos) -> tuple[str, ...]:
    """Normaliza formatos, expande 'todos' y elimina duplicados."""
    if isinstance(formatos, str):
        formatos = (formatos,)

    formatos = tuple(formatos)

    if not formatos:
        raise ValueError("Debe seleccionarse al menos un formato.")

    for formato in formatos:
        if formato not in (*FORMATOS, "todos"):
            raise ValueError(f"Formato desconocido: {formato}")

    if "todos" in formatos:
        return FORMATOS

    return tuple(dict.fromkeys(formatos))


def _validar_y_resolver(solicitud: SolicitudGeneracion) -> tuple[InfoPlan, InfoEstilo]:
    """Comprueba los parámetros de una solicitud de generación."""

    if not isinstance(solicitud, SolicitudGeneracion):
        raise TypeError("Se requiere una SolicitudGeneracion.")

    if type(solicitud.anio) is not int or not 2 <= solicitud.anio <= 9998:
        raise ValueError("El año calendario debe estar entre 2 y 9998.")

    if type(solicitud.anual) is not bool:
        raise TypeError("'anual' debe ser booleano.")

    if type(solicitud.zip) is not bool:
        raise TypeError("'zip' debe ser booleano.")

    if solicitud.anual:
        if solicitud.mes is not None:
            raise ValueError("La generación anual no admite un mes.")
    elif type(solicitud.mes) is not int or not 1 <= solicitud.mes <= 12:
        raise ValueError("El mes debe estar entre 1 y 12.")

    plan = obtener_plan(solicitud.plan)
    estilo = obtener_estilo(solicitud.estilo)

    if (
        type(solicitud.anio_lectura) is not int
        or not 1 <= solicitud.anio_lectura <= plan.duracion_anios
    ):
        raise ValueError(
            f"Año de lectura inválido: {solicitud.anio_lectura}"
        )

    if (
        not isinstance(solicitud.formatos, tuple)
        or normalizar_formatos(solicitud.formatos) != solicitud.formatos
    ):
        raise ValueError("Los formatos deben estar normalizados.")

    if not isinstance(solicitud.salida, Path):
        raise TypeError("'salida' debe ser una ruta Path.")

    if solicitud.salida.exists() and not solicitud.salida.is_dir():
        raise ValueError("La salida debe ser un directorio.")


    return plan, estilo


def validar_solicitud(solicitud: SolicitudGeneracion) -> None:
    """Valida una solicitud sin modificarla."""
    _validar_y_resolver(solicitud)


def crear_solicitud(
    *,
    plan: str | None = None,
    anio: int | None = None,
    mes: int | None = None,
    anio_lectura: int | None = None,
    estilo: str | None = None,
    formatos: tuple[str, ...] | list[str] | str | None = None,
    anual: bool | None = None,
    zip: bool | None = None,
    salida: str | Path | None = None,
) -> SolicitudGeneracion:
    """Construye una solicitud a partir de parámetros y configuración."""

    if anual is True and mes is not None:
        raise ValueError("La generación anual no admite un mes.")

    if mes is not None and anual is None:
        anual = False

    explicitos = {
        "plan": plan,
        "anio": anio,
        "mes": mes,
        "anio_lectura": anio_lectura,
        "estilo": estilo,
        "formatos": formatos,
        "anual": anual,
        "zip": zip,
    }

    overrides = {
        clave: valor
        for clave, valor in explicitos.items()
        if valor is not None
    }

    if salida is not None:
        overrides["salida"] = resolver_ruta(
            salida,
            base=Path.cwd(),
        )

    valores = obtener_predeterminados(overrides=overrides)

    valores["formatos"] = normalizar_formatos(
        valores["formatos"]
    )

    solicitud = SolicitudGeneracion(**valores)

    validar_solicitud(solicitud)

    return solicitud



def generar(
    solicitud: SolicitudGeneracion,
    *,
    notificar: Callable[[EventoGeneracion], None] | None = None,
) -> ResultadoGeneracion:
    """Genera calendarios sin depender de una interfaz de usuario."""

    inicio = perf_counter()

    info_plan, info_estilo = _validar_y_resolver(solicitud)
    plan = cargar_plan(info_plan.ruta)

    obtener_bloque(plan, solicitud.anio_lectura)

    config = cargar_config_exportacion(ARCHIVO_EXPORTACION)
    config_estilo = cargar_config_estilo(solicitud.estilo, info=info_estilo)

    meses = (
        tuple(range(1, 13))
        if solicitud.anual
        else (solicitud.mes,)
    )

    archivos = []
    paquete_zip = None
    completados = 0
    total = len(meses)

    def emitir(etapa, mes=None, archivo=None):
        if notificar is not None:
            notificar(
                EventoGeneracion(
                    etapa=etapa,
                    completados=completados,
                    total=total,
                    mes=mes,
                    archivo=archivo,
                )
            )

    nombre_paquete = nombre_calendario(
        solicitud.anio,
        None if solicitud.anual else solicitud.mes,
        plan,
        solicitud.anio_lectura,
        solicitud.estilo,
    )

    def paginas():
        nonlocal completados

        for mes in meses:
            emitir("renderizando", mes=mes)

            nombre = nombre_calendario(
                solicitud.anio,
                mes,
                plan,
                solicitud.anio_lectura,
                solicitud.estilo,
            )

            with renderizar_calendario(
                solicitud.anio,
                mes,
                plan,
                solicitud.anio_lectura,
                solicitud.estilo,
                config_estilo=config_estilo,
            ) as imagen:

                for formato in solicitud.formatos:
                    if formato == "pdf":
                        continue

                    exportador = EXPORTADORES_IMAGEN[formato]

                    ruta = exportador(
                        imagen,
                        solicitud.salida / f"{nombre}.{formato}",
                        **config[formato],
                    )

                    archivos.append(ruta)

                    emitir(
                        "archivo_generado",
                        mes=mes,
                        archivo=ruta,
                    )

                yield imagen

            completados += 1
            emitir("mes_completado", mes=mes)

    emitir("inicio")

    with_paginas = paginas()

    try:
        if "pdf" in solicitud.formatos:
            ruta = exportar_pdf(
                with_paginas,
                solicitud.salida / f"{nombre_paquete}.pdf",
                **config["pdf"],
            )

            archivos.append(ruta)
            emitir("archivo_generado", archivo=ruta)

        else:
            for _ in with_paginas:
                pass

    finally:
        with_paginas.close()

    if solicitud.zip:
        emitir("empaquetando")

        paquete_zip = exportar_zip(
            archivos,
            solicitud.salida / f"{nombre_paquete}.zip",
        )

        emitir("paquete_generado", archivo=paquete_zip)

    emitir("finalizado")

    return ResultadoGeneracion(
        solicitud=solicitud,
        archivos=tuple(archivos),
        paquete_zip=paquete_zip,
        meses_generados=meses,
        duracion_segundos=perf_counter() - inicio,
    )
