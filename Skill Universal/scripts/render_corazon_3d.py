"""
Render del video '¿Qué es el amor?' — corazón 3D modelado por código.

La malla se construye desde la curva paramétrica clásica del corazón,
inflada en volumen (anillos frontales y traseros + ápices), y se renderiza
por software con el algoritmo del pintor y sombreado plano según la normal
de cada cara. Sin Blender: numpy + PIL.

Uso:
    python3 render.py --out /tmp/frames_base [--fps 24] [--dur 10]
"""
import argparse
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 540, 960          # render interno; se escala a 720x1280 al exportar
CX, CY = W // 2, int(H * 0.44)
FPS_DEFAULT, DUR_DEFAULT = 24, 10.0


# ---------------------------------------------------------------- corazón 3D
def heart_outline(n=72):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    y = y + 2.0  # centra verticalmente (punta ~-15, lóbulos ~+13)
    return np.stack([x, y], axis=1)  # (n, 2), y hacia arriba


def build_mesh():
    outline = heart_outline()
    n = len(outline)
    depth = 10.5
    thetas = [0.0, 0.3, 0.6, 0.9, 1.2, 1.42]  # anillos del ecuador al ápice

    verts = []
    rings = []
    for side in (+1, -1):  # frontal, luego trasero
        side_rings = []
        for th in thetas:
            ring_start = len(verts)
            s, z = math.cos(th), side * depth * math.sin(th)
            for (x, y) in outline:
                verts.append((x * s, y * s, z))
            side_rings.append(list(range(ring_start, ring_start + n)))
        apex = len(verts)
        verts.append((0.0, 0.0, side * depth))
        rings.append((side_rings, apex))

    faces = []
    for side_rings, apex in rings:
        for a, b in zip(side_rings[:-1], side_rings[1:]):
            for j in range(n):
                j1 = (j + 1) % n
                faces.append((a[j], a[j1], b[j1]))
                faces.append((a[j], b[j1], b[j]))
        last = side_rings[-1]
        for j in range(n):
            faces.append((last[j], last[(j + 1) % n], apex))

    return np.array(verts, dtype=float), np.array(faces, dtype=int)


# ------------------------------------------------------------------- sprites
def heart_sprite(size, color):
    """Mini corazón 2D con alpha, para partículas orbitando."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    outline = heart_outline(40)
    scale = size / 36.0
    pts = [(size / 2 + x * scale, size / 2 - y * scale) for x, y in outline]
    d.polygon(pts, fill=color)
    return img


def glow_sprite(size=380):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    outline = heart_outline(48)
    scale = size / 40.0
    pts = [(size / 2 + x * scale, size / 2 - y * scale) for x, y in outline]
    d.polygon(pts, fill=(255, 70, 110, 110))
    return img.filter(ImageFilter.GaussianBlur(28))


def background():
    """Gradiente vertical cálido + viñeta + bokeh fijo."""
    top = np.array([38, 12, 66], dtype=float)
    mid = np.array([122, 28, 72], dtype=float)
    bot = np.array([52, 10, 42], dtype=float)
    grad = np.zeros((H, W, 3), dtype=float)
    for yy in range(H):
        f = yy / H
        grad[yy, :, :] = top * (1 - f * 2) + mid * (2 * f) if f < 0.5 else \
            mid * (2 * (1 - f)) + bot * ((f - 0.5) * 2)
    img = Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")

    # resplandor radial detrás del corazón
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    r = 330
    gd.ellipse([CX - r, CY - r, CX + r, CY + r], fill=(255, 90, 130, 46))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))

    # bokeh
    rng = np.random.default_rng(7)
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        rad = rng.uniform(6, 30)
        a = int(rng.uniform(18, 60))
        bd.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(255, 180, 200, a))
    img.alpha_composite(bok.filter(ImageFilter.GaussianBlur(6)))

    # viñeta
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.35, -H * 0.25, W * 1.35, H * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    black = Image.new("RGBA", (W, H), (10, 0, 18, 255))
    img = Image.composite(img, black, vig)
    return img


# ---------------------------------------------------------------------- frame
LIGHT = np.array([-0.40, 0.60, 0.70]); LIGHT /= np.linalg.norm(LIGHT)
DARK = np.array([138, 14, 54], dtype=float)
LIGHTC = np.array([255, 112, 142], dtype=float)


def rot_matrix(ax, ay):
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    return ry @ rx


def render_frame(t, verts, faces, base_bg, glow, mini_hearts, particles):
    img = base_bg.copy()
    pulse = 1.0 + 0.045 * math.sin(2 * math.pi * 1.15 * t) \
        + 0.02 * math.sin(2 * math.pi * 2.3 * t + 0.6)
    ang_y = 0.55 * t                      # giro completo en ~11 s
    ang_x = 0.30 + 0.10 * math.sin(2 * math.pi * t / 10.0)
    R = rot_matrix(ang_x, ang_y)
    rv = verts @ R.T                       # (V,3) ya rotados, z+ hacia cámara

    # resplandor pulsante detrás
    gs = int(glow.width * pulse)
    g = glow.resize((gs, gs), Image.LANCZOS)
    img.alpha_composite(g, (CX - gs // 2, CY - gs // 2))

    # partículas traseras (círculos)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for (rad, spd, ph, size, alpha) in particles:
        x = CX + rad * math.cos(ph + spd * t) * 1.15
        y = CY + rad * math.sin(ph + spd * t) * 0.62 - 30 * math.sin(spd * t + ph)
        tw = 0.55 + 0.45 * math.sin(3.0 * t + ph * 3)
        a = max(0, int(alpha * tw))
        ld.ellipse([x - size, y - size, x + size, y + size], fill=(255, 170, 195, a))
    img.alpha_composite(layer)

    # corazones orbitando (detrás del principal)
    for (rad, spd, ph, spr) in mini_hearts:
        x = CX + rad * math.cos(ph + spd * t) * 1.25
        y = CY + rad * math.sin(ph + spd * t) * 0.55 + 26 * math.sin(1.7 * t + ph)
        s = spr.resize((max(8, int(spr.width * pulse)),) * 2, Image.LANCZOS) \
            if spr.width > 16 else spr
        img.alpha_composite(s, (int(x - s.width // 2), int(y - s.height // 2)))

    # corazón principal
    S = 10.6 * pulse
    persp = 1.0 / (1.0 - rv[:, 2] * 0.012)
    px = CX + rv[:, 0] * S * persp
    py = CY - rv[:, 1] * S * persp

    tri = rv[faces]                                   # (F,3,3)
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(norms, 1e-9)
    diffuse = np.abs(normals @ LIGHT)                # sombreado estilizado
    cz = tri[:, :, 2].mean(axis=1)
    order = np.argsort(cz)                            # lejos primero

    draw = ImageDraw.Draw(img)
    for fi in order:
        f = faces[fi]
        shade = float(np.clip(0.22 + 0.85 * diffuse[fi], 0, 1))
        col = tuple(int(v) for v in (DARK * (1 - shade) + LIGHTC * shade))
        pts = [(float(px[i]), float(py[i])) for i in f]
        draw.polygon(pts, fill=col + (255,))

    # destellos frontales
    layer2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld2 = ImageDraw.Draw(layer2)
    for (rad, spd, ph, size, alpha) in particles[:22]:
        x = CX + rad * math.cos(ph + spd * t) * 1.3
        y = CY + rad * math.sin(ph + spd * t) * 0.7 + 60
        tw = 0.5 + 0.5 * math.sin(4.0 * t + ph * 5)
        a = max(0, int(alpha * 0.8 * tw))
        ld2.ellipse([x - size, y - size, x + size, y + size], fill=(255, 210, 225, a))
    img.alpha_composite(layer2)
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT)
    ap.add_argument("--dur", type=float, default=DUR_DEFAULT)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    verts, faces = build_mesh()
    base_bg = background()
    glow = glow_sprite()
    rng = np.random.default_rng(11)
    particles = [
        (rng.uniform(150, 330), rng.uniform(0.15, 0.6), rng.uniform(0, 6.28),
         rng.uniform(1.5, 4.5), int(rng.uniform(120, 230)))
        for _ in range(80)
    ]
    sprites = [heart_sprite(s, (255, 120, 155, 200)) for s in (22, 30, 40)]
    mini_hearts = [
        (rng.uniform(190, 300), rng.uniform(0.25, 0.5) * rng.choice([-1, 1]),
         rng.uniform(0, 6.28), sprites[i % 3])
        for i in range(10)
    ]

    n_frames = int(args.fps * args.dur)
    for i in range(n_frames):
        t = i / args.fps
        frame = render_frame(t, verts, faces, base_bg, glow, mini_hearts, particles)
        frame.save(os.path.join(args.out, f"frame_{i:04d}.png"))
        if i % 40 == 0 or i == n_frames - 1:
            print(f"frame {i+1}/{n_frames} (t={t:.1f}s)", flush=True)
    print("OK:", n_frames, "frames en", args.out)


if __name__ == "__main__":
    main()
