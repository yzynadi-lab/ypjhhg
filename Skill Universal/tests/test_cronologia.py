#!/usr/bin/env python3
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "cronologia_video.py"
spec = importlib.util.spec_from_file_location("cronologia", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class CronologiaTest(unittest.TestCase):
    def test_diez_segundos_escenas_y_fotos_independientes(self):
        plan = mod.planificar(10)
        self.assertEqual(plan["frames"], 240)
        self.assertEqual(plan["cortes_escena_s"], [6])
        self.assertEqual(plan["cambios_tres_fotos_s"], [5])
        self.assertEqual(plan["escenas"][-1]["fin_frame_exclusivo"], 240)

    def test_veinte_segundos_y_ultimo_plano_parcial(self):
        plan = mod.planificar(20)
        self.assertEqual(plan["cortes_escena_s"], [6, 12, 18])
        self.assertEqual(plan["cambios_tres_fotos_s"], [5, 10, 15])
        self.assertEqual(plan["escenas"][-1]["inicio_s"], 18)
        self.assertEqual(plan["escenas"][-1]["fin_s"], 20)
        self.assertEqual(len(plan["intervalos_fotos"]), 4)

    def test_no_corte_en_el_final_y_foto_parcial(self):
        plan = mod.planificar(12)
        self.assertEqual(plan["cortes_escena_s"], [6])
        self.assertEqual(plan["cambios_tres_fotos_s"], [5, 10])
        self.assertEqual(plan["intervalos_fotos"][-1]["fin_s"], 12)
        self.assertEqual(mod.planificar(5)["cambios_tres_fotos_s"], [])

    def test_validacion(self):
        for valor in (0, -1, 0.0000001, float("nan"), True, "10", 1.001):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                mod.planificar(valor)


if __name__ == "__main__":
    unittest.main()
