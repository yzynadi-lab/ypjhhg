"""
Render 'El amor camina así' — personajes 2D animados por código (PIL).

Una mujer y un hombre caminan en un parque al atardecer: se encuentran en el
centro, se toman de la mano y siguen caminando juntos. Las piernas y los
brazos son articulaciones de dos segmentos animadas con un ciclo de caminata;
el fondo tiene parallax (colinas, árboles, farolas) cuando avanzan juntos.

Uso:
    python3 render_personajes.py --out /tmp/frames2_base [--fps 24] [--dur 15]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960
GROUND_Y = 798            # línea de pies sobre el sendero
FPS_DEFAULT, DUR_DEFAULT = 24, 15.0
CHAR_H = 275              # altura total del personaje (pies a cabeza)


# --------------------------------------------------------------------- util
def heart_outline(n=40):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, y + 2.0], axis=1)


def heart_sprite(size, color):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    outline = heart_outline(40)
    s = size / 36.0
    pts = [(size / 2 + x * s, size / 2 - y * s) for x, y in outline]
    d.polygon(pts, fill=color)
    return img


def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def envelope(t, points):
    """Interpolación suave entre puntos (tiempo, valor)."""
    if t <= points[0][0]:
        return points[0][1]
    for (t0, v0), (t1, v1) in zip(points[:-1], points[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * smoothstep((t - t0) / max(t1 - t0, 1e-6))
    return points[-1][1]


def track(t, keys, linear_last=False):
    """Posición según keyframes (tiempo, valor)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i, ((t0, v0), (t1, v1)) in enumerate(zip(keys[:-1], keys[1:])):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            if not (linear_last and i == len(keys) - 2):
                u = smoothstep(u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


def limb(draw, start, a1, a2, l1, l2, facing, col1, col2, w1, w2, joint_r):
    """Brazo/pierna de dos segmentos. Ángulos desde la vertical, + = adelante."""
    knee = (start[0] + math.sin(a1) * l1 * facing,
            start[1] + math.cos(a1) * l1)
    end = (knee[0] + math.sin(a2) * l2 * facing,
           knee[1] + math.cos(a2) * l2)
    draw.line([start, knee], fill=col1, width=w1)
    draw.line([knee, end], fill=col2, width=w2)
    for p, r, c in ((start, joint_r, col1), (knee, joint_r, col2)):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c)
    return end


# ------------------------------------------------------------------ personaje
# Paleta: (piel, pelo, ropa_principal, ropa_secundaria, calzado)
MUJER = dict(piel=(255, 217, 179), pelo=(107, 58, 36), pelo2=(138, 79, 48),
             vestido=(233, 79, 100), vestido2=(200, 52, 82), zapato=(160, 30, 55))
HOMBRE = dict(piel=(241, 194, 125), pelo=(43, 33, 24), pelo2=(58, 45, 33),
              camisa=(42, 157, 143), camisa2=(33, 130, 118),
              pantalon=(51, 65, 92), zapato=(101, 67, 33))


def draw_character(img, x, ground_y, facing, phase, amp, kind, t,
                   hand_target=None, head_dx=0.0):
    """Dibuja el personaje. phase = ciclo de caminata, amp = 0..1 cuánto camina."""
    d = ImageDraw.Draw(img)
    pal = MUJER if kind == "mujer" else HOMBRE
    bob = -3.5 * amp * abs(math.sin(phase)) - (1 - amp) * 0.0
    gy = ground_y + bob
    top = gy - CHAR_H
    head_r = 27
    head_cx = x + facing * (4 * amp + 1) + head_dx
    head_cy = top + head_r
    neck_y = head_cy + 24
    shoulder_y = neck_y + 10
    hip_y = shoulder_y + 78
    lean = facing * (5 * amp)
    sh_cx = x + lean
    sway = math.sin(phase) * 4 * amp

    far_leg_stance, near_leg_stance = -0.13, 0.13

    def leg_angles(phi, stance):
        thigh = amp * 0.52 * math.sin(phi) + (1 - amp) * stance
        bend = 0.08 + amp * 0.55 * max(0.0, math.cos(phi)) ** 1.4
        return thigh, thigh - bend

    def arm_angles(phi):
        upper = amp * 0.45 * math.sin(phi)
        fore = upper - 0.18 - amp * 0.25 * max(0.0, -math.sin(phi))
        return upper, fore

    hip = (x, hip_y + (16 if kind == "mujer" else 4))

    # desplazar todo el cuerpo para que el pie más bajo apoye en el suelo
    _a1f, _a2f = leg_angles(phase + math.pi, far_leg_stance)
    _a1n, _a2n = leg_angles(phase, near_leg_stance)
    def _foot_dy(a1, a2):
        return math.cos(a1) * 60 + math.cos(a2) * 60
    _maxfoot = hip[1] + max(_foot_dy(_a1f, _a2f), _foot_dy(_a1n, _a2n))
    _shift = gy - _maxfoot
    top += _shift; head_cy += _shift; neck_y += _shift
    shoulder_y += _shift; hip_y += _shift
    hip = (x, hip_y + (16 if kind == "mujer" else 4))

    # ---------- pierna lejana (detrás)
    a1, a2 = leg_angles(phase + math.pi, far_leg_stance)
    if kind == "hombre":
        foot = limb(d, hip, a1, a2, 60, 60, facing,
                    shade(pal["pantalon"], 0.78), shade(pal["pantalon"], 0.78), 15, 13, 7)
    else:
        foot = limb(d, hip, a1, a2, 60, 60, facing,
                    shade(pal["piel"], 0.85), shade(pal["piel"], 0.85), 11, 10, 5)
    d.line([foot, (foot[0] + 13 * facing, foot[1] + 1)], fill=shade(pal["zapato"], 0.8), width=9)

    # ---------- brazo lejano (detrás del torso)
    sh_far = (sh_cx - facing * 7, shoulder_y + 4)
    u1, u2 = arm_angles(phase)  # opuesto a la pierna cercana
    hand_far = limb(d, sh_far, u1, u2, 42, 40, facing,
                    shade(pal["vestido"] if kind == "mujer" else pal["camisa"], 0.78),
                    shade(pal["piel"], 0.85), 12, 10, 6)
    d.ellipse([hand_far[0] - 7, hand_far[1] - 7, hand_far[0] + 7, hand_far[1] + 7],
              fill=shade(pal["piel"], 0.85))

    # ---------- pelo largo trasero (mujer)
    if kind == "mujer":
        bx = head_cx - facing * 13
        d.rounded_rectangle([bx - 21, head_cy - 20, bx + 21, shoulder_y + 58],
                            radius=20, fill=pal["pelo"])

    # ---------- torso / ropa
    if kind == "hombre":
        d.polygon([(sh_cx - 23, shoulder_y), (sh_cx + 23, shoulder_y),
                   (x + 20, hip_y + 16), (x - 20, hip_y + 16)], fill=pal["camisa"])
        d.ellipse([sh_cx - 23, shoulder_y - 8, sh_cx + 23, shoulder_y + 16],
                  fill=pal["camisa"])
    else:
        waist_y = shoulder_y + 40
        hem_y = hip_y + 42
        # bodice
        d.polygon([(sh_cx - 20, shoulder_y), (sh_cx + 20, shoulder_y),
                   (x + 16, waist_y), (x - 16, waist_y)], fill=pal["vestido"])
        d.ellipse([sh_cx - 20, shoulder_y - 7, sh_cx + 20, shoulder_y + 14],
                  fill=pal["vestido"])
        # pollera con vaivén al caminar
        d.polygon([(x - 17, waist_y - 2), (x + 17, waist_y - 2),
                   (x + 40 + sway, hem_y), (x - 40 + sway, hem_y)],
                  fill=pal["vestido2"])
        d.polygon([(x - 17, waist_y - 2), (x + 17, waist_y - 2),
                   (x + 40 + sway, hem_y), (x - 40 + sway, hem_y)],
                  outline=shade(pal["vestido2"], 0.8))

    # ---------- pierna cercana
    a1, a2 = leg_angles(phase, near_leg_stance)
    if kind == "hombre":
        foot = limb(d, hip, a1, a2, 60, 60, facing,
                    pal["pantalon"], pal["pantalon"], 15, 13, 7)
    else:
        foot = limb(d, hip, a1, a2, 60, 60, facing,
                    pal["piel"], pal["piel"], 11, 10, 5)
    d.line([foot, (foot[0] + 14 * facing, foot[1] + 1)], fill=pal["zapato"], width=9)
    d.ellipse([foot[0] + 12 * facing - 5, foot[1] - 4, foot[0] + 12 * facing + 5, foot[1] + 5],
              fill=pal["zapato"])

    # ---------- cabeza
    d.rectangle([head_cx - 6, neck_y - 10, head_cx + 6, neck_y + 8], fill=pal["piel"])
    d.ellipse([head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
              fill=pal["piel"])
    if kind == "mujer":
        # pelo: casco superior + rodete
        d.pieslice([head_cx - head_r - 3, head_cy - head_r - 5,
                    head_cx + head_r + 3, head_cy + head_r - 2], 180, 360, fill=pal["pelo"])
        d.ellipse([head_cx - facing * 24 - 11, head_cy - head_r - 10,
                   head_cx - facing * 24 + 11, head_cy - head_r + 12], fill=pal["pelo2"])
    else:
        d.pieslice([head_cx - head_r - 2, head_cy - head_r - 4,
                    head_cx + head_r + 2, head_cy + head_r - 6], 180, 360, fill=pal["pelo"])
    # cara: ojo, sonrisa, rubor
    eye_x = head_cx + facing * 13
    d.ellipse([eye_x - 3, head_cy - 4, eye_x + 3, head_cy + 3], fill=(40, 28, 26))
    sx = head_cx + facing * 8
    d.arc([sx - 9, head_cy + 3, sx + 9, head_cy + 16], 15, 165, fill=(120, 60, 50), width=3)
    d.ellipse([head_cx + facing * 15 - 6, head_cy + 7, head_cx + facing * 15 + 6, head_cy + 14],
              fill=(255, 150, 160))

    # ---------- brazo cercano (delante), con mano dirigida si hay objetivo
    sh_near = (sh_cx + facing * 7, shoulder_y + 4)
    u1, u2 = arm_angles(phase + math.pi)
    col_up = pal["vestido"] if kind == "mujer" else pal["camisa"]
    if hand_target is None:
        hand = limb(d, sh_near, u1, u2, 42, 40, facing, col_up, pal["piel"], 12, 10, 6)
    else:
        # codo a mitad de camino, un poco abajo y atrás
        ex = (sh_near[0] + hand_target[0]) / 2 - facing * 8
        ey = (sh_near[1] + hand_target[1]) / 2 + 14
        d.line([sh_near, (ex, ey)], fill=col_up, width=12)
        d.line([(ex, ey), hand_target], fill=pal["piel"], width=10)
        d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=col_up)
        hand = hand_target
    d.ellipse([hand[0] - 7, hand[1] - 7, hand[0] + 7, hand[1] + 7], fill=pal["piel"])
    return dict(head=(head_cx, head_cy), shoulder_y=shoulder_y, hip_y=hip_y, hand=hand)


# ---------------------------------------------------------------------- fondo
def sky_gradient():
    top = np.array([96, 64, 142], dtype=float)
    mid = np.array([226, 110, 108], dtype=float)
    hor = np.array([255, 192, 124], dtype=float)
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = yy / 640.0
        if f < 0.55:
            grad[yy] = top * (1 - f / 0.55) + mid * (f / 0.55)
        elif f < 1.0:
            u = (f - 0.55) / 0.45
            grad[yy] = mid * (1 - u) + hor * u
        else:
            grad[yy] = hor
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def draw_tree(d, x, base_y, s=1.0, tone=(58, 110, 72)):
    d.rectangle([x - 6 * s, base_y - 78 * s, x + 6 * s, base_y], fill=(101, 67, 33))
    for (dx, dy, r) in ((0, -108, 42), (-30, -82, 30), (30, -84, 32), (0, -66, 34)):
        d.ellipse([x + (dx - r) * s, base_y + (dy - r) * s,
                   x + (dx + r) * s, base_y + (dy + r) * s], fill=tone)


def draw_lamp(d, x, base_y):
    d.rectangle([x - 3, base_y - 150, x + 3, base_y], fill=(45, 45, 60))
    d.line([(x, base_y - 150), (x + 22, base_y - 158)], fill=(45, 45, 60), width=5)
    d.ellipse([x + 13, base_y - 172, x + 31, base_y - 154], fill=(255, 224, 150))


def render_frame(t, scroll, st_w, st_m, sky, sun_glow, sprites):
    img = sky.copy()
    d = ImageDraw.Draw(img)

    # sol + resplandor
    sun_x, sun_y, sun_r = 398, 452, 44
    g = sun_glow
    img.alpha_composite(g, (sun_x - g.width // 2, sun_y - g.height // 2))
    d.ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r],
              fill=(255, 217, 138))

    # nubes a la deriva
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cy, sc, sp) in enumerate([(110, 1.0, 7), (180, 0.7, 11), (70, 0.55, 5), (235, 0.8, 9)]):
        cx = ((i * 190 + t * sp) % (W + 260)) - 130
        for (dx, dy, r) in ((0, 0, 34), (-36, 8, 24), (38, 6, 26), (4, -12, 26)):
            ld.ellipse([cx + (dx - r) * sc, cy + (dy - r) * sc,
                        cx + (dx + r) * sc, cy + (dy + r) * sc], fill=(255, 235, 225, 165))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)

    # pájaros
    for i in range(3):
        bx = (60 + i * 55 + t * 9) % (W + 60) - 30
        by = 150 + i * 34 + 6 * math.sin(t * 1.3 + i)
        flap = 4 + 3 * math.sin(t * 6 + i * 2)
        d.line([(bx - 9, by + flap), (bx, by)], fill=(60, 40, 70), width=2)
        d.line([(bx, by), (bx + 9, by + flap)], fill=(60, 40, 70), width=2)

    # colinas lejanas (parallax suave)
    pts = []
    for x in range(-20, W + 21, 20):
        y = 612 - 26 * math.sin((x + scroll * 0.12) * 0.012) - 10 * math.sin((x + scroll * 0.12) * 0.03)
        pts.append((x, y))
    d.polygon(pts + [(W + 20, 700), (-20, 700)], fill=(141, 91, 122))

    # hilera de árboles lejana
    off = -(scroll * 0.3) % 78
    for x in range(int(off) - 78, W + 78, 78):
        d.ellipse([x - 24, 588, x + 24, 636], fill=(109, 76, 113))
        d.rectangle([x - 3, 628, x + 3, 650], fill=(90, 62, 92))

    # suelo: pasto y sendero
    d.rectangle([0, 640, W, H], fill=(74, 143, 96))
    d.rectangle([0, 640, W, 700], fill=(96, 165, 105))
    d.polygon([(0, 728), (W, 728), (W, 884), (0, 884)], fill=(232, 195, 154))
    d.rectangle([0, 884, W, 896], fill=(201, 162, 116))
    # piedritas del sendero (se desplazan con el avance)
    off2 = -scroll % 130
    for i, x in enumerate(range(int(off2) - 130, W + 130, 130)):
        y = 762 + (i % 3) * 34
        d.ellipse([x, y, x + 26, y + 8], fill=(214, 175, 130))

    # árboles y farolas del fondo del sendero (parallax completo)
    off3 = -scroll % 215
    for x in range(int(off3) - 215, W + 215, 215):
        draw_tree(d, x + 30, 736, 1.0)
    off4 = -(scroll + 140) % 310
    for x in range(int(off4) - 310, W + 310, 310):
        draw_lamp(d, x, 742)

    # sombras de los personajes
    for st in (st_w, st_m):
        if st:
            sx, sy = st["shadow"]
            d.ellipse([sx - 46, sy - 8, sx + 46, sy + 8], fill=(198, 166, 122))

    # ---------- personajes (estado calculado por el llamador)
    info_w = draw_character(img, st_w["x"], GROUND_Y, +1, st_w["phase"], st_w["amp"],
                            "mujer", t, hand_target=st_w.get("hand_target"),
                            head_dx=st_w.get("head_dx", 0.0))
    info_m = draw_character(img, st_m["x"], GROUND_Y + st_m.get("hop", 0.0), st_m["facing"],
                            st_m["phase"], st_m["amp"], "hombre", t,
                            hand_target=st_m.get("hand_target"),
                            head_dx=st_m.get("head_dx", 0.0))

    # ---------- corazones
    # corazón grande al encontrarse
    meet = envelope(t, [(4.6, 0), (5.3, 1), (6.2, 1), (6.9, 0)])
    if meet > 0:
        hx = (st_w["x"] + st_m["x"]) / 2
        hy = (info_w["head"][1] + info_m["head"][1]) / 2 - 58 + 4 * math.sin(t * 3)
        size = int(64 * meet * (1 + 0.07 * math.sin(t * 7)))
        if size > 4:
            spr = sprites["big"].resize((size, size), Image.LANCZOS)
            img.alpha_composite(spr, (int(hx - size / 2), int(hy - size / 2)))
    # corazones que suben desde las manos tomadas
    together = envelope(t, [(7.0, 0), (7.8, 1)])
    if together > 0 and info_w.get("hand") and info_m.get("hand"):
        hx = (info_w["hand"][0] + info_m["hand"][0]) / 2
        hy = info_w["hand"][1]
        cyc = (t % 1.7) / 1.7
        yy = hy - 130 * cyc
        size = int((16 + 20 * cyc) * together)
        if size > 3:
            spr = sprites["small"]
            spr = spr.resize((size, size), Image.LANCZOS)
            a = spr.split()[3].point(lambda v: int(v * (1 - cyc) * together))
            spr.putalpha(a)
            img.alpha_composite(spr, (int(hx - size / 2), int(yy - size / 2)))

    d = ImageDraw.Draw(img)
    # pétalos flotando (más visibles al caminar juntos)
    for i in range(14):
        px = (i * 173 + t * (26 + (i % 3) * 9)) % (W + 40) - 20
        py = 120 + ((i * 97 + t * (34 + (i % 4) * 7)) % 560)
        s = 4 + (i % 3) * 2
        d.ellipse([px - s, py - s * 0.6, px + s, py + s * 0.6], fill=(255, 183, 197))

    # pasto en primer plano con flores (parallax rápido)
    d.rectangle([0, 902, W, H], fill=(46, 110, 70))
    off5 = -(scroll * 1.35) % 92
    for i, x in enumerate(range(int(off5) - 92, W + 92, 92)):
        for (dx, dy, c) in ((0, 0, (255, 150, 170)), (16, 14, (255, 220, 130)), (-14, 18, (255, 255, 255))):
            fx, fy = x + dx, 926 + dy + (i % 2) * 8
            d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=c)
            d.line([(fx, fy + 4), (fx, fy + 16)], fill=(30, 90, 52), width=2)

    return img.convert("RGB")


# ------------------------------------------------------------------ coreografía
WOMAN_X = [(0, 78), (4.5, 202), (6.5, 212), (15, 318)]
MAN_X = [(0, 462), (4.5, 338), (6.5, 328), (15, 438)]
WALK_ENV = [(0, 1), (4.1, 1), (4.7, 0), (6.5, 0), (7.2, 1), (15, 1)]


def states_at(t, phase_w, phase_m, scroll):
    amp_w = envelope(t, WALK_ENV)
    amp_m = envelope(t, WALK_ENV)
    wx = track(t, WOMAN_X)
    mx = track(t, MAN_X, linear_last=True)
    facing_m = -1 if t < 6.5 else +1
    hop = -7 * math.sin(math.pi * (t - 6.25) / 0.5) if 6.25 <= t <= 6.75 else 0.0

    st_w = dict(x=wx, phase=phase_w, amp=amp_w, shadow=(wx, GROUND_Y + 14))
    st_m = dict(x=mx, phase=phase_m, amp=amp_m, facing=facing_m, hop=hop,
                shadow=(mx, GROUND_Y + 14))

    # manos: se acercan al encontrarse y quedan tomadas al caminar juntos
    meet_g = envelope(t, [(4.5, 0), (5.2, 1), (6.4, 1), (7.2, 1), (15, 1)])
    if meet_g > 0:
        mid_x = (wx + mx) / 2
        if t < 6.5:
            hy = GROUND_Y - CHAR_H + 118          # altura del pecho al encontrarse
        else:
            hy = GROUND_Y - 128                   # altura de la cadera al caminar
        st_w["hand_target"] = (mid_x, hy)
        st_m["hand_target"] = (mid_x, hy)

    # miradas: inclinación de cabeza hacia el otro al encontrarse / caminando
    glance = envelope(t, [(4.7, 0), (5.4, 1), (6.4, 1), (7.4, 0)])
    st_w["head_dx"] = 5 * glance
    st_m["head_dx"] = -5 * glance if t < 6.5 else 0.0
    together_glance = envelope(t, [(7.4, 0), (8.2, 1), (15, 1)]) * max(0.0, math.sin(t * 0.9))
    st_w["head_dx"] += 5 * together_glance
    st_m["head_dx"] += -6 * together_glance
    return st_w, st_m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT)
    ap.add_argument("--dur", type=float, default=DUR_DEFAULT)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sky = sky_gradient()

    # resplandor del sol pre-renderizado
    yy, xx = np.mgrid[0:340, 0:340]
    rr = np.sqrt((xx - 170) ** 2 + (yy - 170) ** 2) / 170.0
    glow_arr = np.zeros((340, 340, 4), dtype=np.uint8)
    glow_arr[..., 0], glow_arr[..., 1], glow_arr[..., 2] = 255, 195, 115
    glow_arr[..., 3] = (np.clip(1 - rr, 0, 1) ** 2 * 150).astype(np.uint8)
    sun_glow = Image.fromarray(glow_arr, "RGBA")

    sprites = {"big": heart_sprite(72, (255, 80, 115, 255)),
               "small": heart_sprite(40, (255, 110, 145, 255))}

    n_frames = int(args.fps * args.dur)
    dt = 1.0 / args.fps
    phase_w = phase_m = 0.0
    scroll = 0.0
    for i in range(n_frames):
        t = i / args.fps
        st_w, st_m = states_at(t, phase_w, phase_m, scroll)
        frame = render_frame(t, scroll, st_w, st_m, sky, sun_glow, sprites)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        phase_w += 6.8 * st_w["amp"] * dt
        phase_m += 6.8 * st_m["amp"] * dt
        scroll += 58 * envelope(t, [(6.5, 0), (7.3, 1), (15, 1)]) * dt
        if i % 60 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
