import contextlib
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile
import generar


class CLITest(unittest.TestCase):
    def ejecutar(self, *args, codigo=None):
        salida = io.StringIO()
        with patch('sys.argv', ['generar.py', *args]), contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
            if codigo is None:
                generar.main()
            else:
                with self.assertRaises(SystemExit) as error:
                    generar.main()
                self.assertEqual(error.exception.code, codigo)
        return salida.getvalue()

    def test_version(self):
        self.assertIn(f'RetoLecturaAnual {generar.VERSION}', self.ejecutar('--version', codigo=0))

    def test_ayuda(self):
        texto = self.ejecutar('--help', codigo=0)
        for opcion in ('--salida', '--listar-planes', '--listar-estilos', '--version', 'Ejemplos:', 'todos'):
            self.assertIn(opcion, texto)

    def test_listar_planes(self):
        with patch.object(generar, 'generar') as render:
            texto = self.ejecutar('--listar-planes')
            self.assertEqual([linea.split(':')[0] for linea in texto.splitlines()], [p.id for p in generar.listar_planes()])
            render.assert_not_called()

    def test_listar_estilos(self):
        with patch.object(generar, 'generar') as render:
            self.assertEqual(self.ejecutar('--listar-estilos').splitlines(), [e.id for e in generar.listar_estilos()])
            render.assert_not_called()

    def test_todos_y_salida(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp) / 'Mis calendarios'
            self.ejecutar('--plan', 'tematico', '--anio', '2027', '--mes', '1', '--salida', str(raiz), '--formato', 'todos', 'png', 'todos', '--zip')
            self.assertCountEqual([p.suffix for p in raiz.iterdir()], ['.png', '.webp', '.pdf', '.zip'])
            with ZipFile(next(raiz.glob('*.zip'))) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()), 3)

    def test_salida_invalida(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / 'archivo.txt'
            ruta.write_text('original')
            self.assertIn('directorio', self.ejecutar('--salida', str(ruta), codigo=2))
            self.assertEqual(ruta.read_text(), 'original')

    def test_consultas_incompatibles(self):
        self.ejecutar('--listar-planes', '--listar-estilos', codigo=2)

    def test_opciones_negativas(self):
        args = generar.crear_parser().parse_args(['--no-todo', '--no-zip'])
        self.assertIs(args.todo, False)
        self.assertIs(args.zip, False)

    def test_consultas_sin_catalogos(self):
        with patch.object(generar, 'listar_planes', side_effect=OSError), patch.object(generar, 'listar_estilos', side_effect=OSError):
            self.ejecutar('--version', codigo=0)
            self.ejecutar('--help', codigo=0)
