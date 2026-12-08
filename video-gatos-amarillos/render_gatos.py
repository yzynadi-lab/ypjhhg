#!/usr/bin/env python3
"""Gatos amarillos y un hombre, chibi Nijima HD, 10 s.

Adaptado del ejemplo original: conserva su shader de normales, cabeza, pelo,
torso y brazos. Dibuja a 1440x2560 y reduce con LANCZOS a 720x1280.
Los frames se guardan exclusivamente en /tmp; el corte de plano es a 5 s.
"""
import math
import os
import shutil
import argparse
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

W, H, SS, FPS = 720, 1280, 2, 24
W2, H2 = W * SS, H * SS
DUR = 10.0
N = int(FPS * DUR)
OUT = "/tmp/frames_gatos_base"

# ---------------------------------------------------------------- timeline (s)
TL = dict(corte=5.0)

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

# ---------------------------------------------------------------- escena de gatos
_ROOT = Path(__file__).resolve().parent
_BG = {}


def p(v):
    return int(round(v * SS))


def pt(x, y):
    return (p(x), p(y))


def box(x0, y0, x1, y1):
    return [p(x0), p(y0), p(x1), p(y1)]


def build_background(name):
    if name not in _BG:
        im = Image.open(_ROOT / 'fondos' / (name + '.png')).convert('RGB')
        _BG[name] = ImageOps.fit(im, (W2, H2), method=Image.Resampling.LANCZOS).convert('RGBA')
    return _BG[name].copy()


@lru_cache(maxsize=96)
def ellipsoid(w, h, color, spec=22):
    # Esfera de normales de Nijima; reescalada como elipsoide, no como 2D plano.
    r = max(p(max(w, h)) // 2, 2)
    sh = shade_sphere(r, color, spec_pow=26, spec_str=spec/100,
                      amb=.47, diff=.72)
    return Image.fromarray(sh, 'RGBA').resize((p(w), p(h)), Image.Resampling.LANCZOS)


@lru_cache(maxsize=12)
def human_head(radius, eyes):
    return make_head(R=p(radius), eyes=eyes, mouth='neutral', brow='rel')


def paste_center(img, sprite, x, y):
    img.alpha_composite(sprite, (p(x)-sprite.width//2, p(y)-sprite.height//2))


@lru_cache(maxsize=24)
def shadow(width, height):
    margin=24
    im=Image.new('RGBA',(p(width+margin*2),p(height+margin*2)),(0,0,0,0))
    ImageDraw.Draw(im).ellipse(box(margin,margin,margin+width,margin+height),
                               fill=(45,28,15,85))
    return im.filter(ImageFilter.GaussianBlur(p(9)))


def line_round(dr, points, width, color):
    q=[pt(*xy) for xy in points]
    dr.line(q, fill=color, width=max(1,p(width)), joint='curve')
    r=width/2
    for x,y in (points[0],points[-1]):
        dr.ellipse(box(x-r,y-r,x+r,y+r),fill=color)


def capsule_limb(dr, points, width, color, outline, highlight=None):
    line_round(dr, points, width+5, outline)
    line_round(dr, points, width, color)
    if highlight:
        line_round(dr, [(x-width*.15,y-width*.12) for x,y in points],
                   max(1.2,width*.14),highlight)


def draw_cat(img, cx, ground, t, scale=1.0, palette='miel', phase=0.0, tail_dir=1):
    """Gato 3D sentado: sombra en el piso, patas, cola, orejas y cabeza expresiva.

    Devuelve la coronilla para que la mano del hombre permanezca en contacto.
    """
    s=scale
    color=(232,155,62) if palette=='miel' else (243,181,83)
    stripe=(171,94,35,255) if palette=='miel' else (188,122,48,255)
    edge=(158,90,40,255)
    chest=(248,217,159)
    bounce=1.1*math.sin(t*2.0+phase)
    def C(dx,dy): return (cx+dx*s, ground+(dy+bounce)*s)
    dr=ImageDraw.Draw(img)
    paste_center(img,shadow(int(200*s),int(21*s)),cx,ground+6)
    dr=ImageDraw.Draw(img)

    # La cola oscila detrás del cuerpo; la punta nunca queda cortada por el marco.
    swing=8*math.sin(t*2.8+phase)
    # Curva cúbica: la cola no debe atravesar la cara del otro gato.
    a,b,c,d=(C(tail_dir*51,-78), C(tail_dir*107,-35),
             C(tail_dir*151,-59+swing*.4), C(tail_dir*130,-126+swing))
    tail=[]
    for i in range(25):
        u=i/24; v=1-u
        tail.append((v**3*a[0]+3*v*v*u*b[0]+3*v*u*u*c[0]+u**3*d[0],
                     v**3*a[1]+3*v*v*u*b[1]+3*v*u*u*c[1]+u**3*d[1]))
    capsule_limb(dr,tail,20*s,(226,149,58,255),edge,(251,193,97,255))

    # Patitas de atrás y cuerpo con iluminación especular suave.
    for dx in (-42,42):
        x,y=C(dx,-25)
        paste_center(img,ellipsoid(int(54*s),int(47*s),color),x,y)
    bx,by=C(0,-96)
    paste_center(img,ellipsoid(int(160*s),int(164*s),color),bx,by)
    # Pecho suave y rayas anchas laterales.
    x,y=C(-8,-78)
    paste_center(img,ellipsoid(int(74*s),int(96*s),chest,spec=13),x,y)
    dr=ImageDraw.Draw(img)
    for yy,dx in [(-136,48),(-119,56),(-102,61)]:
        a=C(dx-20,yy-4);b=C(dx-10,yy+2);c=C(dx-1,yy+12)
        line_round(dr,[a,b,c],5*s,stripe)

    # Patas delanteras por delante del cuerpo, con dedos suavemente marcados.
    for dx in (-30,27):
        x,y=C(dx,-44)
        paste_center(img,ellipsoid(int(31*s),int(69*s),color),x,y)
        x,y=C(dx,-14)
        paste_center(img,ellipsoid(int(44*s),int(25*s),color,spec=13),x,y)
        dr=ImageDraw.Draw(img)
        for dd in (-5,4):
            a=C(dx+dd,-17);b=C(dx+dd,-10)
            line_round(dr,[a,b],1.3*s,(180,111,52,255))

    # Orejas triangulares detrás de la cabeza: borde oscuro e interior rosado.
    hx,hy=C(-24,-190)
    def H(dx,dy): return (hx+dx*s,hy+dy*s)
    dr=ImageDraw.Draw(img)
    for ex in (-42,42):
        outer=[H(ex-22,-36),H(ex-17,-95),H(ex+1,-88),H(ex+26,-42)] if ex<0 else \
              [H(ex-26,-42),H(ex-1,-88),H(ex+17,-95),H(ex+22,-36)]
        inner=[H(ex-12,-47),H(ex-10,-80),H(ex+1,-77),H(ex+13,-47)] if ex<0 else \
              [H(ex-13,-47),H(ex-1,-77),H(ex+10,-80),H(ex+12,-47)]
        dr.polygon([pt(*v) for v in outer],fill=edge)
        dr.polygon([pt(*v) for v in inner],fill=(240,162,133,255))
    paste_center(img,ellipsoid(int(143*s),int(131*s),color),hx,hy)
    dr=ImageDraw.Draw(img)
    # Tres rayas en la frente y dos en cada mejilla.
    for dx in (-19,0,19):
        line_round(dr,[H(dx-3,-52),H(dx,-42),H(dx+1,-35)],4.2*s,stripe)
    for sx in (-1,1):
        for n in range(2):
            line_round(dr,[H(sx*51,-7+n*12),H(sx*41,-3+n*12)],3.4*s,stripe)

    blink=((t+phase)%4.25)<.15
    for ex in (-25,25):
        if blink:
            line_round(dr,[H(ex-10,-3),H(ex,-1),H(ex+10,-4)],3.8*s,(63,39,26,255))
        else:
            x,y=H(ex,-6)
            dr.ellipse(box(x-11*s,y-15*s,x+11*s,y+15*s),fill=(66,41,25,255))
            dr.ellipse(box(x-7*s,y-12*s,x+7*s,y+12*s),fill=(31,26,20,255))
            dr.ellipse(box(x-5*s,y-10*s,x-1*s,y-5*s),fill=(255,249,229,255))
            dr.ellipse(box(x+2*s,y+4*s,x+4*s,y+6*s),fill=(220,191,130,255))
    # Hocico crema, nariz rosa, boca y bigotes finos.
    for dx in (-12,12):
        x,y=H(dx,23)
        paste_center(img,ellipsoid(int(31*s),int(23*s),(250,227,182),spec=10),x,y)
    dr=ImageDraw.Draw(img)
    dr.polygon([pt(*H(-7,14)),pt(*H(7,14)),pt(*H(0,22))],fill=(161,86,74,255))
    line_round(dr,[H(0,22),H(0,27)],1.6*s,(117,71,52,255))
    for sx in (-1,1):
        line_round(dr,[H(0,27),H(sx*7,31),H(sx*13,27)],1.6*s,(117,71,52,255))
        for k in range(3):
            line_round(dr,[H(sx*29,17+k*6),H(sx*(57+k*2),12+k*10)],1.1*s,
                       (255,236,199,255))
    return {'head': (hx,hy), 'stroke': H(0,-59)}


def draw_person(img, hx, ground, t, target):
    """Rig del ejemplo Nijima: la mano se desliza sobre la cabeza del gato."""
    hy=ground-278 + 1.2*math.sin(t*1.7)
    tx,ty=hx,hy+135
    paste_center(img,shadow(146,19),hx,ground+5)
    dr=ImageDraw.Draw(img)
    # Piernas y zapatos unidos al mismo piso que las patas.
    for sx in (-1,1):
        hip=(hx+sx*24,ty+57); knee=(hx+sx*26,ground-40); foot=(hx+sx*27,ground-11)
        capsule_limb(dr,[hip,knee,foot],26,(69,83,94,255),(43,53,60,255),(103,115,122,255))
        dr.rounded_rectangle(box(foot[0]-20,ground-13,foot[0]+21,ground+3),
                             radius=p(7),fill=(44,36,31,255))
    # Brazo de atrás y torso negro degradado del render original.
    draw_arm(dr,pt(tx-55,ty-42),pt(tx-76,ty+5),pt(tx-65,ty+40),p(10))
    torso=make_torso(w=p(142),h=p(150))
    img.alpha_composite(torso,(p(tx)-torso.width//2,p(ty)-torso.height//2))
    dr=ImageDraw.Draw(img)
    dr.rounded_rectangle(box(hx-16,hy+55,hx+16,hy+92),radius=p(9),fill=(223,169,128,255))
    # La cabeza se dibuja antes del brazo delantero; la mano sí queda sobre el gato.
    eyes='closed' if ((t+.9)%5.3)<.12 else 'open'
    paste_center(img,human_head(72,eyes),hx,hy)
    dr=ImageDraw.Draw(img)
    x,y=target['stroke']
    slide=math.sin(t*2.2)*14
    hand=(x+slide,y-1)
    shoulder=(tx+58,ty-45)
    # Codo flexionado, para que se vea una caricia en lugar de una barra rígida.
    elbow=(shoulder[0]+27, shoulder[1]+18)
    draw_arm(dr,pt(*shoulder),pt(*elbow),pt(*hand),p(10))
    # Dedos marcan la acción de acariciar, no un cepillo.
    for k in range(3):
        qx=hand[0]-6+k*5
        line_round(dr,[(qx,hand[1]+6),(qx+2,hand[1]+10)],1.0,(178,128,96,255))


def build_frame(i):
    t=i/FPS
    if i < int(TL['corte']*FPS):
        img=build_background('sala')
        first=draw_cat(img,426,905,t,scale=1.0,palette='miel',phase=0,tail_dir=-1)
        # El segundo gato tapa la cola trasera, nunca su cara.
        draw_cat(img,585,905,t,scale=.69,palette='dorado',phase=1.6)
        draw_person(img,220,905,t,first)
    else:
        img=build_background('tarde')
        second=draw_cat(img,414,905,t,scale=1.0,palette='dorado',phase=.4,tail_dir=-1)
        draw_cat(img,579,905,t,scale=.70,palette='miel',phase=1.1)
        draw_person(img,210,905,t,second)
    return img.convert('RGB').resize((W,H),Image.Resampling.LANCZOS)


def _render_one(job):
    i,out=job
    im=build_frame(i)
    im.save(os.path.join(out,'frame_%04d.png'%i),compress_level=2)
    return i


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',default=OUT)
    ap.add_argument('--times',help='Instantes para inspección, separados por comas')
    ap.add_argument('--workers',type=int,default=2)
    args=ap.parse_args()
    if not os.path.realpath(args.out).startswith('/tmp/'):
        raise ValueError('Por seguridad los frames deben guardarse dentro de /tmp')
    if args.times:
        os.makedirs(args.out,exist_ok=True)
        indices=[min(N-1,max(0,round(float(x)*FPS))) for x in args.times.split(',')]
        for i in indices:
            _render_one((i,args.out))
            print('frame',i,'=',round(i/FPS,3),'s',flush=True)
        return
    shutil.rmtree(args.out,ignore_errors=True)
    os.makedirs(args.out,exist_ok=True)
    jobs=((i,args.out) for i in range(N))
    if args.workers <= 1:
        iterator=map(_render_one,jobs)
        for n,_ in enumerate(iterator,1):
            if n%48==0: print('frame',n,'/',N,flush=True)
    else:
        from multiprocessing import Pool
        with Pool(processes=args.workers) as pool:
            for n,_ in enumerate(pool.imap_unordered(_render_one,jobs,chunksize=4),1):
                if n%48==0: print('frame',n,'/',N,flush=True)
    print('OK',N,'frames ->',args.out,flush=True)


if __name__=='__main__':
    main()
