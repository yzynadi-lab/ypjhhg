"""
Render 'Tu caballo no corre por miedo' — flat vector 2D con rigging.

Yegua y potro galopan por el campo dibujados por código en estilo flat vector:
patas articuladas en dos segmentos (cadera/hombro → rodilla → casco) con
fases de galope, cuello y cabeza con balanceo, crin y cola animadas, y un
salto sobre el arroyo. Fondo con parallax según la velocidad del galope.

Uso:
    python3 render_caballos.py --out /tmp/frames4_base [--fps 24] [--dur 10]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960
GROUND = 802               # línea de cascos sobre el sendero
FPS_DEFAULT, DUR_DEFAULT = 24, 10.0
GALLOP_SPEED = 142         # px/s de desplazamiento del mundo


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


# ------------------------------------------------------------------ caballo
def draw_horse(img, cx, cy, s, phase, air_w, pal, foal=False):
    """
    Caballo flat vector riggeado de perfil (mirando a la derecha).
    phase: ciclo de galope. air_w: 0..1 peso del pose de salto.
    pal: cuerpo, cuerpo2 (hocico/panza), crin, casco.
    """
    d = ImageDraw.Draw(img)
    body_c, light_c, mane_c, hoof_c = pal["cuerpo"], pal["cuerpo2"], pal["crin"], pal["casco"]
    pitch = 0.055 * math.sin(phase + 0.7) - air_w * 0.10 * math.cos(math.pi * min(air_w * 1.6, 1.0)) * 0.4
    bob = -7 * s * math.sin(phase)

    # cabeza/cuello: balanceo con el galope
    neck_bob = 6 * s * math.sin(phase + 1.2) - air_w * 16 * s
    hx = cx + 128 * s
    hy = cy - 108 * s + neck_bob

    # ---- cola (detrás del cuerpo, ondeando)
    rump = (cx - 98 * s, cy - 14 * s + bob * 0.4)
    for k in range(8, 0, -1):
        tx = rump[0] - k * 11 * s
        ty = rump[1] - k * 3 * s + math.sin(phase * 1.4 - k * 0.8) * (1.5 + k * 0.9) * s
        r = (16 - k * 1.3) * s
        d.ellipse([tx - r, ty - r * 0.75, tx + r, ty + r * 0.75], fill=shade(mane_c, 1 - k * 0.05))

    # ---- patas: rig de dos segmentos
    def leg(hip, ph, front, col, sock=False):
        # ángulos normales de galope
        if front:
            thigh = 0.82 * math.sin(ph)
            bend = 0.22 + 0.62 * max(0.0, math.sin(ph - 2.1))
        else:
            thigh = 0.78 * math.sin(ph)
            bend = 0.22 + 0.55 * max(0.0, math.sin(ph - 2.4))
        shin = thigh - bend
        # pose de salto: delanteras extendidas adelante, traseras atrás
        if front:
            j_thigh, j_shin = 0.95, 0.75
        else:
            j_thigh, j_shin = -0.85, -0.55
        thigh = lerp(thigh, j_thigh, air_w)
        shin = lerp(shin, j_shin, air_w)
        L1, L2 = 62 * s, 58 * s
        knee = (hip[0] + math.sin(thigh) * L1, hip[1] + math.cos(thigh) * L1)
        foot = (knee[0] + math.sin(shin) * L2, knee[1] + math.cos(shin) * L2)
        w1, w2 = 17 * s, 12 * s
        d.line([hip, knee], fill=col, width=max(1, int(w1)))
        d.ellipse([hip[0] - w1 / 2, hip[1] - w1 / 2, hip[0] + w1 / 2, hip[1] + w1 / 2], fill=col)
        mid = ((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2)
        d.line([knee, mid], fill=col, width=max(1, int(w2)))
        if sock:
            d.line([mid, foot], fill=(250, 246, 238), width=max(1, int(w2)))
        else:
            d.line([mid, foot], fill=col, width=max(1, int(w2)))
        d.ellipse([knee[0] - w2 / 2, knee[1] - w2 / 2, knee[0] + w2 / 2, knee[1] + w2 / 2], fill=col)
        # casco
        d.polygon([(foot[0] - 7 * s, foot[1] - 3 * s), (foot[0] + 10 * s, foot[1] - 3 * s),
                   (foot[0] + 11 * s, foot[1] + 6 * s), (foot[0] - 6 * s, foot[1] + 6 * s)], fill=hoof_c)
        return foot

    hip_f = (cx + 74 * s, cy + 26 * s + bob * 0.5)
    hip_b = (cx - 78 * s, cy + 24 * s + bob * 0.5)
    # patas lejanas (más oscuras, fase levemente desfasada)
    leg((hip_f[0] - 10 * s, hip_f[1]), phase + 0.18, True, shade(body_c, 0.76))
    leg((hip_b[0] - 8 * s, hip_b[1]), phase + 2.55, False, shade(body_c, 0.76))

    # ---- cuello (antes del cuerpo para solapar la base)
    neck_top = (hx - 16 * s, hy + 6 * s)
    neck_base_f = (cx + 92 * s, cy - 6 * s)
    neck_base_b = (cx + 48 * s, cy - 34 * s)
    d.polygon([neck_base_b, neck_top, (hx + 20 * s, hy + 34 * s), neck_base_f], fill=body_c)

    # ---- cuerpo
    d.ellipse([cx - 108 * s, cy - 44 * s + bob, cx + 108 * s, cy + 44 * s + bob], fill=body_c)
    d.ellipse([cx - 62 * s, cy + 4 * s + bob, cx + 66 * s, cy + 42 * s + bob], fill=shade(body_c, 1.08))
    # pecho y grupa (redondean la silueta)
    d.ellipse([cx + 62 * s - 34 * s, cy - 36 * s + bob, cx + 62 * s + 34 * s, cy + 36 * s + bob], fill=body_c)
    d.ellipse([cx - 74 * s - 32 * s, cy - 38 * s + bob, cx - 74 * s + 32 * s, cy + 36 * s + bob], fill=body_c)

    # ---- patas cercanas
    leg(hip_f, phase, True, body_c, sock=True)
    leg(hip_b, phase + 2.4, False, body_c, sock=True)

    # ---- crin: mechones a lo largo del cuello, ondeando
    p0 = (cx + 52 * s, cy - 38 * s + bob * 0.5)
    p1 = (hx - 14 * s, hy - 8 * s)
    for i in range(7):
        u = i / 6.0
        bx = lerp(p0[0], p1[0], u)
        by = lerp(p0[1], p1[1], u)
        wave = math.sin(phase * 1.6 - i * 0.9) * 4 * s
        ln = (34 - i * 1.6) * s
        d.polygon([(bx, by - 5 * s), (bx - ln + wave, by + 3 * s),
                   (bx - 4 * s, by + 10 * s)], fill=mane_c)
    # copete entre las orejas
    d.polygon([(hx - 12 * s, hy - 16 * s), (hx - 26 * s, hy - 30 * s + wave),
               (hx + 2 * s, hy - 24 * s)], fill=mane_c)

    # ---- cabeza
    d.polygon([(hx - 16 * s, hy - 14 * s), (hx + 34 * s, hy + 4 * s),
               (hx + 68 * s, hy + 22 * s), (hx + 70 * s, hy + 38 * s),
               (hx + 42 * s, hy + 48 * s), (hx - 2 * s, hy + 36 * s),
               (hx - 20 * s, hy + 14 * s)], fill=body_c)
    # hocico claro
    d.ellipse([hx + 44 * s, hy + 16 * s, hx + 76 * s, hy + 46 * s], fill=light_c)
    # orejas
    d.polygon([(hx - 14 * s, hy - 12 * s), (hx - 20 * s, hy - 34 * s), (hx - 2 * s, hy - 22 * s)],
              fill=body_c)
    d.polygon([(hx - 8 * s, hy - 14 * s), (hx - 8 * s, hy - 30 * s), (hx + 6 * s, hy - 20 * s)],
              fill=shade(body_c, 0.85))
    # ojo, nariz, boca
    ex, ey = hx + 16 * s, hy + 8 * s
    d.ellipse([ex - 5 * s, ey - 5 * s, ex + 5 * s, ey + 5 * s], fill=(35, 25, 20))
    d.ellipse([ex + 1 * s - 1.6 * s, ey - 1.6 * s - 1.6 * s, ex + 1 * s + 1.6 * s, ey - 1.6 * s + 1.6 * s],
              fill=(255, 255, 255))
    flare = 1 + 0.25 * max(0.0, math.sin(phase * 2))
    d.ellipse([hx + 60 * s - 4 * s * flare, hy + 30 * s - 3 * s, hx + 60 * s + 4 * s * flare, hy + 30 * s + 3 * s],
              fill=shade(light_c, 0.75))
    d.arc([hx + 44 * s, hy + 36 * s, hx + 66 * s, hy + 52 * s], 15, 150,
          fill=shade(body_c, 0.7), width=max(1, int(3 * s)))
    # mejilla
    d.ellipse([hx + 2 * s, hy + 18 * s, hx + 22 * s, hy + 34 * s], fill=shade(body_c, 1.1))


MARE = dict(cuerpo=(184, 112, 72), cuerpo2=(224, 178, 140), crin=(92, 52, 30), casco=(70, 58, 52))
FOAL = dict(cuerpo=(214, 164, 108), cuerpo2=(238, 200, 160), crin=(122, 78, 44), casco=(90, 74, 62))


# ---------------------------------------------------------------------- fondo
def sky_gradient():
    top = np.array([116, 168, 232], dtype=float)
    mid = np.array([196, 216, 240], dtype=float)
    hor = np.array([255, 208, 168], dtype=float)
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = min(yy / 620.0, 1.0)
        grad[yy] = top * (1 - f / 0.55) + mid * (f / 0.55) if f < 0.55 else \
            mid * (1 - (f - 0.55) / 0.45) + hor * ((f - 0.55) / 0.45)
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def draw_tree(d, x, base_y, s=1.0):
    d.rectangle([x - 6 * s, base_y - 70 * s, x + 6 * s, base_y], fill=(112, 76, 42))
    for (dx, dy, r) in ((0, -96, 38), (-27, -74, 27), (27, -76, 29), (0, -58, 30)):
        d.ellipse([x + (dx - r) * s, base_y + (dy - r) * s,
                   x + (dx + r) * s, base_y + (dy + r) * s], fill=(74, 138, 88))


def jump_weight(t, t0, t1):
    if t < t0 or t > t1:
        return 0.0, 0.0
    u = (t - t0) / (t1 - t0)
    return math.sin(math.pi * u), u


def render_frame(t, sky, sun_glow):
    img = sky.copy()
    d = ImageDraw.Draw(img)
    scroll = GALLOP_SPEED * t

    # sol y nubes
    sun_x, sun_y = 104, 286
    g = sun_glow
    img.alpha_composite(g, (sun_x - g.width // 2, sun_y - g.height // 2))
    d = ImageDraw.Draw(img)
    d.ellipse([sun_x - 40, sun_y - 40, sun_x + 40, sun_y + 40], fill=(255, 222, 142))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cy, sc, sp) in enumerate([(120, 1.0, 5), (196, 0.7, 8), (82, 0.55, 3)]):
        cx = ((i * 230 + t * sp) % (W + 280)) - 140
        for (dx, dy, r) in ((0, 0, 32), (-34, 8, 22), (36, 6, 24), (4, -12, 24)):
            ld.ellipse([cx + (dx - r) * sc, cy + (dy - r) * sc,
                        cx + (dx + r) * sc, cy + (dy + r) * sc], fill=(255, 250, 244, 175))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)
    # pájaros
    for i in range(3):
        bx = (50 + i * 66 + t * 10) % (W + 60) - 30
        by = 170 + i * 36 + 5 * math.sin(t * 1.3 + i)
        flap = 4 + 3 * math.sin(t * 6 + i * 2)
        d.line([(bx - 9, by + flap), (bx, by)], fill=(70, 90, 120), width=2)
        d.line([(bx, by), (bx + 9, by + flap)], fill=(70, 90, 120), width=2)

    # montañas y colinas (parallax lejano)
    pts = [(x, 560 - 46 * math.sin((x + scroll * 0.15) * 0.011) - 14 * math.sin((x + scroll * 0.15) * 0.035))
           for x in range(-20, W + 21, 20)]
    d.polygon(pts + [(W + 20, 680), (-20, 680)], fill=(150, 140, 190))
    pts = [(x, 630 - 22 * math.sin((x + scroll * 0.35) * 0.014 + 2.0)) for x in range(-20, W + 21, 20)]
    d.polygon(pts + [(W + 20, 720), (-20, 720)], fill=(104, 168, 104))

    # pradera y sendero
    d.rectangle([0, 640, W, H], fill=(110, 182, 106))
    d.rectangle([0, 768, W, 884], fill=(222, 196, 158))
    d.rectangle([0, 884, W, 896], fill=(198, 170, 128))

    # árboles (parallax medio)
    off = -(scroll * 0.65) % 300
    for x in range(int(off) - 300, W + 300, 300):
        draw_tree(d, x + 60, 700, 1.05)

    # cerco del fondo del sendero
    d.rectangle([0, 722, W, 730], fill=(146, 104, 62))
    d.rectangle([0, 752, W, 760], fill=(146, 104, 62))
    off = -(scroll * 0.92) % 158
    for x in range(int(off) - 158, W + 158, 158):
        d.rectangle([x, 712, x + 10, 772], fill=(128, 90, 54))

    # posiciones de los caballos
    mare_x = track(t, [(0, 252), (10, 298)])
    mare_jump_w, _ = jump_weight(t, 4.4, 6.2)
    mare_y = 652 - 88 * mare_jump_w
    foal_jump_w, _ = jump_weight(t, 5.7, 7.4)
    foal_x = mare_x - 162
    foal_y = 724 - 58 * foal_jump_w

    # sombras
    for (sx, sy, sw, air) in ((mare_x, GROUND + 10, 105, mare_jump_w), (foal_x, GROUND + 8, 62, foal_jump_w)):
        wdt = sw * (1 - 0.35 * air)
        d.ellipse([sx - wdt, sy - 8, sx + wdt, sy + 8], fill=(196, 168, 122))

    # arroyo en el sendero (se acerca con el galope)
    stream_x = 980 - GALLOP_SPEED * t
    if -120 < stream_x < W + 120:
        d.ellipse([stream_x - 82, 792, stream_x + 82, 852], fill=(214, 190, 150))
        d.ellipse([stream_x - 68, 798, stream_x + 68, 846], fill=(92, 178, 226))
        d.ellipse([stream_x - 52, 806, stream_x + 52, 838], fill=(122, 198, 238))
        for i in range(3):
            wx = stream_x - 40 + i * 38 + 6 * math.sin(t * 3 + i * 2)
            wy = 814 + (i % 2) * 12
            d.arc([wx - 14, wy - 4, wx + 14, wy + 4], 10, 170, fill=(225, 248, 255), width=2)

    phase_m = t * 12.6
    phase_f = t * 17.0 + 1.1
    draw_horse(img, mare_x, mare_y, 1.0, phase_m, mare_jump_w, MARE)
    draw_horse(img, foal_x, foal_y, 0.55, phase_f, foal_jump_w, FOAL, foal=True)
    d = ImageDraw.Draw(img)

    # pasto en primer plano con flores (parallax rápido)
    d.rectangle([0, 922, W, H], fill=(58, 128, 80))
    off = -(scroll * 1.25) % 84
    for i, x in enumerate(range(int(off) - 84, W + 84, 84)):
        for (dx, dy, c) in ((0, 0, (255, 150, 170)), (15, 12, (255, 220, 130)), (-13, 16, (255, 255, 255))):
            fx, fy = x + dx, 932 + dy + (i % 2) * 7
            d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=c)
            d.line([(fx, fy + 4), (fx, fy + 15)], fill=(36, 98, 58), width=2)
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
    glow_arr[..., 3] = (np.clip(1 - rr, 0, 1) ** 2 * 135).astype(np.uint8)
    sun_glow = Image.fromarray(glow_arr, "RGBA")

    n_frames = int(args.fps * args.dur)
    for i in range(n_frames):
        t = i / args.fps
        frame = render_frame(t, sky, sun_glow)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        if i % 60 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
