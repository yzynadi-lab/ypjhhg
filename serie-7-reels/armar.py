#!/usr/bin/env python3
"""Ensambla cada video: subtítulos sobre los frames, voz, y fotos superpuestas.

Uso: python3 armar.py [slug ...]   (sin argumentos: los siete)
"""
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SKILL = RAIZ / "animacion_nijima" / "scripts"
DUR, FPS = 70, 24


def correr(cmd):
    print("  +", " ".join(str(c) for c in cmd[-6:]), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def armar(v):
    slug, carpeta = v["slug"], RAIZ / v["carpeta"]
    frames = Path(f"/tmp/frames_{slug}")
    subs = Path(f"/tmp/frames_{slug}_sub")
    base = Path(f"/tmp/{slug}_base.mp4")
    final = carpeta / f"{slug}-cuenta-{v['n']}.mp4"
    print(f"== {slug} ==", flush=True)

    if subs.is_dir() and len(list(subs.glob("frame_*.png"))) == DUR * FPS:
        print("  (subtítulos ya aplicados)", flush=True)
    else:
        correr([sys.executable, SKILL / "overlay_subs_reel_hd.py",
                "--in", frames, "--out", subs, "--timings", carpeta / "timings.json",
                "--fps", FPS, "--text-y", 1000, "--font-size", 54, "--workers", 2])

    meta = json.loads((carpeta / "audio_meta.json").read_text(encoding="utf-8"))
    delay = meta["delay_ms"]
    voz = Path(meta["wav_final"])
    filtro = (f"adelay={delay}:all=1,apad,atrim=0:{DUR},"
              f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB")
    correr([FF, "-hide_banner", "-loglevel", "error", "-y",
            "-framerate", FPS, "-start_number", 0, "-i", subs / "frame_%04d.png",
            "-i", voz, "-filter_complex", f"[0:v]fps={FPS},format=yuv420p[v];[1:a]{filtro}[a]",
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "160k",
            "-t", DUR, "-movflags", "+faststart", base])

    correr([sys.executable, SKILL / "agregar_imagenes_referenciales.py",
            "--manifiesto", carpeta / "referencias.json", "--video", base,
            "--salida", final, "--paneles", f"/tmp/pan_{slug}", "--ffmpeg", FF])
    print("  ->", final, f"{final.stat().st_size/1e6:.2f} MB", flush=True)
    return final


def main():
    serie = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
    pedidos = set(sys.argv[1:])
    for v in serie["videos"]:
        if pedidos and v["slug"] not in pedidos:
            continue
        armar(v)


if __name__ == "__main__":
    main()
