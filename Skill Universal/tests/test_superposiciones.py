#!/usr/bin/env python3
"""Pruebas sin descargar imágenes: temporales y fotogramas solo en /tmp."""
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import imageio.v2 as imageio
import imageio_ffmpeg
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "agregar_imagenes_referenciales.py"
spec = importlib.util.spec_from_file_location("superposiciones", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class SuperposicionesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="test_skill_reel_", dir="/tmp")
        self.root = Path(self.temp.name)
        self.fotos = []
        for i in range(12):
            color = (20 + i * 15, 35 + i * 10, 40 + i * 12)
            path = self.root / f"foto_{i}.png"
            Image.new("RGB", (96, 74), color).save(path)
            self.fotos.append({"archivo": path.name, "url": f"https://prueba.invalid/foto/{i}",
                               "licencia": "Imagen sintética de prueba"})

    def tearDown(self):
        self.temp.cleanup()

    def manifiesto(self, duracion=10, n=2):
        data = {"duracion": duracion,
                "grupos": [{"imagenes": self.fotos[i*3:i*3+3]} for i in range(n)]}
        ruta = self.root / "manifiesto.json"
        ruta.write_text(json.dumps(data), encoding="utf-8")
        return ruta

    def test_cantidad_y_ultimo_intervalo_parcial(self):
        self.assertEqual(len(mod.cargar_manifiesto(self.manifiesto(10, 2))[1]), 2)
        self.assertEqual(len(mod.cargar_manifiesto(self.manifiesto(11, 3))[1]), 3)
        self.assertEqual(len(mod.cargar_manifiesto(self.manifiesto(20, 4))[1]), 4)
        with self.assertRaisesRegex(ValueError, "3 grupos"):
            mod.cargar_manifiesto(self.manifiesto(11, 2))
        with self.assertRaisesRegex(ValueError, "entero de frames"):
            mod.cargar_manifiesto(self.manifiesto(0.0000001, 0))

    def test_panel_con_bases_alineadas_y_fondo_transparente(self):
        _, grupos = mod.cargar_manifiesto(self.manifiesto())
        panel = mod.crear_panel(grupos[0])
        self.assertEqual(panel.size, (720, 260))
        self.assertEqual(panel.getpixel((0, 0))[3], 0)
        self.assertEqual([y + h for _, y, _, h in mod.LAYOUT], [242, 242, 242])
        self.assertGreater(mod.LAYOUT[0][2], mod.LAYOUT[1][2])
        self.assertGreater(mod.LAYOUT[1][2], mod.LAYOUT[2][2])
        for i, (x, y, w, h) in enumerate(mod.LAYOUT):
            self.assertEqual(panel.getpixel((x + w // 2, y + h // 2))[:3],
                             (20 + i * 15, 35 + i * 10, 40 + i * 12))
            self.assertEqual(panel.getpixel((x, y))[:3], (18, 17, 16))
        with self.assertRaisesRegex(ValueError, "dentro de /tmp"):
            mod.guardar_paneles(grupos, Path("/no_guardar_skill"))

    def test_repetidas_y_fuentes_incompletas(self):
        ruta = self.manifiesto()
        data = json.loads(ruta.read_text(encoding="utf-8"))
        data["grupos"][1]["imagenes"][0] = dict(data["grupos"][0]["imagenes"][2])
        ruta.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "grupo anterior"):
            mod.cargar_manifiesto(ruta)
        ruta = self.manifiesto()
        data = json.loads(ruta.read_text(encoding="utf-8"))
        del data["grupos"][0]["imagenes"][0]["licencia"]
        ruta.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "licencia"):
            mod.cargar_manifiesto(ruta)

    def test_montaje_cambia_en_el_frame_120_y_conserva_audio(self):
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        base = self.root / "base.mp4"
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", "color=c=gray:s=720x1280:r=24:d=10",
                        "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=10",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-shortest", str(base)], check=True)
        dur, grupos = mod.cargar_manifiesto(self.manifiesto())
        panels = mod.guardar_paneles(grupos, self.root / "paneles")
        final = mod.montar(base, self.root / "final.mp4", dur, panels, ff)
        reader = imageio.get_reader(str(final), format="ffmpeg")
        try:
            meta = reader.get_meta_data()
            self.assertEqual(meta["size"], (720, 1280))
            self.assertEqual(meta["fps"], 24)
            self.assertAlmostEqual(meta["duration"], 10, places=2)
            self.assertEqual(meta.get("audio_codec"), "aac")
            self.assertEqual(reader.count_frames(), 240)
        finally:
            reader.close()
        # Además del códec, comparar el flujo AAC completo antes y después.
        def audio_adts(archivo):
            return subprocess.check_output([ff, "-hide_banner", "-loglevel", "error", "-i", str(archivo),
                                            "-map", "0:a:0", "-c:a", "copy", "-f", "adts", "-"])
        self.assertEqual(audio_adts(base), audio_adts(final))
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(final),
                        "-vf", "select='eq(n,119)+eq(n,120)'", "-fps_mode", "vfr",
                        str(self.root / "corte_%d.png")], check=True)
        for frame, group in ((1, 0), (2, 1)):
            im = Image.open(self.root / f"corte_{frame}.png").convert("RGB")
            for i, (x, y, w, h) in enumerate(mod.LAYOUT):
                valor = group * 3 + i
                esperado = (20 + valor * 15, 35 + valor * 10, 40 + valor * 12)
                real = im.getpixel((x + w // 2, y + h // 2))
                self.assertLess(max(abs(a-b) for a, b in zip(real, esperado)), 12)
        with self.assertRaisesRegex(ValueError, "distinto"):
            mod.montar(base, base, dur, panels, ff)


    def test_segundo_cambio_y_ultimo_tramo_parcial_sin_audio(self):
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        base = self.root / "sin_audio.mp4"
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", "color=c=white:s=720x1280:r=24:d=11",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        str(base)], check=True)
        dur, grupos = mod.cargar_manifiesto(self.manifiesto(11, 3))
        panels = mod.guardar_paneles(grupos, self.root / "paneles2")
        with self.assertRaisesRegex(ValueError, "frames"):
            mod.comprobar_video(base, 10)
        final = mod.montar(base, self.root / "final_sin_audio.mp4", dur, panels, ff)
        reader = imageio.get_reader(str(final), format="ffmpeg")
        try:
            self.assertEqual(reader.count_frames(), 264)
            self.assertAlmostEqual(reader.get_meta_data()["duration"], 11, places=2)
        finally:
            reader.close()
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(final),
                        "-vf", "select='eq(n,119)+eq(n,120)+eq(n,239)+eq(n,240)'", "-fps_mode", "vfr",
                        str(self.root / "dos_cortes_%d.png")], check=True)
        for frame, group in ((1, 0), (2, 1), (3, 1), (4, 2)):
            im = Image.open(self.root / f"dos_cortes_{frame}.png").convert("RGB")
            for i, (x, y, w, h) in enumerate(mod.LAYOUT):
                valor = group * 3 + i
                esperado = (20 + valor * 15, 35 + valor * 10, 40 + valor * 12)
                real = im.getpixel((x + w // 2, y + h // 2))
                self.assertLess(max(abs(a-b) for a, b in zip(real, esperado)), 12)


if __name__ == "__main__":
    unittest.main()
