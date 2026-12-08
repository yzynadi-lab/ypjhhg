"""
Render 'Tu paloma no camina: vuela' — flat vector 2D con rigging, 720x1280.

Palomas de plaza dibujadas por código en estilo flat vector de alta calidad:
cuerpo inclinable, cabeza con vaivén y picoteo, alas articuladas de dos
segmentos (hombro–codo–muñeca con plumas primarias) que se pliegan y se
despliegan, cola en abanico y patas de dos segmentos con dedos. Plaza al
amanecer con fuente animada, skyline, parallax y paneo suave al despegar.

Uso:
    python3 render_palomas.py --out /tmp/frames5_base [--fps 24] [--dur 10]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 720, 1280
FPS_DEFAULT, DUR_DEFAULT = 24, 10.0


# --------------------------------------------------------------------- util
def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def envelope(t, points):
    if t <= points[0][0]:
        return points[0][1]
    for (t0, v0), (t1, v1) in zip(points[:-1], points[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * smoothstep((t - t0) / max(t1 - t0, 1e-6))
    return points[-1][1]


def track(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * smoothstep((t - t0) / max(t1 - t0, 1e-6))
    return keys[-1][1]


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


def lerp(a, b, u):
    return a + (b - a) * u


def peck_pulse(t, period, offset):
    u = ((t + offset) % period) / period
    return max(0.0, math.sin(u * 2 * math.pi)) ** 8


PALETTES = {
    "hero": dict(cuerpo=(128, 138, 162), ala=(96, 106, 134), panza=(206, 211, 226),
                 cuello=(38, 166, 148), cuello2=(146, 92, 182), cola=(84, 94, 120)),
    "marron": dict(cuerpo=(170, 134, 106), ala=(142, 108, 82), panza=(216, 192, 162),
                   cuello=(178, 128, 92), cuello2=(160, 110, 96), cola=(122, 94, 72)),
    "blanca": dict(cuerpo=(243, 243, 245), ala=(226, 227, 233), panza=(252, 252, 252),
                   cuello=(214, 219, 230), cuello2=(200, 206, 222), cola=(205, 207, 216)),
    "gris": dict(cuerpo=(112, 118, 134), ala=(84, 90, 110), panza=(188, 193, 208),
                 cuello=(56, 148, 146), cuello2=(120, 92, 170), cola=(76, 82, 104)),
}
PATA = (226, 96, 66)
PATA_OSC = (190, 78, 54)


# ------------------------------------------------------------------- paloma
def draw_pigeon(img, st, wph, fph):
    d = ImageDraw.Draw(img)
    pal = st["pal"]
    cx, cy, s = st["cx"], st["cy"], st["s"]
    fx = st["facing"]
    P = st["pitch"]
    cosP, sinP = math.cos(P), math.sin(P)
    fly = st["fly_w"]

    def L(lx, ly):
        return (cx + fx * (lx * cosP - ly * sinP) * s,
                cy + (lx * sinP + ly * cosP) * s)

    def ellipse_pts(clx, cly, rx, ry, n=22):
        return [L(clx + rx * math.cos(2 * math.pi * i / n),
                  cly + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]

    # ---- ala (dos segmentos + primarias); en vuelo barre sobre el lomo
    def wing_points(phase_off):
        flap = math.sin(fph + phase_off)
        glide = st.get("glide_w", 0.0)
        S0 = (-8, -32)
        # batir: de atrás-arriba (apertura) a arriba (cierre); planear: barrida atrás
        a1_flap = -2.2 + flap * 0.72
        a2_flap = a1_flap + 0.45 + 0.45 * math.sin(fph + phase_off - 0.9)
        a1_fly = lerp(a1_flap, -2.72, glide)
        a2_fly = lerp(a2_flap, -2.92, glide)
        if a1_fly < 0:
            a1_fly += 2 * math.pi
        if a2_fly < 0:
            a2_fly += 2 * math.pi
        a1 = lerp(2.65, a1_fly, fly)
        a2 = lerp(2.85, a2_fly, fly)
        E = (S0[0] + math.cos(a1) * 46, S0[1] + math.sin(a1) * 46)
        Wr = (E[0] + math.cos(a2) * 40, E[1] + math.sin(a2) * 40)
        tips = []
        for k in range(4):
            ang = a2 + 0.10 + k * 0.22
            tips.append((Wr[0] + math.cos(ang) * 36, Wr[1] + math.sin(ang) * 36))
        m1 = (Wr[0] + 6, Wr[1] + 22)
        m2 = (E[0] + 4, E[1] + 20)
        pts = [L(*S0), L(*E), L(*Wr)] + [L(*tp) for tp in tips] + [L(*m1), L(*m2), L(-34, 4)]
        return pts, E, Wr, tips

    if fly > 0.35:
        pts, E, Wr, tips = wing_points(0.35)
        d.polygon(pts, fill=shade(pal["ala"], 0.78))
        for tp in tips:
            d.line([L(*Wr), L(*tp)], fill=shade(pal["ala"], 0.62), width=max(1, int(3 * s)))

    # ---- cola en abanico
    spread = lerp(13, 30, fly) + (3 * math.sin(fph) * fly if fly > 0.35 else 0)
    tail_pts = [L(-82, -15), L(-150, -spread), L(-160, 0), L(-150, spread), L(-82, 15)]
    d.polygon(tail_pts, fill=pal["cola"])
    for ty in (-spread * 0.55, 0, spread * 0.55):
        d.line([L(-86, 0), L(-152, ty)], fill=shade(pal["cola"], 0.75), width=max(1, int(2.5 * s)))
    d.line([L(-136, -spread * 0.82), L(-136, spread * 0.82)],
           fill=shade(pal["panza"], 0.92), width=max(1, int(6 * s)))

    # ---- patas (rig de dos segmentos; en vuelo se repliegan hacia atrás)
    def leg(hip_lx, phase_off, col):
        hip = L(hip_lx, 36)
        a_walk = 0.55 * st["walk_amp"] * math.sin(wph + phase_off)
        bend = (0.12 + 0.5 * max(0.0, math.cos(wph + phase_off))) * st["walk_amp"]
        a2_walk = a_walk - bend
        a1 = lerp(a_walk, -1.5, fly)
        a2 = lerp(a2_walk, -1.3, fly)
        L1, L2 = 34 * s * (1 - 0.4 * fly), 30 * s * (1 - 0.45 * fly)
        knee = (hip[0] + math.sin(a1) * L1 * fx, hip[1] + math.cos(a1) * L1)
        foot = (knee[0] + math.sin(a2) * L2 * fx, knee[1] + math.cos(a2) * L2)
        d.line([hip, knee], fill=col, width=max(1, int(9 * s)))
        d.line([knee, foot], fill=col, width=max(1, int(6 * s)))
        if fly < 0.4:
            for (dx, dy) in ((12, 3), (9, 6), (9, -1)):
                d.line([foot, (foot[0] + fx * dx * s, foot[1] + dy * s)],
                       fill=col, width=max(1, int(3.5 * s)))
            d.line([foot, (foot[0] - fx * 7 * s, foot[1] + 3 * s)],
                   fill=col, width=max(1, int(3 * s)))
        return foot

    leg(-40, math.pi, PATA_OSC)
    leg(36, 0.0, PATA_OSC)

    # ---- cuerpo y panza
    d.polygon(ellipse_pts(0, 0, 98, 44, 26), fill=pal["cuerpo"])
    d.polygon(ellipse_pts(4, 15, 80, 28, 22), fill=pal["panza"])

    # ---- patas cercanas
    leg(-34, math.pi, PATA)
    leg(42, 0.0, PATA)

    # ---- cuello tornasolado
    d.polygon([L(54, -30), L(88, -52), L(110, -28), L(86, 6)], fill=shade(pal["cuerpo"], 0.94))
    d.polygon(ellipse_pts(74, -18, 30, 23), fill=pal["cuello"])
    d.polygon(ellipse_pts(84, -6, 20, 14), fill=pal["cuello2"])

    # ---- ala cercana
    if fly <= 0.35:
        # ala plegada sobre el cuerpo, con barras oscuras
        d.polygon([L(-58, -20), L(28, -33), L(56, -8), L(26, 24), L(-40, 20)], fill=pal["ala"])
        for (x0, y0, x1, y1) in ((-38, -14, 26, 6), (-30, -2, 34, 14)):
            d.line([L(x0, y0), L(x1, y1)], fill=shade(pal["ala"], 0.78), width=max(1, int(3 * s)))
        d.polygon([L(10, -27), L(21, -23), L(28, 17), L(16, 21)], fill=shade(pal["ala"], 0.66))
        d.polygon([L(-14, -21), L(-3, -17), L(4, 23), L(-7, 25)], fill=shade(pal["ala"], 0.66))
    else:
        pts, E, Wr, tips = wing_points(0.0)
        d.polygon(pts, fill=pal["ala"])
        for tp in tips:
            d.line([L(*Wr), L(*tp)], fill=shade(pal["ala"], 0.7), width=max(1, int(3 * s)))
        d.line([L(*E), L(*Wr)], fill=shade(pal["ala"], 0.55), width=max(1, int(9 * s)))
        d.line([L(*E), L(*Wr)], fill=shade(pal["ala"], 1.12), width=max(1, int(4 * s)))
        d.line([L(-14, -30), L(*E)], fill=shade(pal["ala"], 1.05), width=max(1, int(6 * s)))

    # ---- cabeza: vaivén al caminar, picoteo, ojo rojo, pico
    thrust = st["walk_amp"] * 11 * (math.sin(wph) ** 3) * (1 - fly)
    hx = 104 + thrust - 6 * fly + st["peck_w"] * 16
    hy = -40 + st["peck_w"] * 30 - 4 * fly
    head_c = L(hx, hy)
    r = 21 * s
    d.ellipse([head_c[0] - r, head_c[1] - r, head_c[0] + r, head_c[1] + r], fill=pal["cuerpo"])
    d.polygon([L(hx + 12, hy - 4), L(hx + 36, hy + 3), L(hx + 12, hy + 10)], fill=(72, 68, 68))
    cere = L(hx + 14, hy - 1)
    d.ellipse([cere[0] - 6 * s, cere[1] - 4 * s, cere[0] + 6 * s, cere[1] + 4 * s], fill=(245, 242, 235))
    eye = L(hx + 3, hy - 7)
    if st["blink"]:
        d.line([(eye[0] - 6 * s, eye[1]), (eye[0] + 6 * s, eye[1])], fill=(40, 34, 34), width=max(1, int(3 * s)))
    else:
        d.ellipse([eye[0] - 7.5 * s, eye[1] - 7.5 * s, eye[0] + 7.5 * s, eye[1] + 7.5 * s], fill=(232, 124, 62))
        d.ellipse([eye[0] - 3.4 * s, eye[1] - 3.4 * s, eye[0] + 3.4 * s, eye[1] + 3.4 * s], fill=(25, 20, 20))
        d.ellipse([eye[0] - 3.5 * s, eye[1] - 3.5 * s, eye[0] - 0.5 * s, eye[1] - 0.5 * s], fill=(255, 255, 255))


# ------------------------------------------------------------------ estados
def flyer(t, cx_keys, cy_keys, s, pal_name, takeoff, glide_t, facing=1, peck_off=0.0):
    fly = envelope(t, [(takeoff, 0), (takeoff + 0.8, 1), (10, 1)])
    glide = envelope(t, [(glide_t, 0), (glide_t + 0.8, 1), (10, 1)])
    crouch = envelope(t, [(takeoff - 0.5, 0), (takeoff - 0.05, 1), (takeoff + 0.5, 0)])
    climb = envelope(t, [(takeoff + 0.2, 0), (takeoff + 1.2, 1), (glide_t, 1), (glide_t + 0.8, 0)])
    ground_w = 1 - fly
    peck = peck_pulse(t, 2.3, peck_off) * ground_w * envelope(t, [(0, 1), (takeoff - 0.6, 1), (takeoff, 0)])
    return dict(cx=track(t, cx_keys), cy=track(t, cy_keys), s=s, facing=facing,
                pal=PALETTES[pal_name], pitch=0.05 + 0.30 * peck + 0.20 * crouch - 0.42 * climb + 0.28 * glide * climb,
                walk_amp=ground_w, peck_w=peck, fly_w=fly, glide_w=glide,
                blink=1 if (t % 3.3) < 0.1 else 0,
                walk_rate=ground_w * 8.0, flap_rate=fly * ((1 - glide) * 13.5 + glide * 1.5),
                shadow_y=cy_keys[0][1] + 64 * s)


def states_at(t):
    hero = flyer(t, [(0, 295), (6.1, 402), (8.2, 488), (10, 548)],
                 [(0, 952), (6.1, 952), (6.6, 936), (8.2, 712), (10, 458)],
                 1.05, "hero", 6.1, 9.2, peck_off=0.0)
    brown = flyer(t, [(0, 126), (6.7, 218), (8.6, 335), (10, 415)],
                  [(0, 965), (6.7, 965), (8.6, 802), (10, 612)],
                  0.82, "marron", 6.7, 9.5, peck_off=0.9)
    white = dict(cx=track(t, [(0, 525), (10, 468)]), cy=1005, s=0.9, facing=-1,
                 pal=PALETTES["blanca"], pitch=0.05 + 0.30 * peck_pulse(t, 2.6, 1.7),
                 walk_amp=1.0, peck_w=peck_pulse(t, 2.6, 1.7), fly_w=0.0, glide_w=0.0,
                 blink=1 if ((t + 1.0) % 3.7) < 0.1 else 0,
                 walk_rate=8.0, flap_rate=0.0, shadow_y=1005 + 64 * 0.9)
    hop = 20 * math.sin(math.pi * (t - 5.9) / 0.7) if 5.9 < t < 6.6 else 0.0
    grey = dict(cx=track(t, [(0, 105), (10, 205)]), cy=1052 - hop, s=0.62, facing=1,
                pal=PALETTES["gris"], pitch=0.05 + 0.30 * peck_pulse(t, 2.1, 0.5) - (0.25 if hop > 3 else 0.0),
                walk_amp=1.0, peck_w=peck_pulse(t, 2.1, 0.5), fly_w=0.0, glide_w=0.0,
                blink=1 if ((t + 2.0) % 3.1) < 0.1 else 0,
                walk_rate=8.0, flap_rate=0.0, shadow_y=1052 + 64 * 0.62)
    cam_x = 26 * envelope(t, [(6, 0), (9.8, 1)])
    return [white, grey, brown, hero], cam_x


# ---------------------------------------------------------------------- fondo
def sky_gradient():
    stops = [(0.0, (108, 162, 226)), (0.45, (172, 206, 242)),
             (0.75, (252, 216, 180)), (1.0, (255, 196, 152))]
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = min(yy / 600.0, 1.0)
        for (f0, c0), (f1, c1) in zip(stops[:-1], stops[1:]):
            if f0 <= f <= f1:
                u = (f - f0) / max(f1 - f0, 1e-6)
                grad[yy] = np.array(c0) * (1 - u) + np.array(c1) * u
                break
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def ground_gradient():
    top = np.array([198, 184, 168], dtype=float)
    bot = np.array([234, 216, 194], dtype=float)
    grad = np.zeros((H - 580, W, 3), dtype=float)
    for yy in range(H - 580):
        f = yy / (H - 580)
        grad[yy] = top * (1 - f) + bot * f
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def draw_tree(d, x, base_y, s=1.0):
    d.rectangle([x - 8 * s, base_y - 92 * s, x + 8 * s, base_y], fill=(112, 76, 42))
    for (dx, dy, r, c) in ((0, -128, 52, (84, 152, 96)), (-38, -98, 38, (96, 168, 106)),
                           (38, -100, 40, (78, 144, 92)), (0, -78, 42, (90, 158, 100))):
        d.ellipse([x + (dx - r) * s, base_y + (dy - r) * s,
                   x + (dx + r) * s, base_y + (dy + r) * s], fill=c)


BUILDINGS = [(-20, 70, 150), (55, 54, 105), (115, 66, 185), (188, 50, 120), (244, 72, 165),
             (322, 56, 110), (384, 68, 195), (458, 52, 130), (516, 74, 160), (596, 56, 115), (658, 80, 175)]


def render_frame(t, sky, ground, sun_glow, vignette, pigeons, walk_ph, flap_ph, cam_x):
    img = sky.copy()
    d = ImageDraw.Draw(img)

    # sol con resplandor radial
    sun_x, sun_y = 150, 300
    g = sun_glow
    img.alpha_composite(g, (sun_x - g.width // 2, sun_y - g.height // 2))
    d = ImageDraw.Draw(img)
    d.ellipse([sun_x - 42, sun_y - 42, sun_x + 42, sun_y + 42], fill=(255, 224, 144))

    # nubes suaves
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cy, sc, sp) in enumerate([(128, 1.0, 6), (212, 0.7, 9), (84, 0.55, 4)]):
        cx = ((i * 270 + t * sp) % (W + 300)) - 150
        for (dx, dy, r) in ((0, 0, 36), (-40, 9, 25), (42, 7, 27), (5, -13, 27)):
            ld.ellipse([cx + (dx - r) * sc, cy + (dy - r) * sc,
                        cx + (dx + r) * sc, cy + (dy + r) * sc], fill=(255, 250, 244, 165))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(img)

    # pájaros lejanos
    for i in range(3):
        bx = (60 + i * 80 + t * 11) % (W + 60) - 30
        by = 190 + i * 38 + 5 * math.sin(t * 1.3 + i)
        flap = 4 + 3 * math.sin(t * 6 + i * 2)
        d.line([(bx - 9, by + flap), (bx, by)], fill=(80, 100, 130), width=2)
        d.line([(bx, by), (bx + 9, by + flap)], fill=(80, 100, 130), width=2)

    # skyline de edificios (parallax mínimo con el paneo)
    for (bx, bw, bh) in BUILDINGS:
        x0 = bx - cam_x * 0.4
        d.rectangle([x0, 585 - bh, x0 + bw, 585], fill=(150, 158, 190))
        d.rectangle([x0 + bw - 12, 585 - bh, x0 + bw, 585], fill=(136, 144, 176))
        for wy in range(int(585 - bh + 16), 565, 24):
            for wx in range(int(x0 + 10), int(x0 + bw - 10), 18):
                if (int(wx) * 7 + int(wy) * 13) % 5 == 0:
                    d.rectangle([wx, wy, wx + 7, wy + 10], fill=(232, 226, 190))

    # árboles laterales y arbustos
    draw_tree(d, 86 - cam_x, 668, 1.15)
    draw_tree(d, 648 - cam_x, 676, 1.0)
    for bx in (180, 300, 470, 570):
        d.ellipse([bx - cam_x - 42, 612, bx - cam_x + 42, 662], fill=(104, 164, 108))

    # suelo de la plaza + adoquines en perspectiva
    img.alpha_composite(ground, (0, 580))
    d = ImageDraw.Draw(img)
    y = 622
    step = 34
    while y < 1260:
        d.arc([-160, y - step, W + 160, y + step], 8, 172, fill=(206, 192, 172), width=3)
        y += step
        step = int(step * 1.16) + 4

    # fuente (centro-fondo, con paneo suave)
    fx = 360 - cam_x
    d.ellipse([fx - 155, 638, fx + 155, 708], fill=(158, 164, 182))
    d.ellipse([fx - 138, 646, fx + 138, 698], fill=(112, 188, 228))
    d.polygon([(fx - 17, 566), (fx + 17, 566), (fx + 10, 652), (fx - 10, 652)], fill=(172, 176, 194))
    d.ellipse([fx - 44, 548, fx + 44, 578], fill=(186, 190, 206))
    d.ellipse([fx - 34, 554, fx + 34, 572], fill=(122, 196, 232))
    for side in (-1, 1):
        pts = []
        for k in range(13):
            u = k / 12.0
            pts.append((fx + side * u * 108, 552 + 118 * u * u - 26 * math.sin(math.pi * u) + 2 * math.sin(t * 7 + k)))
        d.line(pts, fill=(190, 232, 248), width=4)
    for i in range(7):
        wx = fx - 110 + i * 36 + 5 * math.sin(t * 2.4 + i * 1.8)
        wy = 664 + 8 * math.sin(t * 3.1 + i * 2.2)
        d.arc([wx - 12, wy - 4, wx + 12, wy + 4], 10, 170, fill=(215, 244, 255), width=2)
    # destellos del agua
    for i in range(6):
        sx = fx - 120 + (i * 47 + int(t * 23) % 47) % 240
        sy = 656 + (i * 13) % 34
        d.ellipse([sx - 3, sy - 2, sx + 3, sy + 2], fill=(235, 250, 255))

    # farolas y bancas
    for lx in (150 - cam_x, 592 - cam_x):
        d.rectangle([lx - 4, 612, lx + 4, 788], fill=(74, 76, 92))
        d.ellipse([lx - 13, 590, lx + 13, 618], fill=(255, 240, 190))
        d.ellipse([lx - 20, 583, lx + 20, 611], fill=(90, 92, 110))
    for bx, by in ((118, 838), (568, 852)):
        bx -= cam_x
        d.rectangle([bx, by, bx + 86, by + 10], fill=(150, 104, 64))
        d.rectangle([bx, by - 26, bx + 86, by - 18], fill=(150, 104, 64))
        d.rectangle([bx + 8, by + 10, bx + 16, by + 32], fill=(110, 76, 46))
        d.rectangle([bx + 70, by + 10, bx + 78, by + 32], fill=(110, 76, 46))

    # migas donde pica la heroína
    rng_pts = [(318, 1032), (332, 1044), (346, 1028), (356, 1046), (326, 1058), (342, 1052), (314, 1050)]
    for (mx, my) in rng_pts:
        d.ellipse([mx - 5, my - 3, mx + 5, my + 3], fill=(216, 184, 128))

    # sombras suaves de las palomas
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for st in pigeons:
        sc = (1 - 0.55 * st["fly_w"]) * st["s"]
        a = int(74 * (1 - 0.45 * st["fly_w"]))
        ld.ellipse([st["cx"] - 92 * sc, st["shadow_y"] - 10, st["cx"] + 92 * sc, st["shadow_y"] + 12],
                   fill=(70, 60, 52, a))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(img)

    # palomas (orden: fondo → frente)
    for i, st in enumerate(pigeons):
        draw_pigeon(img, st, walk_ph[i], flap_ph[i])
        d = ImageDraw.Draw(img)

    # motas de luz en el aire
    for i in range(16):
        mx = (i * 131 + 22 * math.sin(t * 0.8 + i * 2.1)) % W
        my = 500 + (i * 89 + 14 * math.sin(t * 1.1 + i)) % 620
        d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(255, 242, 205))

    # viñeta cinematográfica suave
    img.alpha_composite(vignette)
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT)
    ap.add_argument("--dur", type=float, default=DUR_DEFAULT)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sky = sky_gradient()
    ground = ground_gradient()
    yy, xx = np.mgrid[0:380, 0:380]
    rr = np.sqrt((xx - 190) ** 2 + (yy - 190) ** 2) / 190.0
    glow_arr = np.zeros((380, 380, 4), dtype=np.uint8)
    glow_arr[..., 0], glow_arr[..., 1], glow_arr[..., 2] = 255, 205, 125
    glow_arr[..., 3] = (np.clip(1 - rr, 0, 1) ** 2 * 135).astype(np.uint8)
    sun_glow = Image.fromarray(glow_arr, "RGBA")
    # viñeta radial
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
    vig = np.zeros((H, W, 4), dtype=np.uint8)
    vig[..., 3] = (np.clip(dist - 0.62, 0, 1) * 78).astype(np.uint8)
    vignette = Image.fromarray(vig, "RGBA")

    n_frames = int(args.fps * args.dur)
    dt = 1.0 / args.fps
    walk_ph = [0.0, 2.1, 4.0, 1.2]
    flap_ph = [0.0, 0.8, 0.4, 0.0]
    for i in range(n_frames):
        t = i / args.fps
        pigeons, cam_x = states_at(t)
        frame = render_frame(t, sky, ground, sun_glow, vignette, pigeons, walk_ph, flap_ph, cam_x)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        for k, st in enumerate(pigeons):
            walk_ph[k] += st["walk_rate"] * dt
            flap_ph[k] += st["flap_rate"] * dt
        if i % 60 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
