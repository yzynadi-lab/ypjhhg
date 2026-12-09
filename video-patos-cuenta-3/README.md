# ¿Por qué alimentar a los patos está bien? — Cuenta 3

**Video final:** `patos-alimentar-cuenta-3.mp4` · 20.00 s · 720×1280 · 24 fps · 480 frames · H.264/yuv420p + AAC · 1.4 MB.

## Descargas

- MP4 (Google Drive): https://drive.google.com/file/d/15n8xM84I07vHx7iI4Vbzm9ljib07nRg5/view
- Proyecto ZIP (sin MP4): https://github.com/yzynadi-lab/ypjhhg/raw/arena/35ce671f-ypjhhg/video-patos-cuenta-3/patos-alimentar-cuenta-3-proyecto.zip
- Google Drive, carpeta «videos»: https://drive.google.com/drive/folders/1fOzpnbCFf8VHwKvfco1nJr4AWZuk204_ (archivo `patos-alimentar-cuenta-3.mp4`)

Gancho en el primer segundo («Dicen que no alimentes a los patos») y cierre con llamada a compartir. Tesis: el problema no es darles de comer, es darles pan de más; con avena, maíz, arvejas y poca cantidad, la ayuda suma —sobre todo en invierno, cuando escasea la comida.

## Estilo y montaje

- Personaje **Cuenta 3**: melena oscura con raya al costado, campera violeta con tiradores crema, remera clara. Render procedural chibi 3D sobre `animacion_nijima/cuentas` (perfil `melena-violeta`), no un archivo de Blender.
- Render a 1440×2560 y reducción LANCZOS a 720×1280 (supermuestreo 2×), sin upscale.
- Cuatro escenas: estanque de día (0–6 s), otra orilla con patos en el pasto (6–12 s), plano con patitos y tierra (12–18 s), atardecer de cierre (18–20 s). Cortes en 6, 12 y 18 s.
- Acciones: saludo, negación con la mano, esparcido de granos con vuelo y aterrizaje, inclinación hacia los patos, asentimiento y corazón final. Parpadeo, respiración y balanceo continuos.
- Patos dibujados por código (macho, hembra, patitos) con cabeceo de picoteo y flotación; sombra suave bajo el personaje.
- Subtítulos uppercase bold, contorno negro, caja roja sobre la palabra clave, `y=1000`.
- Tres fotos arriba, de mayor a menor y alineadas por la base, que cambian como set completo cada 5 s: cuatro grupos de tres, 12 fotos distintas, sin repetir. El reloj de fotos (5/10/15 s) es independiente del de escenas (6/12/18 s).
- Voz española, sin música añadida.

## Proyecto

- `guion.md`: narración, plan de subtítulos y fuentes.
- `momentos.json`: escenas, acciones y los dos relojes.
- `timings.json` / `subtitulos.srt`: nueve bloques de subtítulo.
- `referencias/`, `referencias.json`, `fuentes.md`: 12 fotos con página de origen y licencia.
- `revision.md` / `verificacion.json`: defectos encontrados y corregidos, métricas del MP4.
- `render_patos.py`: render de los 480 frames; `personaje.json`: perfil de la Cuenta 3 que consume el render (sin fallback a otro perfil).
- `voz.wav`: voz final; `voz_bueno.wav`: respaldo del audio sin acelerar.

El ZIP de entrega excluye el MP4 y las cachés; el video se entrega por Google Drive. Según la regla vigente, el MP4 se retira del repositorio una vez verificado en Drive: el archivo quedó en la carpeta de Drive del proyecto. Ningún recurso previo se reemplaza.

## Reproducir

Linux + Python 3.11+, DejaVu Sans Bold en `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`, ffmpeg (se usa el binario de `imageio-ffmpeg`).

```bash
python3 -m pip install -r requirements.txt
python3 reproducir.py --salida mi-nuevo-video.mp4
```

La salida debe ser una ruta nueva. Frames y paneles se crean solo en `/tmp`. Se reutiliza `voz.wav`; no hay nuevas llamadas de voz.

Pasos sueltos, si se quiere rehacer una etapa:

```bash
python3 render_patos.py                      # 480 frames -> /tmp/frames_patos
python3 ../animacion_nijima/scripts/overlay_subs_reel_hd.py \
  --in /tmp/frames_patos --out /tmp/frames_patos_sub --timings timings.json \
  --fps 24 --text-y 1000 --font-size 58 --workers 2
# codificar base con la voz (DUR=20, SPEED=1.28125, DELAY=361)
python3 ../animacion_nijima/scripts/agregar_imagenes_referenciales.py \
  --manifiesto referencias.json --video base.mp4 --salida final.mp4 --paneles /tmp/paneles_patos
```
