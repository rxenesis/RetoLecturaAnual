<div align="center">
  <img src="docs/images/icono.png" width="96" alt="Icono de Reto Lectura Anual">
  <h1>Reto Lectura Anual</h1>
  <h2><em>Dandelion Dawn</em></h2>
  <p>Versión 3.0.0</p>
  <p>
    <img src="https://img.shields.io/badge/versi%C3%B3n-3.0.0-blue" alt="Versión 3.0.0">
    <img src="https://img.shields.io/badge/Python-3.15.2-blue" alt="Python 3.15.2">
    <img src="https://img.shields.io/badge/plataforma-Windows-blue" alt="Windows">
    <img src="https://img.shields.io/badge/Biblia-RVR1960-green" alt="RVR1960">
    <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-GPL--3.0--or--later-green" alt="GPL v3 o posterior"></a>
  </p>
  <p>Generador de calendarios de lectura bíblica.</p>
  <img src="docs/images/interfaz.webp" width="960" alt="Ventana principal con vista previa de enero de 2027, estilo olivo">
  <p><a href="https://github.com/rxenesis/RetoLecturaAnual/releases">Descargar aplicación</a> · <a href="https://github.com/rxenesis/RetoLecturaAnual-Data">Ver planes de lectura</a></p>
  <p><em>Desarrollado para servir.</em></p>
</div>

Generador de calendarios de lectura bíblica mensuales y anuales, con planes y estilos configurables mediante JSON. Su propósito es facilitar la planificación y el seguimiento de la lectura de las Escrituras.

**Referencia bíblica:** Reina-Valera 1960.  
**Fecha prevista de lanzamiento:** 5 de diciembre de 2026.  
**Estado:** Release Candidate; compilación y regresión completadas, validación de distribución pendiente.  
**Licencia:** [GNU GPL v3 o posterior](LICENSE).

[Versiones y descargas](https://github.com/rxenesis/RetoLecturaAnual/releases) · [Repositorio de datos](https://github.com/rxenesis/RetoLecturaAnual-Data) · [Historial de cambios](CHANGELOG.md) · [Hoja de ruta](ROADMAP.md)

## 1. Características

- Cinco planes de lectura iniciales y cinco estilos gráficos.
- Vista previa, zoom, progreso, preferencias persistentes y sincronización de planes desde GitHub.
- Años normales y bisiestos; selección de bloque para planes plurianuales.
- Calendarios con casillas de seguimiento.
- Exportación PNG, WebP y PDF mensual o anual; empaquetado ZIP opcional.
- Interfaz gráfica Tkinter/ttk y CLI, directorio de salida configurable y pruebas automatizadas.

## 2. Descarga e instalación

Las distribuciones para Windows se publicarán en [GitHub Releases](https://github.com/rxenesis/RetoLecturaAnual/releases) cuando concluya la validación final.

| Modalidad | Distribución |
|---|---|
| Onefile | Ejecutable único. |
| Onedir | Carpeta completa con el ejecutable y sus dependencias. |

Ambas modalidades están diseñadas para funcionar sin instalar Python por separado. Coloca la aplicación en una carpeta con permisos de escritura. En el modo onedir, conserva todos los archivos de la distribución juntos.

Los recursos iniciales se copian junto al ejecutable cuando faltan. Las preferencias y los calendarios se guardan localmente.

## 3. Uso de la aplicación

Abre la aplicación, selecciona el plan, año, mes o generación anual, estilo y formatos de salida. Para los planes plurianuales, selecciona también el bloque de lectura.

Utiliza la vista previa para revisar el calendario y pulsa **Generar calendario**. Espera a que termine la generación antes de cerrar la aplicación. Al finalizar, puedes abrir el directorio de salida desde la interfaz.

La aplicación también dispone de una interfaz de línea de comandos (CLI).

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

## 6. Exportación

La resolución gráfica predeterminada es 1920 × 1357 píxeles. PNG conserva los píxeles sin pérdida; WebP utiliza compresión con pérdida en la configuración predeterminada. PDF admite A4 y Carta en orientación horizontal.

Configuración de exportación predeterminada (`config/exportacion.json`):

```json
{
  "png": {"dpi": 232, "optimize": false},
  "webp": {"quality": 90, "lossless": false, "method": 2},
  "pdf": {"papel": "A4", "margen_mm": 0}
}
```

Una exportación anual completa genera 12 PNG, 12 WebP y un PDF de 12 páginas. Con `--zip` se añade un paquete con 25 entradas, organizadas en `png/`, `webp/` y `pdf/`. El empaquetado utiliza `ZIP_DEFLATED`.

### Ejemplo de calendario generado

<p align="center"><img src="docs/images/calendario-ejemplo.webp" width="850" alt="Calendario de enero de 2027, plan temático, estilo olivo"></p>

*Enero de 2027 · Plan temático · Estilo olivo.*

## 7. Actualización de datos

El menú Datos permite buscar e instalar actualizaciones y activar la consulta al iniciar (opcional). El origen se configura en `config/actualizacion.json`. Los JSON incluidos permiten trabajar sin conexión. El actualizador compara SHA-256 y valida el conjunto candidato antes de instalar cambios; conserva los planes locales retirados del catálogo remoto.

```powershell
python -m src.actualizador
python -m src.actualizador --aplicar
```

La primera orden consulta sin instalar; la segunda aplica cambios. Evitar ejecutar actualizaciones desde procesos simultáneos. El [repositorio de datos](https://github.com/rxenesis/RetoLecturaAnual-Data) mantiene un versionado independiente del programa. Versión inicial de datos: 1.0.0.

## 8. Instalación desde código fuente

Entorno objetivo: Windows 10 u 11. Requisito de Python documentado: 3.14.10 o posterior; entorno de desarrollo: Python 3.15.2. La compatibilidad con la versión mínima en esta edición está pendiente de confirmación. El motor utiliza Pillow para imágenes y ReportLab para PDF; pypdf se utiliza en las pruebas. `unittest` pertenece a la biblioteca estándar. Se requieren fuentes TrueType (Arial o DejaVu Sans, o fuentes configuradas en `config/estilo.json`).

Desde PowerShell, en la raíz del proyecto:

```powershell
git clone https://github.com/rxenesis/RetoLecturaAnual.git
cd RetoLecturaAnual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Para desarrollo y pruebas, ejecutar además `python -m pip install -r requirements-dev.txt`. Las dependencias directas están fijadas; las transitivas no están completamente fijadas.


Para iniciar la interfaz gráfica: `python interfaz.py`. Comprueba la disponibilidad de Tcl/Tk con `python -m tkinter`.

## 9. Interfaz de línea de comandos

```powershell
python generar.py
python generar.py --help
python generar.py --version
python generar.py --listar-planes
python generar.py --listar-estilos
```


### Parámetros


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
| `--salida` | Directorio de salida | Carpeta Descargas del usuario |
| `--listar-planes` | Listar planes | — |
| `--listar-estilos` | Listar estilos | — |
| `--version` | Mostrar versión | — |
| `--help` | Mostrar ayuda | — |

`--todo` y `--mes` son incompatibles. La CLI tampoco combina `--no-todo` con `--mes`. Los valores predeterminados se leen de `config/general.json`; los argumentos explícitos tienen prioridad. Un mes explícito en la API selecciona generación mensual. Las rutas relativas de `--salida` se interpretan desde el directorio de trabajo actual.


### Ejemplos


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

## 10. Estructura del proyecto

```text
RetoLecturaAnual/
├── generar.py
├── interfaz.py
├── compilar.ps1
├── version_info.txt
├── README.md
├── CHANGELOG.md
├── ROADMAP.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── requirements-build.txt
├── docs/
│   └── images/  # Recursos de documentación
├── assets/
│   └── icono.ico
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
└── output/  # Directorio de salida opcional
```

## 11. Arquitectura y API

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
| src/gui/preferencias.py | Preferencias locales de la interfaz |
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

## 12. Pruebas

```powershell
python -m unittest discover -s tests -v
python -m pip check
python generar.py --version
```

Registro de V3.0.0: 42/42 pruebas aprobadas en 14.671 s, según la salida local compartida.

## 13. Compilación

Con el entorno virtual activo en Windows:

```powershell
python -m pip install -r requirements-build.txt
.\compilar.ps1 -Modo todos
```

También se puede seleccionar `-Modo onedir` o `-Modo onefile`.

Las salidas de esta versión se crean en `dist-onedir-300/` y `dist-onefile-300/`. No se reemplazan recursos locales existentes durante la inicialización de la aplicación. Ambas modalidades se compilaron correctamente en Windows con Python 3.15.2. La ejecución autónoma Onefile y la persistencia de preferencias fueron comprobadas en el equipo de desarrollo. Quedan pendientes la confirmación funcional Onedir, la prueba en Windows sin Python y la sincronización desde el EXE.

## 14. Documentación y soporte

- [CHANGELOG.md](CHANGELOG.md): historial de cambios.
- [ROADMAP.md](ROADMAP.md): planificación del desarrollo.
- [Repositorio de datos](https://github.com/rxenesis/RetoLecturaAnual-Data): planes y estructura bíblica.

Para informar de un problema, utiliza [GitHub Issues](https://github.com/rxenesis/RetoLecturaAnual/issues) si está habilitado e incluye la versión, los pasos para reproducirlo y el mensaje de error.

## 15. Autoría y licencia

<p align="center"><img src="docs/images/acerca-de.webp" width="350" alt="Diálogo Acerca de, Dandelion Dawn, versión 3.0.0"></p>

Desarrollado por **Rxenesis**.

*Desarrollado para servir.*

Copyright © 2026 Rxenesis.

El código propio se distribuye bajo GNU General Public License, versión 3 o (a elección del destinatario) cualquier versión posterior (`GPL-3.0-or-later`), sin garantía, conforme al texto de [LICENSE](LICENSE).

Las dependencias y los recursos de terceros conservan sus respectivas licencias. La GPL del código propio no concede derechos sobre traducciones bíblicas, fuentes u otros materiales ajenos. Antes de distribuir binarios deben revisarse sus avisos, permisos y las obligaciones de suministro del código fuente correspondiente.

