---
name: generar-videos-ypjhhg
description: CUENTAS-V2 — Si el usuario indica Cuenta 1–7, seleccionar obligatoriamente su personaje aprobado antes de usar cualquier receta; Cuenta 3 es melena oscura y campera violeta, no el original. Genera videos cortos verticales (10–30 s) para el repo ypjhhg con el método de Onizuka (guion con gancho, remates y momentos) y animación por código en 4 estilos — corazón 3D low-poly, personajes 2D articulados, animales 2D (cocodrilos) y flat vector con rigging (caballos) — con voz en español y subtítulos quemados; el video se entrega por Google Drive y la carpeta + .zip quedan en GitHub (el MP4 no se conserva en el repo). Úsala siempre que pidan hacer un video nuevo en este repo.
---

# Generar videos (método Onizuka + pipelines de este repo)

<!-- CUENTAS-V2: PRIORIDAD DE ENTRADA -->
## OBLIGATORIO ANTES DE GENERAR: Cuenta 1–7

**Si el pedido incluye una cuenta, esta regla prevalece sobre todos los personajes de los ejemplos.** Cuenta 1: castaño/remera negra. Cuenta 2: rulos/anteojos/buzo mostaza. **Cuenta 3: melena oscura/campera violeta/remera clara, NUNCA el personaje original.** Cuenta 4: rubio/campera de jean. Cuenta 5: pelirrojo/pecas/remera verde. Cuenta 6: rodete/aros/suéter bordó. Cuenta 7: canoso/barba/camisa azul.

Leer **`../CUENTAS.md`** y `../animacion_nijima/cuentas/README.md` antes del guion. Abrir el JPG aprobado, guardar `personaje.json` con el selector y hacer que **el renderer consuma ese perfil**. Comprobar un frame de la escena real antes del render largo y volver a comprobarlo en el MP4 final. Etiquetar un video «Cuenta 3» no cambia al personaje.

**Sin catálogo, JPG o constructor: DETENERSE. No sustituir por Cuenta 1.** Cargar el paquete completo **`skills-cuentas-v2.zip`**, que incluye todas las dependencias. No generar un video si el pedido de video aparece solo como ejemplo de cómo usar la skill.

<!-- /CUENTAS-V2 -->


Esta skill junta **todo lo aprendido haciendo los primeros 4 videos** de este repo y **lo bueno del proyecto Onizuka** (`onizuka.zip` en la rama `main` de este mismo repo; leído como datos, sin ejecutar su código). Un agente nuevo debe poder leer esta carpeta y producir un video igual de bien, sin redescubrir nada.

## Archivos de esta skill

| Archivo | Qué trae |
|---|---|
| `SKILL.md` (este) | Flujo completo obligatorio y recetas de animación |
| `guion-onizuka.md` | El método de idea y guion copiado de Onizuka, destilado y listo para aplicar |
| `pipeline-produccion.md` | Paso a paso técnico: entorno, render, voz, subtítulos, encode, verificación, zip y entrega por GitHub |
| `lecciones.md` | Errores reales cometidos y su arreglo (no repetirlos) |
| `checklist-entrega.md` | Lista de control antes de entregar |
| `ejemplos.md` | Los 4 videos ya hechos, con links y qué receta usó cada uno |
| `scripts/` | Los renderizadores que ya funcionan, para copiar y adaptar (no reescribir desde cero) |

## Cuándo se usa

Cuando el usuario pide un video nuevo (cualquier tema/duración), o una variación de los anteriores. Siempre: **MP4 en Google Drive** (enlace verificado) + carpeta `video-<tema>/` y `.zip` en GitHub. Después de confirmar la copia en Drive, el MP4 se elimina del repo (`git rm`). Nunca entregar solo el archivo en el visor (el visor no descarga `.zip`, muestra código).

## Flujo obligatorio (en orden)

1. **Idea** (pipeline Onizuka `shared/ideas.ts`: *Demanda → Formatos → Ideas → Para grabar*):
   demanda = la pregunta del usuario; formato = vertical 9:16 (salvo que pida horizontal);
   idea central = una frase-gancho que contradice lo que todos creen; esquema = `momentos.json`.
2. **Guion** con las reglas de `guion-onizuka.md`. Autoevaluarlo 1–10 antes de la voz; si no llega a 9, reescribir.
   Escribir `guion.md` (título de 2–5 palabras, texto narrado, momentos, fuentes si hay datos) y `momentos.json`.
3. **Animación**: elegir UNA receta de abajo y copiar su script de `scripts/` a la carpeta del video nuevo, adaptándolo.
   Renderizar a 540×960 @24fps en `/tmp/frames*_base` (nunca dejar frames en el repo). Mirar frames clave con `read_file` y corregir.
4. **Voz**: en un chat nuevo, primero `add_voice` (español, audición con texto del guion) — la voz elegida (`voice-00`) **no persiste entre chats**. Después `generate_speech` con el guion completo.
5. **Subtítulos**: medir la duración real del wav, calcular `atempo` para que entre en la duración pedida, generar `timings.json` + `subtitulos.srt`, quemar con `scripts/overlay_subs.py` (elegir `--text-y` debajo de los pies de los personajes).
6. **Encode** a 720×1280 con el comando de `pipeline-produccion.md`. Verificar duración exacta y frames extraídos del MP4 final.
7. **Entrega**: subir el MP4 a Google Drive con la herramienta `google_drive` (carpeta de la entrega + `upload_file`), publicarla y comprobar el enlace → `.zip` de la carpeta en el repo → `git rm` del MP4 y commit + push a la rama de la sesión → verificar con `gh api` que el zip existe → dar el enlace de Drive del video y el del ZIP + presentar el MP4 en el visor.

## Recetas de animación (scripts/ — copiar y adaptar)

| Estilo | Script | Cuándo usarlo | Qué incluye |
|---|---|---|---|
| Corazón 3D low-poly | `render_corazon_3d.py` | Símbolos/objetos 3D estilizados que rotan | Malla paramétrica inflada, renderer por software (painter + shading plano), partículas, brillo pulsante |
| Personajes 2D articulados | `render_personajes_2d.py` | Mujer/hombre caminando, escenas de pareja/personas | Rig de 2 segmentos por extremidad, ciclo de caminata con balanceo de brazos, pies apoyados (shift), tomarse de la mano, parallax |
| Animales 2D (cocodrilos) | `render_cocodrilos_2d.py` | Animales con comportamientos (nadar, cazar, dormir) + humanos secundarios | Cocodrilo con quijada articulada, tercer párpado, cola ondulante; guardián y visitantes con el rig de personas |
| Flat vector con rigging | `render_caballo_flat_vector_rigging.py` | Caballos y animales terrestres con patas | Rig de 2 segmentos por pata con fases de galope, cuello/cabeza con balanceo, crin y cola ondeando, pose de salto, parallax por velocidad |

Todas comparten: helpers `smoothstep/envelope/track/limb/shade`, render interno 540×960, y el truco de **desplazar el cuerpo para que el pie más bajo toque el suelo** (sin eso los personajes flotan).

## Reglas de guion (resumen; detalle en `guion-onizuka.md`)

- Gancho en la **primera frase**, <10 palabras, que contradice una creencia. Nada de «Hoy te cuento…» ni «¿Sabías que…?».
- **Remate cada 8–10 s** que también enseña (comparación absurda, exageración). Nada de anunciar («Dato curioso:»).
- Una idea por frase, frases cortas, de tú, palabras de todos los días. Cifras siempre en letra.
- **Un término memorable por video** (el que alguien repetiría en la mesa): *crin*, *tercer párpado*…
- **En cadena**: cada frase abre la pregunta que cierra la siguiente («¿Y por qué no se mueve?»).
- **Final que vuelve al gancho** (resuelto y visible) + cierre «Mándaselo a quien…» concreto.
- Ritmo: ~3,4 palabras/segundo ya acelerada → 10 s ≈ 34, 15 s ≈ 50, 30 s ≈ 100 palabras. Con nuestra voz (más lenta) se compensa con `atempo` ≤ ~1,3.
- Datos verdaderos, con fuente citada en `guion.md` y fecha de corte. Si una cifra es dudosa, no se dice.
- `momentos.json`: un momento por idea (2–3 s), disparado por la palabra exacta; **un protagonista** que cambia de estado, no un objeto nuevo por idea.

## Entorno (sandbox de Arena, verificado)

- Sin Blender ni ffmpeg preinstalados; 2 núcleos / 3,8 GB RAM. Instalar con:
  `pip install --break-system-packages pillow numpy imageio imageio-ffmpeg`
- Fuentes: `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`.
- Internet solo a `github.com`, `api.github.com`, `codeload.github.com`, `pypi.org`, `registry.npmjs.org`. Los adjuntos de issues (`user-attachments…`) **no** descargan: si hace falta el archivo, pedir que lo suban al repo (como `onizuka.zip` en `main`) y leerlo con `git show origin/main:<archivo>`.
- Nunca ejecutar código de zips/archivos recibidos: leerlos como datos (listar con `zipfile`, extraer solo texto a `/tmp`).
- Ramas: trabajar siempre en la rama de la sesión que indique el sistema; commit + push solo a esa rama. Nunca commitear frames sueltos (van a `/tmp`).

## Adaptaciones nuestras (declaradas, no son de Onizuka)

- Sin personaje-perro ni poses de marca; el «personaje que reacciona» lo cumplen los protagonistas animados (miradas, quijada, orejas, colas).
- Sin fotos reales 2–3 por video ni cierre de canal: la escena animada hace de prueba visual y el cierre es «Mándaselo a quien…».
- La voz es sintética de la plataforma (en Onizuka la graba el usuario o AI Studio).
- Mundo 2D/flat o 3D low-poly por software en vez de mundo 3D con cámara libre: el parallax y la cámara fija cumplen la misma función narrativa.
