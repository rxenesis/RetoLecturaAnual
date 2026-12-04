"""Valida planes del esquema 1 sin modificar sus archivos. Python 3.10+."""
import argparse
import calendar
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from src.configuracion import DIR_DATA, ARCHIVO_BIBLIA


def cargar_json(ruta):
    def sin_duplicados(pares):
        d = {}
        for k, v in pares:
            if k in d:
                raise ValueError(f'Clave JSON duplicada: {k}')
            d[k] = v
        return d
    return json.loads(Path(ruta).read_text(encoding='utf-8-sig'), object_pairs_hook=sin_duplicados)


class Biblia:
    def __init__(self, ruta):
        datos = cargar_json(ruta)
        self.libros = datos['libros']
        self.version = datos['version']
        if len(self.libros) != 66 or any(not isinstance(c, list) or not c or any(type(n) is not int or n < 1 for n in c) for c in self.libros.values()):
            raise ValueError('Índice bíblico inválido')
        self.orden = [(l, c, v) for l, caps in self.libros.items() for c, n in enumerate(caps, 1) for v in range(1, n+1)]
        if sum(map(len, self.libros.values())) != 1189 or len(self.orden) != 31104:
            raise ValueError('Totales inesperados en el índice bíblico')
        self.pos = {v:i for i,v in enumerate(self.orden)}
        self.patron = re.compile(r'(' + '|'.join(re.escape(l) for l in sorted(self.libros,key=len,reverse=True)) + r') (\d+)(?::(\d+))?(?:-(\d+)(?::(\d+))?)?')

    def expandir(self, texto):
        if not isinstance(texto, str):
            raise ValueError('Lectura no textual')
        resultado = []
        if not texto.strip():
            return resultado
        for parte in texto.split(';'):
            m = self.patron.fullmatch(parte.strip())
            if not m:
                raise ValueError(f'Referencia no reconocida: {parte}')
            libro, c, v, fin, vf = m.groups()
            c = int(c)
            if v is None:
                if vf is not None:
                    raise ValueError(f'Rango ambiguo: {parte}')
                cf, vi = int(fin or c), 1
                if not 1 <= cf <= len(self.libros[libro]):
                    raise ValueError(f'Capítulo inexistente: {parte}')
                ve = self.libros[libro][cf-1]
            else:
                vi = int(v)
                cf, ve = (int(fin), int(vf)) if vf else (c, int(fin or v))
            a, b = (libro,c,vi), (libro,cf,ve)
            if a not in self.pos or b not in self.pos or self.pos[a] > self.pos[b]:
                raise ValueError(f'Rango inválido: {parte}')
            resultado.extend(self.orden[self.pos[a]:self.pos[b]+1])
        return resultado


def fechas(anio):
    inicio = date(anio,1,1)
    return [(inicio+timedelta(days=i)).strftime('%m-%d') for i in range(365+calendar.isleap(anio))]


def validar_plan(plan, biblia):
    errores = []
    estadisticas = []
    secuencia = []
    for campo, tipo in {'version_esquema':int,'id':str,'nombre':str,'version_biblica':str,'modalidad':str,'duracion_anios':int,'jornadas':int,'anios':dict}.items():
        if type(plan.get(campo)) is not tipo:
            errores.append(f'Campo inválido: {campo}')
    if errores:
        return {'errores':errores}
    if plan['version_esquema'] != 1 or plan['version_biblica'] != biblia.version:
        errores.append('Versión de esquema o Biblia incompatible')
    if plan['modalidad'] not in ('tradicional','cronologico','tematico'):
        errores.append('Modalidad desconocida')
    n = plan['duracion_anios']
    if n < 1 or set(plan['anios']) != {str(i) for i in range(1,n+1)}:
        return {'errores':errores+['Bloques anuales incorrectos']}
    cargas = []
    for i in range(1,n+1):
        bloque = plan['anios'][str(i)]
        if not isinstance(bloque,dict) or any(not isinstance(bloque.get(k),dict) for k in ('lecturas','bisiesto')):
            errores.append(f'Año {i}: bloque inválido'); continue
        lect, bis = bloque['lecturas'], bloque['bisiesto']
        normal = fechas(2027)
        if set(lect)-set(normal):
            errores.append(f'Año {i}: fechas ordinarias inválidas {sorted(set(lect)-set(normal))}')
        if set(bis) != {'02-28','02-29'}:
            errores.append(f'Año {i}: excepciones bisiestas incorrectas')
        def expandir(texto, f):
            try:
                return biblia.expandir(texto)
            except ValueError as e:
                errores.append(f'Año {i}, {f}: {e}'); return []
        dias = {f:expandir(lect.get(f,''),f) for f in normal}
        especiales = {f:expandir(bis.get(f,''),f+' bisiesto') for f in ('02-28','02-29')}
        if dias['02-28'] != especiales['02-28']+especiales['02-29']:
            errores.append(f'Año {i}: división bisiesta no equivalente en contenido y orden')
        carga = [len(v) for v in dias.values() if v]
        cargas.extend(carga)
        estadisticas.append({'anio':i,'jornadas_normales':len(carga),'jornadas_bisiestas':len(carga)-bool(dias['02-28'])+sum(bool(v) for v in especiales.values()),'versiculos':sum(carga)})
        for v in dias.values(): secuencia.extend(v)
    if len(cargas) != plan['jornadas']:
        errores.append(f'Jornadas declaradas {plan["jornadas"]}, reales {len(cargas)}')
    conteo = Counter(secuencia)
    omitidos = [v for v in biblia.orden if v not in conteo]
    repetidos = [(v,k) for v,k in conteo.items() if k>1]
    if omitidos: errores.append(f'{len(omitidos)} versículos omitidos')
    if repetidos: errores.append(f'{sum(k-1 for v,k in repetidos)} apariciones duplicadas')
    if plan['modalidad']=='tradicional' and secuencia != biblia.orden:
        errores.append('Secuencia distinta del orden canónico completo')
    return {'errores':errores,'versiculos_unicos':len(conteo),'versiculos_totales':len(secuencia),'omitidos':omitidos,'repetidos':repetidos,'anios':estadisticas,'carga':{'min':min(cargas,default=0),'max':max(cargas,default=0),'promedio':round(sum(cargas)/len(cargas),2) if cargas else 0}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, default=DIR_DATA)
    p.add_argument('--biblia',type=Path)
    p.add_argument('--plan',type=Path,action='append')
    p.add_argument('--reporte',type=Path)
    args = p.parse_args()
    try:
        biblia = Biblia(args.biblia or args.data / ARCHIVO_BIBLIA.name)
    except (OSError,ValueError,KeyError,TypeError) as e:
        print(f'ERROR índice bíblico: {e}'); return 1
    rutas = args.plan or sorted(args.data.glob('plan_*.json'))
    if not rutas:
        print('No se encontraron planes'); return 1
    reporte = {}
    for ruta in rutas:
        try:
            r = validar_plan(cargar_json(ruta),biblia)
        except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:
            r = {'errores':[str(e)]}
        reporte[str(ruta)] = r
        print(f'{"ERROR" if r["errores"] else "OK"} | {ruta.name} | {r.get("versiculos_unicos",0)} versículos únicos')
        for e in r['errores']: print('  -',e)
        if 'carga' in r: print('  Carga:',r['carga'])
    if args.reporte:
        args.reporte.write_text(json.dumps(reporte,ensure_ascii=False,indent=2),encoding='utf-8')
    return int(any(r['errores'] for r in reporte.values()))


if __name__ == '__main__':
    raise SystemExit(main())
