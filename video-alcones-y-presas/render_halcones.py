#!/usr/bin/env python3
"""Halcones y presas — Nijima HD 720x1280, 24 fps, 16 s.
Adaptado por copia del render_ejemplo_nube_sol.py: iluminación, esfera por normales,
cara, torso, brazos y supersampling originales; escenarios y aves nuevos.
"""
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

W, H, SS, FPS = 720, 1280, 2, 24
W2, H2 = W * SS, H * SS
DUR = 10.0
N = int(FPS * DUR)
OUT = "/tmp/frames_depresion"

# ---------------------------------------------------------------- timeline (s)
# Sincronía con la voz (timings.json): "es una enfermedad" 2.40-3.60,
# "tiene tratamiento" 6.00-6.80, "es flojera" 8.00-9.60.
TL = dict(
    treat=5.90, treat_dur=0.90,   # la nube se parte en "tiene tratamiento"
    smile=6.00, smile_dur=0.55,   # el rostro pasa de triste a sonriente
    alarm=99.0,                   # reloj estático (no suena)
)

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
    if brow == "sad":
        # cejas con el extremo interior (hacia la nariz) hacia arriba
        for sx in (-1, 1):
            x0 = cx + sx * ex - bw // 2
            if sx < 0:
                dr.line([(x0, by + int(0.05 * R)), (x0 + bw, by - int(0.04 * R))],
                        fill=brow_c, width=bh)
            else:
                dr.line([(x0, by - int(0.04 * R)), (x0 + bw, by + int(0.05 * R))],
                        fill=brow_c, width=bh)
    else:
        lift = int(0.06 * R) if brow == "up" else 0
        for sx in (-1, 1):
            x0 = cx + sx * ex - bw // 2
            y_a = by - lift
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
    elif mouth == "sad":
        w = int(0.19 * R)
        pts = []
        for i in range(9):
            u = -1 + 2 * i / 8
            px = cx + int(u * w)
            py = my + int((u * u - 0.5) * 0.13 * R)
            pts.append((px, py))
        dr.line(pts, fill=(110, 70, 48, 255), width=max(3, int(0.042 * R)),
                joint="curve")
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

# ---------------------------------------------------------------- fondo
_BG = None

def build_background():
    global _BG
    if _BG is not None:
        return _BG.copy()
    img = Image.new("RGB", (W2, H2), (110, 166, 199))
    dr = ImageDraw.Draw(img)
    # pared con degradado
    top = np.array([116, 172, 204], float)
    bot = np.array([66, 118, 152], float)
    wall_h = int(972 * SS)
    for y in range(wall_h):
        u = y / wall_h
        c = tuple(int(v) for v in (top + (bot - top) * (u ** 0.85)))
        dr.line([(0, y), (W2, y)], fill=c)
    # zócalo
    dr.rectangle([0, int(964 * SS), W2, int(1002 * SS)], fill=(236, 233, 226))
    dr.line([(0, int(966 * SS)), (W2, int(966 * SS))], fill=(214, 210, 200), width=2 * SS)
    # piso de madera
    dr.rectangle([0, int(1002 * SS), W2, H2], fill=(230, 208, 168))
    y = int(1002 * SS)
    plank = int(52 * SS)
    i = 0
    while y < H2:
        dr.line([(0, y), (W2, y)], fill=(206, 178, 132), width=max(1, SS))
        # juntas verticales alternadas
        x0 = (i % 2) * int(160 * SS)
        while x0 < W2:
            dr.line([(x0, y), (x0, y + plank)], fill=(214, 187, 142), width=max(1, SS))
            x0 += int(320 * SS)
        y += plank
        i += 1
    # sombra de viñeta suave en el piso
    for k in range(6):
        a = 10 + k * 4
        dr.rectangle([0, H2 - (6 - k) * int(14 * SS), W2, H2],
                     fill=(max(0, 150 - a), max(0, 128 - a), 96))
    # interruptor en la pared (detalle de la referencia)
    dr.rounded_rectangle([int(618 * SS), int(612 * SS), int(672 * SS), int(684 * SS)],
                         radius=int(7 * SS), fill=(238, 236, 230))
    dr.rounded_rectangle([int(618 * SS), int(612 * SS), int(672 * SS), int(684 * SS)],
                         radius=int(7 * SS), outline=(208, 205, 196), width=max(1, SS))
    dr.rectangle([int(674 * SS), int(618 * SS), int(680 * SS), int(684 * SS)],
                 fill=(96, 140, 168))

    # --- cama
    # cabecera
    dr.rounded_rectangle([int(175 * SS), int(528 * SS), int(665 * SS), int(902 * SS)],
                         radius=int(26 * SS), fill=(240, 237, 230))
    dr.rounded_rectangle([int(175 * SS), int(528 * SS), int(665 * SS), int(902 * SS)],
                         radius=int(26 * SS), outline=(216, 212, 203), width=max(2, SS))
    dr.rounded_rectangle([int(205 * SS), int(556 * SS), int(635 * SS), int(874 * SS)],
                         radius=int(18 * SS), outline=(226, 222, 213), width=max(2, SS))
    # sombra de la cabecera en la pared
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle(
        [int(665 * SS), int(540 * SS), int(690 * SS), int(910 * SS)], fill=(0, 0, 0, 40))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")
    dr = ImageDraw.Draw(img)
    # colchón: cara superior (sábana) y lateral
    dr.rounded_rectangle([int(140 * SS), int(876 * SS), int(692 * SS), int(952 * SS)],
                         radius=int(14 * SS), fill=(246, 243, 237))
    dr.rectangle([int(140 * SS), int(940 * SS), int(692 * SS), int(1078 * SS)],
                 fill=(224, 218, 207))
    dr.line([(int(140 * SS), int(944 * SS)), (int(692 * SS), int(944 * SS))],
            fill=(206, 199, 187), width=max(1, SS))
    # sombra bajo el colchón
    dr.rectangle([int(140 * SS), int(1078 * SS), int(692 * SS), int(1092 * SS)],
                 fill=(172, 148, 112))
    # sombra de la cama en el piso
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(
        [int(90 * SS), int(1150 * SS), int(710 * SS), int(1235 * SS)], fill=(0, 0, 0, 60))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")
    dr = ImageDraw.Draw(img)
    # zócalo de la cama (madera) y patas
    dr.rectangle([int(146 * SS), int(1078 * SS), int(686 * SS), int(1140 * SS)],
                 fill=(107, 74, 51))
    dr.rectangle([int(146 * SS), int(1078 * SS), int(686 * SS), int(1086 * SS)],
                 fill=(128, 92, 64))
    for lx in (168, 646):
        dr.rectangle([int(lx * SS), int(1140 * SS), int((lx + 34) * SS), int(1204 * SS)],
                     fill=(96, 66, 46))
    # almohada
    dr.rounded_rectangle([int(466 * SS), int(852 * SS), int(658 * SS), int(948 * SS)],
                         radius=int(30 * SS), fill=(249, 247, 242))
    dr.rounded_rectangle([int(466 * SS), int(852 * SS), int(658 * SS), int(948 * SS)],
                         radius=int(30 * SS), outline=(224, 220, 211), width=max(2, SS))
    for wx in (512, 566, 616):
        dr.line([(int(wx * SS), int(872 * SS)), (int((wx + 14) * SS), int(930 * SS))],
                fill=(234, 230, 221), width=max(2, SS))
    # mesita a la izquierda
    dr.rectangle([0, int(958 * SS), int(116 * SS), int(1192 * SS)], fill=(138, 96, 56))
    dr.rectangle([0, int(958 * SS), int(116 * SS), int(984 * SS)], fill=(160, 116, 70))
    dr.line([(0, int(1064 * SS)), (int(116 * SS), int(1064 * SS))],
            fill=(112, 76, 44), width=max(2, SS))
    dr.line([(0, int(1130 * SS)), (int(116 * SS), int(1130 * SS))],
            fill=(112, 76, 44), width=max(2, SS))
    dr.ellipse([int(44 * SS), int(1088 * SS), int(72 * SS), int(1112 * SS)],
               fill=(188, 146, 96))
    dr.ellipse([int(44 * SS), int(1008 * SS), int(72 * SS), int(1032 * SS)],
               fill=(188, 146, 96))
    _BG = img
    return img

# ---------------------------------------------------------------- alarma
def draw_clock(dr, t, ringing):
    """Reloj de mesa clásico sobre la mesita (centro ~ (58, 936))."""
    cx, cy = int(56 * SS), int(934 * SS)
    R = int(30 * SS)
    ang = 0.0
    if ringing:
        ang = math.sin(t * 34) * 0.16
    # patas y cuerpo (con shake)
    def rp(px, py, w, h, fill):
        # rota (px,py) alrededor de (cx,cy)
        ca, sa = math.cos(ang), math.sin(ang)
        dx, dy = px - cx, py - cy
        rx = cx + dx * ca - dy * sa
        ry = cy + dx * sa + dy * ca
        dr.rectangle([rx - w // 2, ry - h // 2, rx + w // 2, ry + h // 2], fill=fill)
    rp(cx - R + 4, cy + R - 2, int(8 * SS), int(16 * SS), (60, 60, 64))
    rp(cx + R - 4, cy + R - 2, int(8 * SS), int(16 * SS), (60, 60, 64))
    # campanas
    rp(cx - R + 2, cy - R + 4, int(20 * SS), int(14 * SS), (226, 76, 76))
    rp(cx + R - 2, cy - R + 4, int(20 * SS), int(14 * SS), (226, 76, 76))
    rp(cx, cy - R - int(6 * SS), int(6 * SS), int(12 * SS), (60, 60, 64))
    # cuerpo
    dr.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(236, 236, 240),
               outline=(70, 70, 76), width=max(2, int(3 * SS)))
    dr.ellipse([cx - int(R * 0.78), cy - int(R * 0.78), cx + int(R * 0.78), cy + int(R * 0.78)],
               outline=(190, 190, 198), width=max(1, SS))
    # manecillas
    dr.line([(cx, cy), (cx - int(R * 0.05), cy - int(R * 0.5))], fill=(40, 40, 44),
            width=max(2, int(3.5 * SS)))
    dr.line([(cx, cy), (cx + int(R * 0.42), cy + int(R * 0.12))], fill=(40, 40, 44),
            width=max(2, int(3.5 * SS)))
    dr.ellipse([cx - int(3 * SS), cy - int(3 * SS), cx + int(3 * SS), cy + int(3 * SS)],
               fill=(40, 40, 44))
    if ringing:
        # arcos de sonido
        for k in range(3):
            rr = R + int((10 + k * 12) * SS)
            ph = (t * 8 + k * 0.33) % 1.0
            alpha = int(230 * (1 - ph))
            col = (236, 90, 60, alpha)
            bbox = [cx - rr, cy - rr, cx + rr, cy + rr]
            dr.arc(bbox, start=210, end=330, fill=col, width=max(2, int(3.5 * SS)))
            dr.arc(bbox, start=30, end=150, fill=col, width=max(2, int(3.5 * SS)))

# ---------------------------------------------------------------- Zzz
def draw_zzz(dr, t, cx, cy, alpha_scale=1.0):
    """Zzz flotantes junto a la cabeza."""
    from PIL import ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                              int(40 * SS))
    for i, ch in enumerate(("Z", "z", "z")):
        ph = ((t * 0.55 + i * 0.33) % 1.0)
        x = cx + int((i * 30 - 10) * SS + math.sin(ph * 6.28 + i) * 5 * SS)
        y = cy - int(ph * 95 * SS) - i * int(26 * SS)
        a = int(255 * (1 - ph) * alpha_scale)
        if a <= 8:
            continue
        dr.text((x, y), ch, font=font, fill=(255, 255, 255, a),
                stroke_width=max(2, int(3 * SS)), stroke_fill=(30, 40, 60, a), anchor="mm")

# ---------------------------------------------------------------- clima
def draw_weather(dr, t, p):
    """Sol detrás, nube que se abre en dos y gotas que cesan. p: 0 cerrada -> 1 abierta."""
    cx, cy = int(415 * SS), int(412 * SS)
    # sol (aparece al abrirse la nube)
    if p > 0.02:
        a = int(255 * min(1.0, p * 1.4))
        R = int(70 * SS)
        for k in range(8):
            ang = k * math.pi / 4 + t * 0.35
            x1 = cx + int(math.cos(ang) * (R + int(8 * SS)))
            y1 = cy + int(math.sin(ang) * (R + int(8 * SS)))
            x2 = cx + int(math.cos(ang) * (R + int(27 * SS)))
            y2 = cy + int(math.sin(ang) * (R + int(27 * SS)))
            dr.line([(x1, y1), (x2, y2)], fill=(255, 211, 92, a),
                    width=max(2, int(7 * SS)))
        dr.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 211, 92, a))
        dr.ellipse([cx - int(R * 0.70), cy - int(R * 0.70),
                    cx + int(R * 0.70), cy + int(R * 0.70)], fill=(255, 231, 150, a))
    # nube: dos mitades que se separan y se desvanecen
    a_cloud = int(255 * (1.0 - max(0.0, (p - 0.7) / 0.3)))
    if a_cloud > 8:
        off = int(p * 140 * SS)
        lobes = [(-75, 18, 40), (-28, 24, 50), (-48, -14, 44)]
        for side, dxo in ((-1, -off), (1, off)):
            pos = [(cx + (lx * SS if side < 0 else -lx * SS) + dxo,
                    cy + ly * SS, lr * SS) for lx, ly, lr in lobes]
            for x, y, rr in pos:
                dr.ellipse([x - rr, y - rr, x + rr, y + rr],
                           fill=(123, 134, 152, a_cloud))
            for x, y, rr in pos:
                dr.ellipse([x - rr, y + int(rr * 0.20), x + rr, y + rr],
                           fill=(93, 102, 117, a_cloud))
    # lluvia (cesa al abrirse la nube); las gotas mueren justo sobre la cabeza
    rain = 1.0 - min(1.0, p * 1.2)
    if rain > 0.03:
        a = int(235 * rain)
        for i in range(14):
            xr = ((i * 67) % 176) - 88
            phase = (t * 235 + i * 41) % 76
            y = int((472 + phase) * SS)
            if y > int(546 * SS):
                continue
            x = cx + int(xr * SS)
            dr.line([(x, y), (x - int(2 * SS), y + int(14 * SS))],
                    fill=(159, 196, 232, a), width=max(2, int(4 * SS)))

# ---------------------------------------------------------------- adaptación de escena
# Se conservan sin reescribir shade_sphere, make_head, make_torso y draw_arm
# del render_ejemplo_nube_sol.py. Nuevos props: dos aves de arcilla sombreada.
from functools import lru_cache
from PIL import ImageFilter, ImageFont
DUR = 16.0
N = 384
OUT = '/tmp/frames_halcones'
TL = dict(giro=5.36, picado=7.65, escape=9.18, cierre=13.65)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def P(x,y): return (int(x*SS),int(y*SS))
def box(x0,y0,x1,y1): return (int(x0*SS),int(y0*SS),int(x1*SS),int(y1*SS))
@lru_cache(maxsize=96)
def oval(w,h,color):
    r=int(max(w,h)*SS/2)
    im=Image.fromarray(shade_sphere(r,color,spec_str=.20,amb=.52,diff=.60))
    return im.resize((int(w*SS),int(h*SS)),Image.Resampling.LANCZOS)
def put(im,s,x,y): im.alpha_composite(s,(int(x*SS-s.width/2),int(y*SS-s.height/2)))
def ell(im,x,y,w,h,c): put(im,oval(w,h,c),x,y)

@lru_cache(maxsize=3)
def landscape(scene):
    palettes=[((122,185,216),(214,232,226)),((91,157,198),(198,223,229)),((136,173,199),(248,216,171))]
    top,bot=map(np.array,palettes[scene]); a=np.zeros((H2,W2,3),np.uint8)
    for y in range(H2): a[y,:]=top+(bot-top)*(y/H2)
    im=Image.fromarray(a).convert('RGBA');d=ImageDraw.Draw(im)
    # Sol cálido con halo suave.
    glow=Image.new('RGBA',im.size);gd=ImageDraw.Draw(glow)
    gd.ellipse(box(455,285,660,490),fill=(255,231,177,100));glow=glow.filter(ImageFilter.GaussianBlur(40))
    im=Image.alpha_composite(im,glow);ell(im,558,384,108,108,(255,224,160));d=ImageDraw.Draw(im)
    if scene!=1:
        for pts,c in [([(0,740),(120,540),(280,732),(470,505),(720,770),(720,1280),(0,1280)],(104,153,164)), ([(0,810),(190,659),(340,800),(570,620),(720,740),(720,1280),(0,1280)],(76,125,140))]:
            d.polygon([P(x,y) for x,y in pts],fill=c)
        d.polygon([P(0,945),P(720,895),P(720,1280),P(0,1280)],fill=(194,178,144) if scene==0 else (154,141,126))
        d.line([P(0,946),P(720,896)],fill=(229,216,185),width=6)
        for x in range(-300,1000,160):d.line([P(x,950),P(x-140,1280)],fill=(164,151,128),width=3)
    else:
        d.polygon([P(0,1060),P(200,890),P(440,1040),P(610,935),P(720,1010),P(720,1280),P(0,1280)],fill=(109,156,159))
        d.polygon([P(0,1140),P(220,1020),P(470,1120),P(720,980),P(720,1280),P(0,1280)],fill=(78,131,137))
    return im

def cloud(im,x,y,scale=1):
    for dx,dy,w,h in [(-40,5,100,40),(0,-8,105,64),(50,8,100,38)]:
        ell(im,x+dx*scale,y+dy*scale,w*scale,h*scale,(221,237,239))

def bird(t,falcon=True,fold=0,angle=0,size=1):
    """Ave chibi en perfil: dos alas articuladas, cola independiente y patas replegadas."""
    im=Image.new('RGBA',(640,520)); ox,oy=160,130
    # Coordenadas locales en unidades de 720p, sprite SS=2.
    col=(85,108,131) if falcon else (149,162,184)
    light=(143,163,180) if falcon else (205,211,223)
    flap=math.sin(t*(8.5 if falcon else 13))
    wingang=(-15+flap*65)*(1-fold)-88*fold
    # Ala lejana: plumas elipsoidales orientadas, profundidad por sombreado.
    def wing(far=False):
        wim=Image.new('RGBA',(400,420))
        # Plumas largas separadas: las puntas sobresalen del ala, no se ocultan
        # detrás de una esfera. Raíz de ala abajo, extremos hacia arriba.
        for j in range(7):
            fe=oval(17,108-j*5,tuple(max(0,v-(24 if far else 0)-j*4) for v in light))
            fe=fe.rotate(26-j*7,resample=Image.Resampling.BICUBIC,expand=True)
            put(wim,fe,44+j*12,69+j*4)
        ell(wim,85,123,57,94,col)
        ell(wim,87,145,48,58,light if not far else col)
        return wim.rotate(wingang*(-.65 if far else 1),resample=Image.Resampling.BICUBIC,expand=True)
    back=wing(True);im.alpha_composite(back,(int(ox*2-back.width/2-12),int(oy*2-back.height/2-48)))
    # Cola detrás del cuerpo, más estrecha que las alas.
    for j in range(3):
        sp=oval(70,15,(64+j*8,83+j*8,104+j*8) if falcon else (123+j*10,137+j*10,162+j*10))
        sp=sp.rotate(-8+j*8,Image.Resampling.BICUBIC,expand=True)
        put(im,sp,ox-67,oy+22+j*4)
    ell(im,ox,oy+12,122,87,col);ell(im,ox+19,oy+24,73,66,(219,207,178) if falcon else (181,192,208))
    # Patas acurrucadas: pequeñas, sin parecer una segunda cola.
    ell(im,ox+18,oy+49,22,10,(221,161,61) if falcon else (177,113,123))
    ell(im,ox+37,oy+47,18,9,(221,161,61) if falcon else (177,113,123))
    front=wing(False);im.alpha_composite(front,(int(ox*2-front.width/2-30),int(oy*2-front.height/2-30)))
    ell(im,ox+54,oy-21,89,86,col)
    ell(im,ox+68,oy-8,52,48,(232,219,184) if falcon else (188,198,215))
    if falcon:ell(im,ox+50,oy-3,15,40,(53,65,80))
    ell(im,ox+73,oy-23,26,29,(224,174,66) if falcon else (214,158,103))
    ell(im,ox+76,oy-23,19,23,(17,24,33));ell(im,ox+72,oy-28,6,7,(255,255,250))
    d=ImageDraw.Draw(im)
    d.polygon([P(ox+93,oy-12),P(ox+119,oy-3),P(ox+105,oy+12),P(ox+102,oy+1)],fill=(211,155,56) if falcon else (79,85,98))
    if falcon:
        d.line([P(ox+62,oy-39),P(ox+87,oy-33)],fill=(47,60,76),width=6)
        for j in range(4):d.arc(box(ox+4+j*10,oy+24,ox+12+j*10,oy+36),0,140,fill=(104,101,94),width=3)
    im=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    return im.resize((int(im.width*size),int(im.height*size)),Image.Resampling.LANCZOS)

@lru_cache(maxsize=16)
def head_cached(eyes,mouth,brow):
    orig=make_head(nod=0,eyes=eyes,mouth=mouth,brow=brow)
    im=Image.new('RGBA',(orig.width+32,orig.height+56));im.alpha_composite(orig,(16,56))
    d=ImageDraw.Draw(im);cx=im.width//2
    d.polygon([(cx+3,65),(cx+42,8),(cx+56,70)],fill=(98,62,38))
    return im

def guide(im,t,x=190,y=748,scale=.86,gesture=0):
    """Rig original: cabeza esférica, torso diagonal y brazos en cápsula."""
    lay=Image.new('RGBA',(W2,H2));d=ImageDraw.Draw(lay)
    # y es centro de cabeza; pies estables a y+240.
    idle=math.sin(t*2.1)*2
    tx=x;ty=y+157
    for sx in (-1,1):
        ell(lay,x+sx*42,y+211,43,68,(36,42,49));ell(lay,x+sx*44,y+240,69,27,(45,42,39))
    for sx in (-1,1):
        hand_y=ty+65 if sx==-1 else ty+65-gesture*135
        draw_arm(d,P(tx+sx*80,ty-45),P(tx+sx*(98+gesture*7),ty+15-gesture*40),P(tx+sx*(85+gesture*26),hand_y),12*SS)
    torso=make_torso(w=180*SS,h=168*SS);put(lay,torso,tx,ty)
    ell(lay,x,y+90,41,65,(234,185,141))
    blink=((t+.8)%3.7)<.12
    head=head_cached('closed' if blink else 'open','o' if 7<t<10 else 'neutral','up' if gesture>.3 else 'rel')
    head=head.rotate(math.sin(t*1.6)*2.4,Image.Resampling.BICUBIC,expand=True)
    put(lay,head,x,y+idle-14)
    if scale!=1:
        lay=lay.resize((int(W2*scale),int(H2*scale)),Image.Resampling.LANCZOS)
        # Escala alrededor del punto de apoyo de los pies, no del lienzo.
        im.alpha_composite(lay,(int(x*SS*(1-scale)),int((y+253)*SS*(1-scale))))
    else:im.alpha_composite(lay)

def shadow(im,x,y,w):
    sh=Image.new('RGBA',im.size);ImageDraw.Draw(sh).ellipse(box(x-w/2,y-10,x+w/2,y+10),fill=(24,35,42,95));im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12*SS)))

def build_frame(i):
    t=i/FPS;scene=min(int(t//6),2);im=landscape(scene).copy()
    cloud(im,125+(t*8)%80,355,.85);cloud(im,610-(t*7)%75,480,.55)
    d=ImageDraw.Draw(im)
    labels=['01  /  EL ENCUENTRO','02  /  LA PERSECUCIÓN','03  /  SOBREVIVIR']
    d.text(P(36,282),labels[scene],font=ImageFont.truetype(FONT,23*SS),fill=(29,58,77))
    if scene==0:
        # Chibi observa el vuelo; paloma hace giro en la frase correspondiente.
        shadow(im,200,966,164);guide(im,t,200,713,.94,seg(t,2.30,.7)*(1-seg(t,4.3,.8)))
        u=seg(t,TL['giro'],.6)
        put(im,bird(t,True,size=.88,angle=-5+4*math.sin(t)),330+35*math.sin(t*.8),515+12*math.sin(t*2))
        put(im,bird(t,False,size=.48,angle=30*u),555-48*u,670-90*u+6*math.sin(t*4))
    elif scene==1:
        # Picado sincronizado: pliega alas y baja; presa vira y se separa.
        u=seg(t,TL['picado'],1.65);v=seg(t,TL['escape'],1.35)
        hx=180+230*u-100*v;hy=430+180*u+15*math.sin(t*2)
        put(im,bird(t,True,fold=.82*math.sin(u*math.pi),angle=-42*math.sin(u*math.pi)+12*v,size=1.05),hx,hy)
        put(im,bird(t,False,angle=55*v,size=.65),540+25*v,665-205*v+8*math.sin(t*5))
        # Naturalista en una pequeña cornisa de primer plano.
        d=ImageDraw.Draw(im);d.rounded_rectangle(box(425,956,690,1005),radius=18,fill=(160,150,134))
        shadow(im,559,965,105);guide(im,t,559,713,.61,.7)
    else:
        shadow(im,350,969,205);guide(im,t,350,710,1,.30+.25*math.sin((t-12)*1.4))
        put(im,bird(t,True,size=.61,angle=8*math.sin(t)),166+12*math.sin(t),449+12*math.sin(t*2))
        put(im,bird(t,False,size=.51,angle=-8),560+15*math.sin(t),491+12*math.sin(t*3))
    # Zona inferior despejada para subtítulos blancos con caja roja.
    shade=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shade)
    for y in range(980,1280):sd.line([P(0,y),P(720,y)],fill=(22,35,47,int(65*(y-980)/300)),width=SS)
    im.alpha_composite(shade)
    d=ImageDraw.Draw(im);d.text(P(360,1204),'HALCONES  /  Y PRESAS',font=ImageFont.truetype(FONT,20*SS),fill=(243,237,222),anchor='mm')
    return im.convert('RGB').resize((W,H),Image.Resampling.LANCZOS)

def main():
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    ap=argparse.ArgumentParser();ap.add_argument('--keyframes',action='store_true');ap.add_argument('--workers',type=int,default=2);args=ap.parse_args()
    os.makedirs(OUT,exist_ok=True)
    ids=[0,140,204,372] if args.keyframes else range(N)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for k,_ in enumerate(ex.map(save_frame,ids)):
            if k%48==0:print('frames',k,flush=True)

def save_frame(i):
    im=build_frame(i);im.save(os.path.join(OUT,f'frame_{i:04d}.png'));return i

if __name__=='__main__':main()
