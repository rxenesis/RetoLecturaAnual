import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from dataclasses import replace
from src import motor
from src.configuracion import obtener_predeterminados


class MotorTest(unittest.TestCase):
    def test_prioridad_api(self):
        def predeterminados(*, overrides):
            return obtener_predeterminados(overrides={'anual': True, 'zip': True, **overrides})
        with patch.object(motor, 'obtener_predeterminados', side_effect=predeterminados):
            solicitud = motor.crear_solicitud(plan='tematico', anio=2027, mes=3, zip=False, formatos='todos')
        self.assertEqual(solicitud.mes, 3)
        self.assertFalse(solicitud.anual)
        self.assertFalse(solicitud.zip)
        self.assertEqual(solicitud.formatos, ('png', 'webp', 'pdf'))

    def test_validacion(self):
        with self.assertRaises(ValueError):
            motor.crear_solicitud(anual=True, mes=3)
        solicitud = motor.crear_solicitud(plan='tematico', anio=2027, mes=3)
        with self.assertRaises(ValueError):
            motor.validar_solicitud(replace(solicitud, anio_lectura=2))

    def test_resultado_y_eventos(self):
        with TemporaryDirectory() as tmp:
            solicitud = motor.crear_solicitud(plan='tematico', anio=2027, mes=3, estilo='olivo', formatos='png', zip=False, salida=tmp)
            eventos = []
            with patch.object(motor, 'obtener_plan', wraps=motor.obtener_plan) as plan, patch.object(motor, 'obtener_estilo', wraps=motor.obtener_estilo) as estilo:
                resultado = motor.generar(solicitud, notificar=eventos.append)
                plan.assert_called_once_with('tematico')
                estilo.assert_called_once_with('olivo')
            self.assertEqual(resultado.meses_generados, (3,))
            self.assertEqual(len(resultado.archivos), 1)
            self.assertTrue(resultado.archivos[0].is_file())
            self.assertIsNone(resultado.paquete_zip)
            self.assertEqual(eventos[0].etapa, 'inicio')
            self.assertEqual(eventos[-1].etapa, 'finalizado')
            self.assertEqual(eventos[-1].completados, 1)
