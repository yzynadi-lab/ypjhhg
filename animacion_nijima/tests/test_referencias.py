#!/usr/bin/env python3
"""Comprueba la referencia y la sincronización con la Skill Universal si existe."""
import unittest
from pathlib import Path
from PIL import Image

NIJIMA = Path(__file__).resolve().parents[1]
UNIVERSAL = NIJIMA.parent / "Skill Universal"


class ReferenciasTest(unittest.TestCase):
    def test_referencia_oficial_incluida(self):
        foto = NIJIMA / "referencia" / "imagenes_superpuesta_oficial.png"
        self.assertTrue(foto.is_file())
        with Image.open(foto) as im:
            self.assertEqual(im.size, (637, 1001))
        raiz = NIJIMA.parent / "imagenes_superpuesta_oficial.png"
        if raiz.is_file():
            self.assertEqual(foto.read_bytes(), raiz.read_bytes())

    @unittest.skipUnless(UNIVERSAL.is_dir(), "Skill Universal no está junto a Nijima")
    def test_componentes_compartidos_coinciden(self):
        pares = [
            ("referencia/imagenes_superpuesta_oficial.png", "imagenes_superpuesta_oficial.png"),
            ("scripts/cronologia_video.py", "scripts/cronologia_video.py"),
            ("scripts/agregar_imagenes_referenciales.py", "scripts/agregar_imagenes_referenciales.py"),
            ("scripts/overlay_subs_reel_hd.py", "scripts/overlay_subs_reel.py"),
        ]
        for propio, compartido in pares:
            with self.subTest(archivo=propio):
                self.assertEqual((NIJIMA / propio).read_bytes(), (UNIVERSAL / compartido).read_bytes())


if __name__ == "__main__":
    unittest.main()
