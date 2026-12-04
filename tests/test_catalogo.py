import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.catalogo import listar_planes, listar_estilos, obtener_estilo, cargar_config_estilo
from src.configuracion import DIR_DATA, ARCHIVO_ESTILO


class CatalogoTest(unittest.TestCase):
    def test_descubrimiento_planes(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            plan = json.loads((DIR_DATA / 'plan_tradicional_bisiesto.json').read_text(encoding='utf-8-sig'))
            plan['id'] = 'nuevo'
            ruta = raiz / 'plan_nuevo_bisiesto.json'
            ruta.write_text(json.dumps(plan), encoding='utf-8')
            self.assertEqual([p.id for p in listar_planes(raiz)], ['nuevo'])
            (raiz / 'plan_duplicado_bisiesto.json').write_bytes(ruta.read_bytes())
            with self.assertRaisesRegex(ValueError, 'duplicado'):
                listar_planes(raiz)

    def test_descubrimiento_estilos(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / 'nuevo.json').write_text('{}', encoding='utf-8')
            self.assertEqual([e.id for e in listar_estilos(raiz, archivo_base=ARCHIVO_ESTILO)], ['azul', 'nuevo'])

    def test_estilo_con_metadatos(self):
        info = obtener_estilo('olivo')
        self.assertEqual(cargar_config_estilo('olivo', info=info), cargar_config_estilo('olivo'))
        with self.assertRaises(ValueError):
            cargar_config_estilo('azul', info=info)
