# Tu caballo también te reconoce

Reel vertical de **20 segundos**, 720 × 1280 y 24 fps. Cambia de plano a los 6, 12 y 18 segundos: establo, paseo, encuentro al atardecer y primer plano final. El render parte del ejemplo de `animacion_nijima`, dibuja a 1440 × 2560 y reduce con LANCZOS a 720 × 1280; no escala desde 540 × 960.

## Archivos

- `guion.md`: narración, escenas y fuentes.
- `momentos.json`: acciones y cortes.
- `render_caballos.py`: render del caballo articulado y de la persona chibi.
- `fondos/`: tres placas de escenario generadas para el reel y reutilizadas como fondo de los personajes animados.
- `voz.wav`: seis frases con la misma voz, normalizadas y unidas con pequeñas pausas.
- `voz_produccion.json`: actividad real, velocidad, retraso y límites de las frases.
- `timings.json`, `subtitulos.srt`, `overlay_subs.py`: ventanas y subtítulos estilo reel.

El MP4 se entrega por separado; el ZIP de producción no lo incluye.

## Reproducir el render

Desde esta carpeta, con Python 3 y la fuente DejaVu Sans Bold instalada:

```bash
python3 -m pip install pillow numpy imageio-ffmpeg
python3 render_caballos.py --out /tmp/frames_caballos_base --workers 2
python3 overlay_subs.py --in /tmp/frames_caballos_base --out /tmp/frames_caballos_sub \
  --timings timings.json --fps 24 --text-y 1000 --font-size 58 --workers 2
```

Los frames siempre se escriben en `/tmp`, no en el repositorio. Para inspeccionar instantes sin hacer el render completo:

```bash
python3 render_caballos.py --out /tmp/caballos_revision --times 0.8,8.5,15,18.5
```

## Codificar

La voz unida dura 22,385 s; la actividad medida va aproximadamente de 0,075 a 22,340 s. Se usa `atempo=1.159630`, con 335 ms de retraso; la voz termina antes de los 20 s. Los `asetpts` regeneran marcas de tiempo antes y después del retraso, para que FFmpeg no descarte silencio inicial y desincronice los subtítulos.

```bash
FF=$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')
"$FF" -y -framerate 24 -i /tmp/frames_caballos_sub/frame_%04d.png -i voz.wav \
  -filter_complex '[0:v]fps=24,format=yuv420p[v];[1:a]atempo=1.159630,asetpts=N/SR/TB,adelay=335:all=1,asetpts=N/SR/TB,apad,atrim=0:20,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB[a]' \
  -map '[v]' -map '[a]' -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -t 20 -movflags +faststart caballos-duenos.mp4
```

Para verificar un fotograma ya codificado, el `-ss` va **después** de `-i`:

```bash
"$FF" -i caballos-duenos.mp4 -ss 12.5 -frames:v 1 /tmp/caballos_comprobacion.png
```
