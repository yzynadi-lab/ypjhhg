---
name: animacion_nijima
description: CUENTAS-V2 — Si el usuario indica Cuenta 1–7, seleccionar obligatoriamente su personaje aprobado antes de usar cualquier receta; Cuenta 3 es melena oscura y campera violeta, no el original. Genera videos cortos verticales (10–30 s) con animación 3D chibi suave ALTA CALIDAD estilo reels de Instagram — cabeza esférica sombreada por normales, pelo casco con mechón, torso negro redondeado, habitación minimalista y subtítulos bold con caja roja — render directo 720×1280 con supersampling 2× (nada pixelado/borroso), voz en español sincronizada por palabra; el MP4 se entrega por Google Drive y no se conserva en GitHub. Por defecto cambia de escena cada 6 s y superpone tres imágenes web del tema que cambian cada 5 s. Incluye Cuentas 1–7 con personajes fijos aprobados; «con la cuenta N» selecciona su identidad. Invócala como /animacion_nijima cuando pidan una animación «tipo Instagram/reel», «chibi 3D», «estilo HD» o «esas capturas». NO uses las recetas 2D de 540×960 de otras skills para este estilo: se ve mala.
---

# /animacion_nijima — Animación 3D chibi suave (estilo reel, calidad HD)

<!-- CUENTAS-V2: PRIORIDAD DE ENTRADA -->
## OBLIGATORIO ANTES DE GENERAR: Cuenta 1–7

**Si el pedido incluye una cuenta, esta regla prevalece sobre todos los personajes de los ejemplos.** Cuenta 1: castaño/remera negra. Cuenta 2: rulos/anteojos/buzo mostaza. **Cuenta 3: melena oscura/campera violeta/remera clara, NUNCA el personaje original.** Cuenta 4: rubio/campera de jean. Cuenta 5: pelirrojo/pecas/remera verde. Cuenta 6: rodete/aros/suéter bordó. Cuenta 7: canoso/barba/camisa azul.

Leer **`../CUENTAS.md`** y `../animacion_nijima/cuentas/README.md` antes del guion. Abrir el JPG aprobado, guardar `personaje.json` con el selector y hacer que **el renderer consuma ese perfil**. Comprobar un frame de la escena real antes del render largo y volver a comprobarlo en el MP4 final. Etiquetar un video «Cuenta 3» no cambia al personaje.

**Sin catálogo, JPG o constructor: DETENERSE. No sustituir por Cuenta 1.** Cargar el paquete completo **`skills-cuentas-v2.zip`**, que incluye todas las dependencias. No generar un video si el pedido de video aparece solo como ejemplo de cómo usar la skill.

<!-- /CUENTAS-V2 -->


Skill creada de los videos **«Cansado de dormir»** (`video-duermen-mucho/`) y **«No es flojera»** (`video-depresion/`): el usuario confirmó que **esta** es la calidad que quiere. Reproduce este resultado, no algo «parecido pero más borroso».

## Cuentas — siete personajes fijos

**Asignación aprobada por el usuario.** Si el pedido dice «con la cuenta 1», «cuenta 2», … «cuenta 7», usar el protagonista de esa cuenta en todas las escenas. No elegir un personaje al azar ni conservar la cuenta del video anterior cuando se indicó otra.

| Cuenta | Identidad permanente |
|---|---|
| **Cuenta 1** | Castaño con mechón, remera negra: el personaje original. |
| **Cuenta 2** | Rulos negros, anteojos redondos y buzo mostaza. |
| **Cuenta 3** | Melena oscura, raya al costado, campera violeta y remera clara. |
| **Cuenta 4** | Rubio hacia arriba, campera de jean y remera marfil. |
| **Cuenta 5** | Pelirrojo ondulado, pecas, remera verde y pantalón beige. |
| **Cuenta 6** | Rodete oscuro, aros pequeños y suéter bordó. |
| **Cuenta 7** | Canoso con barba corta y camisa azul de mangas dobladas. |

**Ejemplo:** «Haz un video de qué es el amor con la cuenta 1» → video sobre el amor con el personaje castaño de remera negra. El tema no cambia su identidad. Una frase presentada solo como ejemplo no es un encargo de producción.

Antes de escribir el guion, leer [`cuentas/README.md`](cuentas/README.md), seleccionar el perfil de [`cuentas/perfiles.json`](cuentas/perfiles.json) y abrir su JPG de `cuentas/jpg/`. Guardar la selección con `cuentas/seleccionar.py --cuenta N --salida video-<tema>-cuenta-N/personaje.json` (crear primero la carpeta del proyecto). Esa identidad se incluye en el ZIP del video. Si falta la cuenta en un pedido de este sistema o es inválida, preguntar; no inventar una asignación.

Se pueden cambiar expresiones, movimientos y escenas; **no cambiar automáticamente peinado, ropa, colores, tono de piel o accesorios**. La cuenta no selecciona una voz ni autoriza publicar en redes sociales. Para cambios permanentes de diseño pedir confirmación y conservar los originales.

El constructor de las siete identidades y su core están incluidos en `cuentas/`. Es una base de diseño por capas, no un rig animado completo: adaptar los movimientos pertinentes al guion sin reemplazar al protagonista por una imagen fija. Las referencias de cuenta prevalecen sobre la remera negra y el pelo castaño de los ejemplos genéricos; las reglas de calidad HD se mantienen para las siete.

## ⚠️ Calidad HD — REGLAS OBLIGATORIAS (definen el resultado)

Si saltas alguna, el video se verá peor que los ejemplos. El usuario nota la diferencia y la rechaza:

1. **Render DIRECTO a 720×1280 con supersampling 2× y LANCZOS al bajar.** Prohibido renderizar a 540×960 y hacer upscale (eso se ve blando/pixelado — es exactamente el fallo que el usuario rechazó en otro chat).
2. **Sombreado real:** cabeza = esfera sombreada por normales con numpy (luz difusa + especular + alisado de borde), torso con degradado diagonal, brazos en cápsula con contorno y luz. Nada de círculos/rectángulos planos de PIL.
3. **Empieza COPIANDO un render de ejemplo** (`scripts/render_chibi_3d.py` o `scripts/render_ejemplo_nube_sol.py`) y adapta solo `TL`, paleta y escena. **Nunca reescribas el render desde cero** — los ejemplos ya tienen resueltos sombras, capas, rigs y bugs.
4. **Loop de revisión obligatorio:** renderiza → recorta y amplía a ×2 en `/tmp` **mínimo 4 frames clave** (inicio/acción/clímax/final) y míralos con `read_file` → corrige → re-renderiza. 2–3 vueltas es normal. Sin esta fase los bugs (ojos en el pelo, personaje flotando) pasan al video final.
5. **Voz:** mide la actividad real del wav; `atempo` **objetivo ≤ 1,30, nunca > 1,35**. El TTS varía entre muestras (1,8–2,2 palabras/s): si sale lento, **regenera el mismo texto** hasta conseguir muestra buena.
6. **Subtítulos estilo reel:** bold MAYÚSCULAS, contorno negro grueso, **caja roja** en la palabra clave (`"hl"` en timings.json), `--text-y 1000` (sobre la manta, nunca tapa la cara), `\n` para partir líneas largas.
7. **Verifica el MP4 final:** duración exacta, 720×1280, 24 fps y frames **del MP4** con `-i archivo -ss <t>` (el `-ss` va DESPUÉS de `-i`). Revisa los frames de ambos lados de cada corte y cambio de fotografías, además de subtítulos y escena ya codificados.
8. **Entrega** por el flujo de `Skill Universal/`: carpeta + zip sin MP4 → **sube el MP4 a Google Drive**, publica el enlace y compruébalo → **después elimínalo del repo** (`git rm`) y anota el enlace de Drive en el README. Instrucción vigente del usuario (2026-12-09): cada video generado se agrega a Drive y luego se elimina de la raíz de GitHub; nunca antes de que la copia en Drive esté verificada.
9. **Escenas y movimiento:** cambia de escena cada 6 s (6, 12, 18…) y mantén movimientos naturales pertinentes al tema en cada escena. El tramo final puede durar menos de 6 s.
10. **Tres imágenes referenciales:** sobre el video terminado, coloca tres fotos web del tema siguiendo `referencia/imagenes_superpuesta_oficial.png`. Cambia las tres por otras distintas cada 5 s, independientemente de los cortes de escena. Conserva fuentes y licencias. Estas reglas son por defecto, salvo indicación explícita distinta del usuario.

## 📸 Referencia visual — MIRA ESTAS IMÁGENES ANTES DE ANIMAR

Abre con `read_file` las dos capturas y el PNG oficial de esta carpeta. Usa las capturas como guion visual (paleta, proporciones, caras, subtítulos) y el PNG para la fila de fotos:

- `referencia/Screenshot_2026-12-08-10-17-40-967_com.instagram.android.jpg`
- `referencia/Screenshot_2026-12-08-10-17-49-569_com.instagram.android.jpg`
- `referencia/imagenes_superpuesta_oficial.png` — disposición oficial de las tres fotografías pequeñas.

Claves: chibi de **cabeza esférica grande** con pelo castaño tipo casco y mechón, ojos negros grandes con brillo, torso negro redondeado, brazos delgados de piel, **sombreado suave tipo Blender** (luz cálida desde arriba-izquierda, brillo especular), pared azul + cama con manta morada + piso de madera + mesita con reloj, subtítulos bold con caja roja.

## Archivos

| Archivo | Qué trae |
|---|---|
| `scripts/render_chibi_3d.py` | Render ejemplo A («Cansado de dormir»): alarma, sobresalto, bostezo, cabeceos, siesta con Zzz, manta por capas |
| `scripts/render_ejemplo_nube_sol.py` | Render ejemplo B («No es flojera»): boca `sad` + cejas `sad`, encorvado, **nube/lluvia/sol** que se abre con la palabra clave |
| `scripts/overlay_subs_reel.py` | Subtítulos estilo reel original con resaltado rojo (`hl`); conservado |
| `scripts/overlay_subs_reel_hd.py` | Variante compatible que alinea con precisión la caja roja y permite render paralelo |
| `scripts/cronologia_video.py` | Planifica por separado los cortes de 6 s y los cambios de fotos de 5 s |
| `scripts/agregar_imagenes_referenciales.py` | Añade los grupos de tres fotos después de terminar el video base |
| `referencia/*.jpg` | Las 2 capturas de Instagram que definen el estilo |
| `referencia/imagenes_superpuesta_oficial.png` | Referencia exacta para posición y tamaño de las imágenes |
| `tests/` | Pruebas de cronología, fotos, subtítulos y referencia oficial |

El paquete portable completo y recomendado es **`skills-cuentas-v2.zip`**. Los nombres habituales `animacion_nijima.zip`, `animacion_nijima-cuentas.zip`, `Skill Universal.zip`, `Skill Universal-cuentas.zip` y `skill.zip` ahora contienen el mismo conjunto autocontenido de skills, catálogo, referencias y constructores. Las versiones anteriores se conservan en `versiones-anteriores-skills/pre-cuentas-v2/`.

Los renders comparten: fondo pre-renderizado y cacheado, esfera por normales, pelo con fleco ondulado y laterales afilados, torso con cadera que nunca asoma bajo la manta, brazos en cápsula, manta en 2 capas (el doblez se dibuja DESPUÉS del personaje), supersampling 2× + LANCZOS.

## Composición nueva sin perder el estilo

- La **escena chibi animada** cambia a 6, 12, 18… s; planificar gestos, pasos, respiración, miradas u otros movimientos naturales en cada plano. Para 20 s: `0–6`, `6–12`, `12–18`, `18–20`.
- Las fotos cambian a 5, 10, 15… s con su propio reloj. Para 10 s son dos grupos de tres imágenes distintas; para 20 s son cuatro grupos. El último grupo puede ser más corto.
- En una fila arriba, **imagen 1 grande a la izquierda, imagen 2 mediana al centro, imagen 3 pequeña a la derecha**, alineadas por abajo; de derecha a izquierda crecen. En 720×1280 los rectángulos `(x,y,ancho,alto)` son `(14,62,268,180)`, `(306,108,196,134)` y `(532,130,158,112)`, todos con base `y=242` y borde fino. No tapar caras, acción ni subtítulos.
- Buscar fotos relacionadas con el tema/narración, comprobar página exacta y licencia, guardar archivos y documentar autor si aparece. Cada grupo cambia las tres fotos, sin reordenar las mismas. Si no hay fuentes con derechos claros, pedir material o permiso.
- `python3 animacion_nijima/scripts/cronologia_video.py --duracion 20` da los límites de escena y de fotos en segundos y frames. El montaje es una pasada al final y no cambia la coreografía, la voz ni los subtítulos; consultar `Skill Universal/pipeline-produccion.md` §2 y §5 para fuentes, manifiesto y montaje.
- Los ayudantes de cronología, montaje y subtítulos HD son copias idénticas de los de `Skill Universal/scripts/`; si se mejoran, mantener ambos conjuntos sincronizados. Los renders y subtítulos originales quedan intactos.

## Cuándo se usa

Cuando pidan animación **estilo reel de Instagram / chibi 3D / «como las capturas» / «calidad HD»**. Para flat vector, 2D articulado o 3D low-poly, usa las recetas de `Skill Universal/` (otro estilo, otra skill).

## Flujo completo

### 0. Seleccionar cuenta si se solicita

Aplicar la sección **Cuentas** antes del guion. Dejar constancia del perfil en `personaje.json`; no reinterpretar su diseño por el tema del video.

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
DUR = 10.0  # reemplazar por la duración pedida
with contextlib.closing(wave.open("voz.wav")) as w:
    assert w.getnchannels() == 1 and w.getsampwidth() == 2  # PCM mono de 16 bits
    fr = w.getframerate(); dur_raw = w.getnframes()/fr
    data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
win = int(fr*0.05)
env = np.abs(data[:len(data)//win*win].reshape(-1, win)).max(axis=1)
act = np.where(env > 300)[0]
if not len(act):
    raise ValueError("No se detectó voz")
t0 = act[0]*0.05
act_dur = (act[-1]+1)*0.05 - t0
atempo = max(1.0, act_dur / (DUR - 0.8))
delay = max(0, round(400 - 1000 * t0 / atempo))
print(f"DUR={DUR} SPEED={atempo:.6f} DELAY={delay} ms; actividad={act_dur:.2f} s")
```

3. `atempo` ≤ 1,30 objetivo; **> 1,35 → no sirve** (recorta guion o regenera). Guarda la muestra buena antes de probar otra (`cp voz.wav voz_bueno.wav`; si la nueva es peor, restaura y **borra** el duplicado antes de commitear).
4. Si la voz se acelera con `SPEED`, calcula `DELAY = max(0, round(400 − 1000 × t0 / SPEED))` ms. Define `DUR`, `SPEED` y `DELAY` en el shell con los resultados medidos para el encode de §7. Regenera las marcas de tiempo con `asetpts` antes y después de `adelay` y comprueba la actividad del audio final.

### 4. Timings y coreografía

`timings.json` se puede estimar inicialmente por fracciones de palabra: `start = 0.4 + (DUR−0.8) × palabras_acum/total`; última frase hasta `DUR−0.4`. Esta fórmula es aproximada: escuchar la voz y comprobar y corregir las marcas antes de afirmar sincronía palabra por palabra. Sincroniza `TL` del render con las palabras reales (clímax visual dentro de su frase) y genera `subtitulos.srt` desde los mismos timings corregidos. Planifica por separado los cortes de escena de 6 s y los cambios de fotos de 5 s; no muevas uno para coincidir con el otro.

### 5. Render (copia un ejemplo y adapta `TL`)

- Directo 720×1280 @24 fps, SS 2× + LANCZOS. 10 s = 240 frames en `/tmp/frames_<tema>` (nunca al repo).
- `TL` dicta la coreografía con `seg()/smooth()` (ver ejemplos). Cada escena debe verse distinta a 6, 12, 18… s, con movimiento relacionado con la narración; las fotos cambian en sus propios intervalos de 5 s.
- **Bugs ya resueltos — no los reintroduzcas:**
  1. Coordenadas de la cara: **siempre `cy + …` / `cx + …`** (bug real: ojos y boca dibujados sobre el pelo).
  2. Cadera: recorta con `min(…, 1088*SS)` para que no asome bajo la manta.
  3. Manta: doblez dibujado DESPUÉS del personaje (si no, atraviesa o flota).
  4. Mirar frames **ampliados ×2** con `read_file` — a tamaño normal los bugs no se ven.

### 6. Subtítulos

```bash
python3 animacion_nijima/scripts/overlay_subs_reel_hd.py --in /tmp/frames_<tema> --out /tmp/frames_<tema>_sub \
    --timings timings.json --fps 24 --text-y 1000 --font-size 58 --workers 2
```

También se conserva el renderizador original `animacion_nijima/scripts/overlay_subs_reel.py`: acepta los mismos argumentos salvo `--workers`. Su caja roja se mide aproximadamente, así que revisar su alineación si se utiliza. Ambas opciones guardan los frames de salida en `/tmp`.

### 7. Encode del video base y superposición de fotografías

Primero terminar el video base con voz y subtítulos; todavía sin las fotos:

```bash
"$FF" -y -framerate 24 -start_number 0 -i /tmp/frames_<tema>_sub/frame_%04d.png -i voz.wav \
  -filter_complex "[0:v]fps=24,format=yuv420p[v];[1:a]atempo=$SPEED,asetpts=N/SR/TB,adelay=${DELAY}:all=1,asetpts=N/SR/TB,apad,atrim=0:$DUR,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asetpts=N/SR/TB[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -preset medium -crf 17 \
  -c:a aac -b:a 160k -t "$DUR" -movflags +faststart /tmp/<tema>_base.mp4
```

Buscar y guardar tres fotografías por cada tramo de 5 s; crear `video-<tema>/referencias.json` con duración, grupos, archivos, URL y licencia. Las rutas se resuelven respecto del propio manifiesto. Ejemplo para 10 s: sustituir **todos** los archivos, URLs y licencias por los reales.

```json
{
  "duracion": 10,
  "grupos": [
    {"imagenes": [
      {"archivo": "referencias/01.jpg", "url": "https://fuente.ejemplo/01", "licencia": "verificada"},
      {"archivo": "referencias/02.jpg", "url": "https://fuente.ejemplo/02", "licencia": "verificada"},
      {"archivo": "referencias/03.jpg", "url": "https://fuente.ejemplo/03", "licencia": "verificada"}
    ]},
    {"imagenes": [
      {"archivo": "referencias/04.jpg", "url": "https://fuente.ejemplo/04", "licencia": "verificada"},
      {"archivo": "referencias/05.jpg", "url": "https://fuente.ejemplo/05", "licencia": "verificada"},
      {"archivo": "referencias/06.jpg", "url": "https://fuente.ejemplo/06", "licencia": "verificada"}
    ]}
  ]
}
```

El formato completo también está en `Skill Universal/pipeline-produccion.md` §2. Después superponer las imágenes en una pasada:

```bash
python3 animacion_nijima/scripts/agregar_imagenes_referenciales.py \
  --manifiesto video-<tema>/referencias.json --video /tmp/<tema>_base.mp4 \
  --salida video-<tema>/<tema>.mp4 --paneles /tmp/paneles_<tema>
```

Los paneles son transparentes fuera de los tres recuadros; el audio AAC se conserva. Verificar la duración exacta, 720×1280 y 24 fps. Extraer frames **del MP4 final** usando `-i archivo -ss <t>`, y comparar antes y después de cada cambio de fotos (en 5 s: frames 119/120) y corte de escena (en 6 s: 143/144). Mirar imágenes, personajes, subtítulos y audio ya codificados.

### 8. Entrega (ver `Skill Universal/`)

Carpeta + zip sin MP4 → MP4 a Google Drive (enlace verificado) → borrar el MP4 del repo → enlaces de Drive + zip en GitHub + `present_file`. Incluir `personaje.json` y la cuenta elegida en el ZIP cuando corresponda. El preview del sandbox **no le llega al usuario**: el enlace de Drive es el canal del video.

## Definition of done (checklist antes de entregar)

- [ ] Cuenta solicitada resuelta; perfil guardado en `personaje.json` y JPG aprobado revisado
- [ ] Cabello, ropa, colores y accesorios de esa cuenta se mantienen en todos los planos
- [ ] Miré las 2 capturas de estilo y `referencia/imagenes_superpuesta_oficial.png` antes de animar
- [ ] Escenas distintas cada 6 s con movimientos naturales; último tramo parcial si corresponde
- [ ] Tres fotografías referenciales simultáneas de mayor a menor, con fuente y licencia, cambian las tres cada 5 s
- [ ] Render copiado de un ejemplo (no desde cero), directo 720×1280 con SS 2×
- [ ] `atempo` ≤ 1,35 (ideal ≤ 1,30) y voz con buena actividad
- [ ] `TL` sincronizado con `timings.json` (clímax en su palabra)
- [ ] ≥ 4 frames clave mirados **ampliados ×2** y corregidos (2–3 vueltas)
- [ ] Subtítulos con caja roja en la palabra clave, `--text-y 1000`
- [ ] Fotos añadidas al video base en una pasada final; audio preservado
- [ ] MP4 verificado (duración exacta + frames anteriores y posteriores a cambios de 5 y 6 s)
- [ ] MP4 en Google Drive con enlace verificado y retirado del repo; ZIP (sin MP4) en GitHub

## Ejemplos canónicos (estudia sus scripts)

- `video-duermen-mucho/` — «Cansado de dormir» (10 s): alarma/bostezo/cabeceos/siesta.
- `video-depresion/` — «No es flojera» (10 s): tristeza con nube y lluvia → sol con tratamiento.
