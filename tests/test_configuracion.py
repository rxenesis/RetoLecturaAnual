import json
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from src.configuracion import BASE, cargar_config_general, obtener_predeterminados


class ConfiguracionTest(unittest.TestCase):
    def test_prioridad_y_fecha(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / 'general.json'
            cfg = cargar_config_general()
            cfg['predeterminados'].update(anio=None, mes=4, anual=True, zip=True, salida='output')
            ruta.write_text(json.dumps(cfg), encoding='utf-8')
            fecha = date(2027, 8, 1)
            anual = obtener_predeterminados(ruta, fecha=fecha)
            self.assertIsNone(anual['mes'])
            mensual = obtener_predeterminados(ruta, fecha=fecha, overrides={'anual': False, 'zip': False})
            self.assertEqual((mensual['anio'], mensual['mes']), (2027, 4))
            self.assertIs(mensual['zip'], False)
            self.assertEqual(mensual['salida'], BASE / 'output')

    def test_configuracion_invalida(self):
        with TemporaryDirectory() as tmp:
            ruta = Path(tmp) / 'general.json'
            for cambios in ({'extra': 1}, {'zip': 'false'}, {'formatos': 123}):
                with self.subTest(cambios=cambios):
                    cfg = cargar_config_general()
                    cfg['predeterminados'].update(cambios)
                    ruta.write_text(json.dumps(cfg), encoding='utf-8')
                    with self.assertRaises((ValueError, TypeError)):
                        obtener_predeterminados(ruta)
