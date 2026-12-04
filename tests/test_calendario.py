
"""Pruebas integrales del motor de calendarios - V2.5.2."""

import unittest
from datetime import date, timedelta
from collections import Counter
from itertools import product
from pathlib import Path

from src.calendario import (
    cargar_plan,
    obtener_bloque,
    obtener_lectura,
    obtener_semanas,
)
from src.validador import Biblia


BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"

ANIOS_NORMALES = (1900, 2026, 2027, 2100)
ANIOS_BISIESTOS = (2000, 2028, 2400)

ANIOS = {
    1900: False,
    2000: True,
    2026: False,
    2027: False,
    2028: True,
    2100: False,
    2400: True,
}

# Jornadas normales, mes final, dia final, dias libres.
PLANES = {
    "tradicional": (365, 12, 31, 0),
    "cronologico": (365, 12, 31, 0),
    "tematico": (365, 12, 31, 0),
    "seis_meses": (184, 7, 3, 181),
    "tradicional_2_anios": (360, 12, 26, 5),
}

TRADICIONALES = {
    "tradicional",
    "seis_meses",
    "tradicional_2_anios",
}

CASOS_BIENALES = (
    (1899, 1900, False, False),
    (1900, 1901, False, False),
    (1999, 2000, False, True),
    (2000, 2001, True, False),
    (2026, 2027, False, False),
    (2027, 2028, False, True),
    (2028, 2029, True, False),
    (2099, 2100, False, False),
    (2100, 2101, False, False),
    (2399, 2400, False, True),
    (2400, 2401, True, False),
)


class CalendarioTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.biblia = Biblia(
            DATA / "estructura_biblica_rvr1960.json"
        )

        cls.orden = list(cls.biblia.orden)
        cls.esperado = Counter(cls.orden)

        cls.planes = {
            nombre: cargar_plan(
                DATA / f"plan_{nombre}_bisiesto.json"
            )
            for nombre in PLANES
        }

    # -----------------------------------------------
    # Funciones auxiliares
    # -----------------------------------------------

    @staticmethod
    def _fechas(anio):
        inicio = date(anio, 1, 1)
        dias = (date(anio + 1, 1, 1) - inicio).days

        return [
            inicio + timedelta(days=i)
            for i in range(dias)
        ]

    def _lecturas(self, anio, plan, bloque):
        return {
            fecha.strftime("%m-%d"): obtener_lectura(
                fecha, plan, bloque
            )
            for fecha in self._fechas(anio)
        }

    def _expandir(self, lectura):
        if not lectura:
            return []

        return list(self.biblia.expandir(lectura))

    def _secuencia(self, lecturas):
        return [
            versiculo
            for lectura in lecturas
            for versiculo in self._expandir(lectura)
        ]

    def _comprobar_cobertura(self, anios, bisiesto):
        self.assertEqual(len(self.orden), 31104)
        self.assertEqual(len(self.esperado), 31104)

        for nombre, datos in PLANES.items():
            jornadas = datos[0]
            plan = self.planes[nombre]
            referencia = None

            for anio in anios:
                with self.subTest(plan=nombre, anio=anio):
                    secuencia = []
                    lecturas_totales = []

                    for bloque in range(
                        1, plan["duracion_anios"] + 1
                    ):
                        with self.subTest(bloque=bloque):
                            lecturas = self._lecturas(
                                anio, plan, bloque
                            )

                            self.assertEqual(
                                len(lecturas),
                                365 + int(bisiesto)
                            )

                            self.assertEqual(
                                sum(bool(x) for x in lecturas.values()),
                                jornadas + int(bisiesto)
                            )

                            datos_bloque = plan["anios"][str(bloque)]

                            for clave, lectura in lecturas.items():
                                if bisiesto and clave in (
                                    "02-28", "02-29"
                                ):
                                    original = datos_bloque[
                                        "bisiesto"
                                    ][clave]

                                    self.assertTrue(lectura)
                                else:
                                    original = datos_bloque[
                                        "lecturas"
                                    ].get(clave, "")

                                self.assertEqual(
                                    lectura, original, clave
                                )

                            secuencia.extend(
                                self._secuencia(lecturas.values())
                            )

                            lecturas_totales.extend(
                                lecturas.values()
                            )

                    self.assertEqual(
                        Counter(secuencia), self.esperado
                    )

                    self.assertEqual(len(secuencia), 31104)

                    if nombre in TRADICIONALES:
                        self.assertEqual(secuencia, self.orden)

                    if referencia is None:
                        referencia = lecturas_totales
                    else:
                        self.assertEqual(
                            lecturas_totales, referencia
                        )

    # -----------------------------------------------
    # V2.5.2-A: Calendario gregoriano
    # -----------------------------------------------

    def test_semanas(self):
        for anio, bisiesto in ANIOS.items():
            fechas_anuales = []

            for mes in range(1, 13):
                with self.subTest(anio=anio, mes=mes):
                    semanas = obtener_semanas(anio, mes)

                    self.assertTrue(4 <= len(semanas) <= 6)

                    for semana in semanas:
                        self.assertEqual(len(semana), 7)
                        self.assertEqual(semana[0].weekday(), 6)
                        self.assertEqual(semana[-1].weekday(), 5)

                    fechas = [
                        d for semana in semanas for d in semana
                    ]

                    self.assertTrue(
                        all(
                            b - a == timedelta(days=1)
                            for a, b in zip(fechas, fechas[1:])
                        )
                    )

                    dias_mes = [
                        d for d in fechas
                        if d.year == anio and d.month == mes
                    ]

                    self.assertEqual(
                        len(dias_mes), len(set(dias_mes))
                    )

                    if mes == 2:
                        self.assertEqual(
                            len(dias_mes), 28 + int(bisiesto)
                        )

                    fechas_anuales.extend(dias_mes)

            esperado = [
                date(anio, 1, 1) + timedelta(days=i)
                for i in range(365 + int(bisiesto))
            ]

            self.assertEqual(fechas_anuales, esperado)

    # -----------------------------------------------
    # V2.5.2-B: Cobertura en anios normales
    # -----------------------------------------------

    def test_cobertura_normal(self):
        self._comprobar_cobertura(
            ANIOS_NORMALES, False
        )

    # -----------------------------------------------
    # V2.5.2-C: Cobertura en anios bisiestos
    # -----------------------------------------------

    def test_cobertura_bisiesta(self):
        self._comprobar_cobertura(
            ANIOS_BISIESTOS, True
        )

    # -----------------------------------------------
    # V2.5.2-D: Transicion febrero-marzo
    # -----------------------------------------------

    def test_transicion_febrero_marzo(self):
        for nombre, plan in self.planes.items():
            for bloque in range(
                1, plan["duracion_anios"] + 1
            ):
                for normal, bisiesto in product(
                    ANIOS_NORMALES, ANIOS_BISIESTOS
                ):
                    with self.subTest(
                        plan=nombre,
                        bloque=bloque,
                        normal=normal,
                        bisiesto=bisiesto
                    ):
                        n = self._lecturas(
                            normal, plan, bloque
                        )

                        b = self._lecturas(
                            bisiesto, plan, bloque
                        )

                        self.assertEqual(len(n), 365)
                        self.assertEqual(len(b), 366)

                        self.assertNotIn("02-29", n)
                        self.assertIn("02-29", b)

                        self.assertEqual(
                            set(b) - set(n), {"02-29"}
                        )

                        self.assertFalse(set(n) - set(b))

                        completa = self._expandir(n["02-28"])
                        parte_a = self._expandir(b["02-28"])
                        parte_b = self._expandir(b["02-29"])

                        self.assertTrue(completa)
                        self.assertTrue(parte_a)
                        self.assertTrue(parte_b)

                        self.assertEqual(
                            completa, parte_a + parte_b
                        )

                        self.assertFalse(
                            set(parte_a) & set(parte_b)
                        )

                        for clave in n:
                            if clave != "02-28":
                                self.assertEqual(
                                    n[clave], b[clave], clave
                                )

                        self.assertEqual(
                            self._secuencia(n.values()),
                            self._secuencia(b.values())
                        )

    # -----------------------------------------------
    # V2.5.2-E: Combinaciones del plan bienal
    # -----------------------------------------------

    def test_combinaciones_bienales(self):
        plan = self.planes["tradicional_2_anios"]

        self.assertEqual(plan["duracion_anios"], 2)

        referencia_bloques = {}

        for a1, a2, b1, b2 in CASOS_BIENALES:
            with self.subTest(anio1=a1, anio2=a2):
                self.assertEqual(a2, a1 + 1)

                l1 = self._lecturas(a1, plan, 1)
                l2 = self._lecturas(a2, plan, 2)

                self.assertEqual(len(l1), 365 + int(b1))
                self.assertEqual(len(l2), 365 + int(b2))

                self.assertEqual(
                    sum(bool(x) for x in l1.values()),
                    360 + int(b1)
                )

                self.assertEqual(
                    sum(bool(x) for x in l2.values()),
                    360 + int(b2)
                )

                s1 = self._secuencia(l1.values())
                s2 = self._secuencia(l2.values())

                self.assertTrue(s1)
                self.assertTrue(s2)

                secuencia = s1 + s2

                self.assertEqual(len(secuencia), 31104)

                self.assertEqual(
                    Counter(secuencia), self.esperado
                )

                self.assertEqual(secuencia, self.orden)

                self.assertFalse(set(s1) & set(s2))

                corte = len(s1)

                self.assertEqual(s1, self.orden[:corte])
                self.assertEqual(s2, self.orden[corte:])

                self.assertEqual(
                    s1[-1], self.orden[corte - 1]
                )

                self.assertEqual(
                    s2[0], self.orden[corte]
                )

                for bloque, sec in ((1, s1), (2, s2)):
                    if bloque not in referencia_bloques:
                        referencia_bloques[bloque] = sec
                    else:
                        self.assertEqual(
                            sec, referencia_bloques[bloque]
                        )

    # -----------------------------------------------
    # V2.5.2-F: Finalizacion y recuperacion
    # -----------------------------------------------

    def test_finalizacion_recuperacion(self):
        for nombre, datos in PLANES.items():
            jornadas, mes_fin, dia_fin, vacios = datos
            plan = self.planes[nombre]

            for bloque in range(
                1, plan["duracion_anios"] + 1
            ):
                for anio, bisiesto in ANIOS.items():
                    with self.subTest(
                        plan=nombre,
                        bloque=bloque,
                        anio=anio
                    ):
                        inicio = date(anio, 1, 1)
                        final = date(anio, mes_fin, dia_fin)

                        activas = []
                        inactivas = []

                        fechas = self._fechas(anio)

                        self.assertEqual(
                            len(fechas), 365 + int(bisiesto)
                        )

                        for fecha in fechas:
                            lectura = obtener_lectura(
                                fecha, plan, bloque
                            )

                            if fecha <= final:
                                self.assertTrue(lectura, fecha)
                            else:
                                self.assertEqual(
                                    lectura, "", fecha
                                )

                            if lectura:
                                activas.append(fecha)
                            else:
                                inactivas.append(fecha)

                        self.assertEqual(activas[0], inicio)
                        self.assertEqual(activas[-1], final)

                        self.assertEqual(
                            len(activas),
                            jornadas + int(bisiesto)
                        )

                        self.assertEqual(
                            len(inactivas), vacios
                        )

                        self.assertTrue(
                            all(
                                b - a == timedelta(days=1)
                                for a, b in zip(
                                    activas, activas[1:]
                                )
                            )
                        )

                        self.assertEqual(
                            inactivas,
                            [
                                final + timedelta(days=i)
                                for i in range(1, vacios + 1)
                            ]
                        )

                        if nombre == "tradicional_2_anios":
                            self.assertEqual(
                                inactivas,
                                [
                                    date(anio, 12, d)
                                    for d in range(27, 32)
                                ]
                            )

    # -----------------------------------------------
    # Validacion de bloques invalidos
    # -----------------------------------------------

    def test_bloques_invalidos(self):
        plan = self.planes["tradicional_2_anios"]

        for n in (0, 3, -1):
            with self.subTest(bloque=n):
                with self.assertRaises(ValueError):
                    obtener_bloque(plan, n)


if __name__ == "__main__":
    unittest.main()
