"""Ventana de configuración, vista previa y progreso V2.8-D."""
import tkinter as tk
from PIL import Image, ImageTk
from src.calendario import cargar_plan
from src.render import renderizar_calendario
import os
import re
import sys
import subprocess
from queue import Queue, Empty
from threading import Thread
from tkinter import ttk, filedialog, messagebox
from datetime import date
from src.motor import listar_planes, listar_estilos, listar_formatos, normalizar_formatos, crear_solicitud, generar
from src.configuracion import VERSION, obtener_predeterminados
from src.constantes import MESES
from src.gui import preferencias
from src.actualizador import sincronizar
from src.gui.acerca import mostrar_acerca
from src.metadata import APPNAME


class Ventana(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=20)
        self.root = root
        self._about = None
        nombre_visible = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', APPNAME)
        root.title(f'{nombre_visible} — V{VERSION}')
        root.minsize(960, 650)
        root.geometry('1200x720')
        self.pack(fill='both', expand=True)
        divisor = ttk.Panedwindow(self, orient='horizontal')
        divisor.pack(fill='both', expand=True)
        controles = ttk.Frame(divisor, padding=(0,0,10,0))
        divisor.add(controles, weight=1)
        controles.columnconfigure(1, weight=1)
        d = obtener_predeterminados()
        self.planes = {f'{p.nombre} ({p.id})': p for p in listar_planes()}
        self.plan = tk.StringVar(value=next((k for k,p in self.planes.items() if p.id == d['plan']), ''))
        if not self.plan.get():
            raise ValueError(f"Plan predeterminado desconocido: {d['plan']}")
        self.anio = tk.StringVar(value=str(d['anio']))
        self.bloque = tk.StringVar(value=str(d['anio_lectura']))
        self.anual = tk.BooleanVar(value=d['anual'])
        self.mes = tk.StringVar(value=MESES[(d['mes'] or date.today().month)-1])
        self.estilo = tk.StringVar(value=d['estilo'])
        self.zip = tk.BooleanVar(value=d['zip'])
        self.salida = tk.StringVar(value=str(d['salida']))
        self.estado = tk.StringVar(value='Configuración lista para generar.')
        ttk.Label(controles, text='Reto de lectura bíblica', font=('TkDefaultFont', 16, 'bold')).grid(row=0, columnspan=2, sticky='w', pady=(0,16))
        def campo(fila, texto, control):
            ttk.Label(controles, text=texto).grid(row=fila, column=0, sticky='w', padx=(0,12), pady=6)
            control.grid(row=fila, column=1, sticky='ew', pady=6)
            return control
        self.selector_plan = campo(1,'Plan de lectura',ttk.Combobox(controles,textvariable=self.plan,values=tuple(self.planes),state='readonly'))
        campo(2,'Año calendario',ttk.Spinbox(controles,textvariable=self.anio,from_=2,to=9998))
        self.selector_bloque = campo(3,'Año de lectura',ttk.Combobox(controles,textvariable=self.bloque,state='readonly'))
        periodo = ttk.Frame(controles)
        for texto, valor in [('Mensual',False),('Anual',True)]:
            ttk.Radiobutton(periodo,text=texto,variable=self.anual,value=valor,command=self.actualizar_periodo).pack(side='left',padx=(0,12))
        campo(4,'Periodo',periodo)
        self.selector_mes = campo(5,'Mes',ttk.Combobox(controles,textvariable=self.mes,values=MESES,state='readonly'))
        campo(6,'Estilo',ttk.Combobox(controles,textvariable=self.estilo,values=tuple(e.id for e in listar_estilos()),state='readonly'))
        formatos = ttk.Frame(controles)
        self.formatos = {}
        activos = normalizar_formatos(d['formatos'])
        for f in listar_formatos():
            v = tk.BooleanVar(value=f in activos)
            self.formatos[f] = v
            ttk.Checkbutton(formatos,text=f.upper(),variable=v).pack(side='left',padx=(0,12))
        campo(7,'Formatos',formatos)
        campo(8,'Paquete',ttk.Checkbutton(controles,text='Crear ZIP',variable=self.zip))
        salida = ttk.Frame(controles)
        entrada = ttk.Entry(salida,textvariable=self.salida)
        entrada.pack(side='left',fill='x',expand=True)
        ttk.Label(controles,textvariable=self.salida,wraplength=460).grid(row=14,columnspan=2,sticky='w',pady=(8,0))
        ttk.Button(salida,text='Examinar…',command=self.elegir_salida).pack(side='left',padx=(8,0))
        campo(9,'Directorio de salida',salida)
        self.ocupada = False
        self.cola = Queue()
        self.ultima_salida = None
        self.boton = ttk.Button(controles,text='Generar calendario',command=self.iniciar)
        self.boton.grid(row=10,columnspan=2,sticky='ew',pady=(16,8))
        self.progreso = ttk.Progressbar(controles,mode='determinate', maximum=100, value=0)
        self.progreso.grid(row=12,columnspan=2,sticky='ew',pady=8)
        self.abrir = ttk.Button(controles,text='Abrir directorio de salida',command=self.abrir_salida,state='disabled')
        self.abrir.grid(row=13,columnspan=2,sticky='ew')
        root.protocol('WM_DELETE_WINDOW',self.cerrar)
        ttk.Label(controles,textvariable=self.estado,wraplength=460).grid(row=11,columnspan=2,sticky='w')
        self.selector_plan.bind('<<ComboboxSelected>>',self.actualizar_bloque)
        self.actualizar_bloque()
        self.actualizar_periodo()
        self.panel = ttk.LabelFrame(divisor, text='Vista previa', padding=10)
        divisor.add(self.panel, weight=3)
        barra = ttk.Frame(self.panel)
        barra.pack(fill='x')
        self.mes_previo = tk.StringVar(value=self.mes.get())
        self.selector_previo = ttk.Combobox(barra, textvariable=self.mes_previo, values=MESES, state='readonly', width=13)
        self.selector_previo.pack(side='left')
        ttk.Button(barra, text='Actualizar vista previa', command=self.previsualizar).pack(side='left', padx=8)
        self.auto = tk.BooleanVar(value=False)
        self.pendiente_previa = None
        ttk.Checkbutton(barra, text='Automática', variable=self.auto, command=self.marcar_previa).pack(side='left')
        zoom_barra = ttk.Frame(self.panel)
        zoom_barra.pack(fill='x', pady=4)
        self.zoom = tk.StringVar(value='Ajustar')
        ttk.Label(zoom_barra, text='Zoom').pack(side='left')
        selector_zoom = ttk.Combobox(zoom_barra, textvariable=self.zoom, values=('Ajustar','75%','100%','150%','200%'), state='readonly', width=10)
        selector_zoom.pack(side='left', padx=6)
        selector_zoom.bind('<<ComboboxSelected>>', self.ajustar_previa)
        self.aviso_previo = tk.StringVar(value='Pulsa Actualizar vista previa.')
        ttk.Label(self.panel, textvariable=self.aviso_previo, wraplength=400).pack(fill='x', pady=8)
        marco = ttk.Frame(self.panel)
        marco.pack(fill='both', expand=True)
        marco.rowconfigure(0, weight=1)
        marco.columnconfigure(0, weight=1)
        self.lienzo = tk.Canvas(marco, highlightthickness=0, background='#dddddd', width=320, height=240)
        self.lienzo.grid(row=0,column=0,sticky='nsew')
        sx = ttk.Scrollbar(marco, orient='horizontal', command=self.lienzo.xview)
        sy = ttk.Scrollbar(marco, orient='vertical', command=self.lienzo.yview)
        sx.grid(row=1,column=0,sticky='ew')
        sy.grid(row=0,column=1,sticky='ns')
        self.lienzo.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        resultados = ttk.LabelFrame(controles, text='Última generación', padding=5)
        resultados.grid(row=16,columnspan=2,sticky='nsew',pady=(8,0))
        controles.rowconfigure(16,weight=1)
        self.archivos = []
        self.lista = tk.Listbox(resultados,height=4,exportselection=False)
        self.lista.pack(side='left',fill='both',expand=True)
        scroll = ttk.Scrollbar(resultados,command=self.lista.yview)
        scroll.pack(side='right',fill='y')
        self.lista.configure(yscrollcommand=scroll.set)
        self.lista.bind('<Double-Button-1>',self.abrir_archivo)
        self.lista.bind('<Return>',self.abrir_archivo)
        self.imagen_previa = None
        self.foto_previa = None
        self.lienzo.bind('<Configure>', self.ajustar_previa)
        self.selector_previo.bind('<<ComboboxSelected>>', lambda e: self.previsualizar())
        for variable in (self.plan, self.anio, self.bloque, self.anual, self.mes, self.estilo):
            variable.trace_add('write', self.marcar_previa)
        self.marcar_previa()
        ttk.Button(controles, text='Restablecer valores predeterminados', command=self.restablecer).grid(row=15,columnspan=2,sticky='ew',pady=(8,0))
        menu = tk.Menu(root)
        datos_menu = tk.Menu(menu, tearoff=False)
        datos_menu.add_command(label='Buscar e instalar actualizaciones', command=self.iniciar_actualizacion)
        self.auto_datos = tk.BooleanVar(value=False)
        datos_menu.add_checkbutton(label='Actualizar al iniciar', variable=self.auto_datos)
        menu.add_cascade(label='Datos', menu=datos_menu)
        ayuda = tk.Menu(menu, tearoff=False)
        ayuda.add_command(label="Acerca de", accelerator="Ctrl+Alt+A", command=self.show_about_dialog)
        menu.add_cascade(label="Ayuda", menu=ayuda)
        root.configure(menu=menu)
        root.bind("<Control-Alt-a>", lambda event: self.show_about_dialog())
        datos = preferencias.cargar()
        self.auto_datos.set(datos.get('auto_datos') is True)
        self.aplicar_preferencias(datos)
        geometria = preferencias.geometria_segura(datos.get('geometria'), root.winfo_screenwidth(), root.winfo_screenheight())
        if geometria:
            root.geometry(geometria)
        if self.auto_datos.get():
            self.after(100, lambda: self.iniciar_actualizacion(automatica=True))

    def show_about_dialog(self):
        if self._about is not None and self._about.winfo_exists():
            self._about.lift()
            return
        self._about = mostrar_acerca(self.root)

    def aplicar_preferencias(self, datos):
        d = obtener_predeterminados()
        planes = {p.id: k for k,p in self.planes.items()}
        estilos = {e.id for e in listar_estilos()}
        plan = datos.get('plan')
        if not isinstance(plan, str) or plan not in planes:
            plan = d['plan']
        self.plan.set(planes[plan])
        anio = datos.get('anio')
        self.anio.set(str(anio if type(anio) is int and 2 <= anio <= 9998 else d['anio']))
        bloque = datos.get('anio_lectura', d['anio_lectura'])
        self.bloque.set(str(bloque) if type(bloque) is int else '1')
        self.actualizar_bloque()
        mes = datos.get('mes')
        self.mes.set(MESES[mes-1] if type(mes) is int and 1 <= mes <= 12 else MESES[(d['mes'] or date.today().month)-1])
        estilo = datos.get('estilo')
        self.estilo.set(estilo if isinstance(estilo, str) and estilo in estilos else d['estilo'])
        for clave, variable in [('anual', self.anual), ('zip', self.zip)]:
            valor = datos.get(clave)
            variable.set(valor if type(valor) is bool else d[clave])
        activos = datos.get('formatos')
        if not isinstance(activos, list) or not activos or not all(isinstance(f,str) and f in self.formatos for f in activos):
            activos = normalizar_formatos(d['formatos'])
        for f, variable in self.formatos.items():
            variable.set(f in activos)
        salida = datos.get('salida')
        self.salida.set(salida if isinstance(salida,str) and salida.strip() else str(d['salida']))
        self.actualizar_periodo()
        self.mes_previo.set(self.mes.get())
        self.marcar_previa()

    def restablecer(self):
        if self.ocupada:
            return
        self.aplicar_preferencias({})
        self.winfo_toplevel().geometry('1200x720')
        self.progreso.configure(value=0)
        self.estado.set('Valores predeterminados restablecidos.')

    def guardar_preferencias(self):
        solicitud = self.solicitud()
        preferencias.guardar(dict(plan=solicitud.plan, anio=solicitud.anio,
            anio_lectura=solicitud.anio_lectura, anual=solicitud.anual,
            mes=MESES.index(self.mes.get())+1, estilo=solicitud.estilo,
            formatos=list(solicitud.formatos), zip=solicitud.zip,
            salida=str(solicitud.salida), auto_datos=self.auto_datos.get(), geometria=self.winfo_toplevel().geometry()))

    def marcar_previa(self, *args):
        self.selector_previo.configure(state='readonly' if self.anual.get() else 'disabled')
        if not self.anual.get():
            self.mes_previo.set(self.mes.get())
        self.aviso_previo.set('Configuración modificada. Actualiza la vista previa.')
        if self.pendiente_previa is not None:
            self.after_cancel(self.pendiente_previa)
            self.pendiente_previa = None
        if self.auto.get() and not self.ocupada:
            self.pendiente_previa = self.after(350, self.previa_automatica)

    def previa_automatica(self):
        self.pendiente_previa = None
        self.previsualizar(automatica=True)

    def previsualizar(self, automatica=False):
        if self.ocupada:
            return
        try:
            info = self.planes[self.plan.get()]
            anio = int(self.anio.get())
            if not 2 <= anio <= 9998:
                raise ValueError('Año fuera del intervalo 2–9998.')
            bloque = int(self.bloque.get())
            if not 1 <= bloque <= info.duracion_anios:
                raise ValueError('Bloque de lectura inválido.')
            mes = MESES.index(self.mes_previo.get() if self.anual.get() else self.mes.get()) + 1
            imagen = renderizar_calendario(anio, mes, cargar_plan(info.ruta), bloque, self.estilo.get())
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.aviso_previo.set('No se pudo actualizar la vista previa.')
            if not automatica:
                messagebox.showerror('Vista previa', str(exc), parent=self)
            return
        if self.imagen_previa is not None:
            self.imagen_previa.close()
        self.imagen_previa = imagen
        self.aviso_previo.set(f'{MESES[mes-1]} {anio} · {self.estilo.get()} · Bloque {bloque}')
        self.ajustar_previa()

    def ajustar_previa(self, event=None):
        if self.imagen_previa is None:
            return
        ancho, alto = self.lienzo.winfo_width(), self.lienzo.winfo_height()
        if ancho < 2 or alto < 2:
            return
        with self.imagen_previa.copy() as imagen:
            if self.zoom.get() == 'Ajustar':
                imagen.thumbnail((ancho, alto), Image.Resampling.LANCZOS)
            else:
                factor = int(self.zoom.get().rstrip('%')) / 100
                imagen = imagen.resize((max(1,int(imagen.width*factor)), max(1,int(imagen.height*factor))), Image.Resampling.LANCZOS)
            self.foto_previa = ImageTk.PhotoImage(imagen, master=self.lienzo)
        self.lienzo.delete('all')
        w, h = self.foto_previa.width(), self.foto_previa.height()
        self.lienzo.configure(scrollregion=(0,0,max(w,ancho),max(h,alto)))
        self.lienzo.create_image(max(w,ancho)//2, max(h,alto)//2, image=self.foto_previa)
        self.lienzo.xview_moveto(0)
        self.lienzo.yview_moveto(0)

    def actualizar_bloque(self, event=None):
        valores = tuple(str(i) for i in range(1,self.planes[self.plan.get()].duracion_anios+1))
        self.selector_bloque.configure(values=valores,state='readonly' if len(valores)>1 else 'disabled')
        if self.bloque.get() not in valores:
            self.bloque.set(valores[0])

    def actualizar_periodo(self):
        self.selector_mes.configure(state='disabled' if self.anual.get() else 'readonly')

    def elegir_salida(self):
        ruta = filedialog.askdirectory(parent=self,initialdir=self.salida.get())
        if ruta:
            self.salida.set(ruta)

    def solicitud(self):
        if not self.salida.get().strip():
            raise ValueError('Indica un directorio de salida.')
        return crear_solicitud(plan=self.planes[self.plan.get()].id,anio=int(self.anio.get()),mes=None if self.anual.get() else MESES.index(self.mes.get())+1,anio_lectura=int(self.bloque.get()),estilo=self.estilo.get(),formatos=tuple(f for f,v in self.formatos.items() if v.get()),anual=self.anual.get(),zip=self.zip.get(),salida=self.salida.get())

    def iniciar_actualizacion(self, automatica=False):
        if self.ocupada:
            return
        self.ocupada = True
        self.boton.configure(state='disabled')
        self.estado.set('Consultando y sincronizando datos…')
        self.progreso.configure(mode='indeterminate')
        self.progreso.start(15)
        def trabajador():
            try:
                resultado = sincronizar()
                self.cola.put(('datos_ok', resultado))
            except Exception as exc:
                self.cola.put(('datos_error', str(exc)))
        try:
            Thread(target=trabajador, daemon=False).start()
        except RuntimeError as exc:
            self.finalizar_actualizacion('datos_error', str(exc), automatica)
            return
        self.after(100, lambda: self.consultar_actualizacion(automatica))

    def consultar_actualizacion(self, automatica):
        try:
            tipo, dato = self.cola.get_nowait()
        except Empty:
            self.after(100, lambda: self.consultar_actualizacion(automatica))
            return
        self.finalizar_actualizacion(tipo, dato, automatica)

    def finalizar_actualizacion(self, tipo, dato, automatica):
        self.progreso.stop()
        self.progreso.configure(mode='determinate', value=0)
        try:
            if tipo == 'datos_error':
                raise ValueError(dato)
            seleccionado = self.planes[self.plan.get()].id
            self.planes = {f'{p.nombre} ({p.id})': p for p in listar_planes()}
            self.selector_plan.configure(values=tuple(self.planes))
            self.plan.set(next((k for k,p in self.planes.items() if p.id == seleccionado), next(iter(self.planes))))
            self.actualizar_bloque()
            self.estado.set(f'Datos {dato.version_datos}: {len(dato.actualizados)} actualizados; {len(dato.sin_cambios)} sin cambios.')
        except Exception as exc:
            self.estado.set('No se pudo completar la sincronización de datos.')
            if not automatica:
                messagebox.showerror('Datos', str(exc), parent=self)
        finally:
            self.ocupada = False
            self.boton.configure(state='normal')
        self.marcar_previa()
        if tipo == 'datos_ok' and dato.actualizados:
            self.previsualizar(automatica=True)

    def iniciar(self):
        if self.ocupada:
            return
        try:
            solicitud = self.solicitud()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.estado.set('Configuración inválida.')
            messagebox.showerror('Configuración',str(exc),parent=self)
            return
        self.ocupada = True
        self.boton.configure(state='disabled')
        self.abrir.configure(state='disabled')
        self.estado.set('Generando calendario…')
        self.progreso.configure(value=0)
        self.total_operaciones = (12 if solicitud.anual else 1) + int("pdf" in solicitud.formatos) + int(solicitud.zip)
        self.pdf_completado = 0
        self.zip_completado = 0
        try:
            Thread(target=self.ejecutar,args=(solicitud,),daemon=False).start()
        except RuntimeError as exc:
            self.finalizar('error',str(exc))
            return
        self.after(100,self.consultar)

    def ejecutar(self, solicitud):
        # El hilo trabajador no accede a controles ni variables Tk.
        try:
            resultado = generar(solicitud, notificar=lambda evento: self.cola.put(("progreso", evento)))
        except Exception as exc:
            self.cola.put(('error',str(exc)))
        else:
            self.cola.put(('ok',resultado))

    def consultar(self):
        while True:
            try:
                tipo, dato = self.cola.get_nowait()
            except Empty:
                self.after(50, self.consultar)
                return
            if tipo == 'progreso':
                self.actualizar_progreso(dato)
            else:
                self.finalizar(tipo, dato)
                return

    def actualizar_progreso(self, evento):
        etapa = evento.etapa
        if etapa == 'archivo_generado' and evento.archivo is not None:
            if evento.archivo.suffix.lower() == '.pdf':
                self.pdf_completado = 1
        elif etapa == 'paquete_generado':
            self.zip_completado = 1
        hechos = evento.completados + self.pdf_completado + self.zip_completado
        porcentaje = min(99, int(100 * hechos / self.total_operaciones))
        self.progreso.configure(value=porcentaje)
        if etapa == 'empaquetando':
            detalle = 'Creando paquete ZIP…'
        elif etapa == 'renderizando' and evento.mes is not None:
            detalle = f'Procesando {MESES[evento.mes-1]}…'
        elif etapa == 'mes_completado' and evento.completados == evento.total and not self.pdf_completado:
            detalle = 'Finalizando exportación…'
        else:
            detalle = 'Generando archivos…'
        self.estado.set(f'{detalle} {evento.completados}/{evento.total} meses · {porcentaje}%')

    def finalizar(self, tipo, dato):
        self.ocupada = False
        self.progreso.configure(value=100 if tipo == "ok" else 0)
        self.boton.configure(state='normal')
        if tipo == 'error':
            self.estado.set('Error de generación. Pueden quedar archivos parciales.')
            messagebox.showerror('Generación',dato,parent=self)
        else:
            self.ultima_salida = dato.solicitud.salida
            self.archivos = list(dato.archivos)
            if dato.paquete_zip is not None:
                self.archivos.append(dato.paquete_zip)
            self.lista.delete(0, 'end')
            for archivo in self.archivos:
                self.lista.insert('end', archivo.name)
            cantidad = len(dato.archivos) + int(dato.paquete_zip is not None)
            unidad = 'archivo' if cantidad == 1 else 'archivos'
            self.estado.set(f'Generación completada: {cantidad} {unidad} en {dato.duracion_segundos:.2f} s.')
            self.abrir.configure(state="normal")
            messagebox.showinfo('Generación',self.estado.get(),parent=self)
        if self.ultima_salida is not None:
            self.abrir.configure(state='normal')

    def abrir_archivo(self, event=None):
        seleccion = self.lista.curselection()
        if seleccion:
            self.abrir_ruta(self.archivos[seleccion[0]])

    def abrir_salida(self):
        if self.ultima_salida is None:
            return
        self.abrir_ruta(self.ultima_salida)

    def abrir_ruta(self, ruta):
        ruta = str(ruta)
        try:
            if sys.platform == 'win32':
                os.startfile(ruta)
            else:
                subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open',ruta])
        except OSError as exc:
            messagebox.showerror('Abrir archivo o directorio',str(exc),parent=self)

    def cerrar(self):
        if self.ocupada:
            messagebox.showinfo('Generación','Espera a que termine la operación antes de cerrar.',parent=self)
            return
        try:
            self.guardar_preferencias()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if not messagebox.askyesno('Preferencias', f'No se pudieron guardar las preferencias: {exc}\n¿Cerrar sin guardar?', parent=self):
                return
        if self.imagen_previa is not None:
            self.imagen_previa.close()
        self.winfo_toplevel().destroy()
