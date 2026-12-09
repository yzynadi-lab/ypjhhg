#!/usr/bin/env python3
"""Patos: por qué alimentarlos está bien — 3D chibi suave (Cuenta 3), 720x1280 @24fps, 20 s.

Render directo HD con supersampling 2x (LANCZOS a 720x1280), copiado y adaptado de
animacion_nijima/scripts/render_chibi_3d.py:
  - El renderer CONSUME personaje.json (Cuenta 3 «Melena violeta»: melena oscura,
    raya al costado, campera violeta, remera clara). Nunca usa el castaño/remera negra.
  - Construcción por capas adaptada de cuentas/render_modelos.py (mismo diseño aprobado).
  - Escenas cada 6 s (0-6 lago, 6-12 hora de comer, 12-18 patarritas, 18-20 atardecer).
  - Movimientos naturales: saludo, negativa, reparto de grano, inclinación, asentir,
    brazos abiertos, parpadeo y respiración. Patos nadando/pecking en cada plano.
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
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "animacion_nijima" / "cuentas"))
import nijima_core as core          # noqa: E402  (shade_sphere/make_head/make_torso/draw_arm)
import render_modelos as rm         # noqa: E402  (capas aprobadas: oval/put/ell/line/sleeves)

W, H, SS, FPS = 720, 1280, 2, 24
W2, H2 = W * SS, H * SS
DUR = 20.0
N = int(FPS * DUR)
OUT = "/tmp/frames_patos"

CSS = 3                    # supersampling del personaje (diseño 360x500)
SPR_W, SPR_H = 360 * CSS, 500 * CSS   # 1080x1500
FIT = 0.94                 # native -> lienzo SS al pegar
PASTE_TOP = 879            # SS: borde superior del sprite (pies en y=1105 final)
HEAD_S = 1100              # lienzo de la cabeza (cabeza girada sin recortar)

# ------------------------------------------------------------------ perfil Cuenta 3
PERFIL = json.loads((HERE / "personaje.json").read_text(encoding="utf-8"))["personaje"]
assert PERFIL["cuenta"] == "Cuenta 3" and PERFIL["id"] == 3, "personaje.json no es Cuenta 3"
HAIR = tuple(PERFIL["hair"])        # melena oscura
SKIN = tuple(PERFIL["skin"])
JACKET = tuple(PERFIL["shirt"])     # campera violeta
PANTS = tuple(PERFIL["pants"])
SHOES = tuple(PERFIL["shoes"])
CREAM = (235, 226, 207)             # remera clara

# ------------------------------------------------------------------ timeline (s)
# Sincronía con voz.wav (atempo 1.28125, delay 361 ms): frases medidas en el WAV.
TL = dict(
    wave0=0.35, wave_dur=0.95,
    shake0=1.30, shake_dur=0.90,
    scatter0=7.60, scatter_end=10.60,
    feast0=10.45, feast_dur=0.75,
    lean0=12.40, lean_hold=15.00, lean_out=0.50,
    nod0=16.55, nod_dur=0.75,
    open0=18.30,
    heart0=18.85,
)


# ------------------------------------------------------------------ utilidades
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def seg(t, t0, dur):
    return smooth((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)


def lerp(a, b, u):
    return a + (b - a) * u


def bump(t, t0, dur):
    """0 -> 1 -> 0 suave (asentir, sacudida)."""
    if t <= t0 or t >= t0 + dur:
        return 0.0
    return math.sin(math.pi * (t - t0) / dur)


def rgb(c, k=1.0):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def D(v):
    """Diseño -> píxeles nativos del personaje."""
    return int(round(v * CSS))


def F(v):
    """Final -> píxeles del lienzo SS."""
    return int(round(v * SS))


@lru_cache(maxsize=512)
def oval_px(w, h, c):
    """Óvalo sombreado por normales en píxeles nativos."""
    r = math.ceil(max(w, h) / 2) + 2
    im = Image.fromarray(core.shade_sphere(r, c, spec_str=0.19, amb=0.48, diff=0.67))
    return im.resize((w, h), Image.LANCZOS)


def put_px(img, sprite, cx, cy):
    img.alpha_composite(sprite, (cx - sprite.width // 2, cy - sprite.height // 2))


def scene_at(t):
    if t < 6.0:
        return 0
    if t < 12.0:
        return 1
    if t < 18.0:
        return 2
    return 3


# ------------------------------------------------------------------ cabeza Cuenta 3
def build_head(pose):
    """Cabeza: melena lateral detrás + esfera con pelo/raya al costado + flecos barridos."""
    S = HEAD_S
    c = S // 2
    R = 108 * CSS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Masas laterales largas (diseño 65x215 en +-/78,+19 respecto al centro)
    for sx in (-1, 1):
        put_px(im, oval_px(195, 645, HAIR), c + sx * 234, c + 57)
    # Esfera sombreada + cara + fleco ondulado (estilo long, raya al costado)
    mh = core.make_head(nod=pose["nod"], eyes=pose["eyes"], mouth=pose["mouth"],
                        brow=pose["brow"], R=R, hair=HAIR, skin_rgb=SKIN, style="long")
    put_px(im, mh, c, c)
    # Flecos barridos del diseño aprobado (diseño: (-37,-65) 125x65 r24 / (38,-81) 78x62 r-32)
    t1 = oval_px(375, 195, HAIR).rotate(24, resample=Image.BICUBIC, expand=True)
    put_px(im, t1, c - 111, c - 195)
    t2 = oval_px(234, 186, HAIR).rotate(-32, resample=Image.BICUBIC, expand=True)
    put_px(im, t2, c + 114, c - 243)
    if abs(pose["tilt"]) > 0.05:
        im = im.rotate(-pose["tilt"], resample=Image.BICUBIC)
    return im


# ------------------------------------------------------------------ cuerpo Cuenta 3
def draw_jacket_details(im, b):
    """Panel de remera clara, solapas, bolsillos y vivo — capas del diseño aprobado."""
    d = ImageDraw.Draw(im)
    P = rm.P
    d.polygon([P(151, 254 + b), P(209, 254 + b), P(210, 403 + b), P(150, 403 + b)],
              fill=CREAM + (255,))
    d.polygon([P(150, 251 + b), P(165, 284 + b), P(149, 312 + b), P(130, 270 + b)],
              fill=rgb(JACKET, 1.23) + (255,))
    d.polygon([P(210, 251 + b), P(195, 284 + b), P(211, 312 + b), P(230, 270 + b)],
              fill=rgb(JACKET, 1.12) + (255,))
    for sx in (-1, 1):
        x = 180 + sx * 56
        d.rounded_rectangle(rm.B(x - 17, 307 + b, x + 17, 341 + b), radius=3 * CSS,
                            outline=rgb(JACKET, 1.5) + (255,), width=2 * CSS)
        rm.line(im, [(x - 17, 314 + b), (x + 17, 314 + b)], rgb(JACKET, 0.65), 2)
    rm.line(im, [(148, 303 + b), (148, 400 + b)], rgb(JACKET, 1.45), 2)
    rm.line(im, [(212, 303 + b), (212, 400 + b)], rgb(JACKET, 1.45), 2)


def draw_arm_c3(im, a, elbow, hand):
    """Brazo en cápsula de piel con manga violeta larga y mano al final."""
    d = ImageDraw.Draw(im)
    core.draw_arm(d, rm.P(*a), rm.P(*elbow), rm.P(*hand), 12 * CSS,
                  lighter=rgb(SKIN, 1.12), outline=rgb(SKIN, 0.74), skin_rgb=SKIN)
    # Manga: hombro -> codo -> muñeca (13 unidades antes de la mano)
    vx, vy = hand[0] - elbow[0], hand[1] - elbow[1]
    ln = math.hypot(vx, vy) or 1.0
    cuff = (elbow[0] + vx * (1 - 13.0 / ln), elbow[1] + vy * (1 - 13.0 / ln))
    rm.sleeves(im, a, elbow, cuff, JACKET, 17)
    rm.ell(im, hand[0], hand[1], 25, 32, SKIN)


def build_body(pose):
    """Sprite completo 1080x1500 con el perfil de Cuenta 3 y la pose indicada."""
    im = Image.new("RGBA", (SPR_W, SPR_H), (0, 0, 0, 0))
    b = pose["bob"]
    # Melena larga detrás del cuerpo
    rm.ell(im, 103, 201 + b, 68, 191, HAIR)
    rm.ell(im, 257, 201 + b, 68, 191, HAIR)
    # Piernas y zapatillas claras (suelo fijo, no respira)
    for sx in (-1, 1):
        rm.ell(im, 180 + sx * 40, 421, 43, 72, PANTS)
        x_sh = 180 + sx * 43
        rm.ell(im, x_sh, 458, 68, 27, SHOES)
        rm.line(im, [(x_sh - 26, 465), (x_sh + 26, 465)], (231, 227, 217), 4)
    # Torso de la campera + cuello + detalles
    rm.put(im, core.make_torso(w=178 * CSS, h=166 * CSS, color=JACKET), 180, 325 + b)
    rm.ell(im, 180, 247 + b, 42, 55, SKIN)
    draw_jacket_details(im, b)
    # Brazos por delante (gestos cruzan el torso)
    draw_arm_c3(im, pose["aL"], pose["bL"], pose["cL"])
    draw_arm_c3(im, pose["aR"], pose["bR"], pose["cR"])
    # Cabeza rotada sobre el cuello
    head = build_head(pose)
    put_px(im, head, D(180), D(155 + b + pose["head_dy"]))
    return im


# ------------------------------------------------------------------ pose / coreografía
def pose_at(t):
    s = scene_at(t)
    bob = math.sin(t * 2.4) * 1.6                     # respiración
    b = bob
    tilt = math.sin(t * 1.15) * 1.6                   # balanceo natural
    nod = 0.0
    head_dy = 0.0
    eyes, brow = "open", "rel"

    # Parpadeo
    if (t + 0.55) % 3.1 < 0.13:
        eyes = "closed"

    # Escena 1: saludo + negativa con la cabeza
    u_wave = seg(t, TL["wave0"], 0.25) * (1 - seg(t, TL["wave0"] + TL["wave_dur"], 0.25))
    u_shake = bump(t, TL["shake0"], TL["shake_dur"])
    if 0.35 <= t < 0.75 or 18.3 <= t < 18.8:
        eyes = "wide"

    # Escena 2: reparto de grano + cabeceo del festín
    u_scatter = seg(t, TL["scatter0"], 0.30) * (1 - seg(t, TL["scatter_end"], 0.30))
    nod += 0.35 * bump(t, TL["feast0"], TL["feast_dur"])

    # Escena 3: inclinación sobre las crías + asentir con la cabeza
    u_lean = seg(t, TL["lean0"], 0.50) - seg(t, TL["lean_hold"], TL["lean_out"])
    u_lean = clamp(u_lean)
    nod_n = bump(t, TL["nod0"], TL["nod_dur"])
    nod += 0.60 * nod_n + 0.25 * u_lean

    # Escena 4: brazos abiertos
    u_open = seg(t, TL["open0"], 0.50)

    nod = clamp(nod)
    if nod > 0.45:
        eyes = "closed"
    elif u_lean > 0.6:
        eyes = "half"
    if u_shake > 0.35 or nod_n > 0.3 or u_open > 0.5:
        brow = "up"
    tilt += 6.0 * u_shake * math.sin((t - TL["shake0"]) * 17.0)
    tilt += 10.0 * u_lean
    tilt += 5.0 * nod_n
    head_dy -= 8.0 * u_lean

    # Brazos por defecto (diseño aprobado)
    aR, bR, cR = (260, 275 + b), (283, 329 + b), (268, 388 + b)
    aL, bL, cL = (100, 275 + b), (77, 329 + b), (92, 388 + b)

    # Saludo: mano derecha arriba, oscilando
    if u_wave > 0.001:
        wave_c = (332 + 16 * math.sin((t - TL["wave0"]) * 12.0), 158 + b)
        wave_e = (330, 228 + b)
        cR = (lerp(cR[0], wave_c[0], u_wave), lerp(cR[1], wave_c[1], u_wave))
        bR = (lerp(bR[0], wave_e[0], u_wave), lerp(bR[1], wave_e[1], u_wave))

    # Reparto: brazo derecho barre de fuera hacia dentro
    if u_scatter > 0.001:
        swing = 0.5 - 0.5 * math.cos((t - TL["scatter0"]) * 6.0)
        sc_c = (lerp(326, 224, swing), lerp(352, 300, swing) + b)
        sc_e = ((aR[0] + sc_c[0]) / 2 + 20, (aR[1] + sc_c[1]) / 2 + 12)
        cR = (lerp(cR[0], sc_c[0], u_scatter), lerp(cR[1], sc_c[1], u_scatter))
        bR = (lerp(bR[0], sc_e[0], u_scatter), lerp(bR[1], sc_e[1], u_scatter))

    # Inclinación: manos hacia las crías (abajo-derecha)
    if u_lean > 0.001:
        ln_cR, ln_eR = (296, 415 + b), (318, 358 + b)
        ln_cL, ln_eL = (112, 412 + b), (58, 352 + b)
        cR = (lerp(cR[0], ln_cR[0], u_lean), lerp(cR[1], ln_cR[1], u_lean))
        bR = (lerp(bR[0], ln_eR[0], u_lean), lerp(bR[1], ln_eR[1], u_lean))
        cL = (lerp(cL[0], ln_cL[0], u_lean), lerp(cL[1], ln_cL[1], u_lean))
        bL = (lerp(bL[0], ln_eL[0], u_lean), lerp(bL[1], ln_eL[1], u_lean))

    # Brazos abiertos (cierre): puños arriba al pecho, codos afuera
    if u_open > 0.001:
        rise = 6 * math.sin((t - TL["open0"]) * 3.0)
        op_cR, op_eR = (220, 300 + b - rise), (282, 350 + b)
        op_cL, op_eL = (140, 300 + b - rise), (78, 350 + b)
        cR = (lerp(cR[0], op_cR[0], u_open), lerp(cR[1], op_cR[1], u_open))
        bR = (lerp(bR[0], op_eR[0], u_open), lerp(bR[1], op_eR[1], u_open))
        cL = (lerp(cL[0], op_cL[0], u_open), lerp(cL[1], op_cL[1], u_open))
        bL = (lerp(bL[0], op_eL[0], u_open), lerp(bL[1], op_eL[1], u_open))

    return dict(bob=b, head_dy=head_dy, nod=nod, tilt=tilt, eyes=eyes, brow=brow,
                mouth="neutral", aR=aR, bR=bR, cR=cR, aL=aL, bL=bL, cL=cL)


# ------------------------------------------------------------------ patos
def draw_duck(img, x, y, s=1.0, kind="drake", facing=1, dip=0.0, phase=0.0,
              water=False, water_color=(92, 156, 186)):
    """Pato estilizado sombreado. x,y en coordenadas finales; kind: drake/hen/duckling."""
    dr = ImageDraw.Draw(img, "RGBA")
    bob = (math.sin(phase) * 2.0 * s) if water else 0.0
    y = y + bob
    if kind == "duckling":
        body_c, head_c, bill_c = (240, 202, 96), (243, 208, 106), (238, 168, 62)
    elif kind == "drake":
        body_c, head_c, bill_c = (158, 138, 116), (46, 104, 62), (236, 164, 58)
    else:
        body_c, head_c, bill_c = (156, 118, 78), (140, 104, 66), (236, 164, 58)

    def ov(cx, cy, w, h, c, rot=0):
        spr = oval_px(max(4, int(w * s * SS)), max(4, int(h * s * SS)), c)
        if rot:
            spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(spr, (F(cx) - spr.width // 2, F(cy) - spr.height // 2))

    # Cola
    dr.polygon([(F(x - 44 * s * facing), F(y - 30 * s)),
                (F(x - 66 * s * facing), F(y - 40 * s)),
                (F(x - 42 * s * facing), F(y - 14 * s))],
               fill=rgb(body_c, 0.8) + (255,))
    # Cuerpo + ala
    ov(x, y - 27 * s, 98 * s, 56 * s, body_c)
    ov(x - 6 * s * facing, y - 26 * s, 54 * s, 30 * s, rgb(body_c, 0.86))
    # Cuello + cabeza (dip = cabeceo para comer)
    hx = x + facing * 30 * s
    hy = y - 68 * s + dip * 36 * s
    dr.line([(F(x + facing * 22 * s), F(y - 44 * s)), (F(hx), F(hy))],
            fill=head_c + (255,), width=max(3, int(17 * s * SS)))
    if kind == "drake":
        dr.line([(F(x + facing * 24 * s), F(y - 42 * s)), (F(x + facing * 27 * s), F(y - 34 * s))],
                fill=(238, 238, 234, 255), width=max(2, int(5 * s * SS)))
    ov(hx, hy, 40 * s, 36 * s, head_c)
    # Pico
    dr.polygon([(F(hx + facing * 15 * s), F(hy + 1 * s)),
                (F(hx + facing * 35 * s), F(hy + 7 * s)),
                (F(hx + facing * 15 * s), F(hy + 13 * s))],
               fill=bill_c + (255,))
    # Ojo con brillo
    ex, ey = hx + facing * 5 * s, hy - 5 * s
    r = max(2, int(4 * s * SS))
    dr.ellipse([F(ex) - r, F(ey) - r, F(ex) + r, F(ey) + r], fill=(24, 20, 18, 255))
    g = max(1, int(1.6 * s * SS))
    dr.ellipse([F(ex) - g, F(ey) - g, F(ex) + g, F(ey) + g], fill=(255, 255, 255, 230))
    if water:
        # Línea de agua sobre el cuerpo bajo + ondas
        dr.ellipse([F(x - 58 * s), F(y - 12 * s), F(x + 58 * s), F(y + 14 * s)],
                   outline=(168, 208, 224, 170), width=max(2, int(2.5 * SS)))
        for k in (-1, 1):
            dr.ellipse([F(x + k * 46 * s - 26 * s), F(y - 6 * s),
                        F(x + k * 46 * s + 26 * s), F(y + 10 * s)],
                       outline=(160, 202, 220, 120), width=max(1, int(2 * SS)))


def peck(t, phase, active=True):
    if not active:
        return 0.0
    return max(0.0, math.sin(t * 2.7 + phase)) ** 3


# ------------------------------------------------------------------ fondos por escena
def _vgrad(arr, y0, y1, c_top, c_bot, gamma=1.0):
    y1 = min(y1, arr.shape[0])
    u = (np.linspace(0, 1, y1 - y0) ** gamma)[:, None, None]
    arr[y0:y1] = (np.array(c_top) * (1 - u) + np.array(c_bot) * u).astype(np.uint8)


def _clouds(dr, spots):
    for (cx, cy, sc) in spots:
        for (dx, dy, w, h) in ((0, 0, 120, 44), (-58, 12, 84, 34), (62, 10, 92, 36), (18, -18, 74, 38)):
            x0, y0 = F(cx + dx * sc - w * sc / 2), F(cy + dy * sc - h * sc / 2)
            dr.ellipse([x0, y0, x0 + F(w * sc), y0 + F(h * sc)], fill=(250, 251, 253))


def _trees(dr, base_y, xs, c1=(74, 128, 84), c2=(88, 144, 94), sc=1.0):
    for i, x in enumerate(xs):
        dr.rectangle([F(x - 9 * sc), F(base_y - 20), F(x + 9 * sc), F(base_y + 40)],
                     fill=(96, 74, 52))
        w, h = 150 * sc, 130 * sc
        dr.ellipse([F(x - w / 2), F(base_y - h), F(x + w / 2), F(base_y + 30 * sc)],
                   fill=c1 if i % 2 else c2)


_BG_CACHE = {}


def build_bg(s):
    if s in _BG_CACHE:
        return _BG_CACHE[s].copy()
    if s == 0:
        arr = np.zeros((H2, W2, 3), np.uint8)
        _vgrad(arr, 0, F(790), (122, 182, 220), (198, 228, 240), 0.9)
        _vgrad(arr, F(790), H2, (112, 170, 92), (84, 140, 68), 1.1)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img)
        _clouds(dr, ((110, 190, 1.0), (420, 140, 0.8), (620, 250, 0.7)))
        _trees(dr, 795, (60, 210, 380, 560, 690))
        dr.rounded_rectangle([F(-40), F(838), F(760), F(1016)], radius=F(64), fill=(92, 156, 186))
        dr.rounded_rectangle([F(-40), F(838), F(760), F(858)], radius=F(18), fill=(108, 172, 200))
        dr.line([F(0), F(1016), F(720), F(1016)], fill=(76, 134, 150), width=F(3))
    elif s == 1:
        arr = np.zeros((H2, W2, 3), np.uint8)
        _vgrad(arr, 0, F(530), (132, 190, 224), (204, 230, 240), 0.9)
        _vgrad(arr, F(530), H2, (114, 172, 94), (88, 144, 70), 1.05)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img)
        _clouds(dr, ((150, 150, 0.85), (560, 120, 0.7)))
        _trees(dr, 540, (80, 300, 540, 700), sc=0.9)
        dr.ellipse([F(-210), F(566), F(430), F(866)], fill=(90, 152, 182))
        dr.ellipse([F(-210), F(566), F(430), F(596)], fill=(106, 168, 196))
        # juncos a la orilla
        for x in (355, 385, 415, 448):
            dr.line([F(x), F(806), F(x - 6), F(680)], fill=(64, 116, 66), width=F(5))
            dr.ellipse([F(x - 11), F(656), F(x + 1), F(700)], fill=(122, 92, 56))
        # flor y arbusto
        dr.ellipse([F(560), F(1150), F(700), F(1280)], fill=(72, 128, 76))
        for (fx, fy) in ((90, 1180), (140, 1240), (330, 1210)):
            dr.ellipse([F(fx), F(fy), F(fx + 12), F(fy + 12)], fill=(246, 244, 238))
    elif s == 2:
        arr = np.zeros((H2, W2, 3), np.uint8)
        _vgrad(arr, 0, F(470), (140, 196, 226), (208, 232, 240), 0.9)
        _vgrad(arr, F(470), H2, (120, 178, 98), (92, 148, 74), 1.0)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img)
        _clouds(dr, ((520, 130, 0.8),))
        _trees(dr, 440, (120, 470, 660), sc=0.75)
        dr.rounded_rectangle([F(-40), F(430), F(760), F(566)], radius=F(40), fill=(94, 158, 188))
        dr.rounded_rectangle([F(-40), F(430), F(760), F(452)], radius=F(14), fill=(110, 174, 202))
        dr.ellipse([F(590), F(1040), F(760), F(1200)], fill=(74, 130, 78))
        for (fx, fy) in ((80, 1040), (250, 1150), (470, 1240), (620, 980), (150, 960)):
            dr.ellipse([F(fx), F(fy), F(fx + 11), F(fy + 11)], fill=(248, 246, 240))
            dr.ellipse([F(fx + 3), F(fy + 3), F(fx + 8), F(fy + 8)], fill=(240, 200, 90))
    else:
        arr = np.zeros((H2, W2, 3), np.uint8)
        _vgrad(arr, 0, F(360), (86, 66, 138), (196, 110, 128), 0.8)
        _vgrad(arr, F(360), F(775), (196, 110, 128), (255, 196, 124), 1.1)
        _vgrad(arr, F(775), H2, (76, 106, 74), (60, 88, 62), 1.0)
        img = Image.fromarray(arr)
        dr = ImageDraw.Draw(img)
        # sol bajo + nubes cálidas
        dr.ellipse([F(452), F(636), F(548), F(732)], fill=(255, 226, 152))
        dr.ellipse([F(434), F(618), F(566), F(750)], fill=(255, 210, 130))
        for (cx, cy, w, h) in ((150, 300, 240, 40), (560, 230, 200, 34), (330, 430, 280, 36)):
            dr.ellipse([F(cx - w / 2), F(cy - h / 2), F(cx + w / 2), F(cy + h / 2)],
                       fill=(226, 150, 140))
        _trees(dr, 782, (70, 250, 470, 660), c1=(54, 66, 72), c2=(62, 76, 80), sc=0.95)
        dr.rounded_rectangle([F(-40), F(836), F(760), F(1018)], radius=F(64), fill=(196, 124, 106))
        dr.rounded_rectangle([F(-40), F(836), F(760), F(856)], radius=F(18), fill=(214, 146, 120))
    _BG_CACHE[s] = img
    return img.copy()


# ------------------------------------------------------------------ elementos dinámicos
def draw_water_life(img, s, t):
    dr = ImageDraw.Draw(img, "RGBA")
    if s == 0:
        for k in range(7):
            x = ((t * 16 + k * 240) % (W + 240)) - 120
            y = 872 + (k % 3) * 46
            dr.line([F(x), F(y), F(x + 54), F(y)], fill=(150, 198, 220, 150), width=F(3))
    elif s == 1:
        for k in range(4):
            x = ((t * 12 + k * 170) % 440) - 40
            y = 640 + (k % 2) * 90
            dr.line([F(x), F(y), F(x + 44), F(y)], fill=(150, 198, 220, 140), width=F(3))
    elif s == 3:
        for k in range(9):
            y = 870 + k * 16
            w = 26 + 18 * math.sin(t * 2.2 + k * 0.9)
            dr.line([F(500 - w), F(y), F(500 + w), F(y)],
                    fill=(255, 214, 150, 160), width=F(3))


def grain_dots(s):
    """Grano ya repartido sobre el césped (semilla fija)."""
    if s == 1:
        rng = np.random.RandomState(11)
        return [(float(x), float(y)) for x, y in zip(rng.randint(90, 330, 16),
                                                     rng.randint(1068, 1100, 16))]
    if s == 2:
        rng = np.random.RandomState(23)
        return [(float(x), float(y)) for x, y in zip(rng.randint(430, 650, 12),
                                                     rng.randint(1074, 1104, 12))]
    return []


GRAINS = None


def grain_events(scene_cx):
    """Posiciones de emisión (mano) y trayectoria de cada grano en coordenadas finales."""
    global GRAINS
    if GRAINS is not None:
        return GRAINS
    events = []
    paste_x = scene_cx * 2 - int(SPR_W * FIT) // 2

    def to_final(dx, dy):
        return ((paste_x + D(dx) * FIT) / 2.0, (PASTE_TOP + D(dy) * FIT) / 2.0)

    rng = np.random.RandomState(5)
    ground = 1092.0
    g = 540.0
    for k in range(12):
        tb = TL["scatter0"] + 0.25 * k
        swing = 0.5 - 0.5 * math.cos((tb - TL["scatter0"]) * 6.0)
        hx = lerp(326, 224, swing)
        hy = lerp(352, 300, swing) + math.sin(tb * 2.4) * 1.6
        px, py = to_final(hx, hy)
        vx = -360 - rng.uniform(0, 40)
        vy = -100 - rng.uniform(0, 15)
        # tiempo de aterrizaje: py + vy*dt + g/2*dt^2 = ground
        disc = vy * vy + 2 * g * max(0.0, ground - py)
        dt_land = (-vy + math.sqrt(disc)) / g
        events.append((tb, px, py, vx, vy, dt_land, px + vx * dt_land))
    GRAINS = events
    return events


def draw_grains(img, t, s):
    dr = ImageDraw.Draw(img, "RGBA")
    for (x, y) in grain_dots(s):
        r = F(3)
        dr.ellipse([F(x) - r, F(y) - r, F(x) + r, F(y) + r], fill=(224, 192, 124, 255))
    if s != 1:
        return
    ground = 1092.0
    for (tb, px, py, vx, vy, dt_land, x_land) in grain_events(470):
        dt = t - tb
        if dt < 0 or dt > 3.0:
            continue
        if dt >= dt_land:
            x, y = x_land, ground
            fade = 1.0 - clamp((dt - dt_land - 0.9) / 0.7)
            if fade <= 0.02:
                continue
        else:
            x = px + vx * dt
            y = py + vy * dt + 0.5 * 540 * dt * dt
            fade = 1.0
        r = F(3.2)
        dr.ellipse([F(x) - r, F(y) - r, F(x) + r, F(y) + r],
                   fill=(230, 200, 130, int(255 * fade)))


def draw_heart(img, t):
    if t < TL["heart0"]:
        return
    k = (t - TL["heart0"])
    sc = (1.0 + 0.14 * math.sin(k * 7.0)) * clamp(k / 0.35)
    cx, cy = 548, 548 - 10 * clamp(k / 1.0)
    dr = ImageDraw.Draw(img, "RGBA")
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((F(cx + hx * sc), F(cy + hy * sc)))
    dr.polygon(pts, fill=(228, 68, 82, 255))
    dr.line(pts + [pts[0]], fill=(255, 255, 255, 200), width=F(2))


# ------------------------------------------------------------------ frame
_SHADOW = None


def char_shadow():
    global _SHADOW
    if _SHADOW is None:
        sh = Image.new("RGBA", (F(340), F(70)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, 78))
        _SHADOW = sh.filter(ImageFilter.GaussianBlur(F(9)))
    return _SHADOW


CX_BY_SCENE = (360.0, 470.0, 320.0, 360.0)


def build_frame(i):
    t = i / FPS
    s = scene_at(t)
    img = build_bg(s).convert("RGBA")
    draw_water_life(img, s, t)

    cx = CX_BY_SCENE[s]

    # Patos de cada plano (detrás del personaje)
    if s == 0:
        x_sw = 30 + (t / 6.0) * 210
        draw_duck(img, x_sw, 912, 1.0, "drake", facing=1, phase=t * 3.0, water=True)
        draw_duck(img, 618, 890, 0.85, "hen", facing=-1, phase=t * 2.6 + 1.5, water=True)
    elif s == 1:
        draw_duck(img, 170, 776, 0.8, "hen", facing=-1, phase=t * 2.4, water=True)
        draw_duck(img, 128, 1092, 1.0, "hen", facing=1, dip=peck(t, 0.0, t > 8.4),
                  phase=t * 1.0)
        draw_duck(img, 252, 1086, 1.05, "drake", facing=1, dip=peck(t, 2.1, t > 8.8),
                  phase=t * 1.2 + 1.0)
    elif s == 2:
        draw_duck(img, 452, 1094, 1.0, "hen", facing=1, dip=peck(t, 1.2, t > 12.8),
                  phase=t * 0.8)
        draw_duck(img, 524, 1106, 0.46, "duckling", facing=1, dip=peck(t, 0.4, True),
                  phase=t * 1.4)
        draw_duck(img, 578, 1100, 0.44, "duckling", facing=-1, dip=peck(t, 2.6, True),
                  phase=t * 1.7 + 1.0)
        draw_duck(img, 632, 1108, 0.42, "duckling", facing=1, dip=peck(t, 4.2, True),
                  phase=t * 1.5 + 2.0)
    else:
        draw_duck(img, 540, 1096, 1.0, "drake", facing=-1, dip=peck(t, 0.8, True),
                  phase=t * 1.1, water=False)
        draw_duck(img, 468, 1110, 0.45, "duckling", facing=-1, dip=peck(t, 3.0, True),
                  phase=t * 1.6)
        draw_duck(img, 624, 1104, 0.44, "duckling", facing=-1, dip=peck(t, 1.6, True),
                  phase=t * 1.3 + 1.0)

    # Sombra + personaje
    pose = pose_at(t)
    shadow = char_shadow()
    img.alpha_composite(shadow, (F(cx) - shadow.width // 2, F(1100) - shadow.height // 2))
    sprite = build_body(pose)
    spr = sprite.resize((int(SPR_W * FIT), int(SPR_H * FIT)), Image.LANCZOS)
    px = F(cx) - spr.width // 2
    img.alpha_composite(spr, (px, PASTE_TOP))

    # Grano en el aire y corazón (por delante)
    draw_grains(img, t, s)
    draw_heart(img, t)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--test", default=None,
                    help="frames sueltos a renderizar, p. ej. 0,143,144,287,479")
    args = ap.parse_args()
    out = args.out
    if not out.startswith("/tmp/"):
        raise ValueError("Los frames deben guardarse dentro de /tmp")
    if args.test:
        idxs = [int(x) for x in args.test.split(",")]
        os.makedirs(out, exist_ok=True)
        for i in idxs:
            build_frame(i).save(os.path.join(out, "frame_%04d.png" % i))
            print("test frame", i, flush=True)
        print("OK test ->", out)
        return
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    for i in range(N):
        build_frame(i).save(os.path.join(out, "frame_%04d.png" % i))
        if i % 40 == 0:
            print("frame", i, "/", N, flush=True)
    print("OK", N, "frames ->", out)


if __name__ == "__main__":
    main()
