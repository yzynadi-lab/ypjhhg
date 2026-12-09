"""Contrato de las siete identidades aprobadas y selector de producción."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CUENTAS = Path(__file__).resolve().parents[1] / 'cuentas'
sys.path.insert(0, str(CUENTAS))
from seleccionar import seleccionar


class CuentasTests(unittest.TestCase):
    def test_catalogo_completo_y_unico(self):
        perfiles = json.loads((CUENTAS / 'perfiles.json').read_text())
        self.assertEqual([p['id'] for p in perfiles], list(range(1, 8)))
        self.assertEqual(len({p['slug'] for p in perfiles}), 7)
        self.assertEqual(len({p['style'] for p in perfiles}), 7)
        for i in range(1, 8):
            self.assertEqual(seleccionar(i)['cuenta'], f'Cuenta {i}')

    def test_aliases_explicitos(self):
        for i in range(1, 8):
            for valor in [i, str(i), f'Cuenta {i}', f'cuenta{i}', f' CUENTA {i} ']:
                with self.subTest(valor=valor):
                    self.assertEqual(seleccionar(valor)['id'], i)

    def test_no_fallback_ni_ambiguedad(self):
        for valor in [None, True, False, 0, 8, -1, 1.0, '', 'Cuenta 12', '1 y 2', 'cuenta uno', 'video 7 segundos', 'Cuenta 1 cuenta 2']:
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                seleccionar(valor)

    def test_identidades_aprobadas(self):
        self.assertEqual(seleccionar(1)['outfit'], 'tee')
        self.assertTrue(seleccionar(2)['glasses'])
        self.assertEqual(seleccionar(3)['style'], 'long')
        self.assertEqual(seleccionar(4)['outfit'], 'denim')
        self.assertTrue(seleccionar(5)['freckles'])
        self.assertTrue(seleccionar(6)['earrings'])
        self.assertTrue(seleccionar(7)['beard'])
        self.assertEqual(seleccionar(7)['outfit'], 'shirt')

    def test_mutacion_no_cambia_identidad(self):
        perfil = seleccionar(2)
        perfil['shirt'][0] = 0
        perfil['glasses'] = False
        nuevo = seleccionar(2)
        self.assertTrue(nuevo['glasses'])
        self.assertEqual(nuevo['shirt'][0], 211)

    def test_referencias_jpg(self):
        from PIL import Image
        for i in range(1, 8):
            p = seleccionar(i)
            path = CUENTAS / p['referencia']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), p['referencia_sha256'])
            with Image.open(path) as im:
                self.assertEqual(im.size, (1080, 1440))
                self.assertEqual(im.format, 'JPEG')
                im.verify()

    def test_sprites_distintos_sin_fondo_de_ficha(self):
        from render_modelos import character
        hashes = set()
        for i in range(1, 8):
            im = character(seleccionar(i))
            self.assertEqual(im.mode, 'RGBA')
            self.assertEqual(im.size, (1080, 1500))
            self.assertEqual(im.getpixel((0, 0))[3], 0)
            hashes.add(hashlib.sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(hashes), 7)

    def test_cli_registra_y_no_sobrescribe(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'personaje.json'
            cmd = [sys.executable, str(CUENTAS / 'seleccionar.py'), '--cuenta', 'Cuenta 4', '--salida', str(dest)]
            subprocess.run(cmd, check=True, capture_output=True)
            contenido = dest.read_bytes()
            self.assertEqual(json.loads(contenido)['personaje']['id'], 4)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(dest.read_bytes(), contenido)
            invalid = subprocess.run([sys.executable, str(CUENTAS / 'seleccionar.py'), '--cuenta', '8'], capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)


if __name__ == '__main__':
    unittest.main()
