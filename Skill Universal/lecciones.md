# Lecciones: errores reales ya cometidos y su arreglo

No repetir. Están ordenadas por etapa del pipeline.

## Guion / tiempos

1. **La voz cruda no dura lo que uno calcula.** Nuestra voz TTS va a ~2,0–2,6 palabras/s según el texto (no 3,4). Medir actividad real del WAV (`wave`) y estimar `atempo = actividad / (duración − 0,8)`. Si supera 1,35, **recortar el guion y regenerar**, no acelerar más.
2. **El clímax visual debe caer en su frase.** Con timings proporcionales a caracteres, el golpe de efecto (salto, caza, quijada) tiene que quedar dentro de la ventana de su frase. Verificar contra `timings.json` y adelantar/atrasar la coreografía (nos pasó con «no mastica» en el video de cocodrilos: se movió la secuencia del guardián 1,5 s).

## Subtítulos

3. **`args.in` es SyntaxError** (`in` es palabra reservada). En argparse usar `--in` con `dest="in_dir"`. Ya corregido en `scripts/overlay_subs.py`.
4. **La caja de subtítulo tapa personajes si va a altura fija.** En el video del corazón iba bien a y=690; con personajes de cuerpo entero tapaba torsos y manos. Regla: `--text-y` **debajo de los pies** de cada escena, y verificar con frames extraídos del MP4 final.
5. **Líneas largas se cortan en los bordes.** El overlay achica la fuente hasta que la línea más larga entra (con margen). Si aun así no entra a 18 px, partir la frase en dos líneas en `timings.json`.

## Render 2D / rigging

6. **Los pies flotan.** Largo de pierna ≠ altura de cadera cuando hay ángulos. Arreglo: desplazar todo el cuerpo para que el pie más bajo apoye en el suelo (calculado por frame). Incluido en todos los scripts de `scripts/`.
7. **El orden de dibujo es la profundidad.** Lo que se dibuja después tapa lo de antes: el potro dibujado antes que la yegua quedaba sin cabeza (detrás de la grupa). Personaje que sigue a otro: dibujar primero al de adelante, después al que sigue.
8. **La sombra puede cruzar objetos como una tabla.** La sombra del caballo sobre el arroyo se veía como un tablón sobre el agua. Dibujar el arroyo/agua **después** de las sombras y antes que los personajes.
9. **Crin/cola punteadas.** Segmentos de cola separados por más que su diámetro se ven como cuentas sueltas; y mechones de crin hacia arriba parecen espinas de dinosaurio. Arreglo: solapar segmentos (paso < radio) y mechones **fluyendo hacia atrás** (alargados, no triangulares hacia arriba).
10. **Resplandor del sol con borde cuadrado.** Un `GaussianBlur` sobre un sprite con fondo transparente deja ver el rectángulo. Arreglo: resplandor radial calculado con numpy (`alpha = (1-r)^2`), sin blur.
11. **`alpha_composite` con coordenadas float revienta** (`TypeError: float object cannot be interpreted as integer`) recién en el frame ~481, cuando el sol empieza a moverse. Convertir siempre a `int()` las coordenadas de pegado.
12. **Estrellas azules / luna con sol.** Al anochecer, escalar el blanco de las estrellas por la noche sin tocar el canal azul las vuelve azules saturadas; y la luna no debe aparecer mientras el sol sigue arriba. Arreglo: estrellas en gris que se aclara con la noche, luna solo si `night > 0.55`.

## Render 3D (corazón)

13. **El contorno de cada triángulo convierte el sólido en telaraña.** Sacar el `outline` del `polygon` y dejar solo el sombreado plano por cara. Y más volumen (depth mayor) para que de perfil no sea una lenteja.

## Proceso / herramientas

14. **Ediciones en paralelo al mismo archivo se pisan.** `edit_file` en paralelo sobre el mismo archivo pierde cambios en silencio. Editar de a uno (o con un solo script de parches atómicos con `assert`).
15. **El visor no descarga .zip.** `present_file` sobre un zip muestra código, no un botón de descarga. La entrega descargable es GitHub: zip en el repo + commit/push a la rama de la sesión + links `raw.githubusercontent.com` verificados con `gh api` (ver `pipeline-produccion.md` §5).
16. **Los adjuntos de issues no se pueden bajar** (redirigen fuera de la lista de hosts permitidos). Si el usuario quiere compartir material (como `onizuka.zip`), que lo suba **al repo**; se lee con `git show origin/main:<archivo>` y se inspecciona como datos (listar con `zipfile`, extraer solo texto a `/tmp`, nunca ejecutar).
17. **Los frames no van al repo.** 240–720 PNGs pesan decenas de MB: siempre a `/tmp`. Al repo van solo: MP4 final, guion, momentos, scripts, voz, srt/timings y el zip.
18. **Verificar siempre el MP4 final, no solo los frames sueltos.** El encode puede recortar o alterar los subtítulos. Extraer frames con `-ss` después de `-i` y mirarlos con `read_file`; comparar ambos lados de cortes y cambios de fotos.

## Segunda generación (video 5: palomas HD) — errores nuevos y su arreglo

19. **El upscale desde 540×960 se ve blando.** Renderizar interno chico y escalar al codificar pierde nitidez aunque el MP4 diga 720×1280. **Estándar actual: render directo a 720×1280** (240 frames ≈ 20 s en este sandbox; costo asumible). Ver `scripts/render_palomas_flat_vector_hd.py`.
20. **El ala que apunta hacia atrás se confunde con la cola.** Un ala larga barrida atrás tapa la cola y se lee como vela/abanico de cola. Arreglo: segmentos más cortos, el ala **barre sobre el lomo** (de atrás-arriba a arriba) con las primarias en abanico **por encima** de la línea de la cola; en el planeo, pose de barrida atrás mezclada con `glide_w`. Y ojo al interpolar ángulos: convertir los ángulos de vuelo a +2π para que la transición pliegue→vuelo pase por atrás y no por adelante (si no, el ala gira por la cabeza).
21. **Patas largas en vuelo = rayas naranjas sobre la panza.** En vuelo las patas se **acortan 40–45%** y se repliegan a lo largo de la panza (la paloma real las mete bajo la cola). Sin patas de pie en el aire.
22. **Dos voladores que se cruzan se funden en un solo bulto.** Separar las trayectorias (vertical y horizontal) y **mirar el frame del cruce** antes de entregar; si se pegan, bajar/atrasar al secundario (en palomas: bajar la marrón 24 px y funcionó).
23. **La sincronía se calcula por palabra, no por frase.** Con `timings.json` proporcional, ubicar la palabra exacta del clímax («abre las alas» = palabra 22–24 de 30) y mover los keyframes de despegue para que el agache ocurra en «si algo la asusta» y el despliegue cubra «abre las alas». El sobresalto del personaje secundario va justo antes del despegue.
24. **El wav trae silencios que inflan el atempo.** Medir actividad real (envolvente por ventanas de 50 ms con numpy) antes de calcular: en palomas el wav duraba 11,98 s pero la voz real era 0,15–11,80 s. Atempo hasta ~1,30 se acepta en vertical; >1,35 → recortar guion y regenerar.
25. **`--text-y` en render directo HD:** con personajes en el suelo (pies ~y1100 en 720×1280), el subtítulo va a y≈1170. La regla sigue siendo «debajo de los pies de esa escena», pero hay que recalcularla por escena, no reusar el número de videos anteriores.
26. **El push puede ser rechazado si el remoto avanzó** (otro agente o un upload web del usuario, ej. `video11.mp4`). Protocolo: `git fetch` → `git log --oneline` en ambas direcciones + `git diff --name-only` → si los archivos no se pisan, **rebase** y push. Nunca force-push, nunca borrar trabajo ajeno.
27. **`__pycache__` se cuela al commit** (`py_compile` + `git add carpeta/`). Borrar la carpeta antes de commitear y excluirla del zip (`zip -x "*/__pycache__/*"`).
28. **Esperar 2–3 vueltas de render–inspección–parche.** El primer render siempre trae algo mal (ala vela, cabeza tapada, cuello raro). Presupuestarlas: renderizar → mirar 3–4 frames clave (suelo, acción, cruce, final) → parches atómicos con `assert` → re-renderizar. Ningún video de esta skill salió bien al primer intento.

## Tercera generación (tres referencias superpuestas y dos ritmos)

29. **Escena de 6 s no es grupo de fotos de 5 s.** Planificarlos por separado: 20 s tiene cortes a 6/12/18 y cambios de las tres imágenes a 5/10/15. Si se ajusta uno al otro, se pierde el ritmo solicitado. El último tramo puede ser parcial.
30. **La imagen oficial es horizontal, no una columna vertical.** Abrir `imagenes_superpuesta_oficial.png`: grande a la izquierda, mediana al centro, pequeña a la derecha, alineadas abajo. Los rectángulos en 720×1280 son `(14,62,268,180)`, `(306,108,196,134)` y `(532,130,158,112)`.
31. **Cambiar las tres significa fotos nuevas.** No basta mover las mismas o dejarlas congeladas 10 s: para 10 s buscar dos grupos distintos de tres. Verificar fuente/imagen, licencia y autor; en resultados web la miniatura puede corresponder a otra foto distinta del enlace.
32. **Montar fotos después del video base.** El panel RGBA es transparente fuera de los tres cuadros, evita tapar caras y se aplica sobre voz y subtítulos ya terminados; el script `agregar_imagenes_referenciales.py` conserva el audio AAC y deja los paneles en `/tmp`.
33. **Las fotos no reemplazan la animación.** Cada escena sigue necesitando gestos y movimiento relacionados con el tema. Revisar pies, sombras, contacto de mano/pelo y que la cola de un animal no pase por la cara de otro; inspeccionar cuatro recortes ×2 y volver a renderizar.
34. **El retraso de voz puede desaparecer por marcas `NOPTS`.** Al usar `atempo` y `adelay` antes de `apad/atrim`, regenerar timestamps con `asetpts=N/SR/TB` inmediatamente antes y después de `adelay`; comprobar actividad del audio decodificado.
35. **El fotograma en el cambio debe medirse con precisión.** A 24 fps, los frames 119/120 están a ambos lados de 5 s y los 143/144 de 6 s. Inspeccionar ambos en el MP4 final; `-ss` después de `-i` o `select` por índice.
