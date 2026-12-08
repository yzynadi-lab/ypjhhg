#!/usr/bin/env python3
"""Subtítulos de reel (adaptado de animacion_nijima/overlay_subs_reel.py).

Blanco en MAYÚSCULAS, contorno negro y caja roja en la palabra `hl`. Las
ventanas se toman de timings.json y se aplican a los frames HD ya renderizados.
"""
import argparse
import glob
import json
import os
import re
from functools import lru_cache
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RED = (214, 40, 40)


@lru_cache(maxsize=48)
def get_font(size):
    return ImageFont.truetype(FONT, size)


def process_frame(job):
    path, out, timings, fps, text_y, font_size = job
    idx = int(os.path.basename(path).split("_")[1].split(".")[0])
    t = idx / fps
    with Image.open(path) as source:
        img = source.convert("RGBA")
    active = next((s for s in timings if s["start"] <= t < s["end"]), None)
    if active:
        lines = active["text"].split("\n")
        draw = ImageDraw.Draw(img)
        fsize = font_size
        while fsize > 20:
            font = get_font(fsize)
            widths = [draw.textbbox((0, 0), ln, font=font, stroke_width=3)[2]
                      - draw.textbbox((0, 0), ln, font=font, stroke_width=3)[0]
                      for ln in lines]
            if max(widths) <= img.width - 80:
                break
            fsize -= 2
        font = get_font(fsize)
        line_h = int(fsize * 1.18)
        y = text_y - line_h * len(lines) // 2
        cx = img.width // 2
        for ln in lines:
            hl = active.get("hl")
            match = re.search(r"(?<!\w)" + re.escape(hl) + r"(?!\w)", ln) if hl else None
            if match:
                # Medir el prefijo real evita el corrimiento de la caja en líneas largas.
                left = cx - draw.textlength(ln, font=font) / 2
                x0 = left + draw.textlength(ln[:match.start()], font=font)
                word_w = draw.textlength(match.group(), font=font)
                pad = int(fsize * .14)
                draw.rounded_rectangle(
                    [int(x0 - pad), y + int(fsize * .06),
                     int(x0 + word_w + pad), y + line_h - int(fsize * .16)],
                    radius=int(fsize * .12), fill=RED)
            draw.text((cx, y), ln, font=font, fill=(255, 255, 255, 255), anchor="ma",
                      stroke_width=max(3, int(fsize * .085)), stroke_fill=(10, 10, 12, 255))
            y += line_h
    img.convert("RGB").save(os.path.join(out, os.path.basename(path)), compress_level=2)
    return idx


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="in_dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timings", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--text-y", type=int, default=1000)
    ap.add_argument("--font-size", type=int, default=58)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    if not os.path.realpath(args.out).startswith('/tmp/'):
        raise ValueError('Los frames deben guardarse dentro de /tmp')
    with open(args.timings, encoding="utf-8") as fh:
        timings = json.load(fh)
    if os.path.realpath(args.in_dir) == os.path.realpath(args.out):
        raise ValueError('Los directorios de entrada y salida deben ser diferentes')
    frames = sorted(glob.glob(os.path.join(args.in_dir, "frame_*.png")))
    if not frames:
        raise FileNotFoundError("No hay frames en " + args.in_dir)
    os.makedirs(args.out, exist_ok=True)
    for stale in glob.glob(os.path.join(args.out, "frame_*.png")):
        os.remove(stale)
    jobs = ((path, args.out, timings, args.fps, args.text_y, args.font_size) for path in frames)
    if args.workers <= 1:
        for n, _ in enumerate(map(process_frame, jobs), 1):
            if n % 48 == 0:
                print("subtítulos", n, "/", len(frames), flush=True)
    else:
        with Pool(processes=args.workers) as pool:
            for n, _ in enumerate(pool.imap_unordered(process_frame, jobs, chunksize=4), 1):
                if n % 48 == 0:
                    print("subtítulos", n, "/", len(frames), flush=True)
    print("OK:", len(frames), "frames ->", args.out, flush=True)


if __name__ == "__main__":
    main()
