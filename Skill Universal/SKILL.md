---
name: skill-universal
description: CUENTAS-V2 — Si el usuario indica Cuenta 1–7, seleccionar obligatoriamente su personaje aprobado antes de usar cualquier receta; Cuenta 3 es melena oscura y campera violeta, no el original. Genera videos cortos verticales (10–30 s) con el método Onizuka y animación por código en cinco estilos (corazón 3D, personajes y animales 2D, flat vector y flat vector HD) o chibi HD con /animacion_nijima, voz en español y subtítulos. Por defecto cambia de escena cada 6 s, mantiene movimientos y superpone tres imágenes web del tema en tamaños descendentes, que cambian cada 5 s siguiendo imagenes_superpuesta_oficial.png. Cada video generado se sube a Google Drive y se entrega por su enlace; el MP4 no se conserva en GitHub (solo la carpeta de producción y su ZIP). Respeta la rama asignada por la plataforma.
---

# Skill Universal — Generar videos (método Onizuka + pipelines probados)

<!-- CUENTAS-V2: PRIORIDAD DE ENTRADA -->
## OBLIGATORIO ANTES DE GENERAR: Cuenta 1–7

**Si el pedido incluye una cuenta, esta regla prevalece sobre todos los personajes de los ejemplos.** Cuenta 1: castaño/remera negra. Cuenta 2: rulos/anteojos/buzo mostaza. **Cuenta 3: melena oscura/campera violeta/remera clara, NUNCA el personaje original.** Cuenta 4: rubio/campera de jean. Cuenta 5: pelirrojo/pecas/remera verde. Cuenta 6: rodete/aros/suéter bordó. Cuenta 7: canoso/barba/camisa azul.

Leer **`../CUENTAS.md`** y `../animacion_nijima/cuentas/README.md` antes del guion. Abrir el JPG aprobado, guardar `personaje.json` con el selector y hacer que **el renderer consuma ese perfil**. Comprobar un frame de la escena real antes del render largo y volver a comprobarlo en el MP4 final. Etiquetar un video «Cuenta 3» no cambia al personaje.

**Sin catálogo, JPG o constructor: DETENERSE. No sustituir por Cuenta 1.** Cargar el paquete completo **`skills-cuentas-v2.zip`**, que incluye todas las dependencias. No generar un video si el pedido de video aparece solo como ejemplo de cómo usar la skill.

<!-- /CUENTAS-V2 -->


Esta skill junta **todo lo aprendido haciendo los 5 videos** de este repo (del corazón 3D a las palomas en HD) y **lo bueno del proyecto Onizuka** (`onizuka.zip` en la rama `main` de este mismo repo; leído como datos, sin ejecutar su código). Un agente nuevo debe poder leer esta carpeta y producir un video igual de bien, sin redescubrir nada.

**Versión actual: 3ª generación (HD + referencias visuales).** Render **directo a 720×1280 @24 fps** (sin upscale), animación sincronizada, cambio de escena cada 6 s y tres imágenes del tema que cambian cada 5 s. Son dos relojes independientes. Esta pauta se aplica por defecto salvo una indicación explícita distinta del usuario.

## Archivos de esta skill

| Archivo | Qué trae |
|---|---|
| `SKILL.md` (este) | Flujo completo obligatorio y recetas de animación |
| `guion-onizuka.md` | El método de idea y guion copiado de Onizuka, destilado y listo para aplicar |
| `pipeline-produccion.md` | Paso a paso técnico: entorno, render, voz, subtítulos, encode, verificación, zip y entrega por GitHub |
| `lecciones.md` | Errores reales cometidos y su arreglo (no repetirlos) |
| `checklist-entrega.md` | Lista de control antes de entregar |
| `ejemplos.md` | Videos anteriores y qué receta o lección aporta cada uno |
| `imagenes_superpuesta_oficial.png` | Referencia visual oficial de las tres imágenes superpuestas; abrirla antes de componer |
| `scripts/cronologia_video.py` | Calcula intervalos de escena cada 6 s y de fotografías cada 5 s |
| `scripts/overlay_subs_reel.py` | Subtítulos de reel con resaltado rojo alineado a la palabra |
| `scripts/agregar_imagenes_referenciales.py` | Montaje posterior de las tres fotografías en cada intervalo de 5 s |
| `scripts/` | Renderizadores y subtítulos para copiar y adaptar |
| `tests/` | Pruebas del montaje, incluido el cambio exacto en el frame 120 |

## Cuándo se usa

Cuando el usuario pide un video nuevo (cualquier tema/duración), o una variación de los anteriores. Entrega: **video en Google Drive** (enlace directo) + carpeta `video-<tema>/` (guion, momentos, script, srt, timings, fotos, fuentes) y su `.zip` en GitHub. El MP4 nunca queda en el repositorio.

**Entrega del MP4 (regla obligatoria desde 2026-12-09):** todo video generado **se sube primero a Google Drive** (carpeta de la serie o `Serie …`) y se entrega por el enlace de Drive, que es el único canal del archivo de video. **Después de comprobar que la subida existe y el enlace abre, el MP4 se elimina del repositorio de GitHub** — de la carpeta `video-<tema>/` y de la raíz — y no se vuelve a commitear. En el repo quedan solo la carpeta de producción sin MP4, el ZIP (que nunca incluye el MP4), `fuentes.md` y el enlace de Drive anotado en el `README.md` del video y en el índice de la serie. La única excepción es que el usuario pida explícitamente «guárdalo en el repo como ejemplo».

**Nunca al revés:** no se borra ningún MP4 del repo antes de que exista la copia en Drive con enlace verificado. Si Drive falla (app desconectada, cuota, error de subida), el MP4 se queda en el repo y se avisa al usuario.

## Cuentas — selección de personaje

Cuando el usuario pida un video «con la cuenta 1», «cuenta 2», … «cuenta 7», aplicar **`animacion_nijima/SKILL.md` → Cuentas** y leer `animacion_nijima/cuentas/README.md` antes del guion. Son siete identidades visuales aprobadas, no conexiones a redes sociales. El catálogo canónico es `animacion_nijima/cuentas/perfiles.json`: no mantener otro catálogo en esta skill ni sustituirlo por un personaje de las recetas 2D. Guardar la selección en `personaje.json` del video. Si no está claro qué cuenta usar, preguntar.

La distribución actual de ese módulo es `animacion_nijima-cuentas.zip`, con los siete JPG y constructores incluidos. Mantener su ropa, cabello y accesorios; variar la expresión y el movimiento según el tema.

**Conservación y borrado (instrucción vigente del usuario, 2026-12-09):** cada video generado **debe** agregarse a Google Drive y **luego** eliminarse de la raíz de GitHub. Es una autorización explícita de borrado del MP4 en el repo, limitada a videos que ya estén en Drive con enlace comprobado. Los recursos que no son video (guiones, fotos con licencia, fuentes, scripts, ZIP de producción) se conservan. Los videos históricos que todavía no están en Drive no se borran hasta subirlos.

## Flujo obligatorio (en orden)

1. **Idea y planificación:** aplicar la secuencia Onizuka demanda → formato → idea → para grabar; definir duración y tema; escribir `guion.md` y `momentos.json` con las reglas de `guion-onizuka.md`, autoevaluar el guion y reescribir si no llega a 9. Planificar por separado los cortes de escena a 6, 12, 18… s y los cambios de fotos a 5, 10, 15… s. Cada corte ocurre solo si es anterior al final del video.
2. **Referencias de la web:** buscar imágenes relacionadas con lo que se habla en cada tramo. Se muestran tres a la vez y las tres se sustituyen por otras distintas cada 5 s; guardar archivo, URL de la página correcta, autor si aparece y licencia en `fuentes.md`/manifiesto. Verificar que la foto y la página correspondan. No usar imágenes con marca de agua ni sin derechos claros.
3. **Animación:** copiar la receta apropiada, no reescribirla desde cero. Render directo **720×1280 @24 fps**, sin upscale desde 540×960; escenas diferentes cada 6 s y movimientos naturales durante cada escena. Si es estilo HD/chibi/Instagram, aplicar obligatoriamente `/animacion_nijima` y su supersampling 2× + LANCZOS. Guardar los frames solo en `/tmp`.
4. **Revisión visual:** renderizar → mirar al menos cuatro frames clave ampliados ×2 → corregir → re-renderizar; prever 2–3 vueltas. Los personajes deben realizar acciones relacionadas con el guion, con pies apoyados y sin taparse.
5. **Voz y subtítulos:** registrar una voz en este chat con `add_voice`, generar el WAV, medir actividad real y usar `atempo` objetivo ≤1,30, nunca >1,35. Sincronizar `timings.json` y subtítulos con la voz; si se pide Nijima, mayúsculas bold, contorno negro y caja roja en la palabra `hl`, `--text-y 1000`.
6. **Video base:** terminar y codificar la animación con voz y subtítulos. Después, en una pasada independiente, aplicar los grupos de tres fotografías con `scripts/agregar_imagenes_referenciales.py`; el audio se conserva. Las capas intermedias también van a `/tmp`.
7. **Verificación final:** comprobar MP4 de duración exacta, 720×1280 y 24 fps; extraer frames del MP4 final con `-ss` **después de `-i`**. Revisar ambos lados de cada corte de escena y de cada cambio de imágenes (por ejemplo, frames 119/120 en 5 s), y que no tapen caras ni subtítulos.
8. **Entrega:** subir el MP4 a Google Drive (herramienta `google_drive`: carpeta de la serie + `upload_file`), hacer pública la carpeta si hace falta y **comprobar el enlace**. Recién entonces eliminar el MP4 del repo (`git rm`) y anotar el enlace de Drive en `README.md`. Dejar en GitHub el ZIP de producción sin MP4 ni cachés; `git fetch` antes del push y rebase si avanzó el remoto, nunca force-push. Verificar el ZIP con `gh api`, dar el enlace de Drive y abrir el MP4 con `present_file`.

## Entrega en Google Drive y limpieza de GitHub (obligatorio)

El archivo de video vive en **Google Drive**, no en el repositorio. Secuencia exacta:

1. **Subir:** `create_file` con `mime_type: application/vnd.google-apps.folder` para la carpeta de la entrega y `upload_file` con `file_path` del MP4 en el workspace, un archivo por video con nombre `cuenta-N-tema.mp4`.
2. **Publicar:** `make_public` sobre la carpeta (rol `reader`, `allow_file_discovery: false`) o sobre cada archivo; sin esto el usuario no puede abrir el enlace.
3. **Comprobar:** que `upload_file` devuelva `id` y `web_view_link` y que el tamaño subido coincida con el del MP4 local. Si algo no coincide se vuelve a subir; no se borra nada.
4. **Anotar:** el enlace de Drive va en el `README.md` del video y en el índice de la serie, junto a duración, resolución y licencias.
5. **Borrar del repo:** `git rm` del MP4 (carpeta y raíz) y commit explícito del borrado, mencionando el ID de Drive en el mensaje para dejar rastro. El ZIP se rearma **sin** el MP4 antes de ese commit.
6. **Verificar:** `git ls-files '*.mp4'` no debe listar los videos entregados, salvo los que el usuario haya pedido conservar como ejemplo.

En la entrega al usuario: enlace de Drive de cada video, carpeta de Drive con todo y enlaces del ZIP en GitHub. No se entregan enlaces `raw` de MP4, porque el archivo ya no está en el repo.

## Regla visual oficial: tres imágenes y dos relojes

Abrir `imagenes_superpuesta_oficial.png` antes de montar. De **izquierda a derecha**, imagen 1 grande, imagen 2 mediana e imagen 3 pequeña; están en una **fila horizontal** arriba, alineadas por su borde inferior. De derecha a izquierda crecen en tamaño. No apilarlas en vertical ni usar espacios en blanco en lugar de fotos. En el lienzo 720×1280, el montaje usa `(x, y, ancho, alto)`:

| Posición | Medidas | Borde inferior |
|---|---|---|
| 1 — grande | `(14, 62, 268, 180)` | `y=242` |
| 2 — mediana | `(306, 108, 196, 134)` | `y=242` |
| 3 — pequeña | `(532, 130, 158, 112)` | `y=242` |

Líneas negras finas, recorte sin deformación y exterior transparente. Reservar la zona superior para las fotos y la inferior para subtítulos; no tapar caras ni acciones. El video animado continúa visible detrás; las fotos no sustituyen la animación ni justifican dejar estáticos a los personajes.

- **Escenas**: cortar a 6, 12, 18… s, sin añadir corte al final exacto. Ej.: 20 s → `0–6`, `6–12`, `12–18`, `18–20`.
- **Fotos**: cambiar las tres a 5, 10, 15… s, independientemente de los cortes de escena. Ej.: 10 s → dos grupos de tres (seis fotos); 20 s → cuatro grupos de tres. El último grupo puede durar menos de 5 s.
- Mantener **tres fotos completas en pantalla durante todo el video** y cambiar cada una por una referencia nueva en el siguiente grupo; no basta mover o reescalar las mismas tres. Las fotos deben corresponder al tema/narración de ese intervalo y tener fuente y licencia documentadas.
- Seguir el procedimiento de `pipeline-produccion.md` §5: las fotos se componen **al final**, sobre el video ya terminado. La rutina incluida valida que sean tres y que no se repita una foto del grupo anterior.

## Recetas de animación (scripts/ — copiar y adaptar)

| Estilo | Script | Cuándo usarlo | Qué incluye |
|---|---|---|---|
| Corazón 3D low-poly | `render_corazon_3d.py` | Símbolos/objetos 3D estilizados que rotan | Malla paramétrica inflada, renderer por software (painter + shading plano), partículas, brillo pulsante |
| Personajes 2D articulados | `render_personajes_2d.py` | Mujer/hombre caminando, escenas de pareja/personas | Rig de 2 segmentos por extremidad, ciclo de caminata con balanceo de brazos, pies apoyados (shift), tomarse de la mano, parallax |
| Animales 2D (cocodrilos) | `render_cocodrilos_2d.py` | Animales con comportamientos (nadar, cazar, dormir) + humanos secundarios | Cocodrilo con quijada articulada, tercer párpado, cola ondulante; guardián y visitantes con el rig de personas |
| Flat vector con rigging | `render_caballo_flat_vector_rigging.py` | Caballos y animales terrestres con patas | Rig de 2 segmentos por pata con fases de galope, cuello/cabeza con balanceo, crin y cola ondeando, pose de salto, parallax por velocidad |
| **Flat vector HD con rigging completo** | `render_palomas_flat_vector_hd.py` | **Estándar actual**: aves y animales con vuelo/acción compleja | **Render directo 720×1280**, paleta cálida, plaza con fuente animada, parallax + paneo, viñeta; rig con cabeza vaivén/picoteo, alas de 2 segmentos con primarias (pliegue→batir→planeo), cola en abanico, patas que se repliegan en vuelo |
| **3D chibi suave (reel Instagram) — skill `/animacion_nijima`** | `animacion_nijima/scripts/render_chibi_3d.py` | Personajes chibi con cara expresiva, escenas de habitación, estilo «reel» HD (como las capturas del usuario). **Si el usuario pide este estilo o «calidad HD/Instagram», es OBLIGATORIO usar `/animacion_nijima` con sus reglas de calidad — no las recetas 2D de 540×960** | Esfera-cabeza sombreada por normales (numpy), pelo casco con mechón, torso negro redondeado, brazos en cápsula, manta por capas; subtítulos con caja roja (`animacion_nijima/scripts/overlay_subs_reel.py`). **Pipeline completo + imágenes de referencia + renders de ejemplo en `animacion_nijima/`** (lee su SKILL.md §Calidad HD antes de animar) |

Las recetas reutilizan helpers `smoothstep/envelope/track/limb/shade`, fases integradas frame a frame y el truco de **desplazar el cuerpo para que el pie más bajo toque el suelo**. Algunos scripts antiguos nacían en 540×960: adaptarlos a render directo HD antes de usarlos, nunca resolverlo con upscale; el de palomas ya nace en 720×1280.

## Reglas de guion (resumen; detalle en `guion-onizuka.md`)

- Gancho en la **primera frase**, <10 palabras, que contradice una creencia. Nada de «Hoy te cuento…» ni «¿Sabías que…?».
- **Remate cada 8–10 s** que también enseña (comparación absurda, exageración). Nada de anunciar («Dato curioso:»).
- Una idea por frase, frases cortas, de tú, palabras de todos los días. Cifras siempre en letra.
- **Un término memorable por video** (el que alguien repetiría en la mesa): *crin*, *tercer párpado*, *vaivén*…
- **En cadena**: cada frase abre la pregunta que cierra la siguiente («¿Y por qué no se mueve?»).
- **Final que vuelve al gancho** (resuelto y visible) + cierre «Mándaselo a quien…» concreto.
- Ritmo inicial para nuestra voz: aproximadamente 20–25 palabras en 10 s, 30–40 en 15 s, 60–75 en 30 s. Medir actividad real del WAV; `atempo` objetivo ≤1,30, nunca >1,35: si no entra, recortar o regenerar.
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
- Tres fotos reales de referencia por intervalo de 5 s, superpuestas a la animación según la imagen oficial; no se añade un cierre de marca. El cierre puede ser «Mándaselo a quien…».
- La voz es sintética de la plataforma (en Onizuka la graba el usuario o AI Studio).
- Mundo 2D/flat o 3D low-poly por software en vez de mundo 3D con cámara libre: el parallax y la cámara fija cumplen la misma función narrativa.

---

## Rama de trabajo y mantenimiento de la skill

1. Si la plataforma asignó una rama de sesión, trabajar, commitear y hacer push **solo en esa rama**; no crear ni cambiar de rama en contra de sus instrucciones. Si no existe tal restricción, usar la rama indicada por el usuario.
2. `Skill Universal/` es referencia compartida: **no modificarla salvo petición explícita del usuario**. Cuando se solicite actualizarla, actualizar también `Skill Universal.zip`, revisar que contenga todos sus archivos y verificar ambos entregables.
3. Antes de cada push: `git fetch`; si la rama remota avanzó, integrar mediante rebase sin force-push. No borrar trabajo ajeno. El MP4 se borra del repo **solo** después de subirlo a Drive y verificar el enlace.
4. Si también está `animacion_nijima/`, mantener sincronizados sus ayudantes de cronología, fotos y subtítulos HD con sus equivalentes de esta skill; no reemplazar ni borrar los renders originales. Las pruebas de Nijima verifican que coincidan.
