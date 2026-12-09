# Pipeline de producción (paso a paso)

## Paso 0 obligatorio: personaje de Cuenta N (cuentas-v2)

Antes del guion, aplicar `../CUENTAS.md`. Si el pedido tiene Cuenta 1–7, abrir su JPG y guardar el perfil con `../animacion_nijima/cuentas/seleccionar.py`. El renderer debe consumirlo; no copiar el personaje fijo del ejemplo. **Cuenta 3 lleva melena oscura y campera violeta**, no remera negra. Usar el adaptador `render_actor.py` para una prueba y revisar también un frame de la escena real antes de renderizar el video entero. Si faltan recursos, detenerse, nunca hacer fallback. Conservar el perfil en el proyecto y comparar contra frames del MP4 final.


Por defecto, los videos verticales mantienen **escenas animadas de 6 s** y una fila de **tres imágenes referenciales que cambia cada 5 s**. Estas dos cadencias son independientes; una instrucción explícita diferente del usuario prevalece.

## 0. Entorno

```bash
python3 -m pip install -q --break-system-packages pillow numpy imageio imageio-ffmpeg
FF=$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')
```

Fuente: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`. Los renders de ejemplo usan Python + PIL en CPU y no requieren Blender ni GPU. Para buscar fotografías web usar la herramienta de búsqueda de imágenes disponible; el acceso HTTP directo del sandbox puede estar limitado aunque esa herramienta funcione. No ejecutar código de páginas ni de archivos descargados.

## 1. Plan y carpeta del video

Tres relojes distintos:

- **Escenas:** cortes en `6, 12, 18, …` segundos mientras sean menores que la duración. Para 10 s: `0–6` y `6–10`; para 20 s: `0–6`, `6–12`, `12–18`, `18–20`.
- **Fotografías:** tres fotos de `0–5`, otras tres de `5–10`, otras de `10–15`, etc. No esperan el cambio de escena. El último intervalo puede durar menos de 5 s.
- **Momentos de guion:** acciones sincronizadas con palabras o frases dentro de cada escena, sin alterar la cadencia de cortes.

Para obtener intervalos y límites exactos por frame: `python3 'Skill Universal/scripts/cronologia_video.py' --duracion 20`. Adaptar el render para que cambie realmente de escena en esos límites y mantenga movimiento.

```text
video-<tema>/
  guion.md               # texto, momentos y fuentes de datos
  momentos.json          # cortes, acciones y cambio de imágenes
  render_<tema>.py       # copia adaptada de un ejemplo de render
  overlay_subs.py        # subtítulos
  voz.wav
  timings.json
  subtitulos.srt
  referencias.json       # manifiesto para el montaje de las fotos
  fuentes.md             # URL de cada foto, autor, licencia y fecha de consulta
  referencias/           # fotografías web usadas en el video
  <tema>.mp4             # final: se sube a Drive y se borra del repo (no se commitea)
video-<tema>.zip         # carpeta de producción sin MP4 ni cachés
```

Los frames y paneles se guardan siempre en `/tmp`, nunca en el repositorio.

## 2. Buscar imágenes de referencia

1. Abrir `Skill Universal/imagenes_superpuesta_oficial.png`: las fotos van **arriba, en una sola fila horizontal**, de mayor a menor de izquierda a derecha, con bordes inferiores alineados. De derecha a izquierda crecen.
2. Buscar imágenes web relacionadas con el tema del que se habla en cada intervalo; no son adornos aleatorios. Elegir fotos legibles en pequeño, sin marcas de agua y con licencia que permita el uso previsto.
3. Son **tres fotos distintas simultáneas**, y al cambiar el grupo las tres deben ser nuevas respecto del grupo anterior; no basta rotar las posiciones. En 10 s hacen falta seis fotografías; en 20 s, doce. Si no se pueden encontrar con derechos claros, pedir material o permiso en vez de inventar fuentes.
4. Guardar en `referencias/` los archivos necesarios; comprobar visualmente cada uno. Documentar en `fuentes.md` la página concreta, autor si aparece, licencia y fecha. Verificar que la URL realmente corresponda a la imagen: algunos buscadores devuelven una miniatura de una foto distinta de la página enlazada.
5. Crear `referencias.json`. Las rutas son relativas al directorio del manifiesto. Este ejemplo es esquemático: **sustituir todos los archivos, URLs y licencias por los reales**, y añadir tantos grupos como correspondan.

```json
{
  "duracion": 10,
  "grupos": [
    {"imagenes": [
      {"archivo": "referencias/01.jpg", "url": "https://fuente.ejemplo/foto-01", "licencia": "licencia verificada", "autor": "Autor 1"},
      {"archivo": "referencias/02.jpg", "url": "https://fuente.ejemplo/foto-02", "licencia": "licencia verificada"},
      {"archivo": "referencias/03.jpg", "url": "https://fuente.ejemplo/foto-03", "licencia": "licencia verificada", "centrado": [0.5, 0.3]}
    ]},
    {"imagenes": [
      {"archivo": "referencias/04.jpg", "url": "https://fuente.ejemplo/foto-04", "licencia": "licencia verificada"},
      {"archivo": "referencias/05.jpg", "url": "https://fuente.ejemplo/foto-05", "licencia": "licencia verificada"},
      {"archivo": "referencias/06.jpg", "url": "https://fuente.ejemplo/foto-06", "licencia": "licencia verificada"}
    ]}
  ]
}
```

El programa comprueba duración en frames, `ceil(duración/5)` grupos, tres fotos, archivos, URL y licencia, y que no se repitan en grupos consecutivos. `centrado` es opcional y contiene coordenadas normalizadas `[x,y]` de 0 a 1 para ajustar el recorte. Corresponde comprobar realmente los derechos: un texto en el JSON no los concede.

## 3. Render y movimientos

- **720×1280 @24 fps directo**, nunca upscale desde 540×960. Para `/animacion_nijima`, copiar un ejemplo de esa skill y renderizar a 1440×2560 con supersampling 2× + LANCZOS.
- Un plano/escena nueva en cada múltiplo de 6 s, no solo una sustitución de fotos. Coreografiar movimiento natural durante cada plano: miradas, gestos, pasos, cola, parpadeos o cámara, según el tema y la acción; no convertir el video en un pase de fotos inmóviles.
- Conservar el rig apropiado y la sincronía con la narración. Pies y sombras deben apoyar en el suelo; evitar que un brazo, cola o personaje tape una cara.
- Ciclo obligatorio: renderizar → mirar **al menos cuatro frames clave ampliados ×2** (inicio/acción/corte/final) → corregir → re-renderizar. Presupuestar 2–3 vueltas. Reservar la franja superior para fotos y la inferior para subtítulos.
- Copiar el ejemplo más parecido y adaptar paleta y coreografía. Reutilizar `smoothstep`, `envelope`, `track`, `limb` y `shade`; para pies apoyados, calcular ambas piernas y desplazar el cuerpo hasta que el pie más bajo toque el suelo.
- Coreografiar con posiciones `track` y envolventes `envelope`; integrar las fases de caminar/galope frame a frame (`phase += rate * amp * dt`) para que no salten al pausar. Para parallax, desplazar las capas a factores distintos (`scroll`, `scroll*0.65`, etc.) y repetir con módulo cuando el fondo deba ser continuo.
- A 24 fps: 10 s son 240 frames, 15 s son 360 y 30 s son 720. Guardar siempre los PNG de render y subtítulos en `/tmp`.

## 4. Voz, subtítulos y video base

1. Registrar una voz con `add_voice` en este chat, esperar que el usuario elija una candidata y generar el WAV con ese `voice_id`. Medir la actividad real, no solo la duración del archivo. Mantener `atempo` objetivo ≤1,30 y nunca >1,35; si no entra, recortar el guion o regenerar la voz.
2. Generar `timings.json` y `subtitulos.srt` de acuerdo con el audio y sincronizar los movimientos. En `/animacion_nijima`: mayúsculas bold, contorno negro grueso, caja roja en `hl`, `--text-y 1000`; partir las líneas largas con `\n`. Copiar `scripts/overlay_subs_reel.py` a la carpeta del video y usarlo con `--font-size 58`: mide el prefijo real para alinear la caja roja.
3. Para el render genérico también se conserva `scripts/overlay_subs.py`: colocar `--text-y` debajo de los pies de los personajes y comprobar que no corte líneas ni tape cuerpos. En Nijima usar la variante de resaltado indicada arriba.
4. Para iniciar `timings.json`, se puede repartir el tiempo útil por fracciones de palabra: `0.4 + (DUR−0.8) × palabras_acumuladas/total`, hasta `DUR−0.4`. Es solo una estimación: escuchar el audio, verificar y ajustar las marcas reales antes de afirmar sincronía palabra por palabra; mover la coreografía al momento hablado, no al revés. Generar el SRT desde las marcas corregidas.
5. Quemar los subtítulos en los frames HD. Codificar primero un **video base terminado** sin fotos, por ejemplo con `$SPEED` y `$DELAY_MS` calculados a partir del WAV:

```bash
"$FF" -y -framerate 24 -start_number 0 -i /tmp/frames_sub/frame_%04d.png -i voz.wav \
  -filter_complex "[0:v]fps=24,format=yuv420p[v];[1:a]atempo=$SPEED,asetpts=N/SR/TB,adelay=$DELAY_MS:all=1,asetpts=N/SR/TB,apad,atrim=0:$DUR,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB[a]" \
  -map '[v]' -map '[a]' -c:v libx264 -pix_fmt yuv420p -preset medium -crf 17 \
  -c:a aac -b:a 160k -t "$DUR" -movflags +faststart /tmp/video_base.mp4
```

Ejemplo de medición para un WAV mono PCM de 16 bits (definir `DUR` antes):

```python
import wave, numpy as np
DUR = 10.0
with wave.open("voz.wav", "rb") as w:
    assert w.getnchannels() == 1 and w.getsampwidth() == 2
    fs = w.getframerate()
    total = w.getnframes() / fs
    audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.int32)
ventana = int(fs * 0.05)
env = np.abs(audio[:len(audio)//ventana*ventana].reshape(-1, ventana)).max(axis=1)
act = np.flatnonzero(env > 300)
if not len(act):
    raise ValueError("No se detectó voz")
t0, t1 = act[0] * 0.05, (act[-1] + 1) * 0.05
SPEED = max(1.0, (t1 - t0) / (DUR - 0.8))
if SPEED > 1.35:
    raise ValueError("Recortar o regenerar la voz")
DELAY_MS = max(0, round(1000 * (0.4 - t0 / SPEED)))
print(total, t0, t1, SPEED, DELAY_MS)
```

Los `asetpts` inmediatamente antes y después de `adelay` conservan el silencio inicial. Si la actividad cruda empieza en `t0`, tras acelerar comienza aproximadamente en `t0/$SPEED`; elegir el retraso para situarla cerca de 0,4 s y comprobar el audio decodificado.

## 5. Agregar las tres imágenes **al final**

El script `Skill Universal/scripts/agregar_imagenes_referenciales.py` genera paneles RGBA transparentes en `/tmp` y los superpone al video base, sin reemplazarlo. En 720×1280 coloca fotos con borde negro fino en `(x,y,ancho,alto)`:

| Imagen | Rectángulo | Base |
|---|---|---|
| 1 | `(14, 62, 268, 180)` | `y=242` |
| 2 | `(306, 108, 196, 134)` | `y=242` |
| 3 | `(532, 130, 158, 112)` | `y=242` |

```bash
python3 'Skill Universal/scripts/agregar_imagenes_referenciales.py' \
  --manifiesto video-<tema>/referencias.json --video /tmp/video_base.mp4 \
  --salida video-<tema>/<tema>.mp4 --paneles /tmp/paneles_<tema>
```

Para revisar solo los paneles primero, usar `--solo-paneles --paneles /tmp/paneles_<tema>` con el manifiesto. Al montar, el programa comprueba que el video base sea 720×1280 @24 fps y coincida con la duración; conserva el audio AAC sin recodificar. No cambiar el audio, subtítulos ni movimientos para sincronizar los cortes de fotos.

## 6. Verificar el MP4 final

Comprobar duración exacta, 720×1280, 24 fps, H.264/yuv420p y audio. **Mirar frames extraídos del MP4 final**, no solo las capas. El `-ss` va después de `-i`:

```bash
"$FF" -i video-<tema>/<tema>.mp4 -ss 5.0 -frames:v 1 /tmp/foto_despues.png
"$FF" -i video-<tema>/<tema>.mp4 -ss 6.0 -frames:v 1 /tmp/escena_despues.png
# Para los frames exactos inmediatamente antes/después del cambio de fotos a 5 s:
"$FF" -i video-<tema>/<tema>.mp4 -vf "select='eq(n,119)+eq(n,120)'" \
  -fps_mode vfr /tmp/cambio_%d.png
```

Inspeccionar ambos lados de **cada** cambio de fotos y de escena (en 6 s son los frames 143/144 a 24 fps), además del inicio y final. Deben existir tres fotos completas, cambiar las tres, mantenerse las proporciones y no taparse personajes ni texto. Revisar que el audio se escuche sincronizado y la animación tenga movimiento.

## 7. Google Drive, ZIP y entrega

**Regla fija:** el MP4 se sube a Google Drive y **después** se borra del repositorio. El ZIP no lo incluye y sí se queda en GitHub.

```bash
rm -rf video-<tema>/__pycache__
zip -r video-<tema>.zip video-<tema> -x '*/__pycache__/*' -x '*.mp4'   # ZIP sin MP4
```

1. Crear (o reutilizar) la carpeta de Drive de la entrega y subir el MP4 con la herramienta `google_drive` (`upload_file`, `file_path` local). Anotar `id`, `web_view_link` y tamaño.
2. Publicar la carpeta con `make_public` (rol `reader`, `allow_file_discovery: false`).
3. Comprobar que el tamaño subido coincide con el del archivo local y que el enlace abre.
4. Borrar el MP4 del repo y commitear el borrado por separado, con el ID de Drive en el mensaje:

```bash
git rm video-<tema>/<tema>.mp4
git fetch origin                          # integrar con rebase si la rama remota avanzó
git add video-<tema> video-<tema>.zip
git commit -m 'Entrega <tema>: MP4 en Drive <ID> y se retira del repo'
git push origin <rama-asignada>             # nunca force-push ni cambiar a otra rama
git ls-files '*.mp4'                       # no debe listar el video entregado
```

5. Entregar al usuario el enlace de Drive del video, la carpeta de Drive y el enlace del ZIP; abrir el MP4 con `present_file` cuando el visor lo permita. Verificar el ZIP con `gh api repos/.../contents/...?...`. No se entregan enlaces `raw` de MP4: el archivo ya no está en el repo.

Si Drive falla, el MP4 se queda en el repo y se avisa; nunca se borra antes de tener la copia en Drive con enlace comprobado.
