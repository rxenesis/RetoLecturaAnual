from itertools import groupby
from functools import lru_cache

from src.validador import Biblia
from src.configuracion import ARCHIVO_BIBLIA


@lru_cache(maxsize=1)
def indice():
    return Biblia(ARCHIVO_BIBLIA)

def referencias(lectura, repetir_libro=True):
    b = indice(); original = b.expandir(lectura); partes=[]
    for libro, grupo in groupby(original, key=lambda v:v[0]):
        tokens=[]
        for cap, vs in groupby(grupo,key=lambda v:v[1]):
            nums=[v[2] for v in vs]
            for _, run in groupby(enumerate(nums), key=lambda p:p[1]-p[0]):
                r=[v for _,v in run]; a,z=r[0],r[-1]
                if a==1 and z==b.libros[libro][cap-1]:
                    if tokens and tokens[-1][2] and tokens[-1][1]==cap-1:
                        tokens[-1]=(tokens[-1][0],cap,True)
                    else: tokens.append((cap,cap,True))
                else: tokens.append((f'{cap}:{a}'+(f'-{z}' if a!=z else ''),cap,False))
        textos=[str(a)+(f'-{z}' if full and a!=z else '') for a,z,full in tokens]
        partes.extend((libro,t) for t in textos)
    canon='; '.join(f'{l} {t}' for l,t in partes)
    if b.expandir(canon)!=original: raise ValueError('La compactación alteró la lectura')
    return canon

def visual(lectura):
    canon=referencias(lectura); out=[]; anterior=None
    for p in canon.split('; '):
        if not p: continue
        libro, token=p.rsplit(' ',1)
        if libro==anterior: out[-1]+='; '+token
        else: out.append(p)
        anterior=libro
    return out
