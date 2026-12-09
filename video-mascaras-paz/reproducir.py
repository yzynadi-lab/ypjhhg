#!/usr/bin/env python3
"""Reproduce el proyecto usando recursos incluidos, nunca sobrescribe un MP4."""
import argparse,os,subprocess,sys,tempfile
from pathlib import Path
sys.dont_write_bytecode=True
import imageio_ffmpeg
import render_mascaras as r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--salida',required=True);args=ap.parse_args()
    dest=Path(args.salida).resolve()
    if dest.exists():raise SystemExit('La salida ya existe. Elige otra ruta.')
    root=Path(__file__).resolve().parent;tmp=Path(tempfile.mkdtemp(prefix='paz_',dir='/tmp'));frames=tmp/'frames';frames.mkdir();subs=tmp/'subs';r.OUT=str(frames)
    for i in range(r.N):
        r.save_frame(i)
        if i%120==0:print(f'{i}/{r.N}',flush=True)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    def run(cmd):subprocess.run(cmd,check=True,env=env)
    run([sys.executable,str(root/'overlay_subs_reel_hd.py'),'--in',str(frames),'--out',str(subs),'--timings',str(root/'timings.json'),'--fps','24','--text-y','1000','--font-size','58','--workers','2'])
    base=tmp/'base.mp4'
    run([imageio_ffmpeg.get_ffmpeg_exe(),'-n','-framerate','24','-start_number','0','-i',str(subs/'frame_%04d.png'),'-i',str(root/'voz.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-preset','medium','-crf','17','-c:a','aac','-b:a','160k','-t','70','-movflags','+faststart',str(base)])
    run([sys.executable,str(root/'agregar_imagenes_referenciales.py'),'--manifiesto',str(root/'referencias.json'),'--video',str(base),'--salida',str(dest),'--paneles',str(tmp/'paneles')])
    print(dest)
if __name__=='__main__':main()
