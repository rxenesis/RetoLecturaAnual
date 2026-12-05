# Historial de cambios — RetoLecturaAnual

Este documento registra los cambios implementados y las validaciones relevantes del motor. Las versiones se presentan de la más reciente a la más antigua. Las etapas de validación no se consideran versiones publicadas independientes.

## [3.0.0] — 2026-12-05 (Dandelion Dawn)

Fecha prevista de lanzamiento; publicación y validación final pendientes.

- Identidad centralizada en `src/metadata.py` y diálogo Acerca de con ilustración vectorial, tema oscuro y dedicatoria.
- Menú Ayuda y atajo Ctrl+Alt+A.
- Separación dinámica del nombre visible y ajuste de saltos de línea de la dedicatoria.
- Compilaciones separadas y metadatos Windows actualizados.
- Documentación consolidada; motor y datos bíblicos conservados.
- Apariencia del diálogo confirmada mediante captura del usuario en Windows.
- Compilaciones Onedir y Onefile completadas con PyInstaller 6.22.3 y Python 3.15.2.
- Regresión local: 42/42 pruebas aprobadas en 14.671 s.
- Onefile aislado: creación de recursos locales y generación anual de 12 PNG, 12 WebP, un PDF y un ZIP; guardado y recuperación de preferencias confirmados. No se inspeccionaron individualmente los archivos.
- Licencia del código propio definida como GPL-3.0-or-later.
- Pendientes: funcionamiento Onedir, Windows sin Python, sincronización desde EXE y descubrimiento del plan trienal experimental; revisión de recursos de terceros y publicación.
- Detección dinámica de la carpeta Descargas del usuario mediante la API nativa de Windows.
- Conservación de las rutas personalizadas y preferencias existentes.
- La inicialización deja de crear automáticamente el directorio output.

## [2.9.1] — Candidata

- Sincronización de datos desde GitHub, manifiesto SHA-256, consulta CLI y menú Datos con actualización opcional al iniciar.
- Validación local comunicada: seis archivos sin cambios y recuperación del plan cronológico con hash coincidente.
- No se documentó una compilación independiente de 2.9.1; su integración se compiló en 3.0.0.

## [2.9.0]

- Recursos incluidos, inicialización sin reemplazar personalizaciones, icono y metadatos Windows. Script de construcción onedir/onefile. Compilación Windows en ambas modalidades y generación anual PNG desde EXE autónomo confirmadas por el usuario (12 archivos en 0.95 s).

## [2.8.0]

- Vista previa, progreso, preferencias, zoom, divisor y listado de archivos.

## [2.7.0] — 2026-12-03

- Interfaz gráfica Tkinter/ttk con catálogos dinámicos y configuración compartida con CLI.
- Generación en hilo secundario, cola de resultados, avisos y apertura del directorio de salida.
- Reinicio del indicador de actividad, concordancia singular/plural y ruta visible en varias líneas.
- Identificador del proyecto actualizado; motor de generación, planes, estilos y dependencias conservados.
- Pruebas locales V2.7-C comunicadas mediante capturas: mensual, 1 archivo en 0.15 s; anual bienal 2028 bloque 2, 26 archivos en 3.30 s. No se inspeccionaron individualmente los archivos de la prueba anual.

## [2.6.0] — 2026-12-03

### Añadido y cambiado
- API síncrona en `src/motor.py`: solicitudes, resultados y eventos independientes de argparse.
- Catálogos dinámicos de planes y estilos, configuración general JSON, rutas y versión centralizadas.
- Opciones CLI `--no-todo` y `--no-zip`; prioridad de argumentos explícitos sobre configuración.
- Reutilización de configuración visual durante la generación y reducción de consultas redundantes; sin caché global de catálogos.
- Ayuda y versión independientes de la consulta de catálogos.
- Suite ampliada de 32 a 42 pruebas.

### Validación y alcance
- Registro local D4: 42/42 pruebas aprobadas en 9.169 s con identificador 2.5.6; generación mensual PNG, WebP, PDF y ZIP confirmada.
- Cierre: actualización del identificador a 2.6.0 y documentación, sin cambios en datos bíblicos, geometría gráfica ni versiones de dependencias.
- GUI, empaquetado ejecutable y auditoría editorial quedan pendientes.

## [2.5.6] — 2026-12-03 (consolidación)

### Cambiado
- Identificador del motor y expectativa de versión CLI actualizados a 2.5.6.
- Organización del proyecto activo y separación de respaldos y evidencias históricas.
- Incorporación del `.gitignore` optimizado por el usuario.
- Actualización de README y encabezados de dependencias, sin cambiar sus versiones.
- Reconstrucción del entorno virtual con Python 3.15.2 y actualización de pip a 26.3; se mantienen las versiones de las dependencias directas.

### Validación
- Versión CLI 2.5.6 y 7/7 pruebas CLI aprobadas en 0.847 s, según salida local compartida.
- Tras migrar a Python 3.15.2: 32/32 pruebas aprobadas en 12.421 s, `pip check` sin incompatibilidades y CLI 2.5.6, según registro local compartido.
- ROADMAP y respaldo final pendientes de las etapas C y D.

## [2.5.5] — 2026-12-03

### Cambiado
- Actualización del identificador de versión del motor de 2.4.7 a 2.5.5.
- Configuración WebP: método 6 a método 2, manteniendo calidad 90 y compresión con pérdida (`lossless: false`).
- Se mantienen las configuraciones de PNG, PDF y ZIP.
- Actualización de la expectativa de versión en las pruebas CLI.

### Documentación
- README.md actualizado para V2.5.5.
- Preparados requirements.txt y requirements-dev.txt, con dependencias directas de ejecución y desarrollo separadas.
- Incorporación del presente historial de cambios.

### Validación
- Regresión local comunicada por el usuario: 32 de 32 pruebas aprobadas en 11.600 segundos.
- Versión reportada por CLI: 2.5.5.
- En las mediciones experimentales previas, M2-Q90 frente a M6-Q90 presentó una reducción mediana del tiempo de codificación WebP del 68.60 % y un incremento mediano del tamaño del 4.32 %, en cinco estilos. No representa una medición del tiempo total de generación ni demuestra equivalencia visual.
- Instalación limpia en Python 3.14.10: 32/32 pruebas aprobadas en 18.242 s, pip check sin incompatibilidades y exportación mensual PNG, WebP, PDF y ZIP aprobada según registro local.

## Cambios acumulados durante V2.5.1–V2.5.4

Etapas de desarrollo y validación realizadas sobre el motor identificado como 2.4.7, anteriores al cambio de versión a 2.5.5.

### Corregido
- RLA-ZIP-001: comprobación de colisiones de nombres internos del ZIP.
- RLA-ZIP-002: reintentos de sustitución del ZIP ante errores recuperables de permisos de Windows (WinError 5, 32 y 33).
- RLA-ZIP-002-R1: ampliación de la secuencia de espera con un intervalo adicional de 3.2 segundos. Secuencia: 0.1, 0.2, 0.4, 0.8, 1.6 y 3.2 segundos.
- Ajustes de referencias del plan bienal y del índice bíblico de referencia: Salmos 72 e Isaías 13.

### Validado
- V2.5.1: validación técnica de planes; auditoría hermenéutica, literaria e histórica pospuesta.
- V2.5.2: comportamiento de años normales y bisiestos.
- V2.5.3: motor de calendarios e interfaz CLI.
- V2.5.4: generación anual, estilos, exportaciones PNG/WebP/PDF, integridad ZIP, rendimiento y repetibilidad.
- Repetibilidad: seis ejecuciones aprobadas, 30 archivos finales, sin duplicados inesperados ni temporales residuales, según registro local.
- Validación final H (2026-12-03): 32 de 32 pruebas aprobadas en 14.971 segundos; pip check sin incompatibilidades reportadas; cinco planes y cinco estilos disponibles.

## [2.4.7] — Versión base

### Funcionalidades existentes
- Generación mensual y anual de calendarios de lectura bíblica.
- Cinco planes: tradicional, cronológico, temático, seis meses y tradicional de dos años.
- Soporte de años bisiestos y selección de bloques de lectura.
- Cinco estilos: azul, olivo, pergamino, minimalista e impresión.
- Configuración mediante JSON.
- Exportación PNG, WebP, PDF y empaquetado ZIP.
- Interfaz CLI con selección de plan, año, mes, estilo, formato y directorio de salida.

No se reconstruyen fechas ni cambios de versiones anteriores sin registros suficientes.

## Notas de alcance

- Los resultados de pruebas se basan en registros de ejecución compartidos por el usuario; no constituyen una inspección independiente de todos los archivos generados.
- Se observó una incidencia de codificación de caracteres en una captura de PowerShell; causa exacta sin confirmar.
- La planificación de funcionalidades futuras corresponde al ROADMAP.md, cuando se incorpore al proyecto.
