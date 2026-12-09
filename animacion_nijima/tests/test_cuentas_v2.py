"""Regresiones del fallo: Cuenta 3 no debe caer al actor por defecto."""
import hashlib
import inspect
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CUENTAS = Path(__file__).resolve().parents[1] / 'cuentas'
sys.path.insert(0, str(CUENTAS))
from seleccionar import seleccionar
from render_actor import actor, validar_manifiesto
from render_modelos import character


class CuentasV2Tests(unittest.TestCase):
    def test_cuenta_es_obligatoria(self):
        self.assertEqual(inspect.signature(actor).parameters['cuenta'].default, inspect.Parameter.empty)
        with self.assertRaises(TypeError):
            actor()
        for invalido in [None, 0, 8, '3 y 1']:
            with self.subTest(cuenta=invalido), self.assertRaises(ValueError):
                actor(cuenta=invalido)

    def test_cuenta3_usa_constructor_aprobado_no_original(self):
        real = actor(cuenta=3, t=0, expresion='sonrisa')
        self.assertEqual(real.tobytes(), character(seleccionar(3)).tobytes())
        self.assertNotEqual(real.tobytes(), actor(cuenta=1).tobytes())
        # Píxeles reales de la prenda: componente violeta sobre azul/negro.
        r, g, b, a = real.getpixel((120 * 3, 350 * 3))
        self.assertGreater(r, g)
        self.assertGreater(b, g)
        self.assertEqual(a, 255)

    def test_expresiones_sin_cambiar_ropa(self):
        feliz = actor(cuenta=3, expresion='sonrisa')
        triste = actor(cuenta=3, expresion='triste')
        self.assertNotEqual(feliz.tobytes(), triste.tobytes())
        self.assertEqual(feliz.crop((270, 870, 810, 1500)).tobytes(), triste.crop((270, 870, 810, 1500)).tobytes())

    def test_manifiesto_otro_personaje_o_ropa_incorrecta_falla(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'personaje.json'
            for perfil in [seleccionar(1), dict(seleccionar(3), shirt=[26, 26, 28])]:
                path.write_text(json.dumps({'personaje': perfil}))
                with self.assertRaises(ValueError):
                    validar_manifiesto(3, path)
            path.write_text(json.dumps({'personaje': seleccionar(3)}))
            self.assertEqual(validar_manifiesto(3, path)['id'], 3)

    def test_cli_bloquea_cuenta3_con_manifiesto1(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'personaje.json'
            path.write_text(json.dumps({'personaje': seleccionar(1)}))
            result = subprocess.run([sys.executable, str(CUENTAS / 'render_actor.py'), '--cuenta', '3', '--manifiesto', str(path)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('no coincide', result.stderr)

    def test_tres_entradas_con_regla_antes_del_flujo(self):
        root = CUENTAS.parents[1]
        for name in ['Skill Universal', 'skill', 'animacion_nijima']:
            s = (root / name / 'SKILL.md').read_text()
            head = s[:s.index('<!-- /CUENTAS-V2 -->')]
            self.assertIn('description: CUENTAS-V2', head)
            self.assertIn('Cuenta 3: melena oscura/campera violeta', head)
            self.assertIn('DETENERSE', head)
            self.assertIn('renderer consuma', head)


if __name__ == '__main__':
    unittest.main()
