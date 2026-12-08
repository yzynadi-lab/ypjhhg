#!/usr/bin/env python3
"""Cansado de dormir — 3D chibi suave (estilo captura Instagram), 720x1280 @24fps, 10 s.

Render directo HD con supersampling 2x (LANCZOS a 720x1280) para que no se vea pixelado.
Escena: habitación (pared azul, cama con manta morada, piso de madera) + chibi de cabeza
esférica con sombreado por normales (numpy), torso negro redondeado y brazos articulados.
Coreografía sincronizada con la voz vía TL (segundos).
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
OUT = "/tmp/frames_sueno"

# ---------------------------------------------------------------- timeline (s)
# Sincronía con la voz (timings.json): "apnea" 4.62-5.00, "cortan el sueño
# profundo" 6.15-7.68, "Mándaselo" 7.68-8.86.
TL = dict(
    alarm=4.45,          # la alarma suena (palabra "apnea")
    sit=4.50, sit_dur=0.50,
    yawn=5.15, yawn_dur=0.85,
    nod1=6.25, nod1_dur=0.60,
    nod2=6.95, nod2_dur=0.60,
    lie=7.72, lie_dur=0.60,
    sleep2=8.38,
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

# ---------------------------------------------------------------- character
def build_frame(i):
    t = i / FPS
    img = build_background()  # RGB
    img = img.convert("RGBA")

    # ---- estado de animación
    lying0 = t < TL["alarm"]
    in_sleep2 = t >= TL["sleep2"]
    asleep = lying0 or in_sleep2

    # progreso sentarse / acostarse
    u_sit = seg(t, TL["sit"], TL["sit_dur"])          # 0 dormido -> 1 sentado
    u_lie = seg(t, TL["lie"], TL["lie_dur"])          # 1 sentado -> 0 dormido
    posture = clamp(u_sit - u_lie)                    # 0 = acostado, 1 = sentado

    # cabeceos (solo sentado)
    nod = 0.0
    eyes = "open"
    brow = "rel"
    if TL["nod1"] <= t <= TL["nod1"] + TL["nod1_dur"]:
        p = (t - TL["nod1"]) / TL["nod1_dur"]
        # cae suave, salto rápido de vuelta
        if p < 0.62:
            nod = smooth(p / 0.62)
            eyes = "closed" if nod > 0.35 else "half"
        else:
            q = (p - 0.62) / 0.38
            nod = lerp(1.0, 0.0, smooth(min(1.0, q * 2.2)))
            eyes = "wide" if q < 0.45 else "open"
            brow = "up"
    elif TL["nod2"] <= t <= TL["nod2"] + TL["nod2_dur"]:
        p = (t - TL["nod2"]) / TL["nod2_dur"]
        if p < 0.62:
            nod = smooth(p / 0.62)
            eyes = "closed" if nod > 0.35 else "half"
        else:
            q = (p - 0.62) / 0.38
            nod = lerp(1.0, 0.0, smooth(min(1.0, q * 2.2)))
            eyes = "wide" if q < 0.45 else "open"
            brow = "up"

    # bostezo
    yawning = TL["yawn"] <= t <= TL["yawn"] + TL["yawn_dur"]
    yk = 0.0
    if yawning:
        p = (t - TL["yawn"]) / TL["yawn_dur"]
        yk = smooth(min(1.0, p / 0.35)) if p < 0.5 else smooth(1.0 - (p - 0.5) / 0.5)
        eyes = "closed"
        brow = "up"

    # ojos al dormir / sobresalto
    if asleep and not yawning:
        eyes = "closed"
    if t >= TL["alarm"] and t < TL["alarm"] + 0.35 and posture < 0.5 and not lying0:
        eyes = "wide"
        brow = "up"

    # respiración (durante el sueño)
    breath = 0.0
    if asleep:
        breath = math.sin(t * 3.4) * 4.5 * SS
    idle = 0.0 if asleep else math.sin(t * 2.1) * 2.0 * SS

    # ---- geometría del cuerpo
    # acostado (corona hacia la derecha: rotación CSS positiva = horaria en PIL)
    lie_head = (int(545 * SS), int(902 * SS))
    lie_torso = (int(470 * SS), int(978 * SS))
    lie_tilt = 24
    # sentado
    sit_head = (int(415 * SS), int(658 * SS) + int(idle))
    sit_torso = (int(415 * SS), int(846 * SS) + int(idle))
    sit_tilt = 0.0

    # durante el cabeceo la cara baja y la cabeza se inclina un poco
    nod_dy = int(nod * 26 * SS)
    nod_tilt = nod * 7.0

    hx = int(lerp(lie_head[0], sit_head[0], posture))
    hy = int(lerp(lie_head[1], sit_head[1], posture)) + nod_dy
    tilt = lerp(lie_tilt, sit_tilt, posture) - nod_tilt
    tx = int(lerp(lie_torso[0], sit_torso[0], posture))
    ty = int(lerp(lie_torso[1], sit_torso[1], posture))

    dr = ImageDraw.Draw(img)

    # sombra suave del personaje sobre la cama
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    sdr = ImageDraw.Draw(sh)
    sdr.ellipse([tx - int(150 * SS), ty - int(40 * SS),
                 tx + int(150 * SS), ty + int(90 * SS)], fill=(0, 0, 0, 55))
    sh = sh.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(14 * SS))
    img = Image.alpha_composite(img, sh)
    dr = ImageDraw.Draw(img)

    # ---- brazos
    r = int(13 * SS)
    sh_l = (tx - int(88 * SS), ty - int(56 * SS))
    sh_r = (tx + int(88 * SS), ty - int(56 * SS))
    if posture < 0.25:
        # dormido: brazos bajo la manta (no se dibujan; solo el hombro asoma)
        pass
    elif yawning:
        # brazos estirados hacia arriba
        for sh, sx in ((sh_l, -1), (sh_r, 1)):
            elbow = (sh[0] + sx * int(30 * SS), sh[1] - int(62 * SS))
            hand = (sh[0] + sx * int(52 * SS), sh[1] - int(148 * SS))
            draw_arm(dr, sh, elbow, hand, r)
    else:
        # sentado: manos sobre la cama a los lados
        for sh, sx in ((sh_l, -1), (sh_r, 1)):
            elbow = (sh[0] + sx * int(20 * SS), sh[1] + int(74 * SS))
            hand = (sh[0] + sx * int(6 * SS), sh[1] + int(150 * SS))
            draw_arm(dr, sh, elbow, hand, r)

    # ---- torso (+ cadera para que nunca se vea hueco con la manta)
    torso = make_torso()
    img.alpha_composite(torso, (tx - torso.width // 2, ty - torso.height // 2))
    dr = ImageDraw.Draw(img)
    # cadera (bloque negro bajo el torso; nunca más abajo del doblez de la manta)
    hip_w, hip_h = int(205 * SS), int(96 * SS)
    hip_y0 = ty + int(52 * SS)
    hip_y1 = min(hip_y0 + hip_h, int(1088 * SS))
    dr.rounded_rectangle([tx - hip_w // 2, hip_y0,
                          tx + hip_w // 2, hip_y1],
                         radius=int(30 * SS), fill=(20, 20, 22, 255))
    # cuello
    dr.rounded_rectangle([tx - int(22 * SS), ty - int(96 * SS),
                          tx + int(22 * SS), ty - int(40 * SS)],
                         radius=int(12 * SS), fill=(224, 172, 130, 255))

    # ---- cabeza (rotada sobre la nuca)
    if yawning:
        globals()["_yawn_k"] = yk
    head = make_head(nod=nod, eyes=eyes, mouth=("yawn" if yawning else "neutral"),
                     brow=brow)
    if yawning:
        globals()["_yawn_k"] = 1.0
    rot = head.rotate(-tilt, resample=Image.BICUBIC, expand=True)
    # pivote: nuca = centro de la cabeza desplazado hacia abajo
    ang = math.radians(-tilt)
    px, py = hx, hy + int(0.72 * 108 * SS)          # pivote mundo (nuca)
    # centro tras rotación: el sprite rota sobre su propio centro -> colocar centro en
    # la posición que deja la nuca fija
    cx0, cy0 = hx, hy                               # centro sin rotar
    # vector nuca->centro
    vx, vy = cx0 - px, cy0 - py
    ca, sa = math.cos(ang), math.sin(ang)
    nx = px + vx * ca - vy * sa
    ny = py + vx * sa + vy * ca
    img.alpha_composite(rot, (int(nx - rot.width // 2), int(ny - rot.height // 2)))
    dr = ImageDraw.Draw(img)

    # ---- manta (dibuja encima: el personaje queda metido debajo)
    fold_top0 = 936
    xs = np.arange(int(134 * SS), int(694 * SS))
    top = fold_top0 * SS + 7 * SS * np.sin(xs / (62.0 * SS) + 0.4) + breath
    pts = [(int(x), int(y)) for x, y in zip(xs, top)]
    poly = pts + [(int(xs[-1]), int(1092 * SS)), (int(xs[0]), int(1092 * SS))]
    dr.polygon(poly, fill=(138, 75, 158))
    # luz en el borde superior del doblez
    lip = [(int(x), int(y + 5 * SS)) for x, y in zip(xs, top)]
    dr.line(lip, fill=(176, 116, 196), width=max(2, int(5 * SS)))
    # pliegues verticales
    for fx in (210, 330, 470, 600):
        x = int(fx * SS)
        y0 = int(fold_top0 * SS + 7 * SS * math.sin(x / (62.0 * SS) + 0.4) + breath + 26 * SS)
        dr.line([(x, y0), (x - int(8 * SS), int(1088 * SS))],
                fill=(118, 58, 138), width=max(2, int(7 * SS)))
    # cara frontal más oscura de la manta
    dr.rectangle([int(134 * SS), int(1044 * SS), int(694 * SS), int(1092 * SS)],
                 fill=(110, 57, 128))
    # sombra del doblez sobre la manta
    sh2 = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rectangle(
        [int(134 * SS), int(1092 * SS), int(694 * SS), int(1104 * SS)], fill=(0, 0, 0, 50))
    img = Image.alpha_composite(img, sh2)
    dr = ImageDraw.Draw(img)

    # ---- alarma (sobre la mesita)
    ringing = TL["alarm"] <= t <= TL["alarm"] + 1.6
    draw_clock(dr, t, ringing)

    # ---- Zzz
    if asleep:
        if lying0:
            draw_zzz(dr, t, int(596 * SS), int(790 * SS))
        else:
            draw_zzz(dr, t, int(500 * SS), int(520 * SS), alpha_scale=0.9)

    # ---- downsampling
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    return out

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    for i in range(N):
        frame = build_frame(i)
        frame.save(os.path.join(OUT, "frame_%04d.png" % i))
        if i % 40 == 0:
            print("frame", i, "/", N, flush=True)
    print("OK", N, "frames ->", OUT)

if __name__ == "__main__":
    main()
