# ROADMAP — RetoLecturaAnual

**Punto de partida:** motor 2.6.0.  
**Fecha:** 2026-12-04.  
**Estado:** V3.0.0 RC — Dandelion Dawn; compilaciones y regresión completadas; cierre documental y validación de distribución.

## 1. Objetivo

Evolucionar el generador CLI de calendarios de lectura bíblica hacia una aplicación gráfica distribuible, reutilizando el motor existente y preservando la compatibilidad de los planes, estilos y exportaciones.

## 2. Base de desarrollo

- Motor 2.6.0; Python 3.15.2 en Windows.
- Dependencias directas: Pillow 13.0.0, ReportLab 5.1.3 y pypdf 6.21.4 (pruebas).
- Registro local V2.6-D4: 42/42 pruebas en 9.169 s; el último `pip check` comunicado corresponde a V2.5.6.
- Cinco planes, cinco estilos, generación mensual/anual, años bisiestos, bloques bienales y exportaciones PNG, WebP, PDF y ZIP.
- Configuración y planes JSON; CLI existente como interfaz que debe conservarse.

## 3. V2.5.6 — Cierre de consolidación

- [x] A. Actualización del identificador del motor.
- [x] B. Preparación de documentación y dependencias, incluida la migración a Python 3.15.2.
- [x] C. Incorporación y aprobación de ROADMAP.md.
- [x] D. Respaldo limpio definitivo, sin entornos virtuales, cachés ni resultados generados.

La sustitución local de los documentos de B no ha sido comprobada independientemente.

## 4. V2.6 — Arquitectura reutilizable (implementada)

- [x] Revisar el flujo de coordinación existente en generar.py.
- [x] Definir una interfaz interna para solicitar una generación y recibir sus resultados.
- [x] Extraer únicamente la lógica de coordinación que necesiten compartir CLI y GUI.
- [x] Conservar los módulos existentes de calendario, referencias, renderizado, exportación y validación.
- [x] Separar mensajes de consola de los resultados y errores del motor.

**Criterio de cierre:** una generación puede invocarse desde Python sin depender de argparse; la CLI conserva su comportamiento y pasan las pruebas pertinentes.

## 5. V2.7 — Interfaz gráfica básica (implementada)

- [x] Elegir Tkinter/ttk; Tk 9.0 confirmado en Windows.
- [x] Crear ventana principal y controles de plan, año, mes, bloque, estilo, formato, ZIP y salida.
- [x] Integrar generación mensual y anual mediante la interfaz interna.
- [x] Validar entradas y mostrar resultados y errores comprensibles.

**Criterio de cierre:** generar calendarios desde la interfaz sin duplicar la lógica del motor.

## 6. V2.8 — Experiencia de usuario (implementada)

- [x] Vista previa del calendario.
- [x] Indicador de progreso y ejecución que no bloquee la interfaz.
- [x] Preferencias persistentes de usuario, separadas de los planes y estilos originales.
- [x] Acceso al directorio de salida y a los archivos generados.
- [ ] Revisar accesibilidad, mensajes y comportamiento ante errores.

**Criterio de cierre:** flujo completo de selección, vista previa, generación y acceso a resultados desde la GUI.

## 7. V2.9 — Distribución (implementada; validación final pendiente)

- [x] Seleccionar herramienta de empaquetado compatible con el intérprete y biblioteca gráfica elegidos.
- [x] Incluir configuraciones, planes y recursos iniciales.
- [ ] Revisar permisos y avisos de fuentes y demás recursos de terceros.
- [x] Definir licencia del código propio: GPL-3.0-or-later.
- [ ] Revisar obligaciones de distribución de dependencias y código fuente correspondiente.
- [ ] Probar el paquete en un entorno Windows limpio, sin depender del venv de desarrollo.
- [x] Preparar documentación de instalación y uso.

**Criterio de cierre:** versión candidata portable (onedir y onefile) que genere calendarios correctamente en el entorno objetivo.

## 8. V3.0 — Aplicación gráfica estable (propuesta)

- [ ] Resolver defectos bloqueantes de la versión candidata.
- [ ] Ejecutar regresión final del motor y pruebas de los flujos principales de GUI.
- [ ] Consolidar README, CHANGELOG y requisitos de distribución.
- [ ] Crear respaldo de código y paquete de distribución versionados.

**Criterio de cierre:** aplicación gráfica utilizable, con motor y CLI conservados, documentación y paquete de distribución comprobados dentro del alcance definido.

## 9. Pendientes independientes

| Pendiente | Tratamiento propuesto |
|---|---|
| Auditoría hermenéutica, literaria e histórica de planes | Pospuesta; revisión editorial independiente, no declarada completa |
| Equivalencia visual WebP M2-Q90 frente a M6-Q90 | No demostrada; investigar solo si resulta necesario |
| Optimización ZIP por formato | Baja prioridad |
| Paralelización del motor | Evaluar únicamente ante una necesidad concreta |
| Incidencia de codificación de PowerShell | Revisar si afecta el uso |
| Compatibilidad fuera de Windows | No validada; fuera del alcance inicial propuesto |
| QR, nuevos estilos y personalización avanzada | Ideas para evaluación posterior, no compromisos de entrega |

## 10. Política de desarrollo

1. Priorizar funcionalidades y cambios concretos sobre campañas de medición repetitivas.
2. Realizar cambios incrementales y pruebas proporcionales al alcance modificado.
3. Reutilizar las 42 pruebas existentes; ampliar cobertura cuando se introduzcan comportamientos nuevos.
4. Ejecutar regresiones completas en hitos relevantes, cambios de dependencias o intérprete y antes de distribuir.
5. No cambiar planes, estilos ni parámetros de exportación sin una decisión explícita.
6. Mantener CHANGELOG para cambios realizados, README para uso vigente y ROADMAP para trabajo futuro.
7. Conservar respaldos y evidencias fuera del proyecto activo.

## 11. Próxima acción

Completar las comprobaciones pendientes de C1 y C2, revisar permisos de terceros y preparar paquetes limpios para publicación.

## 12. V2.9.1 — Distribución de datos

- [x] A. Repositorio público y manifiesto.
- [x] B. Motor de sincronización.
- [x] C. Integración gráfica.
- [ ] D. Validación de sincronización desde el EXE; trasladada al cierre de V3.0.0 (recuperación de plan validada desde fuente).


## V3.0.0 RC — Dandelion Dawn

- [x] V3.0-A. Identidad, metadatos y diálogo Acerca de.
- [x] V3.0-B1. Consolidación del código fuente.
- [x] V3.0-B2. Documentación y fecha oficial de lanzamiento.
- [x] V3.0-B3. Compilación onedir y onefile.
- [ ] V3.0-C1. Validación final de distribución.
  - [x] Regresión: 42/42 pruebas.
  - [x] Onefile aislado: recursos, generación anual y preferencias.
  - [ ] Confirmar generación Onedir.
  - [ ] Probar en Windows sin Python.
- [ ] V3.0-C2. Sincronización desde el EXE, recuperación de datos e incorporación de un plan nuevo.
- [ ] V3.0-Final. Respaldo y distribución estable.
  - [x] Elegir GPL-3.0-or-later para el código propio.
  - [ ] Confirmar revisión de documentación y permisos de terceros.
  - [ ] Preparar paquetes limpios y SHA-256.
  - [ ] Crear etiqueta y GitHub Release.

Evidencia previa: V2.9.0 generó 12 PNG desde una copia aislada del EXE en el equipo de desarrollo. V2.9.1 recuperó el plan cronológico desde GitHub con SHA-256 coincidente. Estas comprobaciones no sustituyen la validación final de V3.0.0.

Fecha prevista de lanzamiento: 05/Diciembre/2026. Liberación efectiva pendiente de validación final.
