"""Render V2.3: Pillow y configuración visual externa."""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor
from src.referencias import visual
from src.calendario import obtener_lectura, obtener_semanas
from src.catalogo import cargar_config_estilo
from src.configuracion import BASE
from src.constantes import MESES, DIAS

@lru_cache(maxsize=256)
def fuente(ruta, negrita, tam):
    if ruta:
        return ImageFont.truetype(str(BASE / ruta), tam)
    for nombre in (['arialbd.ttf', 'DejaVuSans-Bold.ttf'] if negrita else ['arial.ttf', 'DejaVuSans.ttf']):
        try:
            return ImageFont.truetype(nombre, tam)
        except OSError:
            pass
    raise OSError('Configura una fuente TrueType en config/estilo.json')

def renderizar_calendario(
    anio,
    mes,
    plan,
    anio_lectura=1,
    estilo="azul",
    *,
    config_estilo=None,
) -> Image.Image:
    cfg = (
        cargar_config_estilo(estilo)
        if config_estilo is None
        else config_estilo
    )

    w,h = cfg['ancho'],cfg['alto']; c=cfg['colores']; s=min(w/1920,h/1357)
    if s < .5: raise ValueError('Resolución demasiado pequeña')
    def px(n): return round(n*s)
    def f(n,b=False): return fuente(cfg['fuentes']['negrita' if b else 'regular'],b,max(1,px(n)))
    im=Image.new('RGB',(w,h),c['fondo']); d=ImageDraw.Draw(im)
    ec=cfg['encabezado']; tip=cfg['tipografia']; check=cfg['seguimiento']; acento=c.get('acento',c['encabezado']); m=px(cfg['margen']); header=px(ec['alto']); top=header+px(28); dh=px(68); bottom=h-px(78)
    if not (px(190)<=header<h-px(750)) or m<px(10): raise ValueError('Geometría del encabezado inválida')
    d.rectangle((0,0,w,header),fill=c['encabezado'])
    if ec['fondo']:
        with Image.open(BASE / ec['fondo']) as src:
            bg=ImageOps.fit(src.convert('RGB'),(w,header))
        bg=Image.blend(bg,Image.new('RGB',bg.size,c['encabezado']),float(ec['opacidad']))
        im.paste(bg,(0,0))
    subt=plan['nombre']+(f' (Año {anio_lectura})' if plan['duracion_anios']>1 else '')
    textos=[(cfg['titulo'],ec['tamano_titulo'],False),(f'{MESES[mes-1].upper()} {anio}',ec['tamano_mes'],True),(subt,ec['tamano_subtitulo'],False)]
    if ec['congregacion']: textos.append((ec['congregacion'],ec['tamano_congregacion'],False))
    limite=w-2*m-(px(ec['logo_ancho']+30) if ec['mostrar_logo'] else 0)
    for factor in range(100,19,-2):
        bloques=[]
        for t,n,bold in textos:
            ft=f(max(8,round(n*factor/100)),bold); bb=d.textbbox((0,0),t,font=ft); bloques.append((t,ft,bb))
        total=sum(bb[3]-bb[1] for _,_,bb in bloques)+px(ec['separacion'])*(len(bloques)-1)
        if total<=header-2*px(ec['margen_vertical']) and all(bb[2]-bb[0]<=limite for _,_,bb in bloques): break
    else: raise ValueError('Texto del encabezado demasiado extenso')
    yy=(header-total)/2
    for t,ft,bb in bloques:
        d.text((m-bb[0],yy-bb[1]),t,font=ft,fill=c['blanco']); yy+=bb[3]-bb[1]+px(ec['separacion'])
    if ec['mostrar_logo'] and cfg['logo']:
        with Image.open(BASE / cfg['logo']) as src:
            logo=src.convert('RGBA'); logo.thumbnail((px(ec['logo_ancho']),px(ec['logo_alto']))); im.paste(logo,(w-m-logo.width,(header-logo.height)//2+px(ec['logo_desplazamiento_y'])),logo)
    elif ec['mostrar_logo']:
        esc=min(ec['logo_ancho']/200,ec['logo_alto']/130); x=w-m-px(200*esc); y=(header-px(140*esc))//2+px(ec['logo_desplazamiento_y'])
        def line(points): d.line([(x+px(a*esc),y+px(b*esc)) for a,b in points],fill=c['blanco'],width=px(4),joint='curve')
        line([(0,15),(30,5),(65,5),(100,20),(135,5),(170,5),(200,15),(200,125),(170,115),(135,115),(100,135),(65,115),(30,115),(0,125),(0,15)])
        line([(100,20),(100,135)])
        for k in (35,57):
            line([(18,k),(43,k-5),(68,k-3),(83,k+5)]); line([(117,k+5),(132,k-3),(157,k-5),(182,k)])
    semanas=obtener_semanas(anio,mes)
    xs=[round(m+i*(w-2*m)/7) for i in range(8)]
    ys=[round(top+dh+i*(bottom-top-dh)/len(semanas)) for i in range(len(semanas)+1)]
    for j,dia in enumerate(DIAS):
        d.rectangle((xs[j],top,xs[j+1],top+dh),fill=c['dias_semana'],outline=c['lineas'],width=px(2))
        d.text(((xs[j]+xs[j+1])/2,top+dh/2),dia.upper(),font=f(tip['dia_semana'],True),fill=acento,anchor='mm')
    for i,semana in enumerate(semanas):
        for j,fecha in enumerate(semana):
            x0,x1=xs[j:j+2]; y0,y1=ys[i:i+2]; actual=fecha.month==mes
            d.rectangle((x0,y0,x1,y1),fill=c['fondo'] if actual else c['fuera_mes'],outline=c['lineas'],width=px(2))
            d.text((x0+px(15),y0+px(9)),str(fecha.day),font=f(tip['fecha'],True),fill=acento if actual else c['inactivo'])
            if not actual: continue
            lectura=obtener_lectura(fecha,plan,anio_lectura)
            if not lectura: continue
            if cfg['casilla']:
                cx=x1-px(check['margen_derecho']); cy=y0+px(check['margen_superior']); z=px(check['tamano'])
                d.rounded_rectangle((cx-z,cy,cx,cy+z),radius=px(check['radio']),outline=check['color'] or c['secundario'],width=max(1,px(check['grosor'])))
            compact=visual(lectura)
            area_w=x1-x0-px(20); a=y0+px(max(45,tip['fecha']+17,check['margen_superior']+check['tamano']+8 if cfg['casilla'] else 0)); b=y1-px(9)
            for n in range(cfg['tamano_lectura'],5,-1):
                font=f(n); lines=[]
                for ref in compact:
                    line=''
                    for word in ref.split():
                        candidate=(line+' '+word).strip()
                        if line and (d.textbbox((0,0),candidate,font=font)[2]-d.textbbox((0,0),candidate,font=font)[0])>area_w: lines.append(line); line=word
                        else: line=candidate
                    if line: lines.append(line)
                step=sum(font.getmetrics())+px(2)
                if len(lines)*step<=b-a and all(d.textbbox((0,0),t,font=font)[2]-d.textbbox((0,0),t,font=font)[0]<=area_w for t in lines): break
            else: raise ValueError(f'Lectura no cabe: {fecha}')
            yy=a+(b-a-len(lines)*step)/2
            for t in lines:
                d.text(((x0+x1)/2,yy),t,font=font,fill=c['texto'],anchor='mt'); yy+=step
    d.text((m,h-px(cfg['pie_config']['margen_inferior'])),cfg['version_visible'],font=f(tip['pie']),fill=c['secundario'],anchor='lm')
    d.text((w-m,h-px(cfg['pie_config']['margen_inferior'])),cfg['pie'],font=f(tip['pie']),fill=c['secundario'],anchor='rm')
    return im


def generar_calendario(anio, mes, plan, carpeta_salida, anio_lectura=1, estilo="azul"):
    """Compatibilidad con la interfaz de V2.3."""
    from src.exportar import nombre_calendario, exportar_png
    with renderizar_calendario(anio, mes, plan, anio_lectura, estilo) as imagen:
        nombre = nombre_calendario(anio, mes, plan, anio_lectura, estilo)
        return exportar_png(imagen, Path(carpeta_salida) / f'{nombre}.png')
