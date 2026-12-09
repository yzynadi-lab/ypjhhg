#!/usr/bin/env python3
"""La máscara: una lectura de Octavio Paz. 70 s, 720x1280, 24fps, SS2.
Core copiado de render_ejemplo_nube_sol.py: cabeza por normales, torso y brazos.
Escenas nuevas: espejo, biblioteca, máscara, escudo, teléfono, pared y escucha.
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

# Adaptación de escena: se preserva el core Nijima copiado del ejemplo.
from functools import lru_cache
from pathlib import Path
from PIL import ImageFont,ImageFilter,ImageOps
import json
DUR=70.0;N=1680;OUT='/tmp/frames_paz'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROOT=Path(__file__).resolve().parent
TIMINGS=json.loads((ROOT/'timings.json').read_text())
LABELS=['LA MÁSCARA','UNA LECTURA DE PAZ','PROTEGER LA INTIMIDAD','EL IDEAL DE HOMBRÍA','GUARDAR DISTANCIA','«ESTOY BIEN»','LA SONRISA Y EL DOLOR','NO ES UNA REGLA','DEL ESCUDO A LA PARED','DEJAR DE ESCUCHARNOS','¿PROTEGE O ENCIERRA?','ALGUIEN DE CONFIANZA']

def P(x,y):return int(x*SS),int(y*SS)
def B(x0,y0,x1,y1):return tuple(int(v*SS) for v in (x0,y0,x1,y1))
@lru_cache(maxsize=32)
def font(n):return ImageFont.truetype(FONT,n*SS)
def text(im,s,x,y,n=24,color=(244,237,220),anchor='mm'):
    ImageDraw.Draw(im).text(P(x,y),s,font=font(n),fill=color,anchor=anchor)
@lru_cache(maxsize=80)
def oval(w,h,c):
    r=int(max(w,h)*SS/2)
    a=shade_sphere(r,c,spec_str=.22,amb=.48,diff=.67)
    return Image.fromarray(a).resize((int(w*SS),int(h*SS)),Image.Resampling.LANCZOS)
def put(im,s,x,y):im.alpha_composite(s,(int(x*SS-s.width/2),int(y*SS-s.height/2)))
def ell(im,x,y,w,h,c):put(im,oval(w,h,c),x,y)
@lru_cache(maxsize=16)
def head(eyes,mouth,brow):
    raw=make_head(eyes=eyes,mouth=mouth,brow=brow)
    pad=Image.new('RGBA',(raw.width+24,raw.height+58));pad.alpha_composite(raw,(12,58));d=ImageDraw.Draw(pad);cx=pad.width//2
    d.polygon([(cx+3,70),(cx+44,10),(cx+56,75)],fill=(98,62,38))
    return pad
@lru_cache(maxsize=4)
def body(color):
    im=make_torso(w=178*SS,h=166*SS).copy()
    if color=='blue':
        a=np.array(im);a[:,:,:3]=np.clip(a[:,:,:3].astype(float)*np.array([1.5,2.7,3.7]),0,255);im=Image.fromarray(a)
    return im
@lru_cache(maxsize=4)
def mask_sprite(smile=True):
    im=Image.new('RGBA',(230*SS,285*SS));put(im,oval(190,238,(234,224,193)),115,128)
    d=ImageDraw.Draw(im)
    for x in [77,153]:
        d.ellipse(B(x-18,94,x+18,118),fill=(57,73,82))
        d.arc(B(x-22,80,x+22,110),200,330,fill=(111,102,83),width=5*SS)
    ell(im,115,142,15,30,(246,232,197))
    d.arc(B(70,157,161,204),0,180 if smile else 0,fill=(99,74,61),width=5*SS)
    d.line([P(185,200),P(196,281)],fill=(169,129,77),width=7*SS)
    return im

def mask(im,x,y,scale=.75,angle=0):
    m=mask_sprite().rotate(angle,Image.Resampling.BICUBIC,expand=True)
    m=m.resize((int(m.width*scale),int(m.height*scale)),Image.Resampling.LANCZOS);put(im,m,x,y)

def shadow(im,x,y,width=180):
    sp=Image.new('RGBA',(int(width*SS+100),90*SS));d=ImageDraw.Draw(sp);d.ellipse((50,28*SS,50+width*SS,47*SS),fill=(20,27,38,100));sp=sp.filter(ImageFilter.GaussianBlur(12*SS));put(im,sp,x,y)

def person(im,t,x=360,floor=954,scale=1,emotion='sad',gesture=0,color='black',tilt=0):
    """Cabeza y torso originales. Pies fijos, respiración, parpadeo y gesto por brazo."""
    lay=Image.new('RGBA',(360*SS,495*SS));d=ImageDraw.Draw(lay)
    idle=math.sin(t*2.1)*2.1
    for sx in [-1,1]:
        ell(lay,180+sx*40,411,42,66,(35,41,49));ell(lay,180+sx*43,443,68,25,(41,39,36))
    for sx in [-1,1]:
        g=gesture if sx==1 else max(0,gesture*.25)
        draw_arm(d,P(180+sx*80,265+idle),P(180+sx*(103+g*5),321-45*g+idle),P(180+sx*(88+g*14),383-140*g+idle),12*SS)
    put(lay,body(color),180,316+idle)
    ell(lay,180,242+idle,42,65,(234,185,141))
    blink=((t+.7)%3.8)<.14
    eyes='closed' if blink else 'open'
    mouth='sad' if emotion=='sad' else ('o' if emotion=='talk' and math.sin(t*14)>.1 else ('flat' if emotion=='neutral' else 'neutral'))
    brow='sad' if emotion=='sad' else ('up' if emotion=='talk' else 'rel')
    h=head(eyes,mouth,brow).rotate(tilt+math.sin(t*1.5)*1.4,Image.Resampling.BICUBIC,expand=True)
    put(lay,h,180,144+idle-14)
    if scale!=1:lay=lay.resize((int(lay.width*scale),int(lay.height*scale)),Image.Resampling.LANCZOS)
    im.alpha_composite(lay,(int((x-180*scale)*SS),int((floor-455*scale)*SS)))

def bubble(im,lines,x,y,width=290):
    d=ImageDraw.Draw(im);h=54+38*(len(lines)-1)
    d.rounded_rectangle(B(x-width/2,y-h/2,x+width/2,y+h/2),radius=20*SS,fill=(246,238,218),outline=(200,188,155),width=2*SS)
    d.polygon([P(x-20,y+h/2-1),P(x-12,y+h/2+22),P(x+15,y+h/2-1)],fill=(246,238,218))
    for k,line in enumerate(lines):text(im,line,x,y+(k-(len(lines)-1)/2)*38,27,(44,58,68))

@lru_cache(maxsize=12)
def background(s):
    pairs=[((45,77,100),(91,133,158)),((67,106,130),(112,151,165)),((64,109,135),(109,154,174)),((47,77,101),(72,111,137)),((69,104,126),(101,140,151)),((79,119,147),(135,172,185)),((69,102,130),(117,143,164)),((81,129,145),(149,182,182)),((48,88,114),(89,128,147)),((51,86,112),(105,139,154)),((60,100,124),(121,157,167)),((89,132,141),(168,188,177))]
    top,bot=map(np.array,pairs[s]);a=np.empty((H2,W2,3),np.uint8)
    for y in range(H2):a[y,:]=top+(bot-top)*(y/H2)
    im=Image.fromarray(a).convert('RGBA');d=ImageDraw.Draw(im)
    # Espacio de fotografías arriba; ambiente limpio bajo y=300.
    d.rectangle(B(0,943,720,1280),fill=(183,161,130) if s!=3 else (129,130,131))
    d.rectangle(B(0,932,720,945),fill=(222,210,185))
    for x in range(-320,1000,150):d.line([P(x,946),P(x-160,1280)],fill=(154,138,119),width=2*SS)
    # iluminación difusa y ventana esmerilada
    if s in [1,2,4,5,7,9,11]:
        x=490 if s not in [4,11] else 55
        d.rounded_rectangle(B(x,355,x+145,590),radius=24*SS,fill=(151,193,201),outline=(205,219,211),width=9*SS)
        d.line([P(x+72,359),P(x+72,585)],fill=(205,219,211),width=7*SS)
        d.line([P(x,470),P(x+145,470)],fill=(205,219,211),width=7*SS)
    # zócalos y mesa / estantes varían por plano
    if s==1:
        for y in [420,560]:
            d.rounded_rectangle(B(55,y,350,y+17),radius=4*SS,fill=(164,135,105))
            for j in range(7):
                c=[(145,83,92),(211,174,101),(83,139,147),(193,188,159)][j%4]
                d.rounded_rectangle(B(68+j*38,y-82-(j%3)*10,96+j*38,y),radius=3*SS,fill=c)
    if s==3:
        d.rounded_rectangle(B(65,355,297,910),radius=12*SS,fill=(106,122,133),outline=(163,177,183),width=9*SS)
        d.ellipse(B(257,638,275,656),fill=(210,176,108))
    if s==5:
        d.rounded_rectangle(B(40,700,210,910),radius=35*SS,fill=(116,84,132))
    return im

def book(im,x,y,angle=0):
    sp=Image.new('RGBA',(330*SS,390*SS));d=ImageDraw.Draw(sp)
    d.rounded_rectangle(B(18,15,310,370),radius=13*SS,fill=(224,207,166),outline=(89,72,63),width=5*SS)
    d.rounded_rectangle(B(18,15,298,359),radius=10*SS,fill=(36,61,78))
    d.line([P(44,22),P(44,352)],fill=(113,143,152),width=3*SS)
    text(sp,'OCTAVIO PAZ',172,65,24,(224,191,124))
    for k,line in enumerate(['EL LABERINTO','DE LA','SOLEDAD']):text(sp,line,172,132+k*38,25)
    # laberinto ornamental, no imitación de una portada publicada
    for k in range(3):d.rectangle(B(90+k*21,255+k*13,249-k*21,332-k*13),outline=(193,160,96),width=3*SS)
    sp=sp.rotate(angle,Image.Resampling.BICUBIC,expand=True);put(im,sp,x,y)

def shield(im,x,y,scale=1):
    sp=Image.new('RGBA',(250*SS,300*SS));d=ImageDraw.Draw(sp)
    pts=[P(125,6),P(236,48),P(220,204),P(125,286),P(30,204),P(14,48)]
    d.polygon(pts,fill=(131,164,178));d.line(pts+[pts[0]],fill=(203,217,212),width=7*SS,joint='curve')
    d.polygon([P(125,23),P(220,60),P(205,197),P(125,264)],fill=(86,123,144))
    ell(sp,125,128,83,102,(231,207,154));d=ImageDraw.Draw(sp);d.arc(B(101,125,151,152),0,180,fill=(89,87,72),width=3*SS)
    sp=sp.resize((int(sp.width*scale),int(sp.height*scale)),Image.Resampling.LANCZOS);put(im,sp,x,y)

def phone(im,t,x=360,y=517):
    d=ImageDraw.Draw(im);d.rounded_rectangle(B(x-118,y-182,x+118,y+182),radius=30*SS,fill=(28,40,54),outline=(168,188,194),width=5*SS)
    d.rounded_rectangle(B(x-105,y-161,x+105,y+157),radius=18*SS,fill=(211,228,224))
    text(im,'MENSAJES',x,y-133,18,(52,76,88))
    d.rounded_rectangle(B(x-93,y-94,x+83,y-16),radius=14*SS,fill=(250,245,225))
    text(im,'¿CÓMO',x-7,y-70,22,(41,65,77));text(im,'ESTÁS?',x-7,y-41,22,(41,65,77))
    if t>34.73:
        d.rounded_rectangle(B(x-63,y+22,x+93,y+100),radius=14*SS,fill=(133,184,172))
        text(im,'ESTOY',x+15,y+45,22,(35,69,70));text(im,'BIEN',x+15,y+75,24,(35,69,70))

def barrier(im,t,open_=0):
    lay=Image.new('RGBA',im.size);d=ImageDraw.Draw(lay)
    x=360+open_*290
    d.rounded_rectangle(B(x-52,450,x+52,923),radius=16*SS,fill=(159,190,202,115),outline=(220,230,223,190),width=4*SS)
    for y in range(475,916,70):d.line([P(x-49,y),P(x+49,y)],fill=(203,223,223,160),width=2*SS)
    im.alpha_composite(lay)

def build_frame(i):
    t=i/FPS;s=min(int(t//6),11);u=t-s*6
    im=background(s).copy()
    text(im,f'{s+1:02d} / {LABELS[s]}',36,292,23,(232,225,204),'lm')
    if s==0:
        # Espejo con expresión triste, máscara sonriente sostenida ante el rostro.
        d=ImageDraw.Draw(im);d.rounded_rectangle(B(43,384,319,875),radius=100*SS,fill=(108,157,175),outline=(212,184,137),width=12*SS)
        person(im,t,180,858,.67,'sad',.1,tilt=-4)
        d=ImageDraw.Draw(im);d.line([P(76,442),P(125,406)],fill=(207,228,225),width=4*SS)
        shadow(im,480,956,200);person(im,t,480,952,1,'sad',.92)
        m=seg(t,1.85,1.4);mask(im,480+115*m,647+75*m,.94,-10*m)
        if t<4:text(im,'GANCHO INTERPRETATIVO · NO ES CITA LITERAL',360,348,17,(236,205,156))
    elif s==1:
        shadow(im,483,955,180);person(im,t,483,950,.93,'neutral',.5+.12*math.sin(t),tilt=-2)
        book(im,220,714,math.sin(t)*2)
        text(im,'MÁSCARAS MEXICANAS',360,351,25,(235,205,151))
    elif s==2:
        shadow(im,280,957,205);person(im,t,280,953,1,'sad',.7)
        mask(im,491,549+5*math.sin(t*1.7),.95,-8)
        shield(im,492,812,.70)
        text(im,'LA INTIMIDAD',360,360,30,(232,207,154))
    elif s==3:
        shadow(im,483,955,190);person(im,t,483,952,.98,'sad',.5,tilt=-6)
        bubble(im,['NO RAJARSE'],440,389,279)
        if u>2.4:shield(im,471,804,.65+.06*math.sin(u))
        text(im,'IDEAL DESCRITO POR PAZ, NO RECOMENDACIÓN',360,1180,17,(62,71,77))
    elif s==4:
        shadow(im,185,954,156);person(im,t,185,951,.83,'sad',.1)
        shadow(im,550,954,150);person(im,t+.7,550,951,.80,'neutral',.45,'blue')
        barrier(im,t)
        bubble(im,['GUARDAR','DISTANCIA'],360,401,270)
    elif s==5:
        shadow(im,218,954,200);person(im,t,218,951,1,'happy' if t<35.6 else 'sad',.65+.2*math.sin(u*2))
        phone(im,t,528,570)
        if 32.65<t<33.9:bubble(im,['JA, JA'],223,442,220)
        if t>35.6:mask(im,400,831,.52,-15)
    elif s==6:
        shadow(im,365,956,220);person(im,t,365,953,1.12,'happy' if t<39.2 else 'sad',.3,tilt=-2)
        mask(im,574,663+8*math.sin(u*1.7),.64,-12)
        bubble(im,['A VECES,','ES ALEGRÍA'] if t<39.2 else ['OTRAS,','ES UN ESCUDO'],225,403,300)
    elif s==7:
        for j,(x,mood) in enumerate([(145,'happy'),(360,'neutral'),(575,'sad')]):
            shadow(im,x,954,126);person(im,t+j,x,950,.70,mood,.2+max(0,math.sin(t+j))*.2,'blue' if j==1 else 'black')
        bubble(im,['NO TODA SONRISA','OCULTA TRISTEZA'],360,416,550)
        text(im,'NO ES EXCLUSIVO DE MÉXICO',360,545,25,(240,219,174))
    elif s==8:
        shadow(im,186,956,170);person(im,t,186,952,.87,'sad',.4)
        shadow(im,546,956,170);person(im,t+.5,546,952,.84,'neutral',.5,'blue')
        barrier(im,t)
        shield(im,184,834,.65*(1-.3*seg(u,0,3)))
        text(im,'UN ESCUDO TAMBIÉN PUEDE SER UNA PARED',360,379,23,(239,215,162))
    elif s==9:
        d=ImageDraw.Draw(im);d.rounded_rectangle(B(420,385,658,868),radius=90*SS,fill=(111,158,173),outline=(210,181,138),width=10*SS)
        person(im,t,537,850,.61,'sad',.1)
        shadow(im,230,957,200);person(im,t,230,952,1,'sad',.83,tilt=4)
        mask(im,410,853,.61,-25)
        text(im,'¿QUÉ SIENTO?',240,414,29,(239,218,172))
    elif s==10:
        shadow(im,360,956,210);person(im,t,360,953,1.07,'sad',.65)
        mask(im,548,699,.68,-12)
        # Barrotes simbólicos a los lados: no cruzan el rostro.
        d=ImageDraw.Draw(im);spread=seg(u,3.1,2.8)*75
        for x in [105-spread,168-spread,575+spread,637+spread]:d.rounded_rectangle(B(x,461,x+14,932),radius=7*SS,fill=(135,166,178))
        bubble(im,['¿PROTEGE','O ENCIERRA?'],360,391,380)
    else:
        # El otro escucha. No se fuerza una sonrisa ni se ofrece una cura instantánea.
        shadow(im,240,956,180);person(im,t,240,951,.95,'sad' if t<68.25 else 'neutral',.42)
        shadow(im,520,956,170);person(im,t+.5,520,951,.89,'neutral',.68,'blue',tilt=4)
        mask(im,83,878,.42,-18)
        bubble(im,['TE ESCUCHO'],505,425,280)
        text(im,'BAJAR LA GUARDIA, SIN PERDERTE',360,1181,20,(58,76,77))
    # Espacio de subtítulos a y=1000 y pies por encima.
    text(im,'OCTAVIO PAZ  /  EL LABERINTO DE LA SOLEDAD',360,1224,17,(48,65,75))
    d=ImageDraw.Draw(im);d.rounded_rectangle(B(40,1255,680,1261),radius=3*SS,fill=(128,135,134));d.rounded_rectangle(B(40,1255,40+640*(t/70),1261),radius=3*SS,fill=(228,196,136))
    return im.convert('RGB').resize((W,H),Image.Resampling.LANCZOS)

def save_frame(i):
    im=build_frame(i);im.save(Path(OUT)/f'frame_{i:04d}.png');return i

def main():
    import argparse
    from concurrent.futures import ProcessPoolExecutor
    ap=argparse.ArgumentParser();ap.add_argument('--keyframes',action='store_true');ap.add_argument('--workers',type=int,default=2);args=ap.parse_args();Path(OUT).mkdir(parents=True,exist_ok=True)
    ids=[48,192,336,480,624,792,912,1056,1200,1344,1488,1644] if args.keyframes else range(N)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for k,_ in enumerate(ex.map(save_frame,ids)):
            if k%120==0:print('frames',k,'/',len(ids),flush=True)
if __name__=='__main__':main()
