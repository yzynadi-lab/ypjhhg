---
name: animacion_nijima
description: Genera videos cortos verticales (10–30 s) con animación 3D chibi suave al estilo de los reels de Instagram — cabeza esférica sombreada por normales, pelo casco con mechón, torso negro redondeado, habitación minimalista (pared azul, cama con manta morada) y subtítulos bold con caja roja en la palabra clave — con voz en español sincronizada por palabra, render directo 720×1280 @24fps y entrega por link raw. Invócala como /animacion_nijima cuando pidan una animación «tipo Instagram/reel», «chibi 3D» o «ese estilo de las capturas».
---

# /animacion_nijima — Animación 3D chibi suave (estilo reel)

Skill creada a partir del video **«Cansado de dormir»** (10 s, `video-duermen-mucho/` en la rama de la sesión): todo el pipeline que hizo funcionar esa animación, listo para copiar y adaptar.

## Cuándo se usa

Cuando el usuario pide una animación **estilo reel de Instagram / chibi 3D / «como las capturas»**: personajes de cabeza grande esférica con cara expresiva, escenas de habitación minimalistas, humor visual corto. Si pide otro estilo (flat vector, 2D articulado, 3D low-poly), usa las recetas de `Skill Universal/`.

## Referencia visual

Capturas en la raíz del repo (reel de Instagram del usuario):

- `Screenshot_2026-12-08-10-17-40-967_com.instagram.android.jpg`
- `Screenshot_2026-12-08-10-17-49-569_com.instagram.android.jpg`

Claves del estilo: chibi de pelo castaño tipo casco con mechón, torso negro, brazos delgados de piel, sombreado suave tipo Blender (luz cálida, brillo especular), pared azul + cama con manta morada + piso de madera, subtítulos bold blancos con contorno negro y **caja roja** en la palabra clave.

## Archivos

| Archivo | Qué trae |
|---|---|
| `scripts/render_chibi_3d.py` | Renderizador 3D chibi completo (copia y adapta: `TL`, paleta, escena) |
| `scripts/overlay_subs_reel.py` | Subtítulos estilo reel con resaltado rojo (`hl` en timings.json) |

## Flujo completo (10 s)

### 1. Entorno (una vez por sandbox)

```bash
python3 -m pip install -q --break-system-packages pillow numpy imageio imageio-ffmpeg
FF=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
```

### 2. Guion (método Onizuka resumen)

Gancho <10 palabras que contradice una creencia → remate que enseña cada 8–10 s → término memorable → final que vuelve al gancho + «Mándaselo a quien…». **Duración:** 10 s ≈ 24–26 palabras con nuestra voz. Autoevaluación ≥ 9 antes de continuar. Ejemplo real: `video-duermen-mucho/guion.md`.

### 3. Voz y atempo (lección clave)

1. `add_voice` (es) → `generate_speech` a `voz.wav`.
2. **Medir actividad real** (el wav trae silencios):

```python
import wave, contextlib, numpy as np
with contextlib.closing(wave.open("voz.wav")) as w:
    fr = w.getframerate(); dur_raw = w.getnframes()/fr
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
win = int(fr*0.05)
env = np.abs(data[:len(data)//win*win].reshape(-1, win)).max(axis=1)
act = np.where(env > 300)[0]
act_dur = (act[-1]+1)*0.05 - act[0]*0.05
atempo = act_dur / (DUR - 0.8)          # DUR = duración del video
```

3. **Objetivo `atempo` ≤ 1,30; nunca > 1,35** (si pasa: recortar guion y regenerar). El TTS tiene **varianza** de ritmo (1,8–2,2 palabras/s entre muestras): si sale lento, **regenera el mismo texto** hasta conseguir muestra buena y guárdala (`cp voz.wav voz_bueno.wav` antes de seguir).

### 4. Timings y coreografía

`timings.json` por **fracciones de palabra**: `start = 0.4 + (DUR−0.8) × palabras_acum/total`, offset 0,4 s; la última frase termina en `DUR−0.4`. Sincroniza `TL` del render con esas palabras exactas (en el ejemplo: alarma en «apnea», cabeceos en «cortan el sueño profundo», vuelta a la cama en «Mándaselo a quien»). `subtitulos.srt` desde los mismos timings.

### 5. Render (`scripts/render_chibi_3d.py`)

- **Directo 720×1280 @24 fps** con supersampling 2× + LANCZOS (nunca upscale: se ve pixelado). 10 s = 240 frames en `/tmp/frames_sueno` (nunca al repo).
- Arquitectura: **fondo pre-renderizado y cacheado** (pared en degradado, cama, cabecera, mesa, alarma); **cabeza = esfera sombreada por normales con numpy** (luz difusa + especular + alisado de borde); pelo = máscara con fleco ondulado y laterales afilados; **cara paramétrica** (ojos `open/half/closed/wide`, boca `neutral/yawn/o`, cejas `rel/up`, parámetro `nod` que baja la cara al cabecear); torso negro con degradado diagonal; brazos en cápsula de 2 segmentos con contorno y luz; **manta en 2 capas** — la del fondo y el **doblez que se dibuja DESPUÉS del personaje** (así queda «metido en la cama» y el dormido no atraviesa la manta); «Zzz» flotantes; alarma con shake y arcos de sonido.
- Coreografía con `seg()/smooth()` sobre `TL` (sentarse → bostezar → cabecear 2 veces → acostarse → dormir = cierra en bucle).
- **Bugs reales ya resueltos (no los repitas):**
  1. **Cara sin offset `cy`**: ojos/boca dibujados en el borde superior del sprite, sobre el pelo. Siempre `cy + …` en todas las coordenadas de la cara.
  2. **Cadera asomando bajo la manta**: recorta el bloque inferior con `min(…, 1088*SS)`.
  3. Sin mirar frames ampliados (`read_file` con recorte 2×) no se ven estos bugs: renderiza → mira inicio/bostezo/cabeceo/final → corrige → re-renderiza (2–3 vueltas es normal).

### 6. Subtítulos (`scripts/overlay_subs_reel.py`)

```bash
python3 overlay_subs_reel.py --in /tmp/frames_sueno --out /tmp/frames_sueno_sub \
    --timings timings.json --fps 24 --text-y 1000 --font-size 58
```

`--text-y 1000` = sobre la manta (nunca tapa la cara visible, que siempre está arriba del doblez). Texto en MAYÚSCULAS; para partir una línea larga usa `\n` en `text`; la palabra clave se resalta con el campo `"hl": "APNEA"` (caja roja).

### 7. Encode

```bash
$FF -y -framerate 24 -i /tmp/frames_sueno_sub/frame_%04d.png -i voz.wav \
  -filter_complex "[0:v]scale=720:1280:flags=lanczos,fps=24[v];[1:a]atempo=$SPEED,adelay=250|250,apad,atrim=0:$DUR,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -preset medium -crf 20 \
  -c:a aac -b:a 160k -t $DUR -movflags +faststart <tema>.mp4
```

`SPEED = atempo` medido; `adelay = 400 − t0×1000` ms (compensa el silencio inicial). Verificar: duración exacta, 720×1280 y mirar 2–3 frames extraídos **del MP4 final** (subtítulo con caja roja incluida).

### 8. Entrega (ver `Skill Universal/`)

Carpeta + `.zip` **sin el MP4** → **subir el MP4** (solo el archivo) → links raw (zip, carpeta y **MP4 de descarga**) + `present_file` → **cuando el usuario confirme la descarga, `git rm` del MP4** (salvo «guárdalo como ejemplo»). El preview del sandbox **no le llega al usuario**: el link raw de GitHub es el canal que funciona.

## Ejemplo completo

`video-duermen-mucho/` — «Cansado de dormir» (10 s): `guion.md`, `momentos.json`, `render_sueno.py` (= `render_chibi_3d.py`), `overlay_subs_reel.py`, `voz.wav`, `timings.json`, `subtitulos.srt`.
