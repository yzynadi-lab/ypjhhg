"""
Render 'Tu auto no corre: pelea con el aire' — flat vector 2D HD, 720x1280.

Auto dibujado por código (rig de perfil: ruedas con radios que giran, rebote,
cabeceo) viajando por una ruta al atardecer, con líneas de viento en contra
que se intensifican con la narración. Sobreposiciones estilo Onizuka: tarjetas
con fotos reales de Wikimedia Commons (Toyota Prius 2004 y Volkswagen XL1)
con crédito de autor y licencia en pantalla.

Uso:
    python3 render_autos.py --out /tmp/frames6_base [--fps 24] [--dur 10]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HERE = os.path.dirname(os.path.abspath(__file__))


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


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


def lerp(a, b, u):
    return a + (b - a) * u


def point_along(pts, u):
    """Punto en el polígono abierto pts con parámetro u∈[0,1] por longitud de arco."""
    segs = []
    total = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append(L)
        total += L
    d = u * total
    for (a, b), L in zip(zip(pts[:-1], pts[1:]), segs):
        if d <= L:
            f = d / L if L > 0 else 0.0
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        d -= L
    return pts[-1]


# ------------------------------------------------------------------ tarjetas
def cover_crop(photo, tw, th):
    scale = max(tw / photo.width, th / photo.height)
    nw, nh = int(photo.width * scale + 0.5), int(photo.height * scale + 0.5)
    photo = photo.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return photo.crop((x0, y0, x0 + tw, y0 + th))


def make_card(photo_path, title, credit):
    """Tarjeta 660x500 RGBA: sombra, borde, foto y barra de crédito."""
    card = Image.new("RGBA", (700, 540), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    # sombra suave
    shadow = Image.new("RGBA", (700, 540), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([30, 34, 670, 514], radius=22, fill=(10, 10, 25, 110))
    card.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(card)
    # cuerpo de la tarjeta
    d.rounded_rectangle([20, 20, 660, 500], radius=22, fill=(248, 246, 240, 255),
                        outline=(28, 32, 54, 255), width=3)
    photo = Image.open(photo_path).convert("RGB")
    ph = cover_crop(photo, 612, 340)
    card.paste(ph, (44, 44))
    # barra de crédito
    d.rounded_rectangle([44, 396, 656, 476], radius=14, fill=(24, 28, 48, 255))
    f_title = ImageFont.truetype(FONT_BOLD, 33)
    d.text((64, 406), title, font=f_title, fill=(255, 255, 255, 255))
    fsize = 23
    while fsize > 12:
        f_cr = ImageFont.truetype(FONT_BOLD, fsize)
        bbox = d.textbbox((0, 0), credit, font=f_cr)
        if bbox[2] - bbox[0] <= 580:
            break
        fsize -= 1
    d.text((64, 444), credit, font=f_cr, fill=(196, 208, 236, 255))
    return card.crop((0, 0, 690, 530))


def paste_card(img, card, t, t0, t1):
    u_in = smoothstep((t - t0) / 0.35)
    u_out = smoothstep((t1 - t) / 0.30)
    u = min(u_in, u_out)
    if u <= 0.01:
        return
    scale = 0.92 + 0.08 * u
    nw, nh = int(card.width * scale), int(card.height * scale)
    c = card.resize((nw, nh), Image.LANCZOS)
    alpha = c.split()[3].point(lambda a: int(a * u))
    c.putalpha(alpha)
    x = (W - nw) // 2
    y = 196 + int((1 - u) * 26)
    img.alpha_composite(c, (int(x), int(y)))


# ---------------------------------------------------------------------- auto
CAR_COLOR = (205, 66, 46)
CAR_DARK = shade(CAR_COLOR, 0.78)
CAR_LIGHT = shade(CAR_COLOR, 1.18)
GLASS = (54, 86, 118)
GLASS_LIGHT = (118, 158, 198)
GROUND_Y = 1045
CAR_CX = 358


def draw_wheel(d, cx, cy, r, phase):
    d.ellipse([cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9], fill=(26, 26, 34))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(38, 38, 48))
    rim = int(r * 0.58)
    d.ellipse([cx - rim, cy - rim, cx + rim, cy + rim], fill=(208, 213, 224))
    for k in range(5):
        a = phase + k * 2 * math.pi / 5
        d.line([(cx, cy), (cx + math.cos(a) * rim * 0.92, cy + math.sin(a) * rim * 0.92)],
               fill=(110, 118, 134), width=max(2, int(r * 0.13)))
    d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16], fill=(52, 56, 68))


def draw_car(img, t, wheel_phase, speed_f):
    d = ImageDraw.Draw(img)
    bounce = (2.0 * math.sin(t * 9.0) + 1.1 * math.sin(t * 23.0)) * (0.5 + 0.5 * speed_f)
    pitch = 0.012 * math.sin(t * 6.5) - 0.020 * (speed_f - 1.0)
    cosP, sinP = math.cos(pitch), math.sin(pitch)
    cx, gy = CAR_CX, GROUND_Y - bounce

    def L(lx, ly):
        # local: x a la derecha (frente), y hacia arriba es negativo; origen en el suelo
        return (cx + lx * cosP - ly * sinP, gy + lx * sinP + ly * cosP)

    # sombra en el asfalto
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - 245, GROUND_Y + 2, cx + 245, GROUND_Y + 30], fill=(15, 14, 24, 110))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)

    # carrocería
    body = [(-220, -34), (-228, -58), (-222, -82), (-198, -94), (-162, -104), (-40, -108),
            (100, -102), (168, -88), (205, -74), (222, -62), (228, -48), (218, -26),
            (196, -16), (-196, -14), (-220, -20)]
    d.polygon([L(x, y) for x, y in body], fill=CAR_COLOR)
    # franja inferior oscura
    skirt = [(-196, -14), (196, -16), (196, -32), (-196, -30)]
    d.polygon([L(x, y) for x, y in skirt], fill=CAR_DARK)
    # brillo superior
    d.line([L(-220, -82), L(-198, -94), L(-162, -104), L(100, -102), L(168, -88), L(205, -74), L(222, -62)],
           fill=CAR_LIGHT, width=5)

    # cabina: techo del color del auto + vidrios
    cabin = [(-122, -104), (-82, -150), (16, -158), (84, -150), (128, -102)]
    d.polygon([L(x, y) for x, y in cabin], fill=CAR_COLOR)
    glass = [(-104, -110), (-72, -144), (14, -150), (74, -144), (110, -108)]
    d.polygon([L(x, y) for x, y in glass], fill=GLASS)
    shine = [(-30, -148), (6, -150), (44, -112), (16, -110)]
    d.polygon([L(x, y) for x, y in shine], fill=GLASS_LIGHT)
    # pilares
    d.line([L(-2, -150), L(-2, -109)], fill=CAR_COLOR, width=7)
    d.line([L(-104, -110), L(-72, -144)], fill=CAR_COLOR, width=6)
    # espejo retrovisor
    mx, my = L(112, -112)
    d.ellipse([mx - 11, my - 8, mx + 11, my + 8], fill=CAR_DARK)
    # moldura cromada de la cintura
    d.line([L(-150, -104), L(140, -100)], fill=(225, 230, 238), width=4)
    # líneas de puertas y manijas
    for dx in (-18, 66):
        d.line([L(dx, -102), L(dx - 4, -22)], fill=shade(CAR_COLOR, 0.72), width=3)
    for hx in (-2, 82):
        d.rounded_rectangle([L(hx, -92)[0], L(hx, -92)[1], L(hx + 20, -92)[0], L(hx, -86)[1]],
                            radius=3, fill=shade(CAR_COLOR, 0.7))

    # faro delantero + resplandor, parrilla, luz trasera, escape
    d.polygon([L(196, -72), L(224, -64), L(220, -52), L(198, -58)], fill=(255, 242, 186))
    d.polygon([L(210, -48), L(225, -46), L(220, -34), L(206, -36)], fill=(40, 40, 52))
    d.rounded_rectangle([L(-228, -72)[0], L(-228, -72)[1], L(-216, -72)[0], L(-216, -60)[1]],
                        radius=3, fill=(240, 70, 60))
    d.rectangle([L(-236, -18)[0], L(-236, -18)[1], L(-222, -18)[0], L(-222, -10)[1]],
                fill=(60, 60, 70))

    # pasos de rueda + ruedas
    for wx in (-145, 145):
        wcx, wcy = L(wx, -35)
        d.ellipse([wcx - 43, wcy - 43, wcx + 43, wcy + 43], fill=(24, 24, 32))
        draw_wheel(d, wcx, wcy, 35, wheel_phase)
        # arco del paso de rueda
        d.arc([wcx - 43, wcy - 43, wcx + 43, wcy + 43], 180, 360,
              fill=shade(CAR_COLOR, 0.8), width=5)


# --------------------------------------------------------------------- fondo
def sky_gradient():
    stops = [(0.0, (102, 156, 224)), (0.45, (170, 202, 240)),
             (0.78, (252, 214, 176)), (1.0, (255, 198, 156))]
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = min(yy / 720.0, 1.0)
        for (f0, c0), (f1, c1) in zip(stops[:-1], stops[1:]):
            if f0 <= f <= f1:
                u = (f - f0) / max(f1 - f0, 1e-6)
                grad[yy] = np.array(c0) * (1 - u) + np.array(c1) * u
                break
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def road_gradient():
    top = np.array([98, 96, 112], dtype=float)
    bot = np.array([56, 54, 70], dtype=float)
    grad = np.zeros((H - 720, W, 3), dtype=float)
    for yy in range(H - 720):
        f = yy / (H - 720)
        grad[yy] = top * (1 - f) + bot * f
    return Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")


def ridge_points(base_y, amp, seed, off):
    pts = []
    for x in range(-60, W + 121, 60):
        y = base_y - amp * (0.6 + 0.4 * math.sin((x + off) * 0.011 + seed)) \
            - amp * 0.35 * math.sin((x + off) * 0.031 + seed * 2.0)
        pts.append((x, y))
    pts += [(W + 120, 730), (-60, 730)]
    return pts


def wind_intensity(t):
    return envelope(t, [(0, 0.35), (2.9, 0.35), (3.6, 1.0), (7.0, 1.0),
                        (7.6, 0.78), (8.3, 0.9), (9.2, 1.25), (10, 1.25)])


def speed_factor(t):
    return envelope(t, [(0, 1.0), (2.9, 1.0), (3.6, 1.12), (7.0, 1.12),
                        (8.3, 1.18), (9.4, 1.45), (10, 1.45)])


def render_frame(t, sky, road, sun_glow, vignette, cards, scroll, wind_scroll, wheel_phase):
    img = sky.copy()
    d = ImageDraw.Draw(img)
    sf = speed_factor(t)
    wi = wind_intensity(t)

    # sol con resplandor (a la derecha: el auto corre hacia el atardecer)
    sun_x, sun_y = 578, 232
    g = sun_glow
    img.alpha_composite(g, (sun_x - g.width // 2, sun_y - g.height // 2))
    d = ImageDraw.Draw(img)
    d.ellipse([sun_x - 34, sun_y - 34, sun_x + 34, sun_y + 34], fill=(255, 228, 150))

    # nubes suaves a la deriva
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i, (cy, sc, sp) in enumerate([(120, 1.0, 5), (196, 0.7, 8), (78, 0.55, 3)]):
        cx = ((i * 280 + t * sp) % (W + 300)) - 150
        for (dx, dy, r) in ((0, 0, 34), (-38, 8, 23), (40, 9, 25), (4, -12, 25)):
            ld.ellipse([cx + (dx - r) * sc, cy + (dy - r) * sc,
                        cx + (dx + r) * sc, cy + (dy + r) * sc], fill=(255, 250, 244, 150))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(img)

    # pájaros lejanos
    for i in range(2):
        bx = (420 + i * 90 + t * 9) % (W + 60) - 30
        by = 168 + i * 34 + 4 * math.sin(t * 1.2 + i)
        fl = 4 + 3 * math.sin(t * 6 + i * 2)
        d.line([(bx - 9, by + fl), (bx, by)], fill=(80, 100, 130), width=2)
        d.line([(bx, by), (bx + 9, by + fl)], fill=(80, 100, 130), width=2)

    # montañas lejanas (parallax mínimo)
    d.polygon(ridge_points(688, 74, 1.3, scroll * 0.05), fill=(154, 144, 174))
    d.polygon(ridge_points(716, 46, 4.1, scroll * 0.11), fill=(112, 106, 138))

    # ruta
    img.alpha_composite(road, (0, 720))
    d = ImageDraw.Draw(img)
    # franja de pasto entre las montañas y el asfalto
    d.rectangle([0, 712, W, 762], fill=(100, 136, 90))

    # árboles intermedios en scroll (detrás del guardarraíl)
    for i in range(6):
        x = (i * 270 - scroll * 0.45) % (W + 280) - 140
        base_y = 760
        d.rectangle([x - 6, base_y - 54, x + 6, base_y], fill=(96, 66, 40))
        for (dx, dy, r, c) in ((0, -86, 40, (82, 146, 94)), (-30, -62, 29, (94, 162, 104)),
                               (30, -64, 30, (76, 138, 90)), (0, -52, 32, (88, 154, 98))):
            d.ellipse([x + dx - r, base_y + dy - r, x + dx + r, base_y + dy + r], fill=c)
    # guardarraíl
    d.rectangle([0, 756, W, 766], fill=(178, 186, 200))
    d.rectangle([0, 766, W, 770], fill=(120, 128, 146))
    for i in range(6):
        x = (i * 170 - scroll * 0.9) % (W + 170) - 85
        d.rectangle([x - 5, 752, x + 5, 800], fill=(104, 110, 126))
        d.ellipse([x - 3, 758, x + 3, 764], fill=(255, 240, 190))
    # línea de borde y guiones de carril en scroll
    d.rectangle([0, 792, W, 797], fill=(235, 232, 220))
    off = scroll % 180
    x = -off
    while x < W + 100:
        d.rounded_rectangle([x, 1112, x + 98, 1124], radius=6, fill=(242, 232, 196))
        x += 180
    off2 = (scroll * 1.0) % 240
    x = -off2
    while x < W + 120:
        d.rounded_rectangle([x, 1232, x + 120, 1244], radius=6, fill=(220, 212, 186))
        x += 240

    # postes de luz en primer plano (pasan frente a la escena)
    for i in range(3):
        x = (i * 430 - scroll * 1.18) % (W + 430) - 215
        d.rectangle([x - 5, 548, x + 5, 792], fill=(70, 72, 88))
        d.rectangle([x, 548, x + 64, 557], fill=(70, 72, 88))
        d.rounded_rectangle([x + 44, 555, x + 72, 568], radius=5, fill=(90, 92, 110))
        d.ellipse([x + 52, 564, x + 66, 574], fill=(255, 240, 190))

    # viento detrás del auto: líneas que vienen de frente (derecha -> izquierda)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i in range(34):
        if i < 24:
            y = 862 + (i * 97) % 210
            ln = (55 + (i * 53) % 130) * (0.65 + 0.55 * wi)
            a = int((110 + (i % 3) * 45) * (0.55 + 0.45 * wi))
        else:
            y = 648 + (i * 61) % 170
            ln = (40 + (i * 41) % 80) * (0.65 + 0.55 * wi)
            a = int(70 * (0.55 + 0.45 * wi))
        x = (i * 173 - wind_scroll) % (W + 320) - 160
        ld.line([(x, y), (x + ln, y)], fill=(232, 245, 255, a), width=3 + (i % 3))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)

    # el auto
    draw_car(img, t, wheel_phase, sf)
    d = ImageDraw.Draw(img)

    # viento sobre el techo: guiones que fluyen hacia atrás siguiendo la cabina
    roof = [(CAR_CX - 140, GROUND_Y - 166), (CAR_CX - 40, GROUND_Y - 176),
            (CAR_CX + 60, GROUND_Y - 172), (CAR_CX + 150, GROUND_Y - 126)]
    for k in range(7):
        u = (k / 7.0 + t * 0.85 * (0.7 + 0.5 * wi)) % 1.0
        p1 = point_along(roof, u)
        p2 = point_along(roof, max(0.0, u - 0.055))
        d.line([p2, p1], fill=(240, 250, 255), width=4)

    # motas de polvo/velocidad cerca del suelo
    for i in range(10):
        mx = (i * 149 - wind_scroll * 0.8) % (W + 80) - 40
        my = 1000 + (i * 37) % 130
        d.ellipse([mx - 3, my - 2, mx + 3, my + 2], fill=(235, 225, 200))

    # sobreposiciones de fotos (estilo Onizuka, con crédito en pantalla)
    paste_card(img, cards[0], t, 3.05, 6.95)
    paste_card(img, cards[1], t, 7.00, 8.55)

    # viñeta suave
    img.alpha_composite(vignette)
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--dur", type=float, default=10.0)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sky = sky_gradient()
    road = road_gradient()

    yy, xx = np.mgrid[0:380, 0:380]
    rr = np.sqrt((xx - 190) ** 2 + (yy - 190) ** 2) / 190.0
    glow_arr = np.zeros((380, 380, 4), dtype=np.uint8)
    glow_arr[..., 0], glow_arr[..., 1], glow_arr[..., 2] = 255, 205, 125
    glow_arr[..., 3] = (np.clip(1 - rr, 0, 1) ** 2 * 135).astype(np.uint8)
    sun_glow = Image.fromarray(glow_arr, "RGBA")

    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
    vig = np.zeros((H, W, 4), dtype=np.uint8)
    vig[..., 3] = (np.clip(dist - 0.62, 0, 1) * 78).astype(np.uint8)
    vignette = Image.fromarray(vig, "RGBA")

    cards = [
        make_card(os.path.join(HERE, "fotos", "toyota-prius-2004.jpg"),
                  "Toyota Prius (2004)",
                  "Foto: Kowloonese · Wikimedia Commons · CC BY-SA 3.0"),
        make_card(os.path.join(HERE, "fotos", "volkswagen-xl1.jpg"),
                  "Volkswagen XL1",
                  "Foto: Thomas Wolf · Wikimedia Commons · CC BY-SA 3.0 DE"),
    ]

    n_frames = int(args.fps * args.dur)
    dt = 1.0 / args.fps
    scroll = 0.0
    wind_scroll = 0.0
    wheel_phase = 0.0
    for i in range(n_frames):
        t = i / args.fps
        frame = render_frame(t, sky, road, sun_glow, vignette, cards,
                             scroll, wind_scroll, wheel_phase)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        speed_px = 430 * speed_factor(t)
        wind_px = 620 + 880 * wind_intensity(t)
        scroll += speed_px * dt
        wind_scroll += wind_px * dt
        wheel_phase -= speed_px * dt / 35.0
        if i % 60 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
