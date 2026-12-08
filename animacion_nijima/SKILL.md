---
name: animacion_nijima
description: Genera videos cortos verticales (10–30 s) con animación 3D chibi suave ALTA CALIDAD estilo reels de Instagram — cabeza esférica sombreada por normales, pelo casco con mechón, torso negro redondeado, habitación minimalista y subtítulos bold con caja roja — render directo 720×1280 con supersampling 2× (nada pixelado/borroso), voz en español sincronizada por palabra y entrega por link raw. Invócala como /animacion_nijima cuando pidan una animación «tipo Instagram/reel», «chibi 3D», «estilo HD» o «esas capturas». NO uses las recetas 2D de 540×960 de otras skills para este estilo: se ve mala.
---

# /animacion_nijima — Animación 3D chibi suave (estilo reel, calidad HD)

Skill creada de los videos **«Cansado de dormir»** (`video-duermen-mucho/`) y **«No es flojera»** (`video-depresion/`): el usuario confirmó que **esta** es la calidad que quiere. Reproduce este resultado, no algo «parecido pero más borroso».

## ⚠️ Calidad HD — REGLAS OBLIGATORIAS (definen el resultado)

Si saltas alguna, el video se verá peor que los ejemplos. El usuario nota la diferencia y la rechaza:

1. **Render DIRECTO a 720×1280 con supersampling 2× y LANCZOS al bajar.** Prohibido renderizar a 540×960 y hacer upscale (eso se ve blando/pixelado — es exactamente el fallo que el usuario rechazó en otro chat).
2. **Sombreado real:** cabeza = esfera sombreada por normales con numpy (luz difusa + especular + alisado de borde), torso con degradado diagonal, brazos en cápsula con contorno y luz. Nada de círculos/rectángulos planos de PIL.
3. **Empieza COPIANDO un render de ejemplo** (`scripts/render_chibi_3d.py` o `scripts/render_ejemplo_nube_sol.py`) y adapta solo `TL`, paleta y escena. **Nunca reescribas el render desde cero** — los ejemplos ya tienen resueltos sombras, capas, rigs y bugs.
4. **Loop de revisión obligatorio:** renderiza → mira **mínimo 4 frames clave ampliados** (recorta con `read_file` a ×2: inicio/acción/clímax/final) → corrige → re-renderiza. 2–3 vueltas es normal. Sin esta fase los bugs (ojos en el pelo, personaje flotando) pasan al video final.
5. **Voz:** mide la actividad real del wav; `atempo` **objetivo ≤ 1,30, nunca > 1,35**. El TTS varía entre muestras (1,8–2,2 palabras/s): si sale lento, **regenera el mismo texto** hasta conseguir muestra buena.
6. **Subtítulos estilo reel:** bold MAYÚSCULAS, contorno negro grueso, **caja roja** en la palabra clave (`"hl"` en timings.json), `--text-y 1000` (sobre la manta, nunca tapa la cara), `\n` para partir líneas largas.
7. **Verifica el MP4 final:** duración exacta, 720×1280, y extrae 2–3 frames **del MP4** con `-ss <t> -i archivo` (**el `-ss` va DESPUÉS de `-i`**: con `-ss` antes cae al keyframe anterior y mienten los frames). Mira subtítulo + escena ya codificados.
8. **Entrega** por el flujo de `Skill Universal/`: carpeta + zip sin MP4 → sube el MP4 para el link raw → al confirmar la descarga, `git rm` del MP4.

## 📸 Referencia visual — MIRA ESTAS IMÁGENES ANTES DE ANIMAR

Abre con `read_file` las dos capturas de esta carpeta y déjalas como guion visual (paleta, proporciones, caras, subtítulos):

- `referencia/Screenshot_2026-12-08-10-17-40-967_com.instagram.android.jpg`
- `referencia/Screenshot_2026-12-08-10-17-49-569_com.instagram.android.jpg`

Claves: chibi de **cabeza esférica grande** con pelo castaño tipo casco y mechón, ojos negros grandes con brillo, torso negro redondeado, brazos delgados de piel, **sombreado suave tipo Blender** (luz cálida desde arriba-izquierda, brillo especular), pared azul + cama con manta morada + piso de madera + mesita con reloj, subtítulos bold con caja roja.

## Archivos

| Archivo | Qué trae |
|---|---|
| `scripts/render_chibi_3d.py` | Render ejemplo A («Cansado de dormir»): alarma, sobresalto, bostezo, cabeceos, siesta con Zzz, manta por capas |
| `scripts/render_ejemplo_nube_sol.py` | Render ejemplo B («No es flojera»): boca `sad` + cejas `sad`, encorvado, **nube/lluvia/sol** que se abre con la palabra clave |
| `scripts/overlay_subs_reel.py` | Subtítulos estilo reel con resaltado rojo (`hl`) |
| `referencia/*.jpg` | Las 2 capturas de Instagram que definen el estilo |

Los renders comparten: fondo pre-renderizado y cacheado, esfera por normales, pelo con fleco ondulado y laterales afilados, torso con cadera que nunca asoma bajo la manta, brazos en cápsula, manta en 2 capas (el doblez se dibuja DESPUÉS del personaje), supersampling 2× + LANCZOS.

## Cuándo se usa

Cuando pidan animación **estilo reel de Instagram / chibi 3D / «como las capturas» / «calidad HD»**. Para flat vector, 2D articulado o 3D low-poly, usa las recetas de `Skill Universal/` (otro estilo, otra skill).

## Flujo completo

### 1. Entorno (una vez por sandbox)

```bash
python3 -m pip install -q --break-system-packages pillow numpy imageio imageio-ffmpeg
FF=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
```

### 2. Guion (método Onizuka)

Gancho <10 palabras que contradice una creencia → remate que enseña → término memorable → final que vuelve al gancho + «Mándaselo a quien…». 10 s ≈ 23–26 palabras. Autoevaluación ≥ 9. Fuentes en `guion.md` (sin cifras dudosas). Ejemplos: `video-duermen-mucho/guion.md`, `video-depresion/guion.md`.

### 3. Voz y atempo (crítico para la calidad)

1. `add_voice` (es, audición con texto del guion) → `generate_speech` a `voz.wav`.
2. Mide actividad real:

```python
import wave, contextlib, numpy as np
with contextlib.closing(wave.open("voz.wav")) as w:
    fr = w.getframerate(); dur_raw = w.getnframes()/fr
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
win = int(fr*0.05)
env = np.abs(data[:len(data)//win*win].reshape(-1, win)).max(axis=1)
act = np.where(env > 300)[0]
t0 = act[0]*0.05
act_dur = (act[-1]+1)*0.05 - t0
atempo = act_dur / (DUR - 0.8)
```

3. `atempo` ≤ 1,30 objetivo; **> 1,35 → no sirve** (recorta guion o regenera). Guarda la muestra buena antes de probar otra (`cp voz.wav voz_bueno.wav`; si la nueva es peor, restaura y **borra** el duplicado antes de commitear).
4. `adelay = 400 − t0×1000` ms en el encode (compensa el silencio inicial).

### 4. Timings y coreografía

`timings.json` por fracciones de palabra: `start = 0.4 + (DUR−0.8) × palabras_acum/total`; última frase termina en `DUR−0.4`. Sincroniza `TL` del render con las palabras exactas (clímax visual dentro de su frase). `subtitulos.srt` desde los mismos timings.

### 5. Render (copia un ejemplo y adapta `TL`)

- Directo 720×1280 @24 fps, SS 2× + LANCZOS. 10 s = 240 frames en `/tmp/frames_<tema>` (nunca al repo).
- `TL` dicta la coreografía con `seg()/smooth()` (ver ejemplos).
- **Bugs ya resueltos — no los reintroduzcas:**
  1. Coordenadas de la cara: **siempre `cy + …` / `cx + …`** (bug real: ojos y boca dibujados sobre el pelo).
  2. Cadera: recorta con `min(…, 1088*SS)` para que no asome bajo la manta.
  3. Manta: doblez dibujado DESPUÉS del personaje (si no, atraviesa o flota).
  4. Mirar frames **ampliados ×2** con `read_file` — a tamaño normal los bugs no se ven.

### 6. Subtítulos

```bash
python3 overlay_subs_reel.py --in /tmp/frames_<tema> --out /tmp/frames_<tema>_sub \
    --timings timings.json --fps 24 --text-y 1000 --font-size 58
```

### 7. Encode

```bash
$FF -y -framerate 24 -i /tmp/frames_<tema>_sub/frame_%04d.png -i voz.wav \
  -filter_complex "[0:v]scale=720:1280:flags=lanczos,fps=24[v];[1:a]atempo=$SPEED,adelay=${DELAY}|${DELAY},apad,atrim=0:$DUR,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -preset medium -crf 20 \
  -c:a aac -b:a 160k -t $DUR -movflags +faststart <tema>.mp4
```

Verifica: `Duration: 00:00:10.00`, 720×1280 y mira frames extraídos **del MP4 final** (`-ss <t> -i`, seek exacto).

### 8. Entrega (ver `Skill Universal/`)

Carpeta + zip sin MP4 → sube el MP4 (solo el archivo) → links raw (zip, carpeta, MP4) + `present_file` → al confirmar el usuario que lo descargó, `gitrm` del MP4 (salvo «guárdalo como ejemplo»). El preview del sandbox **no le llega al usuario**: el link raw es el canal que funciona.

## Definition of done (checklist antes de entregar)

- [ ] Miré las 2 imágenes de `referencia/` antes de animar
- [ ] Render copiado de un ejemplo (no desde cero), directo 720×1280 con SS 2×
- [ ] `atempo` ≤ 1,35 (ideal ≤ 1,30) y voz con buena actividad
- [ ] `TL` sincronizado con `timings.json` (clímax en su palabra)
- [ ] ≥ 4 frames clave mirados **ampliados ×2** y corregidos (2–3 vueltas)
- [ ] Subtítulos con caja roja en la palabra clave, `--text-y 1000`
- [ ] MP4 verificado (duración exacta + frames extraídos del MP4 con seek exacto)
- [ ] Entrega por flujo raw-link + recordatorio de eliminar el MP4

## Ejemplos canónicos (estudia sus scripts)

- `video-duermen-mucho/` — «Cansado de dormir» (10 s): alarma/bostezo/cabeceos/siesta.
- `video-depresion/` — «No es flojera» (10 s): tristeza con nube y lluvia → sol con tratamiento.
