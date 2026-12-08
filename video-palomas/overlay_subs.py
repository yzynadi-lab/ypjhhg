"""
Quema los subtítulos en los frames ya renderizados.

Entrada:  frames_base/*.png + timings.json
  timings.json = [{"start": 0.4, "end": 2.6, "text": "¿Qué es el amor?"}, ...]
Salida:   frames_sub/*.png (mismo tamaño, con el subtítulo del momento dibujado)

Uso:
    python3 overlay_subs.py --in /tmp/frames_base --out /tmp/frames_sub \
        --timings timings.json --fps 24
"""
import argparse
import glob
import json
import os

from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SIZE = 44
TEXT_Y = 890  # sobre el sendero, debajo de los pies de los visitantes


def rounded_box(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timings", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--text-y", type=int, default=890,
                    help="Y central de la caja de subtítulo en el render 540x960 (abajo de los pies)")
    args = ap.parse_args()

    with open(args.timings, encoding="utf-8") as fh:
        timings = json.load(fh)
    font = ImageFont.truetype(FONT, FONT_SIZE)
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
            # achicar la fuente hasta que la línea más larga entre en el frame
            fsize = FONT_SIZE
            while fsize > 18:
                fnt = ImageFont.truetype(FONT, fsize)
                widths = []
                for ln in lines:
                    bbox = draw.textbbox((0, 0), ln, font=fnt, stroke_width=2)
                    widths.append(bbox[2] - bbox[0])
                if max(widths) <= img.width - 110:
                    break
                fsize -= 2
            font = fnt
            line_h = fsize + 12
            total_h = line_h * len(lines)
            box_w = max(widths) + 48
            box_h = total_h + 30
            cx = img.width // 2
            x0, y0 = cx - box_w // 2, args.text_y - box_h // 2
            rounded_box(draw, [x0, y0, x0 + box_w, y0 + box_h], 18, (20, 4, 24, 165))
            y = y0 + 15
            for ln in lines:
                draw.text((cx, y), ln, font=font, fill=(255, 255, 255, 255),
                          anchor="ma", stroke_width=2, stroke_fill=(60, 0, 30, 255))
                y += line_h
        img.convert("RGB").save(os.path.join(args.out, os.path.basename(path)))
    print("OK:", len(frames), "frames ->", args.out)


if __name__ == "__main__":
    main()
