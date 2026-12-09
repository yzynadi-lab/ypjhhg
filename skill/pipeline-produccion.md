# Pipeline de producción (paso a paso)

## Paso 0 obligatorio: personaje de Cuenta N (cuentas-v2)

Antes del guion, aplicar `../CUENTAS.md`. Si el pedido tiene Cuenta 1–7, abrir su JPG y guardar el perfil con `../animacion_nijima/cuentas/seleccionar.py`. El renderer debe consumirlo; no copiar el personaje fijo del ejemplo. **Cuenta 3 lleva melena oscura y campera violeta**, no remera negra. Usar el adaptador `render_actor.py` para una prueba y revisar también un frame de la escena real antes de renderizar el video entero. Si faltan recursos, detenerse, nunca hacer fallback. Conservar el perfil en el proyecto y comparar contra frames del MP4 final.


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
  <tema>.mp4          # video final 720x1280
video-<tema>.zip      # zip de la carpeta, en la raíz del repo
```

Los frames van a `/tmp/frames*_base` y `/tmp/frames*_sub` — **nunca** al repo.

## 2. Render de la animación

- Interno **540×960 @ 24 fps**; el encode escala a 720×1280. Duraciones: 10 s = 240 frames, 15 s = 360, 30 s = 720.
- Copiar el script más parecido de `scripts/` y adaptar paleta/coreografía. Helpers ya resueltos en los scripts: `smoothstep`, `envelope` (envolventes por tiempo), `track` (keyframes de posición), `limb` (extremidad de 2 segmentos), `shade`.
- **Truco clave (pies apoyados)**: calcular los ángulos de ambas piernas, hallar el pie más bajo y desplazar todo el cuerpo verticalmente para que ese pie toque el suelo. Sin esto, los personajes flotan.
- Coreografía por keyframes + envolventes: posiciones con `track`, amplitudes (caminar/quieto, quijada, noche) con `envelope`. Las fases de caminata/galope se **integran** frame a frame (`phase += rate * amp * dt`), no salen de `t` directo: así las pausas no hacen saltar el ciclo.
- Parallax: cada capa se dibuja con su factor de scroll (`scroll`, `scroll*0.65`, …) y offsets con `% espacio` para que el mundo sea infinito.
- Mirar frames clave (inicio, mitad, clímax, final) con `read_file` **antes** de seguir. Corregir en la misma vuelta (ver `lecciones.md`).

## 3. Voz y sincronización de subtítulos

1. Chat nuevo: `add_voice` con `language="es"`, texto de audición = ~15 s del propio guion. El usuario elige; recién ahí `generate_speech` (la voz elegida no persiste entre chats).
2. Medir el wav y calcular `atempo` para que la voz entre en la duración pedida (reserva 0,4 s de entrada y ~0,4 s de cierre):

```python
import wave, contextlib
with contextlib.closing(wave.open("voz.wav")) as w:
    dur_raw = w.getnframes() / w.getframerate()
speed = max(1.0, dur_raw / (DUR - 0.8))   # atempo; si pasa de ~1,35, recortar el guion y regenerar
```

3. `timings.json`: repartir la duración efectiva entre frases **en proporción a sus caracteres**, con offset 0,4 s. La última frase se estira hasta `DUR - 0,3`. Generar `subtitulos.srt` desde los mismos timings (función `srt_time` de los scripts usados).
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
python3 -m zipfile -c video-<tema>.zip video-<tema>     # zip en la raíz del repo
git add video-<tema> video-<tema>.zip
git commit -m "Agregar video: <título> (<DUR> s, <estilo>)"
git push origin <rama-de-la-sesión>
gh api "repos/yzynadi-lab/ypjhhg/contents/video-<tema>.zip?ref=<rama>" --jq '.size'   # verificar que subió
```

Links para el usuario (rama = la de la sesión, ej. `arena/0d479fcb-ypjhhg`):

- Zip: `https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/<rama>/video-<tema>.zip`
- Carpeta: `https://github.com/yzynadi-lab/ypjhhg/tree/<rama>/video-<tema>`
- MP4: `https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/<rama>/video-<tema>/<tema>.mp4`

Y `present_file` sobre el MP4 para que lo vea al instante. En el mensaje de entrega: título, duración, qué se ve por escena, specs verificadas, los 3 links y qué trae la carpeta. Nada de commit a otras ramas ni PRs salvo que se pidan.
