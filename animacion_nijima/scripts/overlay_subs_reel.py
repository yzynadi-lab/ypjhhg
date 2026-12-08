#!/usr/bin/env python3
"""Subtítulos estilo reel: bold blanco, contorno negro grueso, resaltado rojo en la
palabra clave (como las capturas de referencia de Instagram).

Entrada: frames_base/*.png + timings.json
  timings.json = [{"start": 0.4, "end": 2.0, "text": "DORMIR DOCE HORAS", "hl": "APNEA"}]
Salida:  frames_sub/*.png

Uso:
    python3 overlay_subs_reel.py --in /tmp/frames_sueno --out /tmp/frames_sueno_sub \
        --timings timings.json --fps 24 --text-y 790 --font-size 58
"""
import argparse
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RED = (214, 40, 40)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timings", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--text-y", type=int, default=790)
    ap.add_argument("--font-size", type=int, default=58)
    args = ap.parse_args()

    with open(args.timings, encoding="utf-8") as fh:
        timings = json.load(fh)
    os.makedirs(args.out, exist_ok=True)

    frames = sorted(glob.glob(os.path.join(args.in_dir, "frame_*.png")))
    for path in frames:
        idx = int(os.path.basename(path).split("_")[1].split(".")[0])
        t = idx / args.fps
        img = Image.open(path).convert("RGBA")
        active = next((s for s in timings if s["start"] <= t < s["end"]), None)
        if active:
            lines = active["text"].split("\n")
            draw = ImageDraw.Draw(img)
            # achicar hasta que entre
            fsize = args.font_size
            while fsize > 20:
                fnt = ImageFont.truetype(FONT, fsize)
                widths = []
                for ln in lines:
                    bbox = draw.textbbox((0, 0), ln, font=fnt, stroke_width=3)
                    widths.append(bbox[2] - bbox[0])
                if max(widths) <= img.width - 80:
                    break
                fsize -= 2
            font = fnt
            line_h = int(fsize * 1.18)
            total_h = line_h * len(lines)
            cx = img.width // 2
            y = args.text_y - total_h // 2
            for ln in lines:
                bbox = draw.textbbox((0, 0), ln, font=font, stroke_width=3)
                lw = bbox[2] - bbox[0]
                lx = cx - lw // 2
                # resaltado rojo de la palabra clave
                hl = active.get("hl")
                if hl and hl in ln:
                    words = ln.split(" ")
                    # posición de palabras (aprox por ancho proporcional)
                    total_w = sum(draw.textbbox((0, 0), w + " ", font=font, stroke_width=3)[2]
                                  - draw.textbbox((0, 0), w + " ", font=font, stroke_width=3)[0]
                                  for w in words)
                    xw = lx
                    for w in words:
                        wb = draw.textbbox((0, 0), w + " ", font=font, stroke_width=3)
                        ww = wb[2] - wb[0]
                        if w.strip(".,:;") == hl:
                            pad = int(fsize * 0.14)
                            draw.rounded_rectangle(
                                [xw - pad, y + int(fsize * 0.06),
                                 xw + ww - pad, y + line_h - int(fsize * 0.16)],
                                radius=int(fsize * 0.12), fill=RED)
                            break
                        xw += ww
                draw.text((cx, y), ln, font=font, fill=(255, 255, 255, 255),
                          anchor="ma", stroke_width=max(3, int(fsize * 0.085)),
                          stroke_fill=(10, 10, 12, 255))
                y += line_h
        img.convert("RGB").save(os.path.join(args.out, os.path.basename(path)))
    print("OK:", len(frames), "frames ->", args.out)


if __name__ == "__main__":
    main()
