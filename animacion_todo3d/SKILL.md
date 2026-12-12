---
name: animacion-todo3d
description: Genera animaciones 3D por código con personajes, animales y objetos (escenas con luz, sombras suaves, niebla y cámara cinematográfica) usando three.js, y las exporta a MP4 con render determinista frame a frame (Chromium headless + ffmpeg). Incluye el sistema de las 9 CUENTAS (personaje fijo 3D + voz Fish Audio + marca de agua @usuario) bajo el nombre «Animación todo 3D» (Estilo 2 de la Skill Universal). Sirve para pedidos de «hazme una animación 3D», animación de personajes/animales/objetos, escenas 3D de 10–60 s, videos para la cuenta N, o variaciones del ejemplo «Un paseo en el parque». El estilo es low-poly tipo juguete: personajes adorables con cara y rubor, animales con rigs sencillos (perro, pájaro, caballo), objetos del entorno (árboles, rocas, flores, pelota, nubes, sol). Entrega: MP4 en Google Drive por enlace + carpeta de producción en GitHub. Respeta la rama asignada por la plataforma.
---

# animacion-todo3d — Animación 3D por código (personajes, animales, objetos)

Esta skill junta **todo lo aprendido haciendo «Un paseo en el parque»** (20 s: personaje que camina, saluda, lanza una pelota; perro que la persigue, la trae de vuelta y se sienta; pájaros que vuelan; nubes que derivan). Un agente nuevo debe poder leer esta carpeta y producir una animación 3D igual de bien, sin redescubrir nada.

**No es una animación de motion graphics ni de tipografía.** Es una **escena 3D de verdad**: geometría, materiales, luces, sombras proyectadas, niebla y cámara que se mueve por la escena. Si el usuario pide «una animación» sin más, **confirmar que quiere 3D con personajes/animales/objetos** antes de construir (ver `lecciones.md` — el error #1 fue asumir motion graphics).

## Archivos de esta skill

| Archivo | Qué trae |
|---|---|
| `SKILL.md` (este) | Flujo obligatorio, recetas de construcción y reglas duras |
| `pipeline-produccion.md` | Paso a paso técnico: entorno, contrato `?capture=1`, captura, encode, verificación y entrega |
| `lecciones.md` | Errores reales cometidos y su arreglo (no repetirlos) |
| `checklist-entrega.md` | Lista de control antes de entregar |
| `codigo/index.html` | Escena completa de referencia: «Un paseo en el parque» (copiar y adaptar) |
| `codigo/vendor/three.module.js` + `three.core.js` | Motor three.js incluido (funciona sin internet) |
| `herramientas/instalar-entorno.sh` | Instala Chromium headless + ffmpeg sin sudo ni CDNs bloqueados |
| `herramientas/grab.js` | Captura fotogramas puntuales para revisión visual rápida |
| `herramientas/capture3d.js` | Render completo determinista (600 frames @ 30 fps por defecto) |
| `herramientas/renderizar.sh` | Capture + ffmpeg en un solo comando |
| `herramientas/grab-personajes.js` | Renderiza los previews de las 9 cuentas (`cuenta-01…09.png`) |
| `codigo/personajes3d.js` | **Constructor 3D de los 9 personajes de cuenta** (`makePersonaje(perfil)`) |
| `codigo/personajes3d.html` | Preview del personaje de una cuenta (`?cuenta=N`) |
| `cuentas/CUENTAS-3D.md` | Contrato de las 9 cuentas: personaje + voz + marca de agua |
| `cuentas/perfiles3d.json` | Los 9 perfiles con colores/peinado/atuendo/accesorios exactos |
| `cuentas/voces_cuentas.json` | Voces Fish Audio: nombres exactos + `reference_id` + @usuario |
| `cuentas/cuentas_marca_de_agua.json` | @usuario por cuenta + parámetros fijos de la marca |
| `cuentas/scripts/decir.py` | TTS Fish Audio con rotación de claves (`--estado`, `--voces`, `--cuenta N`) |
| `cuentas/scripts/marca_agua.py` | Quema el @usuario con saltos sobre el MP4 final |
| `cuentas/jpg/01…09` | JPG de referencia aprobado de cada cuenta |
| `cuentas/.env.example` | Formato del `.env` de claves (el `.env` real NO viaja en el ZIP) |
| `PROMPT-NUEVO-CHAT-3D.md` | Prompt de arranque para un chat nuevo (Estilo 2 con las 9 cuentas) |
| `ejemplo/personajes/cuenta-01…09.png` | Previews 3D renderizados de los 9 personajes |
| `ejemplo/un-paseo-en-el-parque.mp4` | Resultado de referencia (20.0 s · 1920×1080 · 30 fps) |

## «Animación todo 3D» — Estilo 2 con las 9 cuentas

Este paquete es el **segundo estilo** de la Skill Universal: la misma regla de cuentas
(personaje fijo, voz fija, marca de agua fija) pero la animación se produce **en este
estilo 3D por código**, no en el estilo anterior. El sistema original (Skill Universal /
`skill-cuentas-9` / Nijima) **no se toca**: esto es una copia funcional.

| Cuenta | Personaje 3D | Voz Fish Audio | Marca de agua |
|---|---|---|---|
| 1 | Castaño con mechón, remera negra | Mexicano | @frederrico.nachel |
| 2 | Rulos negros, anteojos, buzo mostaza | mexicano | @quinfue0 |
| 3 | Melena oscura, campera violeta (NUNCA el original) | EL MEXICANO | @reflepirt |
| 4 | Rubio quiff, campera de jean | HOMBRE MEXICANO | @mendayuj |
| 5 | Pelirrojo ondulado, pecas, remera verde | Bangchan | @ramirbl |
| 6 | Rodete, aros, suéter bordó | misterio ESP | @cfrondg |
| 7 | Canoso, barba, camisa azul mangas dobladas | Seungmin | @kanzik67 |
| 8 | Melena y barba castañas, túnica con banda roja | Jesus la biblia | @fediaria01 |
| 9 | Melena blanca, bigote, traje marrón + pizarra E=mc² | Lo que dijo Einstein meme | @randeke |

**Regla:** si el pedido dice «cuenta N», el protagonista es el personaje N construido con
`makePersonaje(perfiles3d.json → cuenta N)`, la voz es la de N (`decir.py --cuenta N`) y la
marca de agua es el @usuario de N (`marca_agua.py --cuenta N`). Sin excepciones. Si no se
indica cuenta, preguntar UNA sola vez. Detalle completo en `cuentas/CUENTAS-3D.md`.

## Resultado de referencia — «Un paseo en el parque» (20 s)

| Tiempo | Escena | Técnica |
|---|---|---|
| 0–5 s | Primer plano de la pelota entre flores; retroceso de cámara; el personaje camina, gira a cámara y recoge la pelota; el perro trota a su lado | dolly-out con keyframes de cámara + ciclo de caminata (`sin`) |
| 5–8 s | El personaje saluda (brazo al lado de la cabeza, sin taparla); el perro lo mira, cola contenta | pivote de hombro con oscilación; mirada del perro hacia cámara |
| 8–11 s | Lanzamiento: brazo izquierdo impulsa, la pelota vuela en parábola; el perro sale corriendo tras ella | parábola `lerp + sin(v·π)·altura`; perro con arranque rápido (`easeOutCubic`) |
| 11–15 s | El perro gira, **regresa con la pelota en la boca** y se sienta | orientación por cadena de `lerp` de ángulo; pelota pegada con `getWorldPosition` de la cabeza |
| 15–20 s | El personaje acaricia al perro; pájaros cruzan; la cámara se abre al plano general | caricias con oscilación; cámara: plano general de cierre |

## Flujo obligatorio (en orden)

1. **Confirmar el estilo y la cuenta.** Si el usuario no dice «3D», preguntar: ¿animación 3D con personajes/animales/objetos (como «Un paseo en el parque»), u otro tipo (motion graphics, video IA)? No asumir. Si el pedido nombra una **cuenta (1–9)**, resolver identidad, voz y marca ANTES del guion (ver sección de cuentas); si es ambigua o está fuera de rango, preguntar.
2. **Historia y cast.** Escribir una mini-historia en 3–5 tiempos (entrada → acción → resolución). Repartir roles: **personaje** (Lead), **animal** (Support con protagonismo), **objetos** (escenografía estática + 2–3 ambientales: nubes, pájaros). Un animal y un objeto que «hacen algo» mínimo (cola que bate, nube que deriva) dan vida sin costo.
3. **Copiar `codigo/index.html` como plantilla.** Es la escena de referencia completa y comentada. Cambiar historia, rigs y colores; conservar la estructura: `updateScene(t)` puro + `window.__seek` + `cameraAt(t)`.
4. **Construir los rigs con primitivas** (ver recetas abajo). Nada de modelos externos: esferas, cápsulas, conos, cajas, icosaedros con `MeshStandardMaterial`. Personajes estilo juguete: cabeza grande, ojos oscuros con brillo, sonrisa (toro), rubor.
5. **Animar SOLO como función del tiempo.** `updateScene(t)` debe ser puro: dado `t`, la escena se dibuja igual siempre. Esto hace el render determinista y permite saltar a cualquier frame. Nada de `Date.now()`, `Math.random()` sin semilla, ni `requestAnimationFrame` dentro de la lógica.
6. **Revisión visual por actos ANTES del render largo** (obligatorio): `grab.js` con tiempos clave (inicio, medio de cada acción, final). Mirar cada PNG. Corregir poses, orientaciones, offsets. Un render de 600 frames tarde 5 minutos; un bucle de corrección tarda 10 segundos.
7. **Render completo + encode** con `renderizar.sh` (o `capture3d.js` + ffmpeg, ver `pipeline-produccion.md`).
8. **Verificar el MP4**: duración exacta (`ffmpeg -i`), y extraer 2–3 frames del propio MP4 para comprobar que lo exportado coincide con lo aprobado.
9. **Entregar**: subir el MP4 a Google Drive (carpeta del proyecto o la que indique el usuario) y dar el enlace. En GitHub queda la carpeta de producción (HTML + código + scripts); el MP4 solo se commitea si el usuario lo pide explícitamente.

## Recetas de construcción

### Rig de personaje (estilo juguete, ~1.6 u de alto)

- Cuerpo: cápsula (`CapsuleGeometry`) a `y≈1.02`, material de camiseta.
- Cabeza: esfera de piel `r=0.31` + gorro de pelo (esfera ligeramente mayor, desplazada arriba/atrás). Ojos: esferas oscuras `r=0.042` + brillo blanco minúsculo. Sonrisa: `TorusGeometry` con `arc=π` rotado `z=π`. Rubor: esferas rosadas achatadas.
- Brazos y piernas: **grupos pivote en hombro/cadera** (`pivot.position`), geometría colgando hacia abajo (`position.y` negativo dentro del pivote). Rotar el pivote, no la geometría.
- Caminata: `legL.rotation.x = sin(fase)·0.62·moviendo`, `legR` en contrafase, brazos opuestos, cuerpo con `bob = |sin(fase)|·0.045`. La fase debe avanzar con la distancia recorrida, no con el reloj a secas.

### Rig de animal (perro, cuerpo a lo largo de +x)

- Torso: cápsula rotada `z=π/2`. Cabeza con hocico (esfera clara), nariz oscura, orejas (conos), cola en **pivote** (`tailPivot.rotation.y = sin(t·(7+…))` para el meneo).
- **Las patas se mueven en `rotation.z`** (adelante/atrás para un cuerpo que va por +x). `rotation.x` las movería de lado — error clásico (ver `lecciones.md`).
- Orientación: cadena de `lerp` de `rotation.y` por tramos (reposo mirando a cámara = `-π/2`, salida `0`, regreso `π`, sentado `1.5π`). Nunca teletransportar el ángulo.
- Sentado: `dogBody.rotation.z` **positivo** (nariz arriba) + patas traseras plegadas (`rotation.z ≈ 1.15`). Negativo = «se desploma», no «se sienta».

### Objetos y entorno

- Suelo: `CircleGeometry` gigante, `receiveShadow`. Árboles: cilindro + 2–3 esferas apiladas de dos verdes. Rocas: `IcosahedronGeometry` con `flatShading`. Flores: cilindro fino + esfera de color (buen primer plano para la apertura). Pelota: esfera + toro blanco (franja). Nubes: grupos de esferas blancas que derivan con wrap en X. Pájaros: cuerpo achatado + alas en pivote (`rotation.x = sin(t·9+φ)·0.75`).
- Luces: `HemisphereLight` + `AmbientLight` suave + `DirectionalLight` cálida con **sombras** (`PCFSoftShadowMap`, `shadow.camera` ajustado a ±16). Cielo: textura de canvas con gradiente vertical como `scene.background`. Niebla: `THREE.Fog` acorde al cielo. `ACESFilmicToneMapping` con `exposure≈1.12`.

### Cámara cinematográfica

- Keyframes `{t, pos[3], look[3]}` interpolados con `easeInOutCubic` por tramo (movimiento en pantalla = ease-in-out). 4–7 keyframes para 20 s.
- Guión típico: primer plano de apertura → retroceso de revelado → acercamiento durante la acción → paneo siguiendo el objeto clave → plano general de cierre.
- Balanceo orgánico mínimo: `pos += sin(t·0.55)·0.06` (cámara en mano, apenas perceptible).

### Reglas de animación (filosofía Emil Kowalski, resumen)

- Entradas: `ease-out` fuerte `cubic-bezier(0.23, 1, 0.32, 1)`; movimientos en pantalla: `ease-in-out` `cubic-bezier(0.77, 0, 0.175, 1)`; constantes (derivas, marquesinas): `linear`. Nunca `ease-in` en UI.
- Nunca `scale(0)`: partir de `scale(0.9)` + opacidad. Nunca animar `width/height/margin/padding`: `transform`/`opacity`.
- Stagger decreciente (100–150 ms en marketing); cada elemento entra con más/menos viaje según su importancia (Lead viaja más).
- Salidas simultáneas, cortas y simétricas (vuelven por donde vinieron). Interacción nunca bloqueada. `prefers-reduced-motion` siempre contemplado (comenzar en pausa sobre un frame amable).

## Render y entrega

- **Entorno**: solo `registry.npmjs.org` y `pypi.org` están disponibles (sin sudo, sin CDNs de Playwright/Chrome). Por eso Chromium viene de `@sparticuz/chromium` (binario dentro del paquete npm) y ffmpeg de `imageio-ffmpeg` (binario dentro del wheel de PyPI). Ejecutar `herramientas/instalar-entorno.sh` una vez.
- **Captura determinista**: `index.html?capture=1` expone `window.__seek(t)` (pausa todas las animaciones en `t` y renderiza). `capture3d.js` hace seek por frame y guarda PNG. 600 frames @ 30 fps = 20.0 s exactos.
- **Encode**: `ffmpeg -framerate 30 -i f_%04d.png -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart salida.mp4`.
- **Entrega**: MP4 a Google Drive por enlace (canal principal del video). En GitHub: carpeta `animacion-<tema>/` con `index.html`, `vendor/` y herramientas.

## Reglas duras

1. Confirmar el estilo antes de construir (3D vs otros). Preguntar cuesta un mensaje; rehacer cuesta 40.
2. Revisar frames de CADA acto con `grab.js` antes del render largo. Sin excepción.
3. `updateScene(t)` puro: sin relojes de pared ni azar sin semilla dentro de la lógica.
4. Toda posición que dependa de otro objeto se calcula con `getWorldPosition`/`applyQuaternion` **después** de `updateWorldMatrix`, y **después** de que ese objeto se haya movido en el mismo frame (orden: personaje → animal → objetos sueltos → cámara).
5. Los controles interactivos (botones) y glifos raros (⏸, ↻) **nunca** van en el MP4: ocultar `.controls` en modo captura.
6. Duración exacta: comprobar con `ffmpeg -i` que dice `00:00:20.00` (o la pedida) antes de entregar.
7. El MP4 se sube a Drive y se entrega por enlace. Solo se commitea en GitHub si el usuario lo pide explícitamente.
8. **Cuentas:** identidad fija por cuenta (personaje N con `makePersonaje`), voz N con `decir.py`, marca @usuario N con `marca_agua.py`. La Cuenta 3 es campera violeta, nunca el original. Nunca inventar un @usuario ni entregar sin marca.
9. **Claves:** el `.env` de Fish Audio se copia al workspace sin mostrarlo, nunca va en ZIPs, commits ni en el chat. Si falta un recurso (perfil, JPG, clave): detenerse y pedirlo.

## Checklist rápida

- [ ] Estilo 3D confirmado con el usuario
- [ ] Historia en 3–5 tiempos + cast (personaje, animal, objetos vivos)
- [ ] Frames de revisión vistos y corregidos por acto
- [ ] `updateScene(t)` puro y determinista
- [ ] MP4 con duración exacta verificada
- [ ] Frames extraídos del MP4 final comprobados
- [ ] MP4 en Drive con enlace entregado
- [ ] Código + herramientas en GitHub
