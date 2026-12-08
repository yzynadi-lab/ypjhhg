# Pipeline de producción (paso a paso)

## 0. Entorno (una sola vez por sandbox)

```bash
python3 -m pip install -q --break-system-packages pillow numpy imageio imageio-ffmpeg
FF=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")  # binario ffmpeg
```

Fuente para subtítulos: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`.
Internet: solo github/pypi/npm. Nada de Blender/GPU: todo el render es Python+PIL en CPU (2 núcleos, 3,8 GB).

## 1. Carpeta del video

```
video-<tema>/
  guion.md            # método aplicado, texto narrado, momentos, fuentes, autoevaluación
  momentos.json       # un momento por idea (formato en guion-onizuka.md)
  render_<tema>.py    # copia adaptada de un script de skill/scripts/
  overlay_subs.py     # copia de skill/scripts/overlay_subs.py
  voz.wav             # narración (generate_speech)
  timings.json        # [{start, end, text}] calculado desde la duración real del wav
  subtitulos.srt
  <tema>.mp4          # video final 720x1280 — NO se commitea (ver regla del MP4 abajo)
video-<tema>.zip      # zip de la carpeta, en la raíz del repo (sin el MP4)
```

Los frames van a `/tmp/frames*_base` y `/tmp/frames*_sub` — **nunca** al repo.

**Regla del MP4:** el video final se genera en la carpeta del video (para mirarlo y codificarlo), pero **no se hace `git add` de él ni entra en el zip**. Se entrega con `present_file` (el usuario lo descarga desde el visor). **Excepción: solo se guarda el MP4 en GitHub si el usuario lo pide explícitamente** (ej. «guárdalo como ejemplo»).

## 2. Render de la animación

- **Estándar 2ª generación: directo a 720×1280 @ 24 fps** (sin upscale; el escalado desde 540×960 se ve blando — `lecciones.md` §19). Duraciones: 10 s = 240 frames, 15 s = 360, 30 s = 720. Los scripts viejos de `scripts/` renderizan 540×960 interno: si se usan, el encode escala a 720×1280 (§4), pero preferir el patrón del script de palomas.
- **Bucle obligatorio:** renderizar → mirar frames clave con `read_file` (inicio / acción / cruce / final) → parches atómicos con `assert` → re-renderizar. Esperar 2–3 vueltas (§28).
- Copiar el script más parecido de `scripts/` y adaptar paleta/coreografía. Helpers ya resueltos en los scripts: `smoothstep`, `envelope` (envolventes por tiempo), `track` (keyframes de posición), `limb` (extremidad de 2 segmentos), `shade`.
- **Truco clave (pies apoyados)**: calcular los ángulos de ambas piernas, hallar el pie más bajo y desplazar todo el cuerpo verticalmente para que ese pie toque el suelo. Sin esto, los personajes flotan.
- Coreografía por keyframes + envolventes: posiciones con `track`, amplitudes (caminar/quieto, quijada, noche) con `envelope`. Las fases de caminata/galope se **integran** frame a frame (`phase += rate * amp * dt`), no salen de `t` directo: así las pausas no hacen saltar el ciclo.
- Parallax: cada capa se dibuja con su factor de scroll (`scroll`, `scroll*0.65`, …) y offsets con `% espacio` para que el mundo sea infinito.
- Mirar frames clave (inicio, mitad, clímax, final) con `read_file` **antes** de seguir. Corregir en la misma vuelta (ver `lecciones.md`).

## 3. Voz y sincronización de subtítulos

1. Chat nuevo: `add_voice` con `language="es"`, texto de audición = ~15 s del propio guion. El usuario elige; recién ahí `generate_speech` (la voz elegida no persiste entre chats).
2. Medir el wav y calcular `atempo` para que la voz entre en la duración pedida (reserva 0,4 s de entrada y ~0,4 s de cierre). Antes, medir la **actividad real** (el wav trae silencios al inicio/final que inflan la medida):

```python
import wave, contextlib, numpy as np
with contextlib.closing(wave.open("voz.wav")) as w:
    dur_raw = w.getnframes() / w.getframerate()
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
win = int(w.getframerate() * 0.05)
env = np.abs(data[:len(data)//win*win].reshape(-1, win)).max(axis=1)
act = np.where(env > 300)[0]           # voz real ≈ act[0]*0.05 … (act[-1]+1)*0.05
speed = max(1.0, dur_raw / (DUR - 0.8))   # atempo; ~1,30 se acepta en vertical; >1,35 → recortar guion y regenerar
```

3. `timings.json`: repartir la duración efectiva **por fracciones de palabra** (contar palabras del guion; cada frontera = `0,4 + (DUR−0,8) × palabras_acumuladas/total`), con offset 0,4 s. La última frase se estira hasta `DUR − 0,4`. **Sincronía:** con esas fracciones, ubicar la palabra del clímax visual y mover los keyframes de la coreografía para que caigan ahí (ej. palomas: agache en «si algo la asusta», despegue cubriendo «abre las alas») — §23. Generar `subtitulos.srt` desde los mismos timings (partir frases largas en 2 líneas).
4. Quemar subtítulos: `python3 overlay_subs.py --in /tmp/frames_base --out /tmp/frames_sub --timings timings.json --fps 24 --text-y <Y>` eligiendo `--text-y` **debajo de los pies** de los personajes (el script achica la fuente sola si una línea no entra; nunca debe tapar cuerpos ni cortarse en los bordes).

## 4. Encode (comando tipo, con $FF y $SPEED ya definidos)

```bash
$FF -y -framerate 24 -i /tmp/frames_sub/frame_%04d.png -i voz.wav \
  -filter_complex "[0:v]scale=720:1280:flags=lanczos,fps=24[v];[1:a]atempo=$SPEED,adelay=400|400,apad,atrim=0:<DUR>,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -preset medium -crf 20 \
  -c:a aac -b:a 160k -t <DUR> -movflags +faststart <tema>.mp4
```

Verificar: duración exacta (`Duration: 00:00:<DUR>.00`), 720×1280, y extraer 2–3 frames del MP4 final (`-ss <t> -frames:v 1`) para mirar subtítulos y escena ya codificados.

## 5. Zip, GitHub y entrega (esto es lo que hace que el usuario pueda descargar)

El visor de Arena **no descarga .zip** (muestra código). Por eso la entrega es siempre por GitHub:

```bash
rm -rf video-<tema>/__pycache__                          # nunca commitear pycache (§27)
zip -r video-<tema>.zip video-<tema> -x "*/__pycache__/*" -x "*.mp4"   # zip en la raíz del repo, SIN el mp4
git fetch origin <rama>                                  # el remoto pudo avanzar (otro agente / upload web)
git add video-<tema> video-<tema>.zip ":(exclude)video-<tema>/*.mp4"   # el mp4 no entra a git
git status                                               # confirmar que no se coló ningún .mp4
git commit -m "Agregar video: <título> (<DUR> s, <estilo>)"
git push origin <rama>                                   # si lo rechaza: rebase (nunca force-push) — §26
gh api "repos/yzynadi-lab/ypjhhg/contents/video-<tema>.zip?ref=<rama>" --jq '.size'   # verificar que subió
```

**El MP4 no se sube a GitHub** (regla de entrega): solo se entrega con `present_file` para descarga directa desde el visor. Si el usuario pide explícitamente guardarlo («guárdalo como ejemplo»), ahí sí se hace `git add` del `.mp4` y el zip lo incluye.

Links para el usuario (rama = la de la sesión, ej. `arena/0d479fcb-ypjhhg`):

- Zip: `https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/<rama>/video-<tema>.zip`
- Carpeta: `https://github.com/yzynadi-lab/ypjhhg/tree/<rama>/video-<tema>`
- ~~MP4~~: no está en GitHub (se entrega por el visor; solo existirá este link si el usuario pidió guardarlo como ejemplo)

Y **`present_file` sobre el MP4 es la entrega del video** (preview + descarga para el usuario). En el mensaje de entrega: título, duración, qué se ve por escena, specs verificadas, los links y qué trae la carpeta. Nada de commit a otras ramas ni PRs salvo que se pidan.
