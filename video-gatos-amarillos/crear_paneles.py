#!/usr/bin/env python3
"""Prepara los dos grupos de 3 fotografías para el montaje final.

Las medidas derivan de imagenes_superpuesta_oficial.png: tres rectángulos
arriba, con borde fino, de mayor a menor y sus bases a la misma altura. Las
fotos cambian al segundo 5. Los PNG se crean únicamente dentro de /tmp.
"""
import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
# x, y, ancho, alto; origen en la esquina superior izquierda de un 720x1280.
LAYOUT = [(14, 62, 268, 180), (306, 108, 196, 134), (532, 130, 158, 112)]
GROUPS = [
    [
        ('01-hombre-gato-pexels.jpg', (.50, .50)),
        ('02-caricia-unsplash.jpg', (.50, .50)),
        ('03-gato-blanco-pexels.jpg', (.50, .15)),
    ],
    [
        ('04-caricia-suelo-unsplash.jpg', (.50, .50)),
        ('05-gato-manos-pexels.jpg', (.50, .50)),
        ('06-caricia-nariz-unsplash.jpg', (.50, .50)),
    ],
]


def build(group):
    panel = Image.new('RGBA', (720, 260), (0, 0, 0, 0))
    for (name, centering), (x, y, w, h) in zip(group, LAYOUT):
        with Image.open(ROOT / 'referencias' / name) as source:
            photo = ImageOps.fit(source.convert('RGB'), (w, h),
                                 method=Image.Resampling.LANCZOS,
                                 centering=centering)
        panel.paste(photo.convert('RGBA'), (x, y))
        ImageDraw.Draw(panel).rectangle((x, y, x+w-1, y+h-1),
                                        outline=(18, 17, 16, 255), width=2)
    return panel


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', default='/tmp/gatos_paneles')
    args=ap.parse_args()
    if not os.path.realpath(args.out).startswith('/tmp/'):
        raise ValueError('Por seguridad, los paneles van dentro de /tmp')
    os.makedirs(args.out, exist_ok=True)
    for i, group in enumerate(GROUPS, 1):
        path=Path(args.out) / f'panel_{i}.png'
        build(group).save(path)
        print(path)


if __name__=='__main__':
    main()
