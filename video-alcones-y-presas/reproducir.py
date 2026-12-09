#!/usr/bin/env python3
"""Reproduce en una ruta nueva, sin borrar ni reemplazar entregables."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
sys.dont_write_bytecode = True
import imageio_ffmpeg
import render_halcones as r


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--salida',required=True)
    args=ap.parse_args()
    output=Path(args.salida).resolve()
    if output.exists():raise SystemExit('La salida ya existe: elige un nombre nuevo.')
    root=Path(__file__).resolve().parent
    temp=Path(tempfile.mkdtemp(prefix='halcones_',dir='/tmp'))
    frames=temp/'frames';frames.mkdir();subs=temp/'subs'
    r.OUT=str(frames)
    # Secuencial para funcionar también en plataformas sin fork.
    for i in range(r.N):
        r.save_frame(i)
        if i%48==0:print(f'{i}/{r.N}',flush=True)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    def run(args):subprocess.run(args,check=True,env=env)
    run([sys.executable,str(root/'overlay_subs_reel_hd.py'),'--in',str(frames),'--out',str(subs),'--timings',str(root/'timings.json'),'--fps','24','--text-y','1000','--font-size','58','--workers','2'])
    base=temp/'base.mp4'
    run([imageio_ffmpeg.get_ffmpeg_exe(),'-n','-framerate','24','-start_number','0','-i',str(subs/'frame_%04d.png'),'-i',str(root/'voz-final.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-preset','medium','-crf','17','-c:a','aac','-b:a','160k','-t','16','-movflags','+faststart',str(base)])
    run([sys.executable,str(root/'agregar_imagenes_referenciales.py'),'--manifiesto',str(root/'referencias.json'),'--video',str(base),'--salida',str(output),'--paneles',str(temp/'paneles')])
    print('Video:',output,'\nTemporales:',temp)

if __name__=='__main__':main()
