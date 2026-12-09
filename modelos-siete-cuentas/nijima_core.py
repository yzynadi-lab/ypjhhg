"""Core adaptado del render Nijima existente. Fuente: video-mascaras-paz/render_mascaras.py."""
import math
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw

SS = 3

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
def make_head(nod=0.0, eyes="open", mouth="neutral", brow="rel", R=None, hair=(98,62,38), skin_rgb=(234,185,141), style="classic", beard=False, freckles=False):
    """Sprite RGBA de la cabeza (esfera + pelo casco + mechón + cara). nod 0..1 baja la cara."""
    R = R or int(108 * SS)
    rgba = shade_sphere(R, skin_rgb, spec_pow=30, spec_str=0.22, amb=0.46, diff=0.70)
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
    if style in ('long','bun'):
        fringe = -0.43 * R + .18 * R * np.sin(dx / R * 2.7 + .8)
    elif style == 'quiff':
        fringe = -.31*R + .13*R*np.sin(dx/R*2.1)
    elif style == 'silver':
        fringe = -.38*R + .12*R*np.sin(dx/R*3.2)
    side_reach = 0.30 * R - 0.9 * np.clip(np.abs(dx) - 0.72 * R, 0, None)
    hair_m = (d < R * 0.995) & (
        (dy < fringe) | ((np.abs(dx) > 0.72 * R) & (dy < side_reach))
    )
    hair_rgba = shade_sphere(R, hair, spec_pow=16, spec_str=0.36, amb=0.42, diff=0.78)
    arr = np.array(img)
    hm = hair_m[..., None]
    arr = np.where(hm, hair_rgba.astype(float), arr.astype(float))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    dr = ImageDraw.Draw(img)

    # Barba y pecas por debajo de los rasgos originales.
    if beard:
        y,x=np.mgrid[0:S,0:S]; dx=x-cx; dy=y-cy
        threshold=.65*R-.36*R*(np.abs(dx)/R)**1.7
        opacity=np.clip((dy-threshold)/(.035*R),0,1)*(dx*dx+dy*dy<(R*.995)**2)
        br=shade_sphere(R, tuple(int(c*.96) for c in hair), spec_str=.12)
        a=np.array(img);a[:,:,:3]=(a[:,:,:3]*(1-opacity[:,:,None])+br[:,:,:3]*opacity[:,:,None]).astype(np.uint8)
        img=Image.fromarray(a);dr=ImageDraw.Draw(img)
        # Discrete short beard hairs follow the lower jaw, avoiding a mask-like edge.
        rng=np.random.default_rng(7)
        for _ in range(850):
            x=int(rng.integers(0,S));y=int(rng.integers(0,S))
            if opacity[y,x]>.95 and ((x-cx)**2+(y-cy+int(.02*R))**2)<(R*.96)**2:
                c=tuple(int(z*.70) for z in a[y,x,:3])+(255,)
                dr.line([(x,y),(x+int(.003*R),y+int(.012*R))],fill=c,width=max(1,int(.003*R)))
    if freckles:
        for sx in [-1,1]:
            for fx,fy in [(.48,.34),(.58,.30),(.65,.38),(.48,.43)]:
                x=cx+int(sx*fx*R);y=cy+int(fy*R);rr=max(2,int(.017*R))
                dr.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(163,94,55,255))

    # --- cara
    ex = int(0.355 * R)
    ey = int(0.10 * R + dy_f)
    erx, ery = int(0.150 * R), int(0.190 * R)
    skin = tuple(skin_rgb) + (255,)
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
def make_torso(w=None, h=None, color=(26,26,28)):
    key = (w, h, tuple(color))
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
    base = np.array(color, float)
    col = np.clip(base[None, None, :] * g[..., None], 0, 255)
    # brillo sutil en el borde superior
    top = np.exp(-yy / (7.0 * SS)) * 34
    col = np.clip(col + top[..., None], 0, 255)
    rgba = np.dstack([col, mask[..., None] * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    _TORSO_CACHE[key] = img
    return img

# ---------------------------------------------------------------- brazos
def draw_arm(dr, p0, p1, p2, r, lighter=(246, 205, 165), outline=(168, 120, 82), skin_rgb=(234,185,141)):
    pts = [p0, p1, p2]
    # contorno
    for i in range(2):
        dr.line([pts[i], pts[i + 1]], fill=outline + (255,), width=int(r * 2 + 7), joint="curve")
    for c in pts:
        dr.ellipse([c[0] - r - 3, c[1] - r - 3, c[0] + r + 3, c[1] + r + 3], fill=outline + (255,))
    # piel
    for i in range(2):
        dr.line([pts[i], pts[i + 1]], fill=tuple(skin_rgb)+(255,), width=int(r * 2), joint="curve")
    for c in pts:
        dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=tuple(skin_rgb)+(255,))
    # luz
    for i in range(2):
        a, b = pts[i], pts[i + 1]
        off = (-int(r * 0.35), -int(r * 0.35))
        dr.line([(a[0] + off[0], a[1] + off[1]), (b[0] + off[0], b[1] + off[1])],
                fill=lighter + (200,), width=max(2, int(r * 0.55)), joint="curve")

