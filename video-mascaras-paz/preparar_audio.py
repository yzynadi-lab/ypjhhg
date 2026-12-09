#!/usr/bin/env python3
"""Mezcla nueve tomas sin cortar voz; subtítulos a pausas medidas, gancho <4 s."""
import wave,json,subprocess
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent
# Límites internos en segundos de la toma ORIGINAL. Pausas verificadas en la señal.
PARTS=[
[(.14,2.80,'EL MEXICANO NO SE\nESCONDE DE LOS DEMÁS','ESCONDE'),(2.94,4.42,'SE ESCONDE\nDE SÍ MISMO','MISMO')],
[(.18,2.64,'ES UNA LECTURA\nDE OCTAVIO PAZ','PAZ'),(2.84,5.75,'NO UNA REGLA SOBRE\nTODOS LOS MEXICANOS','REGLA'),(5.9,10.34,'EN EL LABERINTO\nDE LA SOLEDAD','SOLEDAD')],
[(.14,2.80,'LA MÁSCARA PROTEGE\nLA INTIMIDAD','INTIMIDAD'),(3.3,4.95,'EN MÁSCARAS\nMEXICANAS','MÁSCARAS'),(5.08,7.95,'ABRIRSE APARECE\nCOMO DEBILIDAD','DEBILIDAD'),(8.26,10.65,'MOSTRAR DOLOR\nAMENAZA','DOLOR'),(10.8,12.44,'EL IDEAL\nDE HOMBRÍA','HOMBRÍA')],
[(.14,2.0,'NO ES\nSIMPLEMENTE MENTIR','MENTIR'),(2.24,4.40,'ES APRENDER\nA DEFENDERSE','DEFENDERSE'),(4.64,6.10,'GUARDAR DISTANCIA','DISTANCIA'),(6.34,8.40,'NO DEJAR QUE\nCUALQUIERA VEA','VEA'),(8.64,9.36,'LO QUE DUELE','DUELE')],
[(.18,1.82,'LLEVÉMOSLO A HOY','HOY'),(2.02,4.34,'ALGUIEN PREGUNTA\nCÓMO ESTÁS','ESTÁS'),(4.5,5.42,'SONRÍES','SONRÍES'),(5.62,6.90,'HACES UNA BROMA','BROMA'),(7.02,8.04,'Y RESPONDES','RESPONDES'),(8.2,9.08,'ESTOY BIEN','BIEN'),(9.28,11.02,'AUNQUE NO\nSEA CIERTO','CIERTO')],
[(.12,2.80,'A VECES LA ALEGRÍA\nES AUTÉNTICA','AUTÉNTICA'),(2.98,5.18,'OTRAS, EL HUMOR\nCAMBIA EL TEMA','HUMOR'),(5.28,7.0,'ANTES DE TOCAR\nLA HERIDA','HERIDA'),(7.16,9.52,'NO TODA SONRISA\nOCULTA TRISTEZA','SONRISA'),(9.64,11.9,'NI ESTO OCURRE\nSOLAMENTE EN MÉXICO','MÉXICO')],
[(.18,2.12,'PERO UN ESCUDO\nPERMANENTE','ESCUDO'),(2.28,4.95,'TAMBIÉN PUEDE\nCONVERTIRSE EN PARED','PARED'),(5.12,6.90,'NOS PROTEGE\nDE LAS MIRADAS','MIRADAS'),(7.04,8.30,'Y AL MISMO TIEMPO','TIEMPO'),(8.42,11.34,'DIFICULTA QUE ALGUIEN\nSE ACERQUE DE VERDAD','ACERQUE')],
[(.18,2.46,'Y DE TANTO\nREPRESENTAR FORTALEZA','FORTALEZA'),(2.6,4.72,'PODEMOS DEJAR\nDE ESCUCHARNOS','ESCUCHARNOS'),(4.84,7.60,'LA PREGUNTA QUE\nDEJA ESTA LECTURA ES','PREGUNTA'),(7.72,11.86,'¿CUÁNDO TE PROTEGE\nTU MÁSCARA','MÁSCARA'),(12.0,14.36,'Y CUÁNDO\nTE ENCIERRA?','ENCIERRA')],
[(.12,3.18,'QUITÁRTELA PUEDE EMPEZAR\nCON ALGUIEN DE CONFIANZA','CONFIANZA'),(3.42,4.88,'HOY NO ESTOY BIEN','BIEN')]]

def main():
    ff=imageio_ffmpeg.get_ffmpeg_exe();rate=44100;mix=np.zeros(rate*70,dtype=np.int16);start=0.06;records=[];tl=[]
    files=sorted((ROOT/'audio').glob('[0-9][0-9]-*.wav'))
    for j,f in enumerate(files):
        with wave.open(str(f)) as w:
            sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
        win=int(sr*.02);e=np.abs(a[:len(a)//win*win].reshape(-1,win)).max(1);ix=np.where(e>300)[0];t0=ix[0]*.02;t1=(ix[-1]+1)*.02
        speed=(t1-t0)/3.84 if j==0 else 1.30
        assert speed<=1.35
        if j==1:start=4.0
        out=f'/tmp/paz_audio_{j}.wav'
        subprocess.run([ff,'-y','-loglevel','error','-i',str(f),'-af',f'atrim=start={t0}:end={t1},asetpts=N/SR/TB,atempo={speed},asetpts=N/SR/TB,aresample={rate}','-c:a','pcm_s16le',out],check=True)
        with wave.open(out) as w:b=np.frombuffer(w.readframes(w.getnframes()),np.int16).copy()
        # Microfundidos evitan clics, sin recortar consonantes ni modificar las pausas.
        fade=min(176,len(b)//4);b[:fade]=(b[:fade]*np.linspace(0,1,fade)).astype(np.int16);b[-fade:]=(b[-fade:]*np.linspace(1,0,fade)).astype(np.int16)
        at=round(start*rate);assert at+len(b)<=len(mix);mix[at:at+len(b)]=b
        end=start+(t1-t0)/speed
        for s,en,text,hl in PARTS[j]:tl.append(dict(start=round(start+(s-t0)/speed,3),end=round(min(end,start+(en-t0)/speed),3),text=text,hl=hl))
        records.append(dict(archivo=str(f.relative_to(ROOT)),actividad_original=[t0,t1],atempo=speed,start=start,end=end,duracion_procesada=len(b)/rate))
        start=end+.08
    with wave.open('/tmp/paz_mix.wav','wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(mix.tobytes())
    subprocess.run([ff,'-n','-loglevel','error','-i','/tmp/paz_mix.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB,apad,atrim=0:70','-c:a','pcm_s16le',str(ROOT/'voz.wav')],check=True)
    (ROOT/'voz_produccion.json').write_text(json.dumps(dict(voice_id='voice-00',duracion=70,gancho_fin=records[0]['end'],segmentos=records,metodo='Nueve tomas independientes. Actividad a 20 ms; límites de frases ajustados a pausas reales. Subdivisiones de palabras orientativas, no alineación fonética certificada.'),indent=2,ensure_ascii=False))
    (ROOT/'timings.json').write_text(json.dumps(tl,indent=2,ensure_ascii=False))
    def stamp(t):
        ms=round(t*1000);return f'00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}'
    (ROOT/'subtitulos.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(d["start"])} --> {stamp(d["end"])}\n{d["text"]}' for i,d in enumerate(tl))+'\n')
    print(json.dumps(records,indent=2))
if __name__=='__main__':main()
