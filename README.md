# Reto Lectura Anual

Generador de calendarios de lectura bíblica mensuales y anuales, con planes y estilos configurables mediante JSON.

**Versión del proyecto:** 3.0.0 RC — Dandelion Dawn.  
**Referencia bíblica:** Reina-Valera 1960.  
**Fecha oficial de lanzamiento:** 05/Diciembre/2026.  
**Estado:** candidata; compilación y validación final pendientes.

## 1. Características

- Cinco planes de lectura iniciales y cinco estilos gráficos.
- Vista previa, zoom, progreso, preferencias persistentes y sincronización de planes desde GitHub.
- Años normales y bisiestos; selección de bloque para el plan bienal.
- Calendarios con casillas de seguimiento.
- Exportación PNG, WebP y PDF mensual o anual; empaquetado ZIP opcional.
- Interfaz gráfica Tkinter/ttk y CLI, directorio de salida configurable y pruebas automatizadas.

## 2. Requisitos e instalación

Entorno validado en V2.5.6: Windows 11, Python 3.15.2. El entorno anterior (V2.5.5) se validó con Python 3.14.10. El motor utiliza Pillow para imágenes y ReportLab para PDF; pypdf se utiliza en las pruebas. `unittest` pertenece a la biblioteca estándar. Se requieren fuentes TrueType (Arial o DejaVu Sans, o fuentes configuradas en `config/estilo.json`).

Desde PowerShell, en la raíz del proyecto:

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Para desarrollo y pruebas, ejecutar además `python -m pip install -r requirements-dev.txt`. La instalación limpia se validó en V2.5.5 con Python 3.14.10. En V2.5.6 se reconstruyó el entorno virtual con Python 3.15.2, pip 26.3 y las mismas dependencias directas. Las dependencias directas están fijadas; las transitivas no están completamente fijadas.

## 3. Uso básico

Interfaz gráfica: `python interfaz.py`. Requiere Tcl/Tk disponible (`python -m tkinter`); no añade dependencias pip. Selecciona los parámetros y pulsa Generar calendario. La generación se ejecuta en un hilo secundario; espera a que termine antes de cerrar. Tras finalizar, cierra el aviso y utiliza Abrir directorio de salida. La CLI sigue disponible con los comandos siguientes.

```powershell
python generar.py
python generar.py --help
python generar.py --version
python generar.py --listar-planes
python generar.py --listar-estilos
```

## 4. Planes de lectura

| Identificador | Plan | Duración |
|---|---|---|
| `tradicional` | Tradicional | Un año |
| `cronologico` | Cronológico | Un año |
| `tematico` | Temático | Un año |
| `seis_meses` | Intensivo | Seis meses |
| `tradicional_2_anios` | Tradicional extendido | Dos años |

Los planes se almacenan en `data/`. El año calendario y el bloque de lectura son independientes. El bloque predeterminado es 1; para el segundo bloque bienal se utiliza `--anio-lectura 2`.

## 5. Estilos gráficos

`azul`, `olivo`, `pergamino`, `minimalista`, `impresion`.

La configuración base reside en `config/estilo.json`; los estilos alternativos complementan esta configuración desde `config/estilos/`.

## 6. Parámetros CLI

| Parámetro | Descripción | Predeterminado |
|---|---|---|
| `--plan` | Plan de lectura | tradicional |
| `--anio` | Año calendario (2–9998) | Año actual |
| `--mes` | Mes (1–12) | Mes actual |
| `--anio-lectura` | Bloque del plan | 1 |
| `--todo` / `--no-todo` | Activar / desactivar generación anual | Desactivado |
| `--estilo` | Estilo gráfico | azul |
| `--formato` | png, webp, pdf o todos; admite varios | png |
| `--zip` / `--no-zip` | Activar / desactivar empaquetado | Desactivado |
| `--salida` | Directorio de salida | output/ del proyecto |
| `--listar-planes` | Listar planes | — |
| `--listar-estilos` | Listar estilos | — |
| `--version` | Mostrar versión | — |
| `--help` | Mostrar ayuda | — |

`--todo` y `--mes` son incompatibles. La CLI tampoco combina `--no-todo` con `--mes`. Los valores predeterminados se leen de `config/general.json`; los argumentos explícitos tienen prioridad. Un mes explícito en la API selecciona generación mensual. Las rutas relativas de `--salida` se interpretan desde el directorio de trabajo actual.

## 7. Ejemplos

```powershell
# Mensual
python generar.py --plan tradicional --anio 2027 --mes 1
# Anual
python generar.py --plan tradicional --anio 2027 --todo
# Cronológico
python generar.py --plan cronologico --anio 2027 --mes 3
# Temático con estilo olivo
python generar.py --plan tematico --anio 2027 --mes 1 --estilo olivo
# Seis meses
python generar.py --plan seis_meses --anio 2027 --mes 1
# Segundo bloque bienal
python generar.py --plan tradicional_2_anios --anio 2028 --anio-lectura 2 --mes 2
# WebP
python generar.py --anio 2027 --mes 1 --formato webp
# Varios formatos
python generar.py --anio 2027 --mes 1 --formato png pdf
# PDF anual
python generar.py --anio 2027 --todo --formato pdf
# Todos los formatos y ZIP
python generar.py --plan tematico --anio 2027 --todo --formato todos --zip
# Salida personalizada
python generar.py --anio 2027 --mes 1 --salida "Mis calendarios"
```

## 8. Exportación

La resolución gráfica predeterminada es 1920 × 1357 píxeles. PNG conserva los píxeles sin pérdida; WebP utiliza compresión con pérdida en la configuración predeterminada. PDF admite A4 y Carta en orientación horizontal.

Configuración vigente de V2.6.0 (`config/exportacion.json`):

```json
{
  "png": {"dpi": 232, "optimize": false},
  "webp": {"quality": 90, "lossless": false, "method": 2},
  "pdf": {"papel": "A4", "margen_mm": 0}
}
```

Una exportación anual completa genera 12 PNG, 12 WebP y un PDF de 12 páginas. Con `--zip` se añade un paquete con 25 entradas, organizadas en `png/`, `webp/` y `pdf/`. Se conserva `ZIP_DEFLATED` y las correcciones ZIP incorporadas durante V2.5.4.

### Optimización WebP en V2.5.5

Cambio autorizado: método 6 → 2, calidad 90 y `lossless=false` sin cambios. Según los registros de F7.3.4, la mediana de las variaciones por estilo fue −68.60 % en tiempo de codificación y +4.32 % en tamaño. Estos resultados no representan el tiempo total del generador ni demuestran equivalencia visual. La regresión local de V2.5.5 y su instalación limpia fueron aprobadas según los registros compartidos.

## 9. Estructura del proyecto

```text
RetoLecturaAnual/
├── generar.py
├── interfaz.py
├── compilar.ps1
├── version_info.txt
├── README.md
├── CHANGELOG.md
├── ROADMAP.md
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── requirements-build.txt
├── assets/
├── config/
│   ├── actualizacion.json
│   ├── general.json
│   ├── estilo.json
│   ├── exportacion.json
│   └── estilos/
│       ├── impresion.json
│       ├── minimalista.json
│       ├── olivo.json
│       └── pergamino.json
├── data/
│   ├── estructura_biblica_rvr1960.json
│   ├── plan_tradicional_bisiesto.json
│   ├── plan_cronologico_bisiesto.json
│   ├── plan_tematico_bisiesto.json
│   ├── plan_seis_meses_bisiesto.json
│   └── plan_tradicional_2_anios_bisiesto.json
├── src/
│   ├── metadata.py
│   ├── actualizador.py
│   ├── inicializacion.py
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── ventana.py
│   │   ├── acerca.py
│   │   └── preferencias.py
│   ├── calendario.py
│   ├── catalogo.py
│   ├── configuracion.py
│   ├── constantes.py
│   ├── motor.py
│   ├── exportar.py
│   ├── referencias.py
│   ├── render.py
│   └── validador.py
├── tests/
│   ├── test_calendario.py
│   ├── test_catalogo.py
│   ├── test_cli.py
│   ├── test_configuracion.py
│   ├── test_motor.py
│   ├── test_exportacion.py
│   └── test_referencias.py
└── output/
```

## 10. Arquitectura

| Módulo | Responsabilidad |
|---|---|
| generar.py | CLI |
| interfaz.py | Entrada GUI |
| src/gui/ventana.py | Ventana Tkinter/ttk |
| motor.py | API, validación, coordinación y eventos |
| catalogo.py | Descubrimiento de planes y estilos |
| configuracion.py | Rutas y valores predeterminados |
| metadata.py | Identidad y versión |
| actualizador.py | Sincronización de datos |
| inicializacion.py | Preparación de recursos locales |
| src/gui/acerca.py | Diálogo Acerca de |
| constantes.py | Nombres de meses y días |
| calendario.py | Planes, fechas y bloques |
| referencias.py | Referencias bíblicas |
| render.py | Composición gráfica con Pillow |
| exportar.py | PNG, WebP, PDF y ZIP |
| validador.py | Validación de planes |

Flujo: CLI o GUI → API del motor → configuración y catálogos → renderizado → exportación → ZIP opcional.

### API interna

```python
from src.motor import crear_solicitud, generar

solicitud = crear_solicitud(plan="tematico", anio=2027, mes=3,
                            estilo="olivo", formatos=("pdf",), zip=False)
resultado = generar(solicitud)
print(resultado.archivos)
```

`generar` acepta un callback `notificar` para eventos. La API es síncrona y comunica errores mediante excepciones. Los archivos ya generados pueden permanecer si falla una operación posterior. Los catálogos se descubren desde JSON; `--help` y `--version` no requieren consultarlos.

## 11. Pruebas

```powershell
python -m unittest discover -s tests -v
python -m pip check
python generar.py --version
```

Registros locales del 3 de diciembre de 2026: V2.5.5, 32/32 pruebas aprobadas en 11.600 s; instalación limpia, 32/32 en 18.242 s y `pip check` sin incompatibilidades. V2.5.6-A: versión 2.5.6 y 7/7 pruebas CLI aprobadas en 0.847 s. Tras reconstruir el entorno con Python 3.15.2, V2.5.6 aprobó las 32 pruebas en 12.421 s; `pip check` informó que no había dependencias incompatibles y la CLI confirmó la versión 2.5.6.

Registro local de V2.6-D4: 42/42 pruebas aprobadas en 9.169 s antes del cambio de identificador a 2.6.0.

## 12. Limitaciones y estado

- CLI, API interna y GUI implementadas; distribución V3.0.0 pendiente de validación final.
- Apariencia dependiente de las fuentes disponibles.
- Auditoría hermenéutica, literaria e histórica pospuesta.
- Equivalencia visual M2-Q90 no demostrada; optimizaciones ZIP adicionales pospuestas.
- Incidencia de codificación en captura PowerShell, causa no confirmada.
- Compatibilidad fuera de Windows no validada.

| Etapa | Estado |
|---|---|
| V2.5.1 | Cierre con auditoría pendiente |
| V2.5.2 | Años bisiestos: cerrada |
| V2.5.3 | Motor y CLI: cerrada |
| V2.5.4 | Exportaciones: cerrada dentro del alcance acordado |
| V2.5.5 | Documentación y dependencias: cerrada |
| V2.5.6 | Consolidación estable: cerrada |
| V2.6 | Arquitectura reutilizable: cierre de código |
| V2.7 | GUI básica: implementada |
| V2.8 | Experiencia de usuario: implementada |
| V2.9 | Distribución autónoma: validada en 2.9.0 |
| V2.9.1 | Sincronización validada desde código fuente |
| V3.0 | Identidad y documentación consolidadas; compilación pendiente |

Los calendarios generados se guardan en `output/`. El entorno virtual, las cachés y los resultados generados quedan fuera del control de versiones según `.gitignore`. Los respaldos y evidencias históricas se conservan fuera del proyecto activo. Git no registra carpetas vacías; se puede usar `.gitkeep` para conservarlas.

No se ha definido una licencia de distribución.

## Distribución V3.0.0

En Windows, con el entorno virtual activo, instalar `requirements-build.txt` y ejecutar ` .\compilar.ps1 -Modo todos` (o `onedir` / `onefile`). Las salidas se crean en `dist-onedir-300` y `dist-onefile-300`, separadas de las compilaciones anteriores. El EXE incluye recursos iniciales y los copia junto al ejecutable cuando faltan. Usar una carpeta con permisos de escritura; las preferencias y calendarios quedan allí. No se reemplazan recursos existentes. El modo onedir requiere su carpeta completa; onefile puede distribuirse inicialmente como EXE solo. La versión 2.9.0 se probó en Windows; la compilación y validación de 3.0.0 están pendientes.

## Actualización de datos

El menú Datos permite buscar e instalar actualizaciones y activar la consulta al iniciar (opcional). El origen se configura en `config/actualizacion.json`. Los JSON incluidos permiten trabajar sin conexión. El actualizador compara SHA-256 y valida el conjunto candidato antes de instalar cambios; conserva los planes locales retirados del catálogo remoto.

```powershell
python -m src.actualizador
python -m src.actualizador --aplicar
```

La primera orden consulta sin instalar; la segunda aplica cambios. Evitar ejecutar actualizaciones desde procesos simultáneos. Repositorio: https://github.com/rxenesis/RetoLecturaAnual-Data. Datos iniciales: 1.0.0.

## V3.0.0 — Dandelion Dawn

Ayuda → Acerca de (Ctrl+Alt+A) muestra la identidad y dedicatoria. Los metadatos están en `src/metadata.py`. Compilar con `./compilar.ps1 -Modo todos` en PowerShell: salidas `dist-onedir-300` y `dist-onefile-300`. Validación Windows pendiente.
