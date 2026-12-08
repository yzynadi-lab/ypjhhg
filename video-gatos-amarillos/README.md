# Una caricia sin palabras

Reel vertical de **10 segundos**, 720 × 1280, 24 fps, con voz en español y dos gatos amarillos. El hombre acaricia a un gato en cada plano. El segundo plano comienza exactamente en el segundo 5.

La disposición de `referencias/disposicion_oficial.png` se reproduce con tres fotografías superpuestas en la parte superior: grande, mediana y pequeña, alineadas por abajo. Un primer grupo aparece de 0 a 5 s y otro grupo diferente de 5 a 10 s. El montaje de fotos es una **pasada posterior** al video base; los créditos y licencias están en `fuentes.md`.

## Archivos

- `guion.md`, `momentos.json`: texto narrado, plano y cambio de fotos.
- `render_gatos.py`: adaptado de `animacion_nijima/scripts/render_chibi_3d.py`; mantiene el shader por normales, el torso y los brazos del ejemplo. Renderiza directamente a 1440 × 2560 y reduce con LANCZOS a 720 × 1280.
- `fondos/`: fondos de habitación generados con IA para la escena.
- `voz.wav`, `voz_produccion.json`: voz original y medición de actividad; se usa `atempo=1.19` (por debajo de 1,30) y demora de 250 ms.
- `timings.json`, `subtitulos.srt`, `overlay_subs.py`: subtítulos mayúsculos, contorno negro y palabra resaltada en rojo.
- `referencias/`, `fuentes.md`, `crear_paneles.py`: imágenes de la web, su procedencia y el armado de las dos capas con fondo transparente.

El ZIP de producción **no incluye el MP4**, que se entrega por separado.

## Reproducción

Se requieren Python 3, Pillow, NumPy, imageio-ffmpeg y la fuente DejaVu Sans Bold. Desde la raíz del repositorio:

```bash
python3 -m pip install pillow numpy imageio-ffmpeg
python3 video-gatos-amarillos/render_gatos.py --out /tmp/frames_gatos_base --workers 2
python3 video-gatos-amarillos/overlay_subs.py \
  --in /tmp/frames_gatos_base --out /tmp/frames_gatos_sub \
  --timings video-gatos-amarillos/timings.json --fps 24 --text-y 1000 --font-size 58 --workers 2
python3 video-gatos-amarillos/crear_paneles.py --out /tmp/gatos_paneles
```

Todos los fotogramas y paneles se guardan en `/tmp`, nunca en el repositorio. Para revisar instantes concretos sin renderizar todo:

```bash
python3 video-gatos-amarillos/render_gatos.py --out /tmp/gatos_revision --times 0.5,2.5,5,7.5,9.5
```

### Video base con voz y subtítulos

La voz cruda dura 11,297 s; su actividad medida va de 0,175 a 11,100 s. Los dos `asetpts` alrededor de `adelay` preservan el silencio inicial y mantienen sincronizada la voz.

```bash
FF=$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')
"$FF" -y -framerate 24 -start_number 0 -i /tmp/frames_gatos_sub/frame_%04d.png \
  -i video-gatos-amarillos/voz.wav \
  -filter_complex '[0:v]fps=24,format=yuv420p[v];[1:a]atempo=1.19,asetpts=N/SR/TB,adelay=250:all=1,asetpts=N/SR/TB,apad,atrim=0:10,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB[a]' \
  -map '[v]' -map '[a]' -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -t 10 -movflags +faststart /tmp/gatos_base.mp4
```

### Superposición final de las fotos

Las posiciones son `(x, y, ancho, alto)`: `(14, 62, 268, 180)`, `(306, 108, 196, 134)` y `(532, 130, 158, 112)` en píxeles. Las tres bases quedan a la misma altura (y = 242). Los paneles son transparentes excepto en los rectángulos y cambian en el primer fotograma del segundo 5:

```bash
"$FF" -y -i /tmp/gatos_base.mp4 \
  -loop 1 -framerate 24 -i /tmp/gatos_paneles/panel_1.png \
  -loop 1 -framerate 24 -i /tmp/gatos_paneles/panel_2.png \
  -filter_complex "[0:v][1:v]overlay=x=0:y=0:enable='lt(t,5)'[v0];[v0][2:v]overlay=x=0:y=0:enable='gte(t,5)',format=yuv420p[v]" \
  -map '[v]' -map 0:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a copy -t 10 -movflags +faststart video-gatos-amarillos/gatos-amarillos.mp4
```

Para verificar un fotograma del MP4 resultante, el `-ss` va **después** de `-i`:

```bash
"$FF" -i video-gatos-amarillos/gatos-amarillos.mp4 -ss 5.0 -frames:v 1 /tmp/gatos_verificacion.png
```
