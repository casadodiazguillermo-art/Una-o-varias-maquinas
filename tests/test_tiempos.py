"""Pruebas con los numeros del Problema 3 del examen (12 TB, 8 h, 200 MB/s)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tiempos  # noqa: E402


class Examen(unittest.TestCase):
    def test_a_una_maquina_tarda_16_7_horas_y_no_cabe(self):
        h = tiempos.horas_lectura(12, 200)
        self.assertAlmostEqual(h, 16.67, places=2)
        self.assertGreater(h, 8)

    def test_b_una_maquina_lee_5_76_tb_en_8_horas(self):
        self.assertAlmostEqual(tiempos.tb_por_ventana(8, 200), 5.76)

    def test_c_cuatro_maquinas_todo_repartible(self):
        self.assertAlmostEqual(tiempos.horas_lectura(12, 200, 4), 4.17, places=2)

    def test_c_cuatro_maquinas_con_10_por_ciento_fijo(self):
        # 1,67 h fijas + 15 h / 4 = 3,75 h -> 5,4 h
        self.assertAlmostEqual(tiempos.horas_lectura(12, 200, 4, 0.10), 5.42, places=2)


class Amdahl(unittest.TestCase):
    def test_sin_parte_fija_la_mejora_es_el_numero_de_maquinas(self):
        self.assertAlmostEqual(tiempos.aceleracion(4, 0), 4)

    def test_con_parte_fija_mejora_menos(self):
        self.assertAlmostEqual(tiempos.aceleracion(4, 0.10), 3.08, places=2)

    def test_maquinas_minimas_para_el_examen(self):
        self.assertEqual(tiempos.maquinas_minimas(12, 200, 8), 3)
        self.assertEqual(tiempos.maquinas_minimas(12, 200, 8, 0.10), 3)

    def test_si_la_parte_fija_no_cabe_no_hay_solucion(self):
        # 50 % de 16,7 h = 8,3 h fijas: no cabe en 8 h con ninguna cantidad de maquinas
        self.assertIsNone(tiempos.maquinas_minimas(12, 200, 8, 0.50, tope=200))


class Grafica(unittest.TestCase):
    def test_genera_un_svg(self):
        svg = tiempos.grafica_svg(12, 200, 8, 0.10)
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("Ventana de 8 h", svg)


if __name__ == "__main__":
    unittest.main()
