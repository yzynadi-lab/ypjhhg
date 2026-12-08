#!/usr/bin/env python3
"""Pruebas del subtítulo reel: frames temporales, caja roja y ventanas."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
HD_SCRIPT = ROOT / "scripts" / "overlay_subs_reel_hd.py"
SCRIPT = HD_SCRIPT if HD_SCRIPT.is_file() else ROOT / "scripts" / "overlay_subs_reel.py"


class SubtitulosReelTest(unittest.TestCase):
    def test_resaltado_rojo_y_ventana_en_frames_hd(self):
        with tempfile.TemporaryDirectory(prefix="test_subtitulos_", dir="/tmp") as tmp:
            root = Path(tmp)
            entrada, salida = root / "entrada", root / "salida"
            entrada.mkdir()
            for i in range(3):
                Image.new("RGB", (720, 1280), (64, 64, 64)).save(entrada / f"frame_{i:04d}.png")
            tiempos = root / "timings.json"
            tiempos.write_text(json.dumps([{
                "start": 1 / 24, "end": 2 / 24,
                "text": "FRASE LARGA\nPALABRA IMPORTANTE", "hl": "IMPORTANTE"
            }]), encoding="utf-8")
            subprocess.run([sys.executable, str(SCRIPT), "--in", str(entrada), "--out", str(salida),
                            "--timings", str(tiempos), "--fps", "24", "--text-y", "1000",
                            "--font-size", "58", "--workers", "2"], check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            with Image.open(entrada / "frame_0001.png") as base, \
                 Image.open(salida / "frame_0001.png") as activo:
                self.assertEqual(activo.size, (720, 1280))
                limites = ImageChops.difference(base.convert("RGB"), activo.convert("RGB")).getbbox()
                self.assertIsNotNone(limites)
                self.assertGreater(limites[1], 900)
                self.assertLess(limites[3], 1100)
                colores = activo.convert("RGB").crop((0, 900, 720, 1100)).getcolors(maxcolors=720 * 200)
                self.assertIsNotNone(colores)
                rojos = sum(n for n, (r, g, b) in colores if r > 190 and 20 <= g <= 80 and 20 <= b <= 80)
                self.assertGreater(rojos, 100)
            for i in (0, 2):
                with Image.open(entrada / f"frame_{i:04d}.png") as base, \
                     Image.open(salida / f"frame_{i:04d}.png") as resultado:
                    self.assertIsNone(ImageChops.difference(base.convert("RGB"), resultado.convert("RGB")).getbbox())

    def test_no_acepta_frames_de_salida_fuera_de_tmp(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "--in", "/tmp/entrada_inexistente",
                               "--out", "/no_guardar_skill", "--timings", "/tmp/no_existe.json"],
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("dentro de /tmp", proc.stderr)


if __name__ == "__main__":
    unittest.main()
