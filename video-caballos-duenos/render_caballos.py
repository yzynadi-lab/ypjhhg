#!/usr/bin/env python3
"""Tu caballo también te reconoce — chibi suave, 720x1280 @24fps, 20 s.

Adaptado del render /animacion_nijima: conserva la esfera sombreada por normales,
el pelo, el torso, los brazos y el supersampling 2x. Cuatro planos con cortes a
6, 12 y 18 s; los frames se guardan fuera del repositorio, en /tmp.
"""
import math
import os
import shutil
import argparse
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

W, H, SS, FPS = 720, 1280, 2, 24
W2, H2 = W * SS, H * SS
DUR = 20.0
N = int(FPS * DUR)
OUT = "/tmp/frames_caballos_base"

# ---------------------------------------------------------------- timeline (s)
# Disparos según timings.json; los cortes siempre se evalúan por número de frame.
TL = dict(reconoce=2.39, voz=4.17, paseo=7.29, confianza=8.40,
          vinculo=10.10, paciencia=12.39, equipo=15.33, comparte=17.37,
          corte1=6.0, corte2=12.0, corte3=18.0)

# ---------------------------------------------------------------- utilidades
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def seg(t, t0, dur):
    """progreso suave 0..1 dentro de [t0, t0+dur]"""
    return smooth((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)

def invseg(t, t0, t1):
    """0 antes de t0, 1 después de t1, suave en medio"""
    if t <= t0:
        return 0.0
    if t >= t1:
        return 1.0
    return smooth((t - t0) / (t1 - t0))

def lerp(a, b, u):
    return a + (b - a) * u

# ---------------------------------------------------------------- esfera sombreada
def shade_sphere(R, base, spec_pow=26.0, spec_str=0.32, amb=0.44, diff=0.72,
                 light=(-0.42, -0.58, 0.70)):
    """RGBA (np float) de una esfera de radio R con luz difusa+especular."""
    pad = 4
    S = 2 * R + 2 * pad
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    dx = xx - (S // 2)
    dy = yy - (S // 2)
    d2 = dx * dx + dy * dy
    inside = d2 < R * R
    nz = np.sqrt(np.clip(R * R - d2, 0, None)) / R
    nx = np.where(inside, dx / R, 0.0)
    ny = np.where(inside, dy / R, 0.0)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hv = L + np.array([0.0, 0.0, 1.0])
    Hv /= np.linalg.norm(Hv)
    spec = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** spec_pow
    base = np.asarray(base, float)
    col = base[None, None, :] * (amb + diff * lam[..., None]) + 255.0 * spec_str * spec[..., None]
    col = np.clip(col, 0, 255)
    d = np.sqrt(d2)
    alpha = np.clip((R - d) / 1.6 + 0.5, 0, 1)
    rgba = np.dstack([col, alpha[..., None] * 255.0])
    return rgba.astype(np.uint8)

# ---------------------------------------------------------------- cabeza
def make_head(nod=0.0, eyes="open", mouth="neutral", brow="rel", R=None):
    """Sprite RGBA de la cabeza (esfera + pelo casco + mechón + cara). nod 0..1 baja la cara."""
    R = R or int(108 * SS)
    rgba = shade_sphere(R, (234, 185, 141), spec_pow=30, spec_str=0.22, amb=0.46, diff=0.70)
    img = Image.fromarray(rgba, "RGBA")
    S = img.size[0]
    cx = cy = S // 2
    dy_f = nod * 0.24 * R  # la cara baja cuando cabecea

    # --- pelo: casco con fleco ondulado + laterales
    yy, xx = np.mgrid[0:S, 0:S].astype(float)
    dx = xx - cx
    dy = yy - cy
    d = np.sqrt(dx * dx + dy * dy)
    fringe = -0.20 * R + 0.075 * R * np.sin(dx / R * 5.4 + 0.7)
    side_reach = 0.30 * R - 0.9 * np.clip(np.abs(dx) - 0.72 * R, 0, None)
    hair_m = (d < R * 0.995) & (
        (dy < fringe) | ((np.abs(dx) > 0.72 * R) & (dy < side_reach))
    )
    hair_rgba = shade_sphere(R, (98, 62, 38), spec_pow=16, spec_str=0.50, amb=0.42, diff=0.78)
    arr = np.array(img)
    hm = hair_m[..., None]
    arr = np.where(hm, hair_rgba.astype(float), arr.astype(float))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    dr = ImageDraw.Draw(img)

    # mechón (cowlick) sobre la cabeza
    dr.polygon([
        (cx + int(0.02 * R), cy - int(0.99 * R)),
        (cx + int(0.20 * R), cy - int(1.34 * R)),
        (cx + int(0.26 * R), cy - int(0.93 * R)),
    ], fill=(74, 46, 28, 255))

    # --- cara
    ex = int(0.355 * R)
    ey = int(0.10 * R + dy_f)
    erx, ery = int(0.150 * R), int(0.190 * R)
    skin = (234, 185, 141, 255)
    ink = (22, 16, 12, 255)
    brow_c = (60, 38, 24, 255)

    def eye_pair(fn):
        for sx in (-1, 1):
            fn(cx + sx * ex, cy + ey)

    if eyes == "open" or eyes == "wide":
        k = 1.32 if eyes == "wide" else 1.0
        def draw_open(x, y):
            rx, ry = int(erx * k), int(ery * k)
            dr.ellipse([x - rx, y - ry, x + rx, y + ry], fill=ink)
            # brillo
            hx, hy = x - int(rx * 0.35), y - int(ry * 0.45)
            r = max(2, int(rx * 0.30))
            dr.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(255, 255, 255, 235))
        eye_pair(draw_open)
    elif eyes == "half":
        def draw_half(x, y):
            rx, ry = erx, ery
            dr.ellipse([x - rx, y - ry, x + rx, y + ry], fill=ink)
            # párpado superior (piel) cubre la mitad
            dr.rectangle([x - rx - 1, y - ry - 1, x + rx + 1, y - int(ry * 0.15)], fill=skin)
            dr.line([x - rx, y - int(ry * 0.15), x + rx, y - int(ry * 0.15)],
                    fill=(150, 108, 76, 255), width=max(2, int(0.03 * R)))
        eye_pair(draw_half)
    else:  # closed
        def draw_closed(x, y):
            rx = int(erx * 1.15)
            ry = int(ery * 0.75)
            # parábola hacia abajo (ojo cerrado en calma)
            pts = []
            for i in range(13):
                u = -1 + 2 * i / 12
                px = x + int(u * rx)
                py = y + int((u * u) * ry * 0.9 - ry * 0.25)
                pts.append((px, py))
            dr.line(pts, fill=ink, width=max(3, int(0.045 * R)), joint="curve")
        eye_pair(draw_closed)

    # cejas (sobre la piel, justo debajo del fleco)
    by = cy + ey - int(0.22 * R)
    bw = int(0.16 * R)
    bh = max(3, int(0.045 * R))
    lift = int(0.06 * R) if brow == "up" else 0
    for sx in (-1, 1):
        x0 = cx + sx * ex - bw // 2
        y_a = by - lift if sx < 0 else by - lift
        y_b = by + (int(0.03 * R) if brow == "rel" else -int(0.02 * R))
        dr.line([(x0, y_a), (x0 + bw, y_b)], fill=brow_c, width=bh)

    # boca
    my = cy + int(0.46 * R + dy_f)
    if mouth == "yawn":
        k = max(0.22, globals().get("_yawn_k", 1.0))
        rx, ry = int(0.20 * R * k), int(0.26 * R * k)
        dr.ellipse([cx - rx, my - ry, cx + rx, my + ry], fill=(74, 26, 26, 255))
        dr.ellipse([cx - int(rx * 0.55), my - int(ry * 0.15),
                    cx + int(rx * 0.55), my + int(ry * 0.85)], fill=(140, 62, 62, 255))
    elif mouth == "o":
        r = int(0.105 * R)
        dr.ellipse([cx - r, my - r, cx + r, my + r], fill=(74, 26, 26, 255))
    elif mouth == "flat":
        w = int(0.20 * R)
        dr.line([(cx - w, my), (cx + w, my)], fill=(110, 70, 48, 255),
                width=max(3, int(0.04 * R)))
    else:  # neutral / smile
        w = int(0.17 * R)
        pts = []
        for i in range(9):
            u = -1 + 2 * i / 8
            px = cx + int(u * w)
            py = my + int((u * u) * (-0.30 * R) * 0.35 + 0.03 * R)
            pts.append((px, py))
        dr.line(pts, fill=(110, 70, 48, 255), width=max(3, int(0.042 * R)), joint="curve")
    return img

# ---------------------------------------------------------------- torso
_TORSO_CACHE = {}
def make_torso(w=None, h=None):
    key = (w, h)
    if key in _TORSO_CACHE:
        return _TORSO_CACHE[key]
    w = w or int(205 * SS)
    h = h or int(195 * SS)
    # máscara de rectángulo redondeado
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([2, 2, w - 3, h - 3], radius=int(44 * SS), fill=255)
    mask = np.array(m).astype(float) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    # luz desde arriba-izquierda
    g = 1.18 - 0.42 * (xx / w) - 0.52 * (yy / h)
    base = np.array([26, 26, 28], float)
    col = np.clip(base[None, None, :] * g[..., None], 0, 255)
    # brillo sutil en el borde superior
    top = np.exp(-yy / (7.0 * SS)) * 34
    col = np.clip(col + top[..., None], 0, 255)
    rgba = np.dstack([col, mask[..., None] * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    _TORSO_CACHE[key] = img
    return img

# ---------------------------------------------------------------- brazos
def draw_arm(dr, p0, p1, p2, r, lighter=(246, 205, 165), outline=(168, 120, 82)):
    pts = [p0, p1, p2]
    # contorno
    for i in range(2):
        dr.line([pts[i], pts[i + 1]], fill=outline + (255,), width=int(r * 2 + 7), joint="curve")
    for c in pts:
        dr.ellipse([c[0] - r - 3, c[1] - r - 3, c[0] + r + 3, c[1] + r + 3], fill=outline + (255,))
    # piel
    for i in range(2):
        dr.line([pts[i], pts[i + 1]], fill=(234, 185, 141, 255), width=int(r * 2), joint="curve")
    for c in pts:
        dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(234, 185, 141, 255))
    # luz
    for i in range(2):
        a, b = pts[i], pts[i + 1]
        off = (-int(r * 0.35), -int(r * 0.35))
        dr.line([(a[0] + off[0], a[1] + off[1]), (b[0] + off[0], b[1] + off[1])],
                fill=lighter + (200,), width=max(2, int(r * 0.55)), joint="curve")

# ---------------------------------------------------------------- escenas del caballo
# Los fondos son placas sin personajes, precargadas y compuestas a la resolución
# de supersampling. Los personajes, sus sombras y detalles sí se renderizan a 2x.
_ROOT = Path(__file__).resolve().parent
_BG = {}

def p(v):
    return int(round(v * SS))


def pt(x, y):
    return (p(x), p(y))


def box(x0, y0, x1, y1):
    return [p(x0), p(y0), p(x1), p(y1)]


def build_background(name, t=0.0):
    if name not in _BG:
        raw = Image.open(_ROOT / "fondos" / (name + ".png")).convert("RGB")
        extra = p(80) if name == "potrero" else 0
        _BG[name] = ImageOps.fit(raw, (W2 + extra, H2), method=Image.Resampling.LANCZOS).convert("RGBA")
    if name == "potrero":
        # El horizonte se mueve despacio; el pasto cercano se desplaza más rápido.
        x = p(80 * clamp((t - TL["corte1"]) / (TL["corte2"] - TL["corte1"])))
        return _BG[name].crop((x, 0, x + W2, H2))
    return _BG[name].copy()


@lru_cache(maxsize=48)
def ellipsoid(w, h, color, spec=22):
    """Esfera de normales del render original adaptada como elipsoide suave."""
    w, h = int(w), int(h)
    r = max(p(max(w, h)) // 2, 2)
    arr = shade_sphere(r, color, spec_pow=26, spec_str=spec / 100,
                       amb=0.47, diff=0.72)
    sprite = Image.fromarray(arr, "RGBA")
    return sprite.resize((p(w), p(h)), Image.Resampling.LANCZOS)


@lru_cache(maxsize=12)
def human_head(radius, eyes="open"):
    # make_head es exactamente el rig esférico/pelo de animacion_nijima.
    return make_head(R=p(radius), eyes=eyes, mouth="neutral", brow="rel")


def paste_center(img, sprite, x, y):
    img.alpha_composite(sprite, (p(x) - sprite.width // 2, p(y) - sprite.height // 2))


@lru_cache(maxsize=12)
def shadow_sprite(width, height):
    pad = 22
    im = Image.new("RGBA", (p(width + 2 * pad), p(height + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse(box(pad, pad, pad + width, pad + height), fill=(25, 20, 14, 95))
    return im.filter(ImageFilter.GaussianBlur(p(9)))


def ground_shadow(img, x, y, width, height=24):
    paste_center(img, shadow_sprite(int(width), int(height)), x, y)


def line_round(d, points, width, color):
    pts = [pt(x, y) for x, y in points]
    d.line(pts, fill=color, width=p(width), joint="curve")
    rr = width / 2
    for x, y in (points[0], points[-1]):
        d.ellipse(box(x-rr, y-rr, x+rr, y+rr), fill=color)


def capsule_limb(d, points, width, color, outline, highlight=None):
    line_round(d, points, width + 5, outline)
    line_round(d, points, width, color)
    if highlight:
        q = [(x - width * .15, y - width * .10) for x, y in points]
        line_round(d, q, max(2, width * .16), highlight)


def draw_hoof(d, foot, direction, scale, far=False):
    x, y = foot
    w, h = 24 * scale, 13 * scale
    col = (56, 39, 30, 255) if not far else (67, 47, 36, 255)
    d.rounded_rectangle(box(x-w*.56, y-h*.36, x+w*.56, y+h*.72),
                        radius=p(3*scale), fill=col, outline=(43, 28, 23, 255), width=p(1.4*scale))
    d.line([pt(x-w*.42, y+h*.35), pt(x+w*.35, y+h*.35)],
           fill=(117, 86, 63, 255), width=max(1, p(1.5*scale)))


def draw_horse(img, cx, ground, t, *, direction=1, scale=1.0, walking=False,
               head_lower=0.0, attention=0.0):
    """Caballo articulado; devuelve hocico y silla en coordenadas lógicas.

    El pie más bajo se alinea con el suelo, tanto en el ciclo como en reposo.
    Las patas lejanas quedan detrás de la esfera-cuerpo y las cercanas delante.
    """
    phase = (t - TL["corte1"]) * math.tau * 1.35 if walking else math.sin(t * .8) * .12
    s = scale
    def xw(x): return cx + direction * x * s
    # Caderas/hombros, fases y tonos de las cuatro patas.
    leg_def = [(53, 44, 0.32, True, True), (-69, 42, 2.7, False, True),
               (96, 46, 0.0, True, False), (-107, 44, 2.38, False, False)]
    legs = []
    for hipx, hipy, off, front, far in leg_def:
        a = (.68 * math.sin(phase + off)) if walking else (.06 * math.sin(phase + off))
        bend = (.42 * max(0, math.sin(phase + off - 1.1))) if walking else .03
        shin = a - bend * (1 if front else -1)
        L1, L2 = 62, 65
        knee = (hipx + math.sin(a)*L1, hipy + math.cos(a)*L1)
        foot = (knee[0] + math.sin(shin)*L2, knee[1] + math.cos(shin)*L2)
        legs.append((hipx, hipy, knee, foot, far))
    max_foot = max(item[3][1] for item in legs) + 8
    body_y = ground - max_foot * s
    def wp(x, y): return (xw(x), body_y + y*s)
    dr = ImageDraw.Draw(img)
    ground_shadow(img, cx, ground+8*s, int(360*s), int(27*s))
    dr = ImageDraw.Draw(img)

    # Cola de mechones redondeados con oscilación independiente.
    tail_sway = 12*math.sin((t*4.2 if walking else t*1.6)+.4)
    tail_path = [wp(-135,-20), wp(-168, -2), wp(-182, 43+tail_sway*.45),
                 wp(-170, 82+tail_sway)]
    line_round(dr, tail_path, 35*s, (71, 39, 26, 255))
    line_round(dr, [(x-direction*5*s,y-2*s) for x,y in tail_path], 7*s, (115, 68, 42, 255))
    for k in (-7, 6):
        line_round(dr, [(x+direction*k*s,y+3*s) for x,y in tail_path[1:]], 3*s, (132, 81, 48, 255))

    def leg(item):
        hipx, hipy, knee, foot, far = item
        coords = [wp(hipx,hipy), wp(*knee), wp(*foot)]
        body = (128, 73, 43, 255) if far else (177, 104, 60, 255)
        edge = (93, 55, 37, 255) if far else (115, 62, 38, 255)
        capsule_limb(dr, coords, 21*s, body, edge,
                     (191, 122, 76, 255) if not far else None)
        draw_hoof(dr, coords[-1], direction, s, far)
    for item in legs:
        if item[-1]: leg(item)

    # Cuello curvo y crin, detrás de la cabeza. Se dibujan antes del cuerpo.
    neck_end = (150, -145 + head_lower)
    neck = [wp(66,-20), wp(102,-84+head_lower*.3), wp(*neck_end)]
    capsule_limb(dr, neck, 91*s, (166, 96, 55, 255), (115, 63, 39, 255),
                 (203, 135, 84, 255))
    mane = [wp(53,-64), wp(85,-113+head_lower*.3), wp(119,-173+head_lower*.65),
            wp(145,-208+head_lower)]
    line_round(dr, mane, 33*s, (76, 41, 27, 255))
    line_round(dr, [(x-direction*5*s,y-2*s) for x,y in mane], 5*s, (129, 75, 44, 255))
    for k in range(5):
        q = k/4
        mx = 64 + 65*q
        my = -78 - 107*q + head_lower*q
        flutter = math.sin(t*(7 if walking else 2.5) + k)*3
        a=wp(mx,my); b=wp(mx-16-flutter,my+18); c=wp(mx+2,my+12)
        dr.polygon([pt(*a),pt(*b),pt(*c)], fill=(81, 44, 29, 255))

    # Cuerpo con difusión y especular del shader esférico original.
    paste_center(img, ellipsoid(int(294*s), int(174*s), (168, 98, 57)), cx, body_y)
    dr = ImageDraw.Draw(img)
    for item in legs:
        if not item[-1]: leg(item)

    # Orejas detrás de la esfera de la cabeza (punta inclinada al oír su voz).
    hx, hy = wp(160, -151 + head_lower)
    ear_shift = 5*attention + 2*math.sin(t*2.2)
    def hp(dx,dy): return (hx + direction*dx*s, hy + dy*s)
    for ex, lean in [(-25, -8), (20, 5)]:
        outer = [hp(ex-11,-55), hp(ex-10+lean*.3,-113-ear_shift),
                 hp(ex+2+lean,-128-ear_shift), hp(ex+14,-55)]
        inner = [hp(ex-5,-64), hp(ex-3+lean*.4,-108-ear_shift),
                 hp(ex+5+lean*.5,-111-ear_shift), hp(ex+8,-64)]
        dr.polygon([pt(*v) for v in outer], fill=(100,54,35,255))
        dr.polygon([pt(*v) for v in inner], fill=(194,132,99,255))
    paste_center(img, ellipsoid(int(135*s), int(151*s), (175, 105, 64)), hx, hy)
    dr = ImageDraw.Draw(img)

    # Copete, mancha clara, ojo brillante, hocico alargado y nariz.
    forelock = [hp(-51,-52), hp(-29,-71), hp(5,-70), hp(28,-55), hp(9,-50), hp(-10,-58)]
    dr.polygon([pt(*v) for v in forelock], fill=(72,39,25,255))
    line_round(dr, [hp(-43,-56), hp(-15,-65), hp(12,-57)], 5*s, (125,73,41,255))
    blaze = [hp(12,-58),hp(27,-53),hp(25,-18),hp(20,18),hp(7,20),hp(13,-17)]
    dr.polygon([pt(*v) for v in blaze], fill=(242, 216, 179, 255))
    eye_x, eye_y = hp(31,-17)
    blink = (t % 4.8) < .10 if not walking else (t % 5.6) < .08
    if blink:
        line_round(dr, [(eye_x-10*s,eye_y), (eye_x+10*s,eye_y)], 4*s, (42,27,21,255))
    else:
        dr.ellipse(box(eye_x-12*s,eye_y-16*s,eye_x+12*s,eye_y+16*s), fill=(52,30,22,255))
        dr.ellipse(box(eye_x-8*s,eye_y-12*s,eye_x+7*s,eye_y+11*s), fill=(27,19,16,255))
        dr.ellipse(box(eye_x-5*s,eye_y-10*s,eye_x-1*s,eye_y-5*s), fill=(255,249,236,255))
        dr.ellipse(box(eye_x+3*s,eye_y+3*s,eye_x+5*s,eye_y+5*s), fill=(215,182,146,255))
    mx, my = hp(65,37)
    paste_center(img, ellipsoid(int(104*s), int(69*s), (211, 153, 111), spec=16), mx, my)
    dr = ImageDraw.Draw(img)
    nx, ny = hp(90,29)
    dr.ellipse(box(nx-6*s,ny-4*s,nx+6*s,ny+5*s), fill=(94,52,37,255))
    line_round(dr, [hp(48,53), hp(67,58), hp(82,54)], 2.6*s, (120,69,48,255))
    return {"muzzle": (mx,my), "body": (cx,body_y), "saddle": wp(-6,-80), "head":(hx,hy)}


def arm_pixels(dr, points, radius):
    draw_arm(dr, *(pt(*v) for v in points), p(radius))


def draw_standing_person(img, hx, ground, t, mode="brush"):
    """El mismo rig chibi de la referencia; gestos con brazos de cápsula."""
    hy = ground - 280
    sway = math.sin(t*1.8)*1.4
    hy += sway
    tx, ty = hx, hy + 135
    dr = ImageDraw.Draw(img)
    ground_shadow(img, hx, ground+7, 140, 18)
    dr = ImageDraw.Draw(img)
    # Pantalón y zapatos apoyados en el mismo plano que los cascos.
    for sx in (-1,1):
        hip=(hx+sx*24,ty+60); knee=(hx+sx*27,ground-39); foot=(hx+sx*27,ground-10)
        capsule_limb(dr,[hip,knee,foot],28,(62,76,86,255),(40,48,55,255),(91,104,111,255))
        dr.rounded_rectangle(box(foot[0]-21,ground-13,foot[0]+22,ground+3),
                             radius=p(7), fill=(43,35,31,255))
    # Brazo posterior y torso negro con degradado diagonal del ejemplo.
    if mode == "brush":
        arm_pixels(dr, [(tx-57,ty-45),(tx-80,ty+5),(tx-64,ty+45)], 11)
    torso=make_torso(w=p(142),h=p(150))
    img.alpha_composite(torso,(p(tx)-torso.width//2,p(ty)-torso.height//2))
    dr=ImageDraw.Draw(img)
    dr.rounded_rectangle(box(hx-16,hy+56,hx+16,hy+94),radius=p(9),fill=(222,166,126,255))
    # En el abrazo, el brazo de delante cruza el torso y rodea el hombro.
    if mode == "hug":
        u = seg(t, TL["corte2"] + .25, 1.25)
        arm_pixels(dr, [(tx-53,ty-39), (tx-62+65*u,ty+9+8*u),
                        (tx-58+193*u,ty+46-106*u)], 11)
    # Mano hacia el caballo; el cepillo se mueve en la primera escena.
    if mode == "brush":
        u=math.sin(t*5.0)*7
        sh=(tx+59,ty-43); elbow=(tx+83,ty-88); hand=(tx+102,hy-11+u)
    else:
        u=seg(t, TL["corte2"]+.25, 1.25)
        sh=(tx+58,ty-42); elbow=(tx+88,ty-62-14*u); hand=(tx+131,hy+39-20*u)
    arm_pixels(dr,[sh,elbow,hand],11)
    if mode=="brush":
        bx,by=hand
        dr.rounded_rectangle(box(bx-15,by-11,bx+19,by+7),radius=p(6),fill=(124,75,42,255),outline=(76,45,28,255),width=p(2))
        for k in range(4):
            dr.line([pt(bx-11+k*8,by+6),pt(bx-11+k*8,by+12)],fill=(228,203,158,255),width=p(2))
    eyes="closed" if mode=="hug" and 14.5 < t < 17.3 else ("closed" if (t%5.1)<.09 else "open")
    head=human_head(72,eyes)
    paste_center(img,head,hx,hy)
    return (hx,hy)


def draw_rider(img, x, ground, t, horse):
    """Jinete sobre silla: pelvis y pierna ancladas al cuerpo del caballo."""
    body_y=horse['body'][1]
    bounce=3*math.sin((t-TL['corte1'])*math.tau*2.7)
    hx,hy=x,body_y-279+bounce
    tx,ty=x+3,hy+125
    dr=ImageDraw.Draw(img)
    # Manta y silla visibles sobre el lomo.
    dr.rounded_rectangle(box(x-56,body_y-99,x+53,body_y-63),radius=p(12),
                         fill=(110,43,36,255),outline=(69,36,29,255),width=p(3))
    dr.rounded_rectangle(box(x-32,body_y-102,x+29,body_y-76),radius=p(9),
                         fill=(106,65,39,255))
    # Pierna lateral: el muslo descansa sobre la silla; el pie llega al estribo.
    hip=(x+3,body_y-78);knee=(x+53,body_y-10+bounce*.3);foot=(x+34,body_y+45)
    capsule_limb(dr,[hip,knee,foot],27,(63,77,88,255),(42,49,56,255),(100,109,115,255))
    dr.rounded_rectangle(box(foot[0]-12,foot[1]-6,foot[0]+26,foot[1]+10),radius=p(6),fill=(40,34,31,255))
    dr.line([pt(x+12,body_y-82),pt(foot[0]+10,body_y+48)],fill=(105,73,49,255),width=p(3))
    dr.arc(box(foot[0]-5,foot[1]-5,foot[0]+26,foot[1]+18),0,180,fill=(204,184,150,255),width=p(3))
    # Brazo posterior, torso y brazo que sujeta las riendas.
    arm_pixels(dr,[(tx-49,ty-36),(tx-62,ty+9),(tx-47,ty+34)],10)
    torso=make_torso(w=p(132),h=p(142))
    img.alpha_composite(torso,(p(tx)-torso.width//2,p(ty)-torso.height//2))
    dr=ImageDraw.Draw(img)
    dr.rounded_rectangle(box(hx-15,hy+52,hx+15,hy+89),radius=p(8),fill=(222,166,126,255))
    sh=(tx+53,ty-35);elbow=(tx+89,ty-6);hand=(tx+122,ty+14)
    arm_pixels(dr,[sh,elbow,hand],10)
    muzzle=horse['muzzle']
    dr.line([pt(*hand),pt(muzzle[0]-8,muzzle[1]+5),pt(muzzle[0]+6,muzzle[1]+6)],
            fill=(75,49,34,255),width=p(3),joint='curve')
    head=human_head(68,"closed" if t%5.3<.08 else "open")
    paste_center(img,head,hx,hy)
    # Casco de equitación (la cara del rig queda libre).
    dr=ImageDraw.Draw(img)
    dr.pieslice(box(hx-69,hy-78,hx+69,hy+25),180,360,fill=(35,37,39,255),outline=(17,18,19,255),width=p(2))
    line_round(dr,[(hx-58,hy-31),(hx+58,hy-31)],7,(29,29,30,255))
    line_round(dr,[(hx-38,hy-65),(hx-8,hy-69),(hx+16,hy-65)],3,(93,96,99,255))


def draw_closeup(img, t):
    """Cuarto plano: ambos miran a cámara, con un rig frontal de la misma yegua."""
    dr=ImageDraw.Draw(img)
    # Hombros y cuello del caballo detrás de la cabeza.
    paste_center(img,ellipsoid(252,300,(153,86,51)),485,797)
    dr=ImageDraw.Draw(img)
    for ex in (-55,55):
        dr.polygon([pt(485+ex-22,487),pt(485+ex-15,365),pt(485+ex+4,341),pt(485+ex+22,487)],fill=(104,56,35,255))
        dr.polygon([pt(485+ex-10,475),pt(485+ex-6,382),pt(485+ex+3,365),pt(485+ex+10,475)],fill=(201,139,104,255))
    paste_center(img,ellipsoid(244,255,(175,105,64)),485,548)
    dr=ImageDraw.Draw(img)
    dr.polygon([pt(373,481),pt(398,438),pt(445,422),pt(491,429),pt(537,423),pt(576,448),pt(594,486),
                pt(564,474),pt(538,480),pt(510,466),pt(484,478),pt(458,465),pt(430,478),pt(406,470)],fill=(76,41,26,255))
    line_round(dr,[(408,453),(447,435),(480,441)],5,(133,77,44,255))
    dr.polygon([pt(473,466),pt(496,466),pt(502,560),pt(491,589),pt(476,582),pt(469,550)],fill=(242,219,185,255))
    blink=(t-18)>.9 and (t-18)<1.04
    for ex in (-53,53):
        if blink:
            line_round(dr,[(485+ex-13,542),(485+ex+13,542)],5,(42,25,20,255))
        else:
            dr.ellipse(box(485+ex-16,521,485+ex+16,560),fill=(48,29,22,255))
            dr.ellipse(box(485+ex-9,525,485+ex+10,554),fill=(26,18,15,255))
            dr.ellipse(box(485+ex-7,526,485+ex-2,533),fill=(255,248,232,255))
    paste_center(img,ellipsoid(174,93,(214,158,116),spec=16),485,626)
    dr=ImageDraw.Draw(img)
    for ex in (-51,51):
        dr.ellipse(box(485+ex-10,617,485+ex+10,630),fill=(98,55,37,255))
    line_round(dr,[(455,649),(485,656),(515,649)],3,(132,75,51,255))
    # Persona en primer plano: torso, cuello, cara y un brazo alrededor del caballo.
    tx,ty=228,778
    dr=ImageDraw.Draw(img)
    arm_pixels(dr,[(295,718),(350,700),(398,713)],15)
    torso=make_torso(w=p(205),h=p(200))
    img.alpha_composite(torso,(p(tx)-torso.width//2,p(ty)-torso.height//2))
    dr=ImageDraw.Draw(img)
    dr.rounded_rectangle(box(204,649,252,707),radius=p(12),fill=(223,169,128,255))
    head=human_head(104,"open")
    paste_center(img,head,228,570)
    dr=ImageDraw.Draw(img)
    arm_pixels(dr,[(300,732),(344,706),(393,712)],13)


def draw_grass(img, t):
    # Capa de movimiento sobre el fondo cacheado, a distinta velocidad.
    d=ImageDraw.Draw(img)
    shift=(t-6)*150
    for j in range(9):
        x=((j*113-shift)%910)-95
        y=905 + (j%3)*13
        c=(100+5*(j%2),151+8*(j%2),63,255)
        d.line([pt(x-6,y+6),pt(x,y),pt(x+5,y+6)],fill=c,width=p(2.5),joint='curve')


def build_frame(i):
    t=i/FPS
    if i < int(TL['corte1']*FPS):
        img=build_background('establo')
        draw_horse(img,468,886,t,direction=-1,attention=seg(t,TL['reconoce'],.7))
        draw_standing_person(img,140,886,t,mode='brush')
    elif i < int(TL['corte2']*FPS):
        img=build_background('potrero',t)
        h=draw_horse(img,320,886,t,direction=1,walking=True)
        draw_rider(img,282,886,t,h)
        draw_grass(img,t)
    elif i < int(TL['corte3']*FPS):
        img=build_background('atardecer')
        lower=24*seg(t,TL['corte2']+.4,1.8)
        draw_horse(img,462,886,t,direction=-1,head_lower=lower,attention=.7)
        draw_standing_person(img,170,886,t,mode='hug')
    else:
        # Cambio real de cámara: nuevo rig frontal y encuadre más cercano.
        img=build_background('atardecer')
        draw_closeup(img,t)
        # La cerca pasa delante del encuadre y oculta el final del torso;
        # en lugar de parecer que las figuras flotan en el plano cerrado.
        foreground = build_background('atardecer').crop((0, p(1100), W2, H2))
        # Fundir el borde inferior de la placa para evitar una costura horizontal.
        alpha = Image.new('L', foreground.size, 255)
        fade = p(48)
        ad = ImageDraw.Draw(alpha)
        for yy in range(foreground.height - fade, foreground.height):
            ad.line([(0,yy),(foreground.width,yy)], fill=int(255*(foreground.height-yy-1)/fade))
        foreground.putalpha(alpha)
        img.alpha_composite(foreground, (0, p(862)))
    return img.convert('RGB').resize((W,H),Image.Resampling.LANCZOS)


def _render_one(args):
    i,out=args
    im=build_frame(i)
    im.save(os.path.join(out,'frame_%04d.png'%i),compress_level=2)
    return i


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',default=OUT,help='Directorio temporal de frames, por defecto /tmp')
    ap.add_argument('--times',help='Instantes separados por comas para inspección; no limpia --out')
    ap.add_argument('--workers',type=int,default=2)
    args=ap.parse_args()
    if not os.path.realpath(args.out).startswith('/tmp/'):
        raise ValueError('Por seguridad los frames deben guardarse dentro de /tmp')
    if args.times:
        os.makedirs(args.out,exist_ok=True)
        indices=[min(N-1,max(0,round(float(v)*FPS))) for v in args.times.split(',')]
        for i in indices:
            _render_one((i,args.out))
            print('frame',i,'=',round(i/FPS,3),'s',flush=True)
        return
    shutil.rmtree(args.out,ignore_errors=True)
    os.makedirs(args.out,exist_ok=True)
    if args.workers <= 1:
        iterator=map(_render_one,((i,args.out) for i in range(N)))
        for n,_ in enumerate(iterator,1):
            if n%48==0: print('frame',n,'/',N,flush=True)
    else:
        from multiprocessing import Pool
        with Pool(processes=args.workers) as pool:
            for n,_ in enumerate(pool.imap_unordered(_render_one,((i,args.out) for i in range(N)),chunksize=4),1):
                if n%48==0: print('frame',n,'/',N,flush=True)
    print('OK',N,'frames ->',args.out,flush=True)

if __name__=='__main__':
    main()
