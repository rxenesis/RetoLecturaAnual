"""Motor de calendarios V2: esquema 1 y bloques de lectura."""
import calendar
from src.configuracion import cargar_json, VERSION_ESQUEMA
import re


def normalizar_texto(texto):
    return re.sub(r'\s+', ' ', texto).strip() if texto is not None else ''


def cargar_plan(ruta):
    plan = cargar_json(ruta)
    if plan.get('version_esquema') != VERSION_ESQUEMA:
        raise ValueError('Se requiere el esquema JSON 1 homogeneizado.')
    bloques = plan['anios']
    if set(bloques) != {str(i) for i in range(1, plan['duracion_anios'] + 1)}:
        raise ValueError('Bloques anuales inconsistentes.')
    for bloque in bloques.values():
        for campo in ('lecturas', 'bisiesto'):
            bloque[campo] = {k: normalizar_texto(v) for k, v in bloque.get(campo, {}).items()}
    return plan


def obtener_bloque(plan, anio_lectura=1):
    try:
        return plan['anios'][str(anio_lectura)]
    except KeyError:
        raise ValueError(f'Año de lectura inválido: {anio_lectura}') from None


def obtener_lectura(fecha, plan, anio_lectura=1):
    bloque = obtener_bloque(plan, anio_lectura)
    clave = fecha.strftime('%m-%d')
    if calendar.isleap(fecha.year) and clave in bloque['bisiesto']:
        return bloque['bisiesto'][clave]
    return bloque['lecturas'].get(clave, '')


def obtener_semanas(anio, mes):
    return calendar.Calendar(firstweekday=calendar.SUNDAY).monthdatescalendar(anio, mes)
