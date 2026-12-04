import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
from PIL import Image
from pypdf import PdfReader
import generar
from src.calendario import cargar_plan
from src.render import renderizar_calendario
from src.exportar import cargar_config_exportacion, exportar_zip

BASE=Path(__file__).resolve().parents[1]

class ExportacionTest(unittest.TestCase):
    def test_estilos(self):
        plan=cargar_plan(BASE/'data/plan_tematico_bisiesto.json')
        cfg=json.loads((BASE/'config/estilo.json').read_text(encoding='utf-8-sig'))
        for estilo in ('azul','olivo','pergamino','minimalista','impresion'):
            with self.subTest(estilo=estilo), renderizar_calendario(2027,1,plan,1,estilo) as im:
                self.assertEqual(im.size,(cfg['ancho'],cfg['alto']))
                self.assertEqual(im.mode,'RGB')

    def ejecutar(self, raiz, *args):
        with patch('sys.argv', ['generar.py', *args, '--salida', str(raiz/'output')]):
            generar.main()
        return raiz/'output'

    def test_mensual_y_anual(self):
        for anual in (False,True):
            with self.subTest(anual=anual), TemporaryDirectory() as tmp:
                out=self.ejecutar(Path(tmp),'--plan','tematico','--anio','2027',*(['--todo'] if anual else ['--mes','1']),'--formato','png','webp','pdf','--zip')
                n=12 if anual else 1
                archivos=list(out.iterdir())
                self.assertEqual(len(archivos),2*n+2)
                for ext in ('png','webp'):
                    imagenes=list(out.glob('*.'+ext)); self.assertEqual(len(imagenes),n)
                    for ruta in imagenes:
                        with Image.open(ruta) as im:
                            self.assertEqual(im.format,ext.upper()); im.load()
                            cfg=json.loads((BASE/'config/estilo.json').read_text(encoding='utf-8-sig'))
                            self.assertEqual(im.size,(cfg['ancho'],cfg['alto']))
                pdf=next(out.glob('*.pdf'))
                with pdf.open('rb') as f:
                    paginas=PdfReader(f).pages
                    self.assertEqual(len(paginas),n)
                    from reportlab.lib.pagesizes import A4,letter,landscape
                    cfg=cargar_config_exportacion(BASE/'config/exportacion.json')
                    w,h=landscape(A4 if cfg['pdf']['papel']=='A4' else letter)
                    for p in paginas:
                        self.assertAlmostEqual(float(p.mediabox.width),w,places=2)
                        self.assertAlmostEqual(float(p.mediabox.height),h,places=2)
                with ZipFile(next(out.glob('*.zip'))) as z:
                    self.assertIsNone(z.testzip())
                    esperados={f'{p.suffix[1:]}/{p.name}':p for p in archivos if p.suffix!='.zip'}
                    self.assertCountEqual(z.namelist(),esperados.keys())
                    for nombre,p in esperados.items(): self.assertEqual(z.read(nombre),p.read_bytes())

    def test_sin_zip(self):
        with TemporaryDirectory() as tmp:
            out=self.ejecutar(Path(tmp),'--plan','tradicional_2_anios','--anio','2028','--mes','2','--anio-lectura','2','--estilo','olivo','--formato','png','png')
            self.assertEqual([p.name for p in out.iterdir()],['2028-02-febrero-tradicional_2_anios-bloque-2-olivo.png'])

    def test_argumentos_invalidos(self):
        import contextlib,io
        for args in (['--todo','--mes','1'],['--mes','13'],['--anio','1'],['--plan','inexistente'],['--formato','jpg'],['--anio-lectura','2','--plan','tematico']):
            with self.subTest(args=args), patch('sys.argv',['generar.py',*args]), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
                generar.main()
            self.assertEqual(e.exception.code,2)

    def test_zip_colision_nombres(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            a = raiz / 'carpeta_A'
            b = raiz / 'carpeta_B'

            a.mkdir()
            b.mkdir()

            primero = a / 'enero.png'
            segundo = b / 'enero.png'

            primero.write_bytes(b'Contenido A')
            segundo.write_bytes(b'Contenido B')

            ruta = raiz / 'colision.zip'

            with self.assertRaisesRegex(
                ValueError,
                'Nombre interno duplicado:'
            ):
                exportar_zip(
                    [primero, segundo],
                    ruta
                )

            self.assertFalse(ruta.exists())

    def test_zip_rutas_repetidas(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            archivo = raiz / 'enero.png'
            archivo.write_bytes(b'Contenido original')

            ruta = raiz / 'repetido.zip'

            exportar_zip(
                [archivo, archivo, archivo],
                ruta
            )

            with ZipFile(ruta) as z:
                self.assertIsNone(z.testzip())

                self.assertEqual(
                    z.namelist(),
                    ['png/enero.png']
                )

                self.assertEqual(
                    z.read('png/enero.png'),
                    archivo.read_bytes()
                )

    def test_zip_colision_conserva_previo(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            a = raiz / 'carpeta_A'
            b = raiz / 'carpeta_B'

            a.mkdir()
            b.mkdir()

            primero = a / 'enero.png'
            segundo = b / 'enero.png'

            primero.write_bytes(b'Contenido A')
            segundo.write_bytes(b'Contenido B')

            ruta = raiz / 'preexistente.zip'

            exportar_zip([primero], ruta)

            contenido_previo = ruta.read_bytes()

            with self.assertRaisesRegex(
                ValueError,
                'Nombre interno duplicado:'
            ):
                exportar_zip(
                    [primero, segundo],
                    ruta
                )

            self.assertTrue(ruta.exists())

            self.assertEqual(
                ruta.read_bytes(),
                contenido_previo
            )

            with ZipFile(ruta) as z:
                self.assertIsNone(z.testzip())

                self.assertEqual(
                    z.namelist(),
                    ['png/enero.png']
                )

                self.assertEqual(
                    z.read('png/enero.png'),
                    b'Contenido A'
                )

    def test_zip_colision_sin_temporales(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)

            a = raiz / 'carpeta_A'
            b = raiz / 'carpeta_B'
            destino = raiz / 'destino'

            a.mkdir()
            b.mkdir()
            destino.mkdir()

            primero = a / 'enero.png'
            segundo = b / 'enero.png'

            primero.write_bytes(b'Contenido A')
            segundo.write_bytes(b'Contenido B')

            ruta = destino / 'colision.zip'

            with self.assertRaisesRegex(
                ValueError,
                'Nombre interno duplicado:'
            ):
                exportar_zip(
                    [primero, segundo],
                    ruta
                )

            self.assertFalse(ruta.exists())

            self.assertEqual(
                list(destino.iterdir()),
                []
            )

            self.assertEqual(
                list(raiz.rglob('*.tmp')),
                []
            )

    def _comprobar_reintentos_zip(
        self, errores, esperas_esperadas,
        excepcion_esperada=None, previo=False
    ):
        import hashlib

        replace_original = Path.replace

        with TemporaryDirectory() as temporal:

            raiz = Path(temporal)

            archivo = raiz / "referencia.png"
            archivo.write_bytes(b"RLA-ZIP-002-ORIGINAL")

            salida = raiz / "salida"
            salida.mkdir()

            destino = salida / "referencia.zip"

            if previo:
                exportar_zip([archivo], destino)
                contenido_previo = destino.read_bytes()
            else:
                contenido_previo = None

            # El contenido nuevo difiere del ZIP previo.
            archivo.write_bytes(b"RLA-ZIP-002-NUEVO")

            hash_original = hashlib.sha256(
                archivo.read_bytes()
            ).hexdigest()

            intentos = []

            def replace_simulado(self_path, target):
                indice = len(intentos)
                intentos.append(1)

                if indice < len(errores):
                    error = errores[indice]

                    if isinstance(error, int):
                        excepcion = PermissionError(
                            f"WinError simulado: {error}"
                        )
                        excepcion.winerror = error
                        raise excepcion

                    raise error

                return replace_original(
                    self_path, target
                )

            with patch.object(
                Path, "replace", new=replace_simulado
            ), patch("time.sleep") as dormir:

                if excepcion_esperada is None:
                    resultado = exportar_zip(
                        [archivo], destino
                    )
                    self.assertEqual(resultado, destino)

                else:
                    with self.assertRaises(
                        excepcion_esperada
                    ) as contexto:

                        exportar_zip(
                            [archivo], destino
                        )

                    self.assertIs(
                        type(contexto.exception),
                        excepcion_esperada
                    )

                    if isinstance(errores[-1], int):
                        self.assertEqual(
                            getattr(
                                contexto.exception,
                                "winerror",
                                None
                            ),
                            errores[-1]
                        )

                esperas = [
                    llamada.args[0]
                    for llamada in dormir.call_args_list
                ]

                self.assertEqual(
                    esperas, esperas_esperadas
                )

            self.assertEqual(
                len(intentos),
                len(esperas_esperadas) + 1
            )

            self.assertEqual(
                hashlib.sha256(
                    archivo.read_bytes()
                ).hexdigest(),
                hash_original
            )

            self.assertEqual(
                list(salida.glob("*.tmp")),
                []
            )

            if excepcion_esperada is None:

                self.assertTrue(destino.is_file())

                with ZipFile(destino) as paquete:
                    self.assertIsNone(paquete.testzip())

                    self.assertEqual(
                        paquete.namelist(),
                        ["png/referencia.png"]
                    )

                    self.assertEqual(
                        paquete.read("png/referencia.png"),
                        archivo.read_bytes()
                    )

            elif previo:

                self.assertTrue(destino.is_file())

                self.assertEqual(
                    destino.read_bytes(),
                    contenido_previo
                )

                with ZipFile(destino) as paquete:
                    self.assertIsNone(paquete.testzip())

                    self.assertEqual(
                        paquete.read("png/referencia.png"),
                        b"RLA-ZIP-002-ORIGINAL"
                    )

            else:
                self.assertFalse(destino.exists())

            esperados = (
                {destino.name}
                if excepcion_esperada is None or previo
                else set()
            )

            self.assertEqual(
                {a.name for a in salida.iterdir()},
                esperados
            )

    def test_zip_exito_inmediato(self):
        self._comprobar_reintentos_zip([], [])

    def test_zip_errores_recuperables(self):
        for codigo in (5, 32, 33):
            with self.subTest(winerror=codigo):
                self._comprobar_reintentos_zip(
                    [codigo], [0.1]
                )

    def test_zip_recuperacion_limite(self):
        esperas = [0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
        errores = [5, 32, 33, 5, 32, 33]

        for cantidad in (5, 6):
            with self.subTest(
                intento=cantidad + 1
            ):
                self._comprobar_reintentos_zip(
                    errores[:cantidad],
                    esperas[:cantidad]
                )

    def test_zip_errores_no_recuperables(self):
        casos = [
            (1314, PermissionError),
            (
                PermissionError("Sin WinError"),
                PermissionError
            ),
            (
                OSError("Error no recuperable"),
                OSError
            ),
        ]

        for error, tipo in casos:
            with self.subTest(error=str(error)):
                self._comprobar_reintentos_zip(
                    [error], [], tipo
                )

    def test_zip_agotamiento_con_previo(self):
        for codigo in (5, 32, 33):
            with self.subTest(winerror=codigo):
                self._comprobar_reintentos_zip(
                    [codigo] * 7,
                    [0.1, 0.2, 0.4, 0.8, 1.6, 3.2],
                    PermissionError,
                    previo=True
                )

    def test_zip_agotamiento_sin_previo(self):
        for codigo in (5, 32, 33):
            with self.subTest(winerror=codigo):
                self._comprobar_reintentos_zip(
                    [codigo] * 7,
                    [0.1, 0.2, 0.4, 0.8, 1.6, 3.2],
                    PermissionError
                )

