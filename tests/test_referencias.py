"""Pruebas de equivalencia de referencias, sin modificar los planes."""
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from src.referencias import indice, referencias, visual
from src.validador import cargar_json, validar_plan

class ReferenciasTest(unittest.TestCase):
    def test_ejemplos(self):
        casos = {
            'Génesis 1:1-31': 'Génesis 1',
            'Génesis 1:1-31; Génesis 2:1-25': 'Génesis 1-2',
            'Génesis 2:11-25; Génesis 3:1-24': 'Génesis 2:11-25; Génesis 3',
            'Génesis 2:1-10': 'Génesis 2:1-10',
            '': '',
        }
        for entrada, salida in casos.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(referencias(entrada), salida)

    def test_visual(self):
        self.assertEqual(visual('Génesis 1:1-31; Génesis 2:1-10'), ['Génesis 1; 2:1-10'])

    def test_invalidas(self):
        for s in ('Génesis 99', 'Génesis 1:1-99'):
            with self.subTest(s=s), self.assertRaises(ValueError):
                referencias(s)

    def test_planes(self):
        b = indice()
        rutas = sorted((BASE/'data').glob('plan_*.json'))
        self.assertEqual(len(rutas), 5)
        for ruta in rutas:
            plan = cargar_json(ruta)
            with self.subTest(plan=ruta.name):
                self.assertEqual(validar_plan(plan,b)['errores'], [])
            for anio, bloque in plan['anios'].items():
                for tipo in ('lecturas','bisiesto'):
                    for fecha, lectura in bloque[tipo].items():
                        with self.subTest(plan=ruta.name, anio=anio,tipo=tipo,fecha=fecha):
                            self.assertEqual(b.expandir(lectura), b.expandir(referencias(lectura)))

if __name__ == '__main__':
    unittest.main(verbosity=2)
