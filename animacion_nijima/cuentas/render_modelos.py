#!/usr/bin/env python3
"""Siete fichas JPG con el core Nijima existente, sin generadores externos.
Render 2160x2880 -> JPG 1080x1440 LANCZOS. No modifica proyectos anteriores.
"""
import json, math
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import nijima_core as core

SS=3; core.SS=SS
ROOT=Path(__file__).resolve().parent
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
REG='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
PROFILES=json.loads((ROOT/'perfiles.json').read_text())

def P(x,y):return (int(x*SS),int(y*SS))
def B(*v):return tuple(int(x*SS) for x in v)
def rgb(c,k=1):return tuple(max(0,min(255,round(x*k))) for x in c)
@lru_cache(maxsize=200)
def oval(w,h,c):
    r=math.ceil(max(w,h)*SS/2)
    return Image.fromarray(core.shade_sphere(r,c,spec_str=.19,amb=.48,diff=.67)).resize(P(w,h),Image.Resampling.LANCZOS)
def put(im,s,x,y):im.alpha_composite(s,(int(x*SS-s.width/2),int(y*SS-s.height/2)))
def ell(im,x,y,w,h,c):put(im,oval(w,h,tuple(c)),x,y)
def line(im,points,c,width=2):ImageDraw.Draw(im).line([P(*p) for p in points],fill=tuple(c),width=max(1,int(width*SS)),joint='curve')
def text(im,s,x,y,n=20,c=(39,55,65),bold=False,anchor='mm'):
    ImageDraw.Draw(im).text(P(x,y),s,font=ImageFont.truetype(BOLD if bold else REG,n*SS),fill=c,anchor=anchor)

def sleeves(im,a,b,c,color,r=15):
    d=ImageDraw.Draw(im)
    for p,q in [(a,b),(b,c)]:
        d.line([P(*p),P(*q)],fill=rgb(color,.64),width=int((2*r+2)*SS))
    for x,y in [a,b,c]:d.ellipse(B(x-r-1,y-r-1,x+r+1,y+r+1),fill=rgb(color,.64))
    for p,q in [(a,b),(b,c)]:d.line([P(*p),P(*q)],fill=rgb(color,.9),width=int(2*r*SS))
    for x,y in [a,b,c]:d.ellipse(B(x-r,y-r,x+r,y+r),fill=rgb(color,.9))
    line(im,[(a[0]-4,a[1]),(b[0]-4,b[1]),(c[0]-4,c[1])],rgb(color,1.12),4)

def head(im,p,*,ojos="open",boca="neutral",cejas="rel"):
    # Hair silhouettes behind the sphere use the same normals-based lighting.
    hc=p['hair']; cx=180;cy=155
    if p['style']=='long':
        ell(im,102,174,65,215,hc);ell(im,258,174,65,215,hc)
    if p['style']=='bun':
        ell(im,218,42,87,76,hc)
        line(im,[(192,62),(217,69),(237,61)],(194,146,61),5)
    h=core.make_head(eyes=ojos,mouth=boca,brow=cejas,R=108*SS,hair=hc,skin_rgb=p['skin'],style=p['style'],beard=p.get('beard',False),freckles=p.get('freckles',False))
    put(im,h,cx,cy)
    style=p['style']
    if style=='classic':
        # Retain the recognizable raised front tuft of the current character.
        d=ImageDraw.Draw(im)
        d.polygon([P(181,51),P(205,16),P(209,60)],fill=rgb(hc,.78))
        line(im,[(189,47),(201,28),(201,49)],rgb(hc,1.15),2)
    elif style=='curly':
        for j,(x,y,w) in enumerate([(91,100,44),(103,75,48),(126,57,50),(155,48,48),(185,48,48),(215,56,50),(241,73,47),(260,100,43),(113,111,45),(144,102,47),(177,106,46),(211,108,48),(240,119,39)]):
            ell(im,x,y,w,w*.95,rgb(hc,1+.035*(j%3)))
    elif style=='wavy':
        for x,y,w,hh,rot in [(103,102,49,76,-18),(128,69,63,73,-30),(168,61,78,65,-20),(212,72,76,65,20),(249,99,46,79,18)]:
            tuft=oval(w,hh,tuple(hc)).rotate(rot,Image.Resampling.BICUBIC,expand=True);put(im,tuft,x,y)
    elif style=='quiff':
        for x,y,w,hh,rot in [(130,60,88,77,-30),(170,40,72,82,-28),(208,45,67,73,-22),(241,69,42,64,-19)]:
            tuft=oval(w,hh,tuple(hc)).rotate(rot,Image.Resampling.BICUBIC,expand=True);put(im,tuft,x,y)
    elif style in ('long','bun'):
        # Swept side fringe, kept above the eye line.
        for x,y,w,hh,rot in [(143,90,125,65,24),(218,74,78,62,-32)]:
            tuft=oval(w,hh,tuple(hc)).rotate(rot,Image.Resampling.BICUBIC,expand=True);put(im,tuft,x,y)
    elif style=='silver':
        for x,y,w,hh,rot in [(132,81,87,56,20),(174,65,100,50,12),(221,79,69,51,-25)]:
            tuft=oval(w,hh,tuple(hc)).rotate(rot,Image.Resampling.BICUBIC,expand=True);put(im,tuft,x,y)
        # Subtle temple strands, not new skin-colored lids.
        line(im,[(92,127),(98,147)],rgb(hc,1.2),3)
        line(im,[(264,126),(258,147)],rgb(hc,1.2),3)
    if p.get('glasses'):
        d=ImageDraw.Draw(im)
        for x in [142,218]:
            d.ellipse(B(x-30,132,x+30,197),outline=(38,40,45),width=4*SS)
            d.arc(B(x-25,138,x+25,191),205,245,fill=(224,230,226),width=2*SS)
        line(im,[(172,162),(180,158),(188,162)],(38,40,45),4)
        line(im,[(112,158),(84,149)],(38,40,45),4);line(im,[(248,158),(276,149)],(38,40,45),4)
    if p.get('earrings'):
        for x in [90,270]:
            d=ImageDraw.Draw(im);d.ellipse(B(x-6,190,x+6,207),outline=(233,189,88),width=3*SS)

def character(p,*,ojos="open",boca="neutral",cejas="rel"):
    im=Image.new('RGBA',P(360,500));shirt=p['shirt'];skin=p['skin'];kind=p['outfit']
    # Back hair first, before clothing; neck and head rendered later.
    if p['style']=='long':
        ell(im,103,201,68,191,p['hair']);ell(im,257,201,68,191,p['hair'])
    for sx in [-1,1]:
        ell(im,180+sx*40,421,43,72,p['pants'])
        ell(im,180+sx*43,458,68,27,p['shoes'])
        if kind in ('hoodie','jacket','denim'):
            line(im,[(180+sx*43-26,465),(180+sx*43+26,465)],(231,227,217),4)
    for sx in [-1,1]:
        a=(180+sx*80,275);b=(180+sx*103,329);c=(180+sx*88,388)
        # Existing Nijima capsule drawing, recolored with skin-specific values.
        core.draw_arm(ImageDraw.Draw(im),P(*a),P(*b),P(*c),12*SS,lighter=rgb(skin,1.12),outline=rgb(skin,.74),skin_rgb=skin)
        # Add consistent skin normals on hands; no new rig assumptions.
        ell(im,c[0],c[1],25,32,skin)
        if kind=='tee':end=(180+sx*95,303)
        elif kind=='shirt':end=(180+sx*101,339)
        else:end=(180+sx*90,375)
        sleeves(im,a,(180+sx*100,min(326,end[1]-8)),end,shirt,17)
        if kind=='shirt':
            line(im,[(end[0]-13,end[1]),(end[0]+13,end[1])],rgb(shirt,1.35),8)
        elif kind in ('sweater','hoodie'):
            line(im,[(end[0]-11,end[1]),(end[0]+11,end[1])],rgb(shirt,.72),6)
    put(im,core.make_torso(w=178*SS,h=166*SS,color=tuple(shirt)),180,325)
    ell(im,180,247,42,55,skin)
    d=ImageDraw.Draw(im)
    # Garment construction changes as well as colors.
    if kind in ('jacket','denim'):
        d.polygon([P(151,254),P(209,254),P(210,403),P(150,403)],fill=(235,226,207))
        d.polygon([P(150,251),P(165,284),P(149,312),P(130,270)],fill=rgb(shirt,1.23))
        d.polygon([P(210,251),P(195,284),P(211,312),P(230,270)],fill=rgb(shirt,1.12))
        for sx in [-1,1]:
            x=180+sx*56
            d.rounded_rectangle(B(x-17,307,x+17,341),radius=3*SS,outline=rgb(shirt,1.5),width=2*SS)
            line(im,[(x-17,314),(x+17,314)],rgb(shirt,.65),2)
        line(im,[(148,303),(148,400)],rgb(shirt,1.45),2)
        line(im,[(212,303),(212,400)],rgb(shirt,1.45),2)
    elif kind=='hoodie':
        d.arc(B(137,240,223,292),0,180,fill=rgb(shirt,.64),width=13*SS)
        for x in [159,201]:
            line(im,[(x,278),(x,315)],(240,219,173),3)
            ell(im,x,316,5,9,(236,215,169))
        d.rounded_rectangle(B(130,346,230,386),radius=11*SS,outline=rgb(shirt,.66),width=2*SS)
        line(im,[(130,346),(141,364)],rgb(shirt,.66),2);line(im,[(230,346),(219,364)],rgb(shirt,.66),2)
    elif kind=='shirt':
        d.polygon([P(153,251),P(180,274),P(164,294),P(143,263)],fill=rgb(shirt,1.32))
        d.polygon([P(207,251),P(180,274),P(196,294),P(217,263)],fill=rgb(shirt,1.16))
        line(im,[(180,276),(180,401)],rgb(shirt,.65),2)
        for y in [300,327,354,381]:ell(im,185,y,4,4,(224,218,197))
        d.rectangle(B(212,306,244,337),outline=rgb(shirt,1.3),width=2*SS)
    else:
        d.arc(B(151,239,209,283),0,180,fill=rgb(shirt,.64),width=5*SS)
        if kind=='sweater':
            for x in range(130,235,8):line(im,[(x,393),(x,404)],rgb(shirt,1.28),1)
            for x in range(114,250,12):line(im,[(x,291),(x,383)],rgb(shirt,1.07),1)
    head(im,p,ojos=ojos,boca=boca,cejas=cejas)
    return im

def card(p):
    # Neutral studio: equal pose, scale and light across all seven designs.
    w,h=720*SS,960*SS
    yy,xx=np.mgrid[0:h,0:w];rr=np.sqrt(((xx-w*.48)/w)**2+((yy-h*.42)/h)**2)
    base=np.array([240,237,229]);a=np.clip(base[None,None,:]-rr[:,:,None]*np.array([16,13,9]),0,255).astype('uint8')
    im=Image.fromarray(a).convert('RGBA');d=ImageDraw.Draw(im);ac=tuple(p['accent'])
    d.rounded_rectangle(B(38,35,682,925),radius=22*SS,outline=(204,204,194),width=SS)
    text(im,'NIJIMA  /  IDENTIDADES',65,66,12,(87,99,102),True,'lm')
    d.rounded_rectangle(B(551,52,654,79),radius=12*SS,fill=ac)
    text(im,f"CUENTA {p['id']:02d}",602,65,11,(255,255,249),True)
    text(im,p['name'],360,121,33,(36,50,60),True)
    text(im,'MISMO ESTILO. OTRA IDENTIDAD.',360,162,11,(105,112,110),True)
    # Large, low contrast disc and grounded studio shadows.
    wash=tuple(round(.12*c+.88*bg) for c,bg in zip(ac,[238,235,225]))
    d.ellipse(B(106,264,614,772),fill=wash)
    shadow=Image.new('RGBA',im.size);sd=ImageDraw.Draw(shadow)
    sd.ellipse(B(204,770,520,804),fill=(46,55,55,55));shadow=shadow.filter(ImageFilter.GaussianBlur(12*SS));im.alpha_composite(shadow)
    ch=character(p);scale=1.29
    ch=ch.resize((int(ch.width*scale),int(ch.height*scale)),Image.Resampling.LANCZOS)
    # Soles at y 788 on every card.
    put(im,ch,360,788-(470-250)*scale)
    d=ImageDraw.Draw(im);d.line([P(77,833),P(643,833)],fill=(198,201,193),width=SS)
    text(im,p['detail'],360,859,17,(45,60,66),True)
    text(im,p['note'],360,886,13,(91,102,105))
    for j,c in enumerate([p['hair'],p['shirt'],p['pants']]):d.ellipse(B(332+j*22,907,342+j*22,917),fill=tuple(c))
    return im.convert('RGB').resize((1080,1440),Image.Resampling.LANCZOS)

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--salida',required=True,help='Directorio nuevo para las fichas; nunca las referencias aprobadas')
    out=Path(ap.parse_args().salida).resolve();out.mkdir(parents=True,exist_ok=False)
    for p in PROFILES:
        path=out/f"{p['id']:02d}-{p['slug']}.jpg"
        card(p).save(path,quality=96,subsampling=0,optimize=True)
        print(path.name,flush=True)

if __name__=='__main__':main()
