"""V2.4.2: exportación configurable de imágenes."""
from pathlib import Path
from PIL import Image
from src.constantes import MESES
from src.configuracion import (
    ARCHIVO_EXPORTACION,
    cargar_json,
)


def nombre_calendario(
    anio,
    mes,
    plan,
    anio_lectura=1,
    estilo="azul",
):
    """Construye nombres de archivos mensuales o anuales."""

    sufijo = (
        f"-bloque-{anio_lectura}"
        if plan["duracion_anios"] > 1
        else ""
    )

    periodo = (
        "anual"
        if mes is None
        else f"{mes:02d}-{MESES[mes-1].lower()}"
    )

    return f'{anio}-{periodo}-{plan["id"]}{sufijo}-{estilo}'


def exportar_png(imagen: Image.Image, ruta, dpi=232, optimize=False):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    imagen.save(ruta, format='PNG', dpi=(dpi, dpi), optimize=optimize)
    return ruta



def cargar_config_exportacion(ruta=ARCHIVO_EXPORTACION):
    """Carga y valida la configuración de exportación."""

    cfg = cargar_json(ruta)

    png, webp = cfg["png"], cfg["webp"]

    for valor, minimo, maximo, nombre in (
        (png["dpi"], 1, 2400, "dpi"),
        (webp["quality"], 0, 100, "quality"),
        (webp["method"], 0, 6, "method"),
    ):
        if type(valor) is not int or not minimo <= valor <= maximo:
            raise ValueError(f"Valor inválido: {nombre}")

    if (
        type(png["optimize"]) is not bool
        or type(webp["lossless"]) is not bool
    ):
        raise ValueError("optimize y lossless deben ser booleanos")

    pdf = cfg["pdf"]

    if (
        pdf["papel"] not in ("A4", "Carta")
        or type(pdf["margen_mm"]) not in (int, float)
        or not 0 <= pdf["margen_mm"] <= 50
    ):
        raise ValueError("Configuración PDF inválida")

    return cfg



def exportar_webp(imagen: Image.Image, ruta, quality=90, lossless=False, method=2):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    imagen.save(ruta, format='WEBP', quality=quality, lossless=lossless, method=method)
    return ruta


def exportar_pdf(imagenes, ruta, papel='A4', margen_mm=0):
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4, letter, landscape
    from reportlab.lib.utils import ImageReader
    from reportlab.lib.units import mm
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ancho, alto = landscape(A4 if papel == 'A4' else letter)
    margen = margen_mm * mm
    pdf = canvas.Canvas(str(ruta), pagesize=(ancho, alto))
    for imagen in imagenes:
        escala = min((ancho-2*margen)/imagen.width, (alto-2*margen)/imagen.height)
        w, h = imagen.width*escala, imagen.height*escala
        pdf.drawImage(ImageReader(imagen), (ancho-w)/2, (alto-h)/2, w, h)
        pdf.showPage()
    pdf.save()
    return ruta


def exportar_zip(archivos, ruta):
    """Empaqueta exclusivamente las rutas recibidas, agrupadas por formato."""
    from zipfile import ZipFile, ZIP_DEFLATED
    from tempfile import NamedTemporaryFile
    ruta = Path(ruta)
    archivos = list(dict.fromkeys(Path(a) for a in archivos))
    if not archivos:
        raise ValueError('No hay archivos para empaquetar.')

    nombres = set()

    for archivo in archivos:
        nombre = f'{archivo.suffix[1:].lower()}/{archivo.name}'

        if nombre in nombres:
            raise ValueError(
                f'Nombre interno duplicado: {nombre}'
            )

        nombres.add(nombre)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=ruta.parent, suffix='.tmp', delete=False) as tmp:
        temporal = Path(tmp.name)
    try:
        with ZipFile(temporal, 'w', compression=ZIP_DEFLATED) as paquete:
            for archivo in archivos:
                paquete.write(archivo, arcname=f'{archivo.suffix[1:].lower()}/{archivo.name}')
        # RLA-ZIP-002: reintentos ante bloqueos de Windows.
        from time import sleep

        esperas = (0.1, 0.2, 0.4, 0.8, 1.6, 3.2)

        for intento in range(len(esperas) + 1):
            try:
                temporal.replace(ruta)
                break

            except PermissionError as error:
                recuperable = (
                    getattr(error, "winerror", None)
                    in (5, 32, 33)
                )

                if not recuperable or intento == len(esperas):
                    raise

                sleep(esperas[intento])
    finally:
        temporal.unlink(missing_ok=True)
    return ruta
