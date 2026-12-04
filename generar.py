"""Interfaz de línea de comandos de RetoLecturaAnual."""

import argparse
from pathlib import Path

from src.configuracion import VERSION
from src.motor import (
    EventoGeneracion,
    listar_planes,
    listar_estilos,
    listar_formatos,
    crear_solicitud,
    generar,
)


def crear_parser() -> argparse.ArgumentParser:
    """Construye la interfaz de línea de comandos."""

    formatos = listar_formatos()

    parser = argparse.ArgumentParser(
        description="Genera calendarios de lectura bíblica.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos:\n"
            "  python generar.py --plan tematico --anio 2027 --mes 1\n"
            "  python generar.py --anio 2027 --todo --formato todos --zip\n"
            "  python generar.py --plan tradicional_2_anios --anio-lectura 2\n"
            '  python generar.py --salida "Mis calendarios" --formato pdf'
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RetoLecturaAnual {VERSION}",
    )

    consultas = parser.add_mutually_exclusive_group()

    consultas.add_argument(
        "--listar-planes",
        action="store_true",
        help="Muestra los planes disponibles y termina.",
    )

    consultas.add_argument(
        "--listar-estilos",
        action="store_true",
        help="Muestra los estilos disponibles y termina.",
    )

    parser.add_argument(
        "--plan",
        help="Plan de lectura. Consulta --listar-planes.",
    )

    parser.add_argument(
        "--anio",
        type=int,
        help="Año calendario.",
    )

    periodo = parser.add_mutually_exclusive_group()

    periodo.add_argument(
        "--mes",
        type=int,
        choices=range(1, 13),
        help="Mes del 1 al 12.",
    )

    periodo.add_argument(
        "--todo",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Activa o desactiva la generación anual.",
    )


    parser.add_argument(
        "--anio-lectura",
        type=int,
        help="Bloque del plan de lectura.",
    )

    parser.add_argument(
        "--estilo",
        help="Estilo gráfico. Consulta --listar-estilos.",
    )

    parser.add_argument(
        "--formato",
        nargs="+",
        choices=(*formatos, "todos"),
        help="Formatos de salida.",
    )

    parser.add_argument(
        "--zip",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Activa o desactiva el empaquetado ZIP.",
    )

    parser.add_argument(
        "--salida",
        type=Path,
        help="Directorio de salida.",
    )

    return parser



def mostrar_evento(evento: EventoGeneracion) -> None:
    """Presenta los eventos del motor en la consola."""

    if evento.etapa == "archivo_generado":
        print(f"Calendario generado: {evento.archivo}")

    elif evento.etapa == "paquete_generado":
        print(f"Paquete generado: {evento.archivo}")


def main():
    """Punto de entrada de la interfaz de consola."""

    try:
        parser = crear_parser()

    except (OSError, ValueError, KeyError, TypeError) as exc:
        argparse.ArgumentParser().error(str(exc))

    args = parser.parse_args()

    try:
        if args.listar_planes:
            for plan in listar_planes():
                print(f"{plan.id}: {plan.nombre}")
            return

        if args.listar_estilos:
            for estilo in listar_estilos():
                print(estilo.id)
            return

        solicitud = crear_solicitud(
            plan=args.plan,
            anio=args.anio,
            mes=args.mes,
            anio_lectura=args.anio_lectura,
            estilo=args.estilo,
            formatos=args.formato,
            anual=args.todo,
            zip=args.zip,
            salida=args.salida,
        )

        generar(
            solicitud,
            notificar=mostrar_evento,
        )

    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

