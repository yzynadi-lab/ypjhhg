#!/usr/bin/env python3
"""Rehace el video completo en una ruta nueva (no sobrescribe nada).

Etapas: 480 frames -> subtítulos -> codificación con la voz -> fotos superpuestas.
Todo lo intermedio vive dentro de /tmp; la salida debe ser un MP4 nuevo.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
SKILL = RAIZ / "animacion_nijima" / "scripts"
DUR, SPEED, DELAY, FPS = 20, 1.28125, 361, 24


def correr(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--salida", required=True, help="MP4 nuevo; no puede existir")
    ap.add_argument("--ffmpeg", default=None, help="ruta opcional al binario ffmpeg")
    args = ap.parse_args()

    salida = Path(args.salida).expanduser().resolve()
    if salida.exists():
        sys.exit(f"Ya existe {salida}: elegí otra ruta para no pisar un video previo")
    if salida.suffix.lower() != ".mp4":
        sys.exit("La salida debe terminar en .mp4")

    base = Path("/tmp/frames_patos")
    subs = Path("/tmp/frames_patos_sub")
    paneles = Path("/tmp/paneles_patos")
    for d in (base, subs):
        shutil.rmtree(d, ignore_errors=True)
    paneles.mkdir(parents=True, exist_ok=True)

    correr([sys.executable, AQUI / "render_patos.py", "--out", base])
    correr([sys.executable, SKILL / "overlay_subs_reel_hd.py",
            "--in", base, "--out", subs,
            "--timings", AQUI / "timings.json", "--fps", FPS,
            "--text-y", 1000, "--font-size", 58, "--workers", 2])

    if args.ffmpeg:
        ff = Path(args.ffmpeg).expanduser().resolve()
    else:
        import imageio_ffmpeg
        ff = Path(imageio_ffmpeg.get_ffmpeg_exe())
    if not ff.is_file():
        sys.exit(f"No se encontró ffmpeg: {ff}")

    con_voz = Path("/tmp/patos_base.mp4")
    filtro = (f"[0:v]fps={FPS},format=yuv420p[v];"
              f"[1:a]atempo={SPEED},asetpts=N/SR/TB,adelay={DELAY}:all=1,"
              f"asetpts=N/SR/TB,apad,atrim=0:{DUR},"
              f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB[a]")
    correr([ff, "-hide_banner", "-loglevel", "error", "-y",
            "-framerate", FPS, "-start_number", 0, "-i", base / "frame_%04d.png",
            "-i", AQUI / "voz.wav", "-filter_complex", filtro,
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "17",
            "-c:a", "aac", "-b:a", "160k", "-t", DUR, "-movflags", "+faststart", con_voz])

    correr([sys.executable, SKILL / "agregar_imagenes_referenciales.py",
            "--manifiesto", AQUI / "referencias.json",
            "--video", con_voz, "--salida", salida,
            "--paneles", paneles, "--ffmpeg", ff])
    print("Listo:", salida, f"({salida.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
