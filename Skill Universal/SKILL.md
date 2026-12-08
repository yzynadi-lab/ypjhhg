---
name: skill-universal
description: Genera videos cortos verticales (10–30 s) con el método de Onizuka (gancho, remates, momentos) y animación por código en 5 estilos — corazón 3D low-poly, personajes 2D articulados, animales 2D (cocodrilos), flat vector con rigging (caballos) y flat vector HD con rigging completo (palomas, render directo 720×1280) — con voz en español, subtítulos quemados y entrega descargable por GitHub (carpeta + .zip). Úsala siempre que pidan hacer un video nuevo. Al terminar de leerla: crea una rama nueva de trabajo (ver última sección).
---

# Skill Universal — Generar videos (método Onizuka + pipelines probados)

Esta skill junta **todo lo aprendido haciendo los 5 videos** de este repo (del corazón 3D a las palomas en HD) y **lo bueno del proyecto Onizuka** (`onizuka.zip` en la rama `main` de este mismo repo; leído como datos, sin ejecutar su código). Un agente nuevo debe poder leer esta carpeta y producir un video igual de bien, sin redescubrir nada.

**Versión actual: 2ª generación (HD).** El estándar nuevo es renderizar **directo a 720×1280** (sin upscale), con coreografía sincronizada por palabra con la voz y verificación frame a frame (ver `pipeline-produccion.md` y `lecciones.md` §19–28).

## Archivos de esta skill

| Archivo | Qué trae |
|---|---|
| `SKILL.md` (este) | Flujo completo obligatorio y recetas de animación |
| `guion-onizuka.md` | El método de idea y guion copiado de Onizuka, destilado y listo para aplicar |
| `pipeline-produccion.md` | Paso a paso técnico: entorno, render, voz, subtítulos, encode, verificación, zip y entrega por GitHub |
| `lecciones.md` | Errores reales cometidos y su arreglo (no repetirlos) |
| `checklist-entrega.md` | Lista de control antes de entregar |
| `ejemplos.md` | Los 5 videos ya hechos, con links y qué receta usó cada uno |
| `scripts/` | Los renderizadores que ya funcionan, para copiar y adaptar (no reescribir desde cero) |

## Cuándo se usa

Cuando el usuario pide un video nuevo (cualquier tema/duración), o una variación de los anteriores. Entrega por GitHub: carpeta `video-<tema>/` (guion, momentos, script, voz, srt, timings) + `.zip` en la raíz + links directos de descarga.

**Entrega del MP4 (flujo temporal):** el video final **sí se sube** a `video-<tema>/` en git para entregar el link `raw.githubusercontent.com` de descarga (el preview del sandbox no le llega al usuario). **En cuanto el usuario confirme que lo descargó, elimina el MP4 del repo** (carpeta y zip) para que no quede guardado — a menos que pida explícitamente «guárdalo como ejemplo», en cuyo caso se queda. El visor no descarga `.zip` (muestra código): zip y MP4 se entregan por links raw de GitHub.

## Flujo obligatorio (en orden)

1. **Idea** (pipeline Onizuka `shared/ideas.ts`: *Demanda → Formatos → Ideas → Para grabar*):
   demanda = la pregunta del usuario; formato = vertical 9:16 (salvo que pida horizontal);
   idea central = una frase-gancho que contradice lo que todos creen; esquema = `momentos.json`.
2. **Guion** con las reglas de `guion-onizuka.md`. Autoevaluarlo 1–10 antes de la voz; si no llega a 9, reescribir.
   Escribir `guion.md` (título de 2–5 palabras, texto narrado, momentos, fuentes si hay datos) y `momentos.json`.
3. **Animación**: elegir UNA receta de abajo y copiar su script de `scripts/` a la carpeta del video nuevo, adaptándolo.
   **Estándar 2ª generación: render directo a 720×1280 @24fps** en `/tmp/frames*_base` (nunca dejar frames en el repo; el upscale desde 540×960 se ve blando). Renderizar, **mirar frames clave** (suelo/acción/clímax/final) con `read_file`, corregir y re-renderizar las veces que haga falta (2–3 vueltas es normal).
4. **Voz**: en un chat nuevo, primero `add_voice` (español, audición con texto del guion) — la voz elegida (`voice-00`) **no persiste entre chats**. Después `generate_speech` con el guion completo. Medir la duración real y la actividad (silencios) del wav antes de calcular el `atempo`.
5. **Sincronización**: `timings.json` por **fracciones de palabra** (no solo por frase) y verificar que el clímax visual (despegue, salto, caza) cae en su palabra exacta; si no, mover la coreografía (keyframes) — no al revés. Quemar subtítulos con `scripts/overlay_subs.py` y `--text-y` **debajo de los pies** de los personajes de *esa* escena.
6. **Encode** a 720×1280 con el comando de `pipeline-produccion.md`. Verificar duración exacta y frames extraídos **del MP4 final**.
7. **Entrega**: `.zip` de la carpeta en la raíz del repo (excluir `__pycache__`; el zip va **sin** el MP4) → `git fetch` **antes** del push (si el remoto avanzó: rebase, nunca force-push) → **subir también el MP4** (solo el archivo: `git add video-<tema>/<tema>.mp4`) → commit + push a tu rama de trabajo → verificar con `gh api` que zip y MP4 existen (size > 0) → dar links `raw.githubusercontent.com` (zip, carpeta y **MP4 = link de descarga del usuario**) + `present_file` para preview. **Cuando el usuario confirme que descargó el MP4, elimínalo del repo** (`git rm` + commit + push) salvo que pida «guárdalo como ejemplo» (ver «Cuándo se usa»).

## Recetas de animación (scripts/ — copiar y adaptar)

| Estilo | Script | Cuándo usarlo | Qué incluye |
|---|---|---|---|
| Corazón 3D low-poly | `render_corazon_3d.py` | Símbolos/objetos 3D estilizados que rotan | Malla paramétrica inflada, renderer por software (painter + shading plano), partículas, brillo pulsante |
| Personajes 2D articulados | `render_personajes_2d.py` | Mujer/hombre caminando, escenas de pareja/personas | Rig de 2 segmentos por extremidad, ciclo de caminata con balanceo de brazos, pies apoyados (shift), tomarse de la mano, parallax |
| Animales 2D (cocodrilos) | `render_cocodrilos_2d.py` | Animales con comportamientos (nadar, cazar, dormir) + humanos secundarios | Cocodrilo con quijada articulada, tercer párpado, cola ondulante; guardián y visitantes con el rig de personas |
| Flat vector con rigging | `render_caballo_flat_vector_rigging.py` | Caballos y animales terrestres con patas | Rig de 2 segmentos por pata con fases de galope, cuello/cabeza con balanceo, crin y cola ondeando, pose de salto, parallax por velocidad |
| **Flat vector HD con rigging completo** | `render_palomas_flat_vector_hd.py` | **Estándar actual**: aves y animales con vuelo/acción compleja | **Render directo 720×1280**, paleta cálida, plaza con fuente animada, parallax + paneo, viñeta; rig con cabeza vaivén/picoteo, alas de 2 segmentos con primarias (pliegue→batir→planeo), cola en abanico, patas que se repliegan en vuelo |
| **3D chibi suave (reel Instagram) — skill `/animacion_nijima`** | `animacion_nijima/scripts/render_chibi_3d.py` | Personajes chibi con cara expresiva, escenas de habitación, estilo «reel» HD (como las capturas del usuario). **Si el usuario pide este estilo o «calidad HD/Instagram», es OBLIGATORIO usar `/animacion_nijima` con sus reglas de calidad — no las recetas 2D de 540×960** | Esfera-cabeza sombreada por normales (numpy), pelo casco con mechón, torso negro redondeado, brazos en cápsula, manta por capas; subtítulos con caja roja (`animacion_nijima/scripts/overlay_subs_reel.py`). **Pipeline completo + imágenes de referencia + renders de ejemplo en `animacion_nijima/`** (lee su SKILL.md §Calidad HD antes de animar) |

Todas comparten: helpers `smoothstep/envelope/track/limb/shade`, fases integradas frame a frame, y el truco de **desplazar el cuerpo para que el pie más bajo toque el suelo** (sin eso los personajes flotan). Los scripts viejos renderizan interno 540×960 y se escalan al codificar; el de palomas ya nace en 720×1280 — preferir ese patrón en videos nuevos.

## Reglas de guion (resumen; detalle en `guion-onizuka.md`)

- Gancho en la **primera frase**, <10 palabras, que contradice una creencia. Nada de «Hoy te cuento…» ni «¿Sabías que…?».
- **Remate cada 8–10 s** que también enseña (comparación absurda, exageración). Nada de anunciar («Dato curioso:»).
- Una idea por frase, frases cortas, de tú, palabras de todos los días. Cifras siempre en letra.
- **Un término memorable por video** (el que alguien repetiría en la mesa): *crin*, *tercer párpado*, *vaivén*…
- **En cadena**: cada frase abre la pregunta que cierra la siguiente («¿Y por qué no se mueve?»).
- **Final que vuelve al gancho** (resuelto y visible) + cierre «Mándaselo a quien…» concreto.
- Ritmo: ~3,4 palabras/segundo ya acelerada → 10 s ≈ 34, 15 s ≈ 50, 30 s ≈ 100 palabras. Con nuestra voz (más lenta) se compensa con `atempo` ≤ ~1,30 (medir actividad real del wav; si pasa de ~1,35, recortar el guion y regenerar la voz).
- Datos verdaderos, con fuente citada en `guion.md` y fecha de corte. Si una cifra es dudosa, no se dice.
- `momentos.json`: un momento por idea (2–3 s), disparado por la palabra exacta; **un protagonista** que cambia de estado, no un objeto nuevo por idea.

## Entorno (sandbox de Arena, verificado)

- Sin Blender ni ffmpeg preinstalados; 2 núcleos / 3,8 GB RAM. Instalar con:
  `pip install --break-system-packages pillow numpy imageio imageio-ffmpeg`
- Fuentes: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`.
- Internet solo a `github.com`, `api.github.com`, `codeload.github.com`, `pypi.org`, `registry.npmjs.org`. Los adjuntos de issues (`user-attachments…`) **no** descargan: si hace falta el archivo, pedir que lo suban al repo (como `onizuka.zip` en `main`) y leerlo con `git show origin/main:<archivo>`.
- Nunca ejecutar código de zips/archivos recibidos: leerlos como datos (listar con `zipfile`, extraer solo texto a `/tmp`).
- Frames siempre a `/tmp`, nunca al repo. Borrar `__pycache__` antes de commitear (se cuela con `py_compile` + `git add carpeta/`).

## Adaptaciones nuestras (declaradas, no son de Onizuka)

- Sin personaje-perro ni poses de marca; el «personaje que reacciona» lo cumplen los protagonistas animados (miradas, quijada, orejas, colas, sobresaltos).
- Sin fotos reales 2–3 por video ni cierre de canal: la escena animada hace de prueba visual y el cierre es «Mándaselo a quien…».
- La voz es sintética de la plataforma (en Onizuka la graba el usuario o AI Studio).
- Mundo 2D/flat o 3D low-poly por software en vez de mundo 3D con cámara libre: el parallax y la cámara fija cumplen la misma función narrativa.

---

## ⚠️ Al terminar de leer esta skill

**Una vez que hayas leído toda esta skill, crea una nueva rama en donde trabajarás.**

Reglas de esa rama de trabajo:

1. Crea la rama nueva desde el commit más reciente (ej. `git checkout -b trabajo/<tema>-<fecha>` o el nombre que indique el usuario) y haz **todo** tu trabajo ahí: videos, carpetas, zips, commits y pushes.
2. **Nunca modifiques la carpeta `Skill Universal`** (ni este `SKILL.md` ni sus scripts): es la referencia compartida y queda intacta.
3. La Skill Universal **solo se actualiza cuando el usuario lo pida explícitamente** (en ese caso, se actualiza en la rama que el usuario indique y se vuelve a entregar el zip).
4. Si la plataforma ya te asignó una rama de trabajo para la sesión, úsala como tu rama nueva: las reglas 2 y 3 se aplican igual.
5. Antes de cada push: `git fetch` y revisa que el remoto no haya avanzado; si avanzó, integra con rebase (nunca force-push) — puede haber uploads web u otros agentes trabajando en paralelo.
