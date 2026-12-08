"""
Render 'Tu cocodrilo no está dormido' — cocodrilos 2D animados en el zoológico.

Protagonista: un cocodrilo (y su cría) dibujado por código que nada, se hunde
como periscopio, camina a la roca a tomar sol, caza el pescado que le tira el
guardián y descansa de noche mostrando el tercer párpado. Humanos (guardián y
visitantes) con el mismo ciclo de caminata articulado de los videos anteriores.

Uso:
    python3 render_cocodrilos.py --out /tmp/frames3_base [--fps 24] [--dur 30]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 540, 960
POND = (185, 625, 175, 78)         # centro x, centro y, radio x, radio y
WATERLINE = 612
KEEPER_GROUND = 718
VISITOR_GROUND = 828
FPS_DEFAULT, DUR_DEFAULT = 24, 30.0
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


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


def limb(draw, start, a1, a2, l1, l2, facing, col1, col2, w1, w2, joint_r):
    knee = (start[0] + math.sin(a1) * l1 * facing, start[1] + math.cos(a1) * l1)
    end = (knee[0] + math.sin(a2) * l2 * facing, knee[1] + math.cos(a2) * l2)
    draw.line([start, knee], fill=col1, width=max(1, int(w1)))
    draw.line([knee, end], fill=col2, width=max(1, int(w2)))
    for p, r, c in ((start, joint_r, col1), (knee, joint_r, col2)):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c)
    return end


# ------------------------------------------------------------------ humanos
def draw_human(img, x, ground, height, facing, phase, amp, pal,
               hat=False, bucket=False, hand_target=None, tongs=False):
    d = ImageDraw.Draw(img)
    u = height / 275.0
    bob = -3.5 * u * amp * abs(math.sin(phase))
    gy = ground + bob
    top = gy - height
    head_r = 26 * u
    head_cx = x + facing * (4 * amp + 1) * u
    head_cy = top + head_r
    neck_y = head_cy + 24 * u
    shoulder_y = neck_y + 10 * u
    hip_y = shoulder_y + 78 * u
    lean = facing * 5 * amp * u
    sh_cx = x + lean
    hip = (x, hip_y + 4 * u)
    legL = 60 * u

    def leg_angles(phi, stance):
        thigh = amp * 0.52 * math.sin(phi) + (1 - amp) * stance
        bend = 0.08 + amp * 0.55 * max(0.0, math.cos(phi)) ** 1.4
        return thigh, thigh - bend

    def arm_angles(phi):
        upper = amp * 0.45 * math.sin(phi)
        fore = upper - 0.18 - amp * 0.25 * max(0.0, -math.sin(phi))
        return upper, fore

    # apoyar el pie más bajo en el suelo (como en los videos anteriores)
    _a1f, _a2f = leg_angles(phase + math.pi, -0.13)
    _a1n, _a2n = leg_angles(phase, 0.13)
    def _foot_dy(a1, a2):
        return math.cos(a1) * legL + math.cos(a2) * legL
    _shift = gy - (hip[1] + max(_foot_dy(_a1f, _a2f), _foot_dy(_a1n, _a2n)))
    top += _shift; head_cy += _shift; neck_y += _shift
    shoulder_y += _shift; hip_y += _shift
    hip = (x, hip_y + 4 * u)

    # pierna lejana
    a1, a2 = leg_angles(phase + math.pi, -0.13)
    foot = limb(d, hip, a1, a2, legL, legL, facing,
                shade(pal["pantalon"], 0.78), shade(pal["pantalon"], 0.78), 15 * u, 13 * u, 7 * u)
    d.line([foot, (foot[0] + 13 * u * facing, foot[1] + 1)], fill=shade(pal["zapato"], 0.8), width=max(1, int(9 * u)))
    # brazo lejano
    sh_far = (sh_cx - facing * 7 * u, shoulder_y + 4 * u)
    u1, u2 = arm_angles(phase)
    hand_far = limb(d, sh_far, u1, u2, 42 * u, 40 * u, facing,
                    shade(pal["camisa"], 0.78), shade(pal["piel"], 0.85), 12 * u, 10 * u, 6 * u)
    d.ellipse([hand_far[0] - 7 * u, hand_far[1] - 7 * u, hand_far[0] + 7 * u, hand_far[1] + 7 * u],
              fill=shade(pal["piel"], 0.85))
    # torso
    d.polygon([(sh_cx - 23 * u, shoulder_y), (sh_cx + 23 * u, shoulder_y),
               (x + 20 * u, hip_y + 16 * u), (x - 20 * u, hip_y + 16 * u)], fill=pal["camisa"])
    d.ellipse([sh_cx - 23 * u, shoulder_y - 8 * u, sh_cx + 23 * u, shoulder_y + 16 * u],
              fill=pal["camisa"])
    if pal.get("pollera"):
        d.polygon([(x - 18 * u, hip_y - 6 * u), (x + 18 * u, hip_y - 6 * u),
                   (x + 34 * u, hip_y + 34 * u), (x - 34 * u, hip_y + 34 * u)],
                  fill=pal["camisa"])
    # pierna cercana
    a1, a2 = leg_angles(phase, 0.13)
    foot = limb(d, hip, a1, a2, legL, legL, facing,
                pal["pantalon"], pal["pantalon"], 15 * u, 13 * u, 7 * u)
    d.line([foot, (foot[0] + 14 * u * facing, foot[1] + 1)], fill=pal["zapato"], width=max(1, int(9 * u)))
    # cabeza
    d.rectangle([head_cx - 6 * u, neck_y - 10 * u, head_cx + 6 * u, neck_y + 8 * u], fill=pal["piel"])
    d.ellipse([head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r], fill=pal["piel"])
    if hat:
        d.ellipse([head_cx - 36 * u, head_cy - 16 * u, head_cx + 36 * u, head_cy - 3 * u],
                  fill=(150, 128, 84))
        d.pieslice([head_cx - 22 * u, head_cy - 34 * u, head_cx + 22 * u, head_cy + 2 * u],
                   180, 360, fill=(176, 150, 90))
    else:
        d.pieslice([head_cx - head_r - 2 * u, head_cy - head_r - 4 * u,
                    head_cx + head_r + 2 * u, head_cy + head_r - 6 * u], 180, 360, fill=pal["pelo"])
        if pal.get("moños"):
            for sgn in (-1, 1):
                mx = head_cx + sgn * 26 * u
                d.ellipse([mx - 8 * u, head_cy - 14 * u, mx + 8 * u, head_cy + 2 * u], fill=pal["pelo"])
    eye_x = head_cx + facing * 13 * u
    d.ellipse([eye_x - 3 * u, head_cy - 4 * u, eye_x + 3 * u, head_cy + 3 * u], fill=(40, 28, 26))
    sx = head_cx + facing * 8 * u
    d.arc([sx - 9 * u, head_cy + 3 * u, sx + 9 * u, head_cy + 16 * u], 15, 165, fill=(120, 60, 50), width=max(1, int(3 * u)))
    # brazo cercano
    sh_near = (sh_cx + facing * 7 * u, shoulder_y + 4 * u)
    if hand_target is None:
        u1, u2 = arm_angles(phase + math.pi)
        hand = limb(d, sh_near, u1, u2, 42 * u, 40 * u, facing,
                    pal["camisa"], pal["piel"], 12 * u, 10 * u, 6 * u)
    else:
        ex = (sh_near[0] + hand_target[0]) / 2 - facing * 8 * u
        ey = (sh_near[1] + hand_target[1]) / 2 + 14 * u
        d.line([sh_near, (ex, ey)], fill=pal["camisa"], width=max(1, int(12 * u)))
        d.line([(ex, ey), hand_target], fill=pal["piel"], width=max(1, int(10 * u)))
        d.ellipse([ex - 6 * u, ey - 6 * u, ex + 6 * u, ey + 6 * u], fill=pal["camisa"])
        hand = hand_target
    d.ellipse([hand[0] - 7 * u, hand[1] - 7 * u, hand[0] + 7 * u, hand[1] + 7 * u], fill=pal["piel"])
    if bucket:
        bw = 15 * u
        d.polygon([(hand[0] - bw, hand[1] + 4 * u), (hand[0] + bw, hand[1] + 4 * u),
                   (hand[0] + bw * 0.75, hand[1] + 26 * u), (hand[0] - bw * 0.75, hand[1] + 26 * u)],
                  fill=(150, 155, 165))
        d.rectangle([hand[0] - bw - 2 * u, hand[1] + 1 * u, hand[0] + bw + 2 * u, hand[1] + 6 * u],
                    fill=(110, 115, 125))
        # cola de pescado asomando
        d.polygon([(hand[0] - 3 * u, hand[1] + 2 * u), (hand[0] + 9 * u, hand[1] - 8 * u),
                   (hand[0] + 11 * u, hand[1] + 3 * u)], fill=(140, 180, 200))
    if tongs:
        tip = (hand[0] + facing * 36 * u, hand[1] + 14 * u)
        d.line([hand, tip], fill=(90, 90, 100), width=max(1, int(3 * u)))
        d.line([(hand[0] + 3 * u, hand[1] + 3 * u), (tip[0] + facing * 6 * u, tip[1] + 4 * u)],
               fill=(90, 90, 100), width=max(1, int(3 * u)))
    return hand


# --------------------------------------------------------------- cocodrilo
def draw_croc(img, cx, cy, s, facing, tail_phase, leg_phase, leg_amp, leg_base,
              jaw, membrane, blink, head_dx=0.0, head_dy=0.0):
    d = ImageDraw.Draw(img)
    body = (74, 124, 89); dark = (45, 90, 58); belly = (168, 198, 134)
    snout_c = (104, 158, 110)
    fx = facing

    # cola (segmentos que ondulan)
    rear = (cx - fx * 68 * s, cy + 8 * s)
    for k in range(7, 0, -1):
        tx = rear[0] - fx * k * 16 * s
        ty = rear[1] + math.sin(tail_phase - k * 0.55) * (1.5 + k * 1.3) * s + k * 1.0 * s
        r = (16 - k * 1.6) * s
        d.ellipse([tx - r, ty - r * 0.72, tx + r, ty + r * 0.72], fill=shade(body, 1 - k * 0.045))

    def croc_leg(hipx, ph, col):
        thigh = leg_base + leg_amp * 0.5 * math.sin(ph)
        shin = thigh - (0.22 + leg_amp * 0.45 * max(0.0, math.cos(ph)))
        foot = limb(d, (hipx, cy + 20 * s), thigh, shin, 20 * s, 18 * s, fx,
                    col, col, 11 * s, 9 * s, 5 * s)
        for cg in (-1, 0, 1):
            d.line([foot, (foot[0] + fx * (8 + abs(cg) * 2) * s, foot[1] + (3 + cg * 2) * s)],
                   fill=col, width=max(1, int(2.5 * s)))
        return foot

    # patas lejanas
    croc_leg(cx - fx * 44 * s, leg_phase + math.pi, shade(dark, 0.9))
    croc_leg(cx + fx * 40 * s, leg_phase, shade(dark, 0.9))

    # cuerpo y panza
    d.ellipse([cx - 80 * s, cy - 30 * s, cx + 64 * s, cy + 32 * s], fill=body)
    d.ellipse([cx - 58 * s, cy + 6 * s, cx + 52 * s, cy + 30 * s], fill=belly)
    # escamas dorsales
    for i in range(8):
        bx = cx + fx * (46 - i * 17) * s
        by = cy - 27 * s + i * i * 0.5 * s
        d.polygon([(bx - 7 * s, by + 8 * s), (bx, by - 9 * s), (bx + 7 * s, by + 8 * s)], fill=dark)
    # patas cercanas
    croc_leg(cx - fx * 40 * s, leg_phase + math.pi, body)
    croc_leg(cx + fx * 44 * s, leg_phase, body)

    # cabeza
    hx = cx + fx * 54 * s + head_dx
    hy = cy - 8 * s + head_dy
    J = (hx + fx * 8 * s, hy + 8 * s)                       # articulación de la quijada
    tipU = (hx + fx * 66 * s, hy - 2 * s)
    a = jaw * 0.55
    lx = 58 * s * math.cos(a) - 7 * s * math.sin(a)
    ly = 58 * s * math.sin(a) + 7 * s * math.cos(a)
    tipL = (J[0] + fx * lx, J[1] + ly)
    if jaw > 0.06:
        d.polygon([J, tipU, tipL], fill=(150, 45, 55))
    # cráneo y hocico superior
    d.ellipse([hx - 30 * s, hy - 24 * s, hx + 30 * s, hy + 22 * s], fill=snout_c)
    d.polygon([(hx + fx * 4 * s, hy - 15 * s), (hx + fx * 60 * s, hy - 11 * s),
               (hx + fx * 66 * s, hy - 3 * s), (hx + fx * 60 * s, hy + 4 * s),
               (hx + fx * 4 * s, hy + 6 * s)], fill=(118, 170, 118))
    d.ellipse([hx + fx * 56 * s - 9 * s, hy - 12 * s, hx + fx * 56 * s + 9 * s, hy + 6 * s],
              fill=(118, 170, 118))
    # quijada inferior
    d.line([J, tipL], fill=body, width=max(1, int(11 * s)))
    d.ellipse([tipL[0] - 6 * s, tipL[1] - 5 * s, tipL[0] + 6 * s, tipL[1] + 6 * s], fill=body)
    # dientes superiores
    for i in range(5):
        tx = hx + fx * (20 + i * 11) * s
        ty = hy + 4 * s
        d.polygon([(tx - 4 * s, ty), (tx + 4 * s, ty), (tx, ty + 7 * s)], fill=(255, 250, 240))
    # nariz
    d.ellipse([hx + fx * 58 * s - 2.5 * s, hy - 10 * s, hx + fx * 58 * s + 2.5 * s, hy - 5 * s],
              fill=dark)
    # ojo: protuberancia, pupila, parpadeo y tercer párpado
    ex, ey = hx + fx * 14 * s, hy - 22 * s
    d.ellipse([ex - 11 * s, ey - 9 * s, ex + 11 * s, ey + 9 * s], fill=dark)
    if membrane > 0.35:
        d.ellipse([ex - 8 * s, ey - 7 * s, ex + 8 * s, ey + 7 * s], fill=(198, 230, 238))
    elif blink:
        d.line([(ex - 6 * s, ey), (ex + 6 * s, ey)], fill=(240, 220, 140), width=max(1, int(3 * s)))
    else:
        d.ellipse([ex - 6.5 * s, ey - 6.5 * s, ex + 6.5 * s, ey + 6.5 * s], fill=(240, 220, 140))
        d.ellipse([ex + fx * 1.5 * s - 3 * s, ey - 3 * s, ex + fx * 1.5 * s + 3 * s, ey + 3 * s],
                  fill=(25, 22, 20))
    d.arc([ex - 11 * s, ey - 13 * s, ex + 11 * s, ey - 2 * s], 200, 340, fill=dark, width=max(1, int(2.5 * s)))
    return tipU


def draw_fish(img, x, y, s, angle):
    d = ImageDraw.Draw(img)
    ca, sa = math.cos(angle), math.sin(angle)
    def rot(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    body_pts = [rot(-14 * s, 0), rot(-4 * s, -6 * s), rot(10 * s, -4 * s),
                rot(14 * s, 0), rot(10 * s, 4 * s), rot(-4 * s, 6 * s)]
    d.polygon(body_pts, fill=(140, 185, 205))
    d.polygon([rot(-14 * s, 0), rot(-22 * s, -7 * s), rot(-22 * s, 7 * s)], fill=(110, 155, 180))
    ex, ey = rot(8 * s, -1 * s)
    d.ellipse([ex - 2 * s, ey - 2 * s, ex + 2 * s, ey + 2 * s], fill=(30, 40, 50))


# ---------------------------------------------------------------------- fondo
def sky_gradient():
    top = np.array([104, 162, 226], dtype=float)
    mid = np.array([168, 208, 240], dtype=float)
    hor = np.array([255, 226, 172], dtype=float)
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = min(yy / 560.0, 1.0)
        grad[yy] = top * (1 - f / 0.6) + mid * (f / 0.6) if f < 0.6 else \
            mid * (1 - (f - 0.6) / 0.4) + hor * ((f - 0.6) / 0.4)
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def draw_tree(d, x, base_y, s=1.0, tone=(62, 118, 78)):
    d.rectangle([x - 6 * s, base_y - 74 * s, x + 6 * s, base_y], fill=(101, 67, 33))
    for (dx, dy, r) in ((0, -102, 40), (-28, -78, 28), (28, -80, 30), (0, -62, 32)):
        d.ellipse([x + (dx - r) * s, base_y + (dy - r) * s,
                   x + (dx + r) * s, base_y + (dy + r) * s], fill=tone)


# ------------------------------------------------------------------ coreografía
def states_at(t):
    # cocodrilo grande
    sub = envelope(t, [(2.5, 0), (5, 1), (8.5, 1), (12, 0)])
    big_cx = track(t, [(0, 175), (9, 285), (13, 338), (30, 342)])
    big_cy = track(t, [(0, 602), (9, 608), (13, 614), (30, 616)]) + sub * 24
    bask = envelope(t, [(11, 0), (13, 1), (16.5, 1), (18, 0)])
    feed = envelope(t, [(17.3, 0), (18.8, 1), (19.7, 1), (20.2, 0)])
    jaw = 0.16 * bask + feed
    night = envelope(t, [(22.5, 0), (27, 1), (30, 1)])
    membrane = envelope(t, [(22, 0), (23.3, 1), (25.5, 1), (26.8, 0), (30, 0)])
    blink = 1 if ((t % 3.4) < 0.12 or (25.5 < t < 28.5 and (t % 2.2) < 0.7)) else 0
    leg_amp = envelope(t, [(0, 0.35), (9, 0.35), (9.8, 1), (12.5, 1), (13.5, 0), (30, 0)])
    leg_base = 0.55 - 0.5 * envelope(t, [(9, 0), (11.5, 1)])
    big = dict(cx=big_cx, cy=big_cy, s=1.0, jaw=min(jaw, 1.0), sub=sub,
               leg_amp=leg_amp, leg_base=leg_base, membrane=membrane, blink=blink,
               head_dx=9 * feed, head_dy=-11 * feed - 4 * bask,
               tail_rate=3.2 - 1.8 * bask + 2.5 * feed + 2.0 * envelope(t, [(25.6, 0), (26.2, 1), (27, 1), (27.8, 0)]),
               leg_rate=1.6 + 4.2 * leg_amp)

    # cocodrilito: sigue a la madre, luego a la roca, de noche junto a ella
    trans = envelope(t, [(9, 0), (13, 1)])
    off_x = -150 + 72 * trans
    off_y = 14 - 40 * trans
    off_x = off_x + (58 - off_x) * night
    off_y = off_y + (30 - off_y) * night
    baby = dict(cx=big_cx + off_x, cy=big_cy + off_y + sub * 8, s=0.45,
                jaw=min(jaw * 0.7, 1.0), sub=sub, leg_amp=leg_amp, leg_base=leg_base,
                membrane=membrane, blink=1 if ((t + 1.3) % 3.9) < 0.14 else 0,
                head_dx=0.0, head_dy=0.0, tail_rate=big["tail_rate"] * 1.3,
                leg_rate=big["leg_rate"] * 1.4)

    # guardián: entra por la derecha con balde, alimenta con pinzas, se retira
    kx = track(t, [(11, 578), (17, 478), (22, 478), (26.5, 578)])
    kamp = envelope(t, [(11, 0), (11.7, 1), (16.5, 1), (17.3, 0), (22, 0), (22.7, 1), (26, 1), (26.7, 0)])
    feeding = envelope(t, [(17.3, 0), (18.1, 1), (21.1, 1), (21.9, 0)])
    keeper = dict(x=kx, ground=KEEPER_GROUND, height=232, facing=-1, amp=kamp,
                  bucket=(feeding < 0.5), tongs=(feeding >= 0.5),
                  hand_target=(kx - 44, KEEPER_GROUND - 168) if feeding > 0.5 else None,
                  leg_rate=6.8 * kamp)

    # visitantes: caminan a la izquierda por el sendero; la niña señala al cazar
    ax = 565 - 26 * t
    point = envelope(t, [(16, 0), (17, 1), (22, 1), (23, 0)])
    adult = dict(x=ax, ground=VISITOR_GROUND, height=190, facing=-1,
                 amp=1.0 if -60 < ax < 600 else 0.0, leg_rate=6.8)
    child = dict(x=ax + 62, ground=VISITOR_GROUND, height=132, facing=-1,
                 amp=1.0 if -60 < ax + 62 < 600 else 0.0, leg_rate=8.2,
                 hand_target=(ax + 62 - 40, VISITOR_GROUND - 118) if point > 0.5 else None)
    return big, baby, keeper, adult, child, night


KEEPER_PAL = dict(piel=(232, 180, 140), pelo=(80, 58, 36), camisa=(176, 150, 90),
                  pantalon=(92, 82, 60), zapato=(101, 67, 33))
ADULT_PAL = dict(piel=(255, 217, 179), pelo=(50, 38, 30), camisa=(240, 180, 80),
                 pantalon=(70, 90, 140), zapato=(60, 60, 70))
CHILD_PAL = dict(piel=(255, 220, 190), pelo=(107, 58, 36), camisa=(120, 180, 240),
                 pantalon=(255, 220, 190), zapato=(220, 60, 90), pollera=True, moños=True)


def render_frame(t, sky, sun_glow, stars, big, baby, keeper, adult, child, night,
                 tail_big, leg_big, tail_baby, leg_baby, ph_keep, ph_adult, ph_child):
    img = sky.copy()
    d = ImageDraw.Draw(img)
    dusk = envelope(t, [(22, 0), (27, 1)])
    sun_x, sun_y = 415, int(118 + 432 * dusk)

    # sol (se pone tras las colinas al anochecer)
    g = sun_glow
    img.alpha_composite(g, (sun_x - g.width // 2, sun_y - g.height // 2))
    d = ImageDraw.Draw(img)
    d.ellipse([sun_x - 38, sun_y - 38, sun_x + 38, sun_y + 38], fill=(255, 220, 140))

    # nubes
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cy, sc, sp) in enumerate([(96, 1.0, 6), (160, 0.7, 10), (64, 0.55, 4)]):
        cx = ((i * 210 + t * sp) % (W + 260)) - 130
        for (dx, dy, r) in ((0, 0, 32), (-34, 8, 22), (36, 6, 24), (4, -12, 24)):
            ld.ellipse([cx + (dx - r) * sc, cy + (dy - r) * sc,
                        cx + (dx + r) * sc, cy + (dy + r) * sc], fill=(255, 248, 240, 170))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)

    # pájaros (de día)
    if dusk < 0.6:
        for i in range(3):
            bx = (40 + i * 60 + t * 8) % (W + 60) - 30
            by = 140 + i * 30 + 5 * math.sin(t * 1.2 + i)
            flap = 4 + 3 * math.sin(t * 6 + i * 2)
            d.line([(bx - 9, by + flap), (bx, by)], fill=(60, 80, 110), width=2)
            d.line([(bx, by), (bx + 9, by + flap)], fill=(60, 80, 110), width=2)

    # colinas y árboles lejanos
    pts = [(x, 545 - 18 * math.sin(x * 0.015) - 8 * math.sin(x * 0.04)) for x in range(-20, W + 21, 20)]
    d.polygon(pts + [(W + 20, 640), (-20, 640)], fill=(110, 150, 110))
    for x in range(-30, W + 40, 86):
        draw_tree(d, x + 24, 575, 0.62, tone=(84, 130, 96))

    # pasto del recinto
    d.rectangle([0, 545, W, H], fill=(96, 168, 104))
    d.rectangle([0, 700, W, H], fill=(82, 152, 94))

    # orilla de arena y laguna
    d.ellipse([150, 575, 555, 750], fill=(232, 205, 160))
    px, py, prx, pry = POND
    d.ellipse([px - prx, py - pry, px + prx, py + pry], fill=(72, 164, 214))
    d.ellipse([px - prx + 18, py - pry + 14, px + prx - 30, py + pry - 26], fill=(96, 182, 226))
    for i in range(6):
        wx = 60 + i * 52 + 8 * math.sin(t * 1.4 + i * 1.7)
        wy = 585 + (i % 3) * 26
        d.arc([wx - 16, wy - 5, wx + 16, wy + 5], 10, 170, fill=(200, 235, 250), width=2)

    # roca de sol y tronco
    d.polygon([(288, 658), (308, 622), (358, 610), (408, 624), (424, 654), (404, 674), (312, 674)],
              fill=(148, 142, 136))
    d.line([(320, 640), (345, 652)], fill=(120, 114, 108), width=3)
    d.line([(370, 630), (385, 648)], fill=(120, 114, 108), width=3)
    d.rounded_rectangle([408, 688, 512, 710], radius=10, fill=(130, 92, 54))
    d.ellipse([408, 688, 430, 710], fill=(170, 128, 84))

    # sombra del guardián
    if -40 < keeper["x"] < W + 40:
        d.ellipse([keeper["x"] - 38, KEEPER_GROUND + 2, keeper["x"] + 38, KEEPER_GROUND + 14],
                  fill=(198, 166, 122))

    # guardián
    if -60 < keeper["x"] < W + 60:
        draw_human(img, keeper["x"], keeper["ground"], keeper["height"], keeper["facing"],
                   ph_keep, keeper["amp"], KEEPER_PAL, hat=True, bucket=keeper["bucket"],
                   hand_target=keeper["hand_target"], tongs=keeper["tongs"])
        d = ImageDraw.Draw(img)

    # pescado en vuelo (20,2–21,3 s)
    if 18.7 <= t <= 19.8:
        u = (t - 18.7) / 1.1
        fx_ = 440 + (462 - 440) * u
        fy_ = 562 + (612 - 562) * u - math.sin(math.pi * u) * 46
        draw_fish(img, fx_, fy_, 1.0, -0.5 + u * 1.1)
        d = ImageDraw.Draw(img)

    # cocodrilito y cocodrilo grande
    draw_croc(img, baby["cx"], baby["cy"], baby["s"], +1, tail_baby, leg_baby,
              baby["leg_amp"], baby["leg_base"], baby["jaw"], baby["membrane"],
              baby["blink"], baby["head_dx"], baby["head_dy"])
    mouth = draw_croc(img, big["cx"], big["cy"], big["s"], +1, tail_big, leg_big,
                      big["leg_amp"], big["leg_base"], big["jaw"], big["membrane"],
                      big["blink"], big["head_dx"], big["head_dy"])

    # frente de agua (la parte sumergida se tiñe)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    arc_pts = []
    for k in range(25):
        ang = math.pi * (k / 24.0)          # mitad inferior de la elipse
        arc_pts.append((px + prx * math.cos(math.pi - ang), WATERLINE + 6 + (pry - 6) * math.sin(ang) * 0.96))
    ld.polygon([(px - prx, WATERLINE + 4)] + arc_pts + [(px + prx, WATERLINE + 4)],
               fill=(86, 176, 222, 130))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    for i in range(5):
        wx = 70 + i * 58 + 6 * math.sin(t * 1.8 + i)
        d.arc([wx - 15, WATERLINE - 3, wx + 15, WATERLINE + 5], 5, 175, fill=(220, 245, 255), width=2)

    # salpicadura al cazar
    if 19.8 <= t <= 20.9:
        u = (t - 19.8) / 1.1
        for rr, al in ((14 + 34 * u, 200), (26 + 44 * u, 130)):
            d.ellipse([mouth[0] - rr, 648 - rr * 0.35, mouth[0] + rr, 648 + rr * 0.35],
                      outline=(210, 240, 252), width=2)

    # baranda del sendero
    d.rectangle([0, 762, W, 770], fill=(96, 68, 42))
    d.rectangle([0, 798, W, 806], fill=(96, 68, 42))
    for x in range(18, W + 20, 88):
        d.rectangle([x, 748, x + 9, 838], fill=(110, 78, 48))

    # visitantes (frente a la baranda)
    for st, pal, ph in ((adult, ADULT_PAL, ph_adult), (child, CHILD_PAL, ph_child)):
        if -70 < st["x"] < W + 70:
            d.ellipse([st["x"] - 32, VISITOR_GROUND + 2, st["x"] + 32, VISITOR_GROUND + 12],
                      fill=(196, 168, 122))
            draw_human(img, st["x"], st["ground"], st["height"], st["facing"], ph, st["amp"],
                       pal, hand_target=st.get("hand_target"))
            d = ImageDraw.Draw(img)

    # sendero y pasto en primer plano
    d.rectangle([0, 838, W, 928], fill=(224, 198, 162))
    d.rectangle([0, 928, W, H], fill=(52, 116, 74))
    for i, x in enumerate(range(-20, W + 20, 64)):
        for (dx, dy, c) in ((0, 0, (255, 150, 170)), (14, 10, (255, 220, 130)), (-12, 14, (255, 255, 255))):
            fx2, fy2 = x + dx + (i % 2) * 9, 938 + dy
            d.ellipse([fx2 - 4, fy2 - 4, fx2 + 4, fy2 + 4], fill=c)

    # noche: velo, luna, estrellas, luciérnagas
    if night > 0.01:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rectangle([0, 0, W, H], fill=(16, 26, 72, int(118 * night)))
        img.alpha_composite(layer)
        d = ImageDraw.Draw(img)
        for (sx_, sy_, tw) in stars:
            a = 0.4 + 0.6 * abs(math.sin(t * 1.5 + tw))
            r = 1.6
            v = int((185 + 70 * a) * night)
            d.ellipse([sx_ - r, sy_ - r, sx_ + r, sy_ + r], fill=(v, v, v))
        if night > 0.55:
            mx_, my_ = 88, 104
            d.ellipse([mx_ - 27, my_ - 27, mx_ + 27, my_ + 27], fill=(245, 240, 210))
        for i in range(10):
            fx3 = (i * 97 + 60 * math.sin(t * 0.7 + i * 2.1)) % W
            fy3 = 640 + 60 * math.sin(t * 0.9 + i * 1.3) + (i % 4) * 36
            if 0 < fx3 < W and 600 < fy3 < 820:
                d.ellipse([fx3 - 3, fy3 - 3, fx3 + 3, fy3 + 3], fill=(255, 240, 150))
        # "z" del cocodrilito dormido
        if t > 26:
            cyc = ((t - 26) % 2.4) / 2.4
            zx = baby["cx"] + 26 + 14 * cyc
            zy = baby["cy"] - 34 - 34 * cyc
            fnt = ImageFont.truetype(FONT_PATH, int(16 + 14 * cyc))
            d.text((zx, zy), "z", font=fnt, fill=(205, 215, 255))
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT)
    ap.add_argument("--dur", type=float, default=DUR_DEFAULT)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sky = sky_gradient()
    yy, xx = np.mgrid[0:340, 0:340]
    rr = np.sqrt((xx - 170) ** 2 + (yy - 170) ** 2) / 170.0
    glow_arr = np.zeros((340, 340, 4), dtype=np.uint8)
    glow_arr[..., 0], glow_arr[..., 1], glow_arr[..., 2] = 255, 205, 125
    glow_arr[..., 3] = (np.clip(1 - rr, 0, 1) ** 2 * 140).astype(np.uint8)
    sun_glow = Image.fromarray(glow_arr, "RGBA")
    rng = np.random.default_rng(5)
    stars = [(float(rng.uniform(0, W)), float(rng.uniform(10, 480)), float(rng.uniform(0, 6.28)))
             for _ in range(70)]

    n_frames = int(args.fps * args.dur)
    dt = 1.0 / args.fps
    tail_big = leg_big = tail_baby = leg_baby = 0.0
    ph_keep = ph_adult = ph_child = 0.0
    for i in range(n_frames):
        t = i / args.fps
        big, baby, keeper, adult, child, night = states_at(t)
        frame = render_frame(t, sky, sun_glow, stars, big, baby, keeper, adult, child, night,
                             tail_big, leg_big, tail_baby, leg_baby, ph_keep, ph_adult, ph_child)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        tail_big += big["tail_rate"] * dt
        leg_big += big["leg_rate"] * dt
        tail_baby += baby["tail_rate"] * dt
        leg_baby += baby["leg_rate"] * dt
        ph_keep += keeper["leg_rate"] * dt
        ph_adult += adult["leg_rate"] * adult["amp"] * dt
        ph_child += child["leg_rate"] * child["amp"] * dt
        if i % 120 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
