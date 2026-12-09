#!/usr/bin/env python3
"""Motor de render de la serie: chibi 3D suave, 720x1280 @24 fps, supersampling 2x.

Consume SIEMPRE el personaje.json del proyecto (la cuenta indicada) y una lista de
escenas de 6 s. Construido sobre las capas aprobadas de cuentas/render_modelos.py y
nijima_core.py: mismo sombreado por normales, mismos materiales, mismas proporciones.

Uso:
    python3 render_serie.py --config <proyecto>/escenas.json [--out /tmp/frames_x] [--test 0,144]
"""
import argparse
import json
import math
import os
import shutil
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
sys.path.insert(0, str(RAIZ / "animacion_nijima" / "cuentas"))
import nijima_core as core          # noqa: E402
import render_modelos as rm         # noqa: E402

W, H, SS, FPS = 720, 1280, 2, 24
W2, H2 = W * SS, H * SS
CSS = 3
SPR_W, SPR_H = 360 * CSS, 500 * CSS
FIT = 0.94
PASTE_TOP = 879
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def seg(t, t0, dur):
    return smooth((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)


def lerp(a, b, u):
    return a + (b - a) * u


def rgb(c, k=1.0):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def D(v):
    return int(round(v * CSS))


def F(v):
    return int(round(v * SS))


@lru_cache(maxsize=400)
def oval_px(w, h, c):
    r = math.ceil(max(w, h) / 2) + 2
    im = Image.fromarray(core.shade_sphere(r, c, spec_str=0.19, amb=0.48, diff=0.67))
    return im.resize((w, h), Image.LANCZOS)


def put_px(img, sprite, cx, cy):
    img.alpha_composite(sprite, (int(cx - sprite.width // 2), int(cy - sprite.height // 2)))


# --------------------------------------------------------------------- personaje
def pose_default():
    return dict(aR=(260, 275), bR=(283, 329), cR=(268, 388),
                aL=(100, 275), bL=(77, 329), cL=(92, 388))


GESTOS = {
    "talk":     dict(cR=(262, 386), bR=(283, 330)),
    "point":    dict(cR=(332, 168), bR=(305, 240)),
    "count":    dict(cR=(316, 196), bR=(300, 248)),
    "present":  dict(cR=(238, 366), bR=(268, 330), cL=(122, 366), bL=(92, 330)),
    "open":     dict(cR=(338, 292), bR=(304, 316), cL=(22, 292), bL=(56, 316)),
    "think":    dict(cR=(214, 228), bR=(252, 288)),
    "warn":     dict(cR=(330, 236), bR=(306, 286)),
    "cheer":    dict(cR=(330, 196), bR=(306, 244), cL=(30, 196), bL=(54, 244)),
}


def arm_end(p, sx):
    kind = p["outfit"]
    if kind == "tee":
        return (180 + sx * 95, 303)
    if kind == "shirt":
        return (180 + sx * 101, 339)
    return (180 + sx * 90, 375)


def draw_arm_pose(im, p, a, elbow, hand):
    """Brazo en cápsula de piel + manga del outfit hasta la muñeca + mano."""
    skin = tuple(p["skin"])
    shirt = tuple(p["shirt"])
    core.draw_arm(ImageDraw.Draw(im), rm.P(*a), rm.P(*elbow), rm.P(*hand), 12 * CSS,
                  lighter=rgb(skin, 1.12), outline=rgb(skin, 0.74), skin_rgb=skin)
    vx, vy = hand[0] - elbow[0], hand[1] - elbow[1]
    ln = math.hypot(vx, vy) or 1.0
    cuff = (elbow[0] + vx * (1 - 13.0 / ln), elbow[1] + vy * (1 - 13.0 / ln))
    rm.sleeves(im, a, elbow, cuff, shirt, 17)
    rm.line(im, [a, elbow, cuff], rgb(shirt, 1.28), 3)
    rm.ell(im, hand[0], hand[1], 25, 32, skin)


def draw_garment(im, p):
    d = ImageDraw.Draw(im)
    shirt = tuple(p["shirt"])
    kind = p["outfit"]
    if kind in ("jacket", "denim"):
        d.polygon([rm.P(151, 254), rm.P(209, 254), rm.P(210, 403), rm.P(150, 403)], fill=(235, 226, 207))
        d.polygon([rm.P(150, 251), rm.P(165, 284), rm.P(149, 312), rm.P(130, 270)], fill=rgb(shirt, 1.23))
        d.polygon([rm.P(210, 251), rm.P(195, 284), rm.P(211, 312), rm.P(230, 270)], fill=rgb(shirt, 1.12))
        for sx in (-1, 1):
            x = 180 + sx * 56
            d.rounded_rectangle(rm.B(x - 17, 307, x + 17, 341), radius=3 * CSS,
                                outline=rgb(shirt, 1.5), width=2 * CSS)
            rm.line(im, [(x - 17, 314), (x + 17, 314)], rgb(shirt, 0.65), 2)
        rm.line(im, [(148, 303), (148, 400)], rgb(shirt, 1.45), 2)
        rm.line(im, [(212, 303), (212, 400)], rgb(shirt, 1.45), 2)
    elif kind == "hoodie":
        d.arc(rm.B(137, 240, 223, 292), 0, 180, fill=rgb(shirt, 0.64), width=13 * CSS)
        for x in (159, 201):
            rm.line(im, [(x, 278), (x, 315)], (240, 219, 173), 3)
            rm.ell(im, x, 316, 5, 9, (236, 215, 169))
        d.rounded_rectangle(rm.B(130, 346, 230, 386), radius=11 * CSS, outline=rgb(shirt, 0.66), width=2 * CSS)
        rm.line(im, [(130, 346), (141, 364)], rgb(shirt, 0.66), 2)
        rm.line(im, [(230, 346), (219, 364)], rgb(shirt, 0.66), 2)
    elif kind == "shirt":
        d.polygon([rm.P(153, 251), rm.P(180, 274), rm.P(164, 294), rm.P(143, 263)], fill=rgb(shirt, 1.32))
        d.polygon([rm.P(207, 251), rm.P(180, 274), rm.P(196, 294), rm.P(217, 263)], fill=rgb(shirt, 1.16))
        rm.line(im, [(180, 276), (180, 401)], rgb(shirt, 0.65), 2)
        for y in (300, 327, 354, 381):
            rm.ell(im, 185, y, 4, 4, (224, 218, 197))
        d.rectangle(rm.B(212, 306, 244, 337), outline=rgb(shirt, 1.3), width=2 * CSS)
    else:
        d.arc(rm.B(151, 239, 209, 283), 0, 180, fill=rgb(shirt, 0.64), width=5 * CSS)
        if kind == "sweater":
            for x in range(130, 235, 8):
                rm.line(im, [(x, 393), (x, 404)], rgb(shirt, 1.28), 1)
            for x in range(114, 250, 12):
                rm.line(im, [(x, 291), (x, 383)], rgb(shirt, 1.07), 1)


def build_head_layer(p, pose):
    """Cabeza en capa aparte: permite inclinación (tilt) y cabeceo (nod) sin recortes."""
    hl = Image.new("RGBA", (SPR_W, SPR_H), (0, 0, 0, 0))
    rm.head(hl, p, ojos=pose["eyes"], boca=pose["mouth"], cejas=pose["brow"])
    bb = hl.getbbox()
    if not bb:
        return hl
    crop = hl.crop(bb)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    if abs(pose["tilt"]) > 0.05:
        crop = crop.rotate(-pose["tilt"], resample=Image.BICUBIC, expand=True)
    out = Image.new("RGBA", (SPR_W, SPR_H), (0, 0, 0, 0))
    out.alpha_composite(crop, (int(cx - crop.width // 2), int(cy - crop.height // 2 + pose["head_dy"] * CSS)))
    return out


def build_sprite(p, pose):
    im = Image.new("RGBA", (SPR_W, SPR_H), (0, 0, 0, 0))
    b = pose["bob"]
    hair = tuple(p["hair"])
    if p["style"] == "long":
        rm.ell(im, 103, 201 + b, 68, 191, hair)
        rm.ell(im, 257, 201 + b, 68, 191, hair)
    for sx in (-1, 1):
        rm.ell(im, 180 + sx * 40, 421, 43, 72, p["pants"])
        rm.ell(im, 180 + sx * 43, 458, 68, 27, p["shoes"])
        if p["outfit"] in ("hoodie", "jacket", "denim"):
            rm.line(im, [(180 + sx * 43 - 26, 465), (180 + sx * 43 + 26, 465)], (231, 227, 217), 4)
    rm.put(im, core.make_torso(w=178 * CSS, h=166 * CSS, color=tuple(p["shirt"])), 180, 325 + b)
    rm.ell(im, 180, 247 + b, 42, 55, p["skin"])
    draw_garment(im, p)
    # Los brazos van DELANTE del torso: así los gestos al pecho no quedan ocultos.
    for sx in (-1, 1):
        a = (180 + sx * 80, 275 + b)
        elbow = pose["bR" if sx > 0 else "bL"]
        hand = pose["cR" if sx > 0 else "cL"]
        elbow = (elbow[0], elbow[1] + b)
        hand = (hand[0], hand[1] + b)
        draw_arm_pose(im, p, a, elbow, hand)
    head = build_head_layer(p, dict(pose, head_dy=pose["head_dy"]))
    if b:                       # la cabeza acompaña la respiración
        ch = Image.new("RGBA", (SPR_W, SPR_H), (0, 0, 0, 0))
        ch.alpha_composite(head, (0, D(b)))
        head = ch
    im.alpha_composite(head)
    return im


def pose_at(t, escenas, acciones):
    """Pose continua: respiración, balanceo, parpadeo y el gesto de la escena."""
    bob = math.sin(t * 2.2) * 1.6
    tilt = math.sin(t * 1.1) * 1.5
    nod = 0.0
    head_dy = 0.0
    eyes, brow, mouth = "open", "rel", "neutral"
    pose = pose_default()
    pose.update(bob=bob, tilt=tilt, nod=nod, head_dy=head_dy, eyes=eyes, brow=brow, mouth=mouth)

    # escena actual y gesto con entrada/salida suave
    idx = 0
    for i, e in enumerate(escenas):
        if t >= e["t0"]:
            idx = i
    esc = escenas[idx]
    accion = esc.get("accion", "talk")
    u = seg(t, esc["t0"] + 0.25, 0.45) * (1 - seg(t, esc["t1"] - 0.35, 0.35))
    g = GESTOS.get(accion, {})
    for key, val in g.items():
        base = pose[key]
        pose[key] = (lerp(base[0], val[0], u), lerp(base[1], val[1], u))

    # énfasis: pequeño asentimiento al empezar cada escena + respiración
    nod = 0.30 * math.sin((t - esc["t0"]) * 2.2) * math.exp(-(t - esc["t0"]) * 1.4)
    if accion in ("count", "point"):
        brow = "up"
    if accion in ("warn", "think"):
        head_dy -= 4.0 * u
    if accion == "cheer":
        tilt += 4.0 * math.sin((t - esc["t0"]) * 5.0) * u
    pose["tilt"] = tilt
    pose["head_dy"] = head_dy - 6.0 * max(0.0, math.sin((t - esc["t0"]) * 2.2) * math.exp(-(t - esc["t0"]) * 1.6)) * 3
    if (t + 0.4) % 3.3 < 0.12:
        eyes = "closed"
    if esc.get("gesto_cara") == "serio":
        mouth = "flat"
    if idx >= len(escenas) - 2 and u > 0.5:
        brow = "up"
    pose.update(eyes=eyes, brow=brow, mouth=mouth, escena=idx, u=u, accion=accion)
    return pose


# --------------------------------------------------------------------- fondos
def _vgrad(arr, y0, y1, c_top, c_bot, gamma=1.0):
    y1 = min(y1, arr.shape[0])
    u = (np.linspace(0, 1, max(1, y1 - y0)) ** gamma)[:, None, None]
    arr[y0:y1] = (np.array(c_top) * (1 - u) + np.array(c_bot) * u).astype(np.uint8)


def _radial(w, h, c_in, c_out, cx=0.5, cy=0.42, r=0.75):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w * cx) / w) ** 2 + ((yy - h * cy) / h) ** 2) / r
    d = np.clip(d, 0, 1)[:, :, None]
    return (np.array(c_in) * (1 - d) + np.array(c_out) * d).astype(np.uint8)


PALETAS = {
    "study": dict(wall=(58, 66, 88), wall2=(38, 44, 62), floor=(72, 62, 56), accent=(120, 178, 196)),
    "night": dict(wall=(26, 32, 52), wall2=(14, 18, 30), floor=(30, 32, 44), accent=(246, 190, 108)),
    "tech": dict(wall=(16, 30, 46), wall2=(8, 16, 30), floor=(20, 34, 48), accent=(86, 224, 214)),
    "cinema": dict(wall=(58, 20, 28), wall2=(26, 10, 16), floor=(40, 24, 26), accent=(246, 206, 130)),
    "stage": dict(wall=(52, 24, 74), wall2=(20, 12, 36), floor=(38, 24, 52), accent=(250, 120, 200)),
    "forest": dict(wall=(20, 40, 40), wall2=(8, 20, 22), floor=(24, 40, 30), accent=(150, 214, 190)),
    "studio": dict(wall=(236, 228, 214), wall2=(206, 198, 186), floor=(196, 182, 166), accent=(126, 140, 190)),
}


@lru_cache(maxsize=32)
def build_bg(name):
    pal = PALETAS.get(name, PALETAS["studio"])
    if name in ("studio", "tech", "cinema", "stage"):
        arr = _radial(W2, H2, pal["wall"], pal["wall2"], cy=0.38, r=0.8)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img, "RGBA")
        if name == "studio":
            dr.rectangle([0, F(880), W2, H2], fill=pal["floor"] + (255,))
            dr.ellipse([F(-140), F(820), F(860), F(1010)], fill=rgb(pal["accent"], 0.42) + (170,))
            for x in (120, 300, 480):
                dr.rounded_rectangle([F(x), F(300), F(x + 150), F(430)], radius=F(18),
                                     fill=(255, 255, 255, 26), outline=(255, 255, 255, 40), width=F(2))
        elif name == "tech":
            for x in range(0, W2, F(90)):
                dr.line([(x, 0), (x, H2)], fill=pal["accent"] + (26,), width=F(2))
            for y in range(0, H2, F(90)):
                dr.line([(0, y), (W2, y)], fill=pal["accent"] + (26,), width=F(2))
            for (cx, cy, r) in ((180, 420, 150), (1280, 560, 190)):
                dr.ellipse([F(cx - r), F(cy - r), F(cx + r), F(cy + r)], fill=pal["accent"] + (28,))
            dr.rectangle([0, F(900), W2, H2], fill=(12, 22, 34, 255))
        elif name == "cinema":
            for x in range(-40, 760, 46):
                dr.rectangle([F(x), 0, F(x + 24), H2], fill=(72, 24, 32, 120))
            dr.rounded_rectangle([F(40), F(300), F(680), F(760)], radius=F(24),
                                 fill=(246, 238, 214, 30), outline=(246, 238, 214, 60), width=F(3))
            dr.rectangle([0, F(900), W2, H2], fill=(34, 18, 22, 255))
        else:  # stage
            for x in range(6):
                x0 = F(20 + x * 130)
                dr.polygon([(x0, 0), (x0 + F(70), 0), (x0 + F(180), F(820)), (x0 + F(60), F(820))],
                           fill=(250, 140, 210, 26))
            dr.rectangle([0, F(880), W2, H2], fill=(30, 18, 44, 255))
            dr.ellipse([F(120), F(820), F(600), F(960)], fill=(250, 140, 210, 40))
    else:  # study / night / forest: muro + piso
        arr = np.zeros((H2, W2, 3), np.uint8)
        _vgrad(arr, 0, F(880), pal["wall"], pal["wall2"], 1.0)
        _vgrad(arr, F(880), H2, rgb(pal["floor"], 1.15), pal["floor"], 1.0)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img, "RGBA")
        if name == "study":
            dr.rounded_rectangle([F(430), F(240), F(700), F(520)], radius=F(14),
                                 fill=rgb(pal["accent"], 1.1) + (200,), outline=(240, 240, 236, 120), width=F(5))
            dr.line([F(565), F(240), F(565), F(520)], fill=(240, 240, 236, 130), width=F(5))
            dr.line([F(430), F(380), F(700), F(380)], fill=(240, 240, 236, 130), width=F(5))
            for x in (90, 950, 1130):
                dr.rounded_rectangle([x, F(600), x + F(180), F(680)], radius=F(8), fill=(252, 236, 190, 90))
            dr.ellipse([F(40), F(880), F(320), F(1010)], fill=(30, 34, 46, 120))
        elif name == "night":
            dr.ellipse([F(1120), F(200), F(1260), F(340)], fill=(248, 244, 214, 210))
            rng = np.random.RandomState(7)
            for i in range(16):
                bw = int(rng.randint(70, 150))
                bx = int(rng.randint(-40, 700))
                bh = int(rng.randint(220, 520))
                dr.rectangle([F(bx), F(880 - bh), F(bx + bw), F(882)], fill=(42, 48, 74, 255))
                for wy in range(880 - bh + 34, 830, 72):
                    for wx in range(bx + 20, bx + bw - 30, 58):
                        if rng.rand() > 0.55:
                            dr.rectangle([F(wx), F(wy), F(wx + 20), F(wy + 26)], fill=(250, 206, 120, 150))
            dr.ellipse([F(60), F(940), F(660), F(1060)], fill=(40, 46, 70, 90))
        else:  # forest
            rng = np.random.RandomState(13)
            for i in range(10):
                x = int(rng.randint(-40, 700))
                w = int(rng.randint(40, 90))
                dr.polygon([(F(x), F(880)), (F(x + w // 2), F(240)), (F(x + w), F(880))],
                           fill=(14, 30, 30, 220))
            for i, y in enumerate((520, 640, 760)):
                dr.rectangle([0, F(y), W2, F(y + 40)], fill=(180, 220, 210, 16 + i * 6))
            dr.rectangle([0, F(880), W2, H2], fill=(18, 34, 26, 255))
    return img


# --------------------------------------------------------------------- iconos
def _glyph(name, color, size):
    """Dibuja un ícono vectorial 4x y lo reduce: coherencia con el estilo sombreado."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = tuple(color)
    c_dark = rgb(c, 0.55)
    c_light = rgb(c, 1.22)
    cx = cy = S // 2

    def circle(x, y, r, fill):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    if name == "bulb":
        circle(cx, int(S * 0.42), int(S * 0.24), c)
        circle(cx - int(S * 0.07), int(S * 0.36), int(S * 0.09), c_light)
        d.rounded_rectangle([cx - int(S * 0.11), int(S * 0.60), cx + int(S * 0.11), int(S * 0.72)],
                            radius=int(S * 0.03), fill=c_dark)
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx + math.cos(a) * S * 0.30, int(S * 0.42) + math.sin(a) * S * 0.30),
                    (cx + math.cos(a) * S * 0.38, int(S * 0.42) + math.sin(a) * S * 0.38)],
                   fill=c, width=int(S * 0.02))
    elif name == "globe":
        circle(cx, cy, int(S * 0.30), c)
        circle(cx - int(S * 0.08), cy - int(S * 0.09), int(S * 0.12), c_light)
        for k in (0.12, 0.22):
            d.ellipse([cx - S * 0.30, cy - S * k, cx + S * 0.30, cy + S * k], outline=c_dark, width=int(S * 0.02))
        d.line([(cx, cy - S * 0.30), (cx, cy + S * 0.30)], fill=c_dark, width=int(S * 0.02))
    elif name == "film":
        circle(cx, cy, int(S * 0.31), c)
        for k in range(6):
            a = k * math.pi / 3
            circle(cx + int(math.cos(a) * S * 0.20), cy + int(math.sin(a) * S * 0.20), int(S * 0.055), c_dark)
        circle(cx, cy, int(S * 0.05), c_light)
    elif name == "robot":
        d.rounded_rectangle([cx - S * 0.26, cy - S * 0.20, cx + S * 0.26, cy + S * 0.22],
                            radius=int(S * 0.07), fill=c)
        d.line([(cx, cy - S * 0.20), (cx, cy - S * 0.34)], fill=c_dark, width=int(S * 0.02))
        circle(cx, cy - int(S * 0.36), int(S * 0.04), c_dark)
        circle(cx - int(S * 0.11), cy - int(S * 0.03), int(S * 0.05), (255, 255, 255, 240))
        circle(cx + int(S * 0.11), cy - int(S * 0.03), int(S * 0.05), (255, 255, 255, 240))
        d.rounded_rectangle([cx - S * 0.13, cy + S * 0.08, cx + S * 0.13, cy + S * 0.16],
                            radius=int(S * 0.03), fill=c_light)
    elif name == "note":
        circle(cx - int(S * 0.13), cy + int(S * 0.20), int(S * 0.09), c)
        circle(cx + int(S * 0.16), cy + int(S * 0.12), int(S * 0.09), c)
        d.line([(cx - int(S * 0.06), cy + int(S * 0.20)), (cx - int(S * 0.06), cy - int(S * 0.16))],
               fill=c, width=int(S * 0.04))
        d.line([(cx + int(S * 0.23), cy + int(S * 0.12)), (cx + int(S * 0.23), cy - int(S * 0.24))],
               fill=c, width=int(S * 0.04))
        d.line([(cx - int(S * 0.06), cy - int(S * 0.16)), (cx + int(S * 0.23), cy - int(S * 0.24))],
               fill=c, width=int(S * 0.05))
    elif name == "sparkle":
        pts = []
        for k in range(8):
            a = k * math.pi / 4
            r = S * (0.34 if k % 2 == 0 else 0.11)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=c)
        circle(cx, cy, int(S * 0.05), (255, 255, 255, 220))
    elif name == "search":
        circle(cx - int(S * 0.05), cy - int(S * 0.05), int(S * 0.21), None)
        d.ellipse([cx - S * 0.26, cy - S * 0.26, cx + S * 0.16, cy + S * 0.16], outline=c, width=int(S * 0.05))
        d.line([(cx + int(S * 0.12), cy + int(S * 0.12)), (cx + int(S * 0.30), cy + int(S * 0.30))],
               fill=c, width=int(S * 0.06))
    elif name == "eye":
        d.ellipse([cx - S * 0.30, cy - S * 0.17, cx + S * 0.30, cy + S * 0.17], fill=c)
        circle(cx, cy, int(S * 0.12), (26, 22, 26, 255))
        circle(cx - int(S * 0.04), cy - int(S * 0.04), int(S * 0.04), (255, 255, 255, 230))
    elif name == "spiral":
        pts = []
        for k in range(90):
            a = k * 0.28
            r = S * 0.02 + k * S * 0.0034
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.line(pts, fill=c, width=int(S * 0.035), joint="curve")
    elif name == "chat":
        d.rounded_rectangle([cx - S * 0.30, cy - S * 0.24, cx + S * 0.30, cy + S * 0.14],
                            radius=int(S * 0.08), fill=c)
        d.polygon([(cx - S * 0.10, cy + S * 0.12), (cx + S * 0.02, cy + S * 0.12), (cx - S * 0.10, cy + S * 0.28)],
                  fill=c)
        for i in (-1, 0, 1):
            circle(cx + i * int(S * 0.12), cy - int(S * 0.05), int(S * 0.035), (255, 255, 255, 230))
    elif name == "question":
        d.text((cx, cy), "?", font=ImageFont.truetype(FONT, int(S * 0.62)), fill=c, anchor="mm")
    elif name == "star":
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = S * (0.33 if k % 2 == 0 else 0.14)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=c)
    elif name == "heart":
        circle(cx - int(S * 0.11), cy - int(S * 0.06), int(S * 0.13), c)
        circle(cx + int(S * 0.11), cy - int(S * 0.06), int(S * 0.13), c)
        d.polygon([(cx - S * 0.235, cy - S * 0.02), (cx + S * 0.235, cy - S * 0.02), (cx, cy + S * 0.30)], fill=c)
    elif name == "play":
        d.rounded_rectangle([cx - S * 0.30, cy - S * 0.22, cx + S * 0.30, cy + S * 0.22],
                            radius=int(S * 0.07), fill=c)
        d.polygon([(cx - S * 0.07, cy - S * 0.11), (cx + S * 0.13, cy), (cx - S * 0.07, cy + S * 0.11)],
                  fill=(255, 255, 255, 240))
    elif name == "moon":
        d.ellipse([cx - S * 0.28, cy - S * 0.28, cx + S * 0.28, cy + S * 0.28], fill=c)
        d.ellipse([cx - S * 0.06, cy - S * 0.36, cx + S * 0.40, cy + S * 0.10], fill=(0, 0, 0, 0))
    elif name == "mask":
        d.ellipse([cx - S * 0.28, cy - S * 0.26, cx + S * 0.28, cy + S * 0.26], fill=c)
        d.ellipse([cx - S * 0.17, cy - S * 0.12, cx - S * 0.04, cy - S * 0.02], fill=(24, 20, 24, 255))
        d.ellipse([cx + S * 0.04, cy - S * 0.12, cx + S * 0.17, cy - S * 0.02], fill=(24, 20, 24, 255))
        d.arc([cx - S * 0.10, cy + S * 0.02, cx + S * 0.10, cy + S * 0.16], 200, 340, fill=(24, 20, 24, 255),
              width=int(S * 0.025))
    else:
        circle(cx, cy, int(S * 0.28), c)
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(maxsize=200)
def glyph(name, color, size):
    return _glyph(name, color, size)


# --------------------------------------------------------------------- composición
def camera_crop(img, zoom, dx, dy):
    if abs(zoom - 1.0) < 1e-4 and abs(dx) < 1 and abs(dy) < 1:
        return img
    cw, ch = int(W2 / zoom), int(H2 / zoom)
    x0 = clamp((W2 - cw) / 2 + dx * (W2 - cw), 0, W2 - cw)
    y0 = clamp((H2 - ch) / 2 + dy * (H2 - ch), 0, H2 - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W2, H2), Image.LANCZOS)


def apply_tint(img, tint):
    if not tint:
        return img
    arr = np.asarray(img).astype(np.float32)
    k = np.array(tint, dtype=np.float32)
    out = np.clip(arr * k, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def ellipse_shadow(cx, cy, w, h, alpha):
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([F(cx - w / 2), F(cy - h / 2), F(cx + w / 2), F(cy + h / 2)],
                               fill=(26, 22, 26, alpha))
    return sh.filter(ImageFilter.GaussianBlur(F(9)))


class Renderer:
    def __init__(self, config):
        self.bg_cache = {}
        self.shadow_cache = {}
        self.cfg = config
        self.escenas = config["escenas"]
        self.duracion = config["duracion"]
        self.perfil = config["perfil"]
        self.sprite_cache = {}
        self.accent = tuple(self.perfil.get("accent", (140, 160, 200)))

    def pose(self, t):
        return pose_at(t, self.escenas, None)

    def sprite(self, pose, key):
        if key in self.sprite_cache:
            return self.sprite_cache[key]
        spr = build_sprite(self.perfil, pose)
        spr = spr.resize((int(SPR_W * FIT), int(SPR_H * FIT)), Image.LANCZOS)
        if len(self.sprite_cache) > 4000:
            self.sprite_cache.clear()
        self.sprite_cache[key] = spr
        return spr

    def frame(self, idx):
        t = idx / FPS
        pose = self.pose(t)
        esc = self.escenas[pose["escena"]]
        span = max(0.001, esc["t1"] - esc["t0"])
        u = (t - esc["t0"]) / span

        zoom = round(esc.get("zoom", 1.06), 2)      # cámara fija por escena: fondo en caché
        dx = 0.0
        dy = 0.0
        bkey = (esc["bg"], tuple(esc.get("tint", (1, 1, 1))), zoom, dx, dy)
        img = self.bg_cache.get(bkey)
        if img is None:
            bg = apply_tint(build_bg(esc["bg"]).convert("RGB"), tuple(esc.get("tint", (1, 1, 1))))
            img = camera_crop(bg, zoom, dx, dy).convert("RGBA")
            img.alpha_composite(self._vignette())
            # piso: ligero oscurecido para asentar al personaje (se mezcla aquí, no por frame)
            img.alpha_composite(self._piso())
            if len(self.bg_cache) > 30:
                self.bg_cache.clear()
            self.bg_cache[bkey] = img
        img = img.copy()


        # íconos de fondo (detrás del personaje)
        icon = esc.get("icon")
        if icon:
            size = F(168)
            g = glyph(icon, rgb(self.accent, 1.0), size)
            sway = math.sin(t * 1.3) * 0.02
            img.alpha_composite(g, (int(F(96) + sway * F(40)), int(F(430) + math.sin(t * 1.7) * F(14))))
            g2 = glyph(icon, rgb(self.accent, 0.78), int(size * 0.62))
            img.alpha_composite(g2, (int(F(556) + math.sin(t * 1.1) * F(22)), int(F(470) + math.cos(t * 1.5) * F(16))))
        icon2 = esc.get("icon2")
        if icon2:
            g3 = glyph(icon2, rgb(self.accent, 0.92), int(F(96)))
            img.alpha_composite(g3, (int(F(600) + math.cos(t * 0.9) * F(16)), int(F(950) + math.sin(t * 1.4) * F(12))))

        # sombra en el piso + personaje
        cx_final = esc.get("centro_x", self.cfg.get("centro_x", 360))
        paste_x = F(cx_final) - int(SPR_W * FIT) // 2
        sh = self.shadow_cache.get(cx_final)
        if sh is None:
            sh = ellipse_shadow(cx_final, 1102, 330, 60, 60)
            self.shadow_cache[cx_final] = sh
        img.alpha_composite(sh, (0, 0))
        def q(v, step=5.0):
            return int(round(v / step))
        key = (round(pose["bob"], 0), pose["eyes"], pose["brow"], pose["mouth"],
               round(pose["tilt"] / 2) * 2, round(pose["head_dy"] / 2) * 2,
               (q(pose["cR"][0]), q(pose["cR"][1])), (q(pose["cL"][0]), q(pose["cL"][1])),
               (q(pose["bR"][0]), q(pose["bR"][1])), (q(pose["bL"][0]), q(pose["bL"][1])))
        spr = self.sprite(pose, key)
        img.alpha_composite(spr, (paste_x, PASTE_TOP))

        if esc.get("icon3"):
            g4 = glyph(esc["icon3"], rgb(self.accent, 0.86), int(F(84)))
            img.alpha_composite(g4, (int(F(150) + math.sin(t * 1.9) * F(18)), int(F(900) + math.cos(t * 1.2) * F(10))))

        return img.resize((W, H), Image.LANCZOS).convert("RGB")

    @lru_cache(maxsize=1)
    def _piso(self):
        capa = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
        ImageDraw.Draw(capa).rectangle([0, F(1140), W2, H2], fill=(0, 0, 0, 16))
        return capa

    @lru_cache(maxsize=1)
    def _vignette(self):
        yy, xx = np.mgrid[0:H2, 0:W2]
        d = np.sqrt(((xx - W2 / 2) / (W2 / 2)) ** 2 + ((yy - H2 / 2) / (H2 / 2)) ** 2)
        a = np.clip((d - 0.72) / 0.6, 0, 1) ** 1.5 * 92
        arr = np.zeros((H2, W2, 4), np.uint8)
        arr[:, :, 3] = a.astype(np.uint8)
        return Image.fromarray(arr)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--test", default=None, help="frames sueltos, p. ej. 0,144,1439")
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out = args.out or f"/tmp/frames_{cfg['slug']}"
    if not out.startswith("/tmp/"):
        raise ValueError("Los frames deben guardarse dentro de /tmp")
    total = round(cfg["duracion"] * FPS)
    renderer = Renderer(cfg)
    if args.test:
        idxs = [int(x) for x in args.test.split(",")]
        os.makedirs(out, exist_ok=True)
        for i in idxs:
            renderer.frame(i).save(os.path.join(out, "frame_%04d.png" % i), compress_level=1)
            print("test", i, flush=True)
        print("OK test ->", out)
        return
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    for i in range(total):
        renderer.frame(i).save(os.path.join(out, "frame_%04d.png" % i), compress_level=1)
        if i % 120 == 0:
            print("frame", i, "/", total, flush=True)
    print("OK", total, "frames ->", out)


if __name__ == "__main__":
    main()
