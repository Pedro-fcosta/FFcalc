"""Independent educational checks for fatigue and creep formulas."""
import math
import unittest

from src.fadiga import (
    calcular_parametros_ciclo,
    fator_seguranca_goodman,
    fator_seguranca_soderberg,
    fator_seguranca_gerber,
)
from src.fluencia import (
    calcular_temperatura_homologa,
    calcular_taxa_norton_arrhenius,
    estimar_deformacao,
    estimar_tempo_para_deformacao,
)


class FatigueTests(unittest.TestCase):
    def test_cycle(self):
        result = calcular_parametros_ciclo(150, -50)
        self.assertEqual(result["sigma_a"], 100)
        self.assertEqual(result["sigma_m"], 50)
        self.assertAlmostEqual(result["razao_r"], -1 / 3)

    def test_linear_criteria(self):
        self.assertAlmostEqual(fator_seguranca_goodman(100, 100, 200, 500), 1 / 0.7)
        self.assertAlmostEqual(fator_seguranca_soderberg(100, 100, 200, 250), 1 / 0.9)

    def test_gerber_intersection(self):
        for sa, sm in [(100, 100), (50, 400), (250, 100), (25, 25)]:
            with self.subTest(sa=sa, sm=sm):
                n = fator_seguranca_gerber(sa, sm, 200, 500)
                self.assertAlmostEqual(n * sa / 200 + (n * sm / 500) ** 2, 1)

    def test_gerber_axis_limits(self):
        self.assertAlmostEqual(fator_seguranca_gerber(100, 0, 200, 500), 2)
        self.assertAlmostEqual(fator_seguranca_gerber(0, 100, 200, 500), 5)
        self.assertAlmostEqual(fator_seguranca_gerber(100, -50, 200, 500), 2)
        self.assertTrue(math.isinf(fator_seguranca_gerber(0, 0, 200, 500)))

    def test_gerber_invalid_inputs(self):
        for values in [(-1, 0, 200, 500), (1, 0, 0, 500), (1, 0, 200, -1)]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                fator_seguranca_gerber(*values)


class CreepTests(unittest.TestCase):
    def test_homologous_temperature(self):
        self.assertAlmostEqual(calcular_temperatura_homologa(226.85, 726.85), 0.5)

    def test_norton_zero_activation_energy(self):
        rate = calcular_taxa_norton_arrhenius(10, 300, 0.001, 2, 0)
        self.assertAlmostEqual(rate, 0.1)

    def test_constant_rate(self):
        self.assertAlmostEqual(estimar_deformacao(0.002, 10), 0.02)
        self.assertAlmostEqual(estimar_tempo_para_deformacao(0.002, 0.02), 10)


if __name__ == "__main__":
    unittest.main()
