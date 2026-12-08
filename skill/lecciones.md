# Lecciones: errores reales ya cometidos y su arreglo

No repetir. Están ordenadas por etapa del pipeline.

## Guion / tiempos

1. **La voz cruda no dura lo que uno calcula.** Nuestra voz TTS va a ~2,0–2,6 palabras/s según el texto (no 3,4). Siempre medir el wav (`wave`) y calcular `atempo = cruda / (duración − 0,8)`. Si el atempo necesario pasa de ~1,35, **recortar el guion y regenerar la voz**, no acelerar más.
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
18. **Verificar siempre el MP4 final, no solo los frames sueltos.** El encode puede recortar, el subtítulo puede quedar bajo el encode, etc. Extraer 2–3 frames del MP4 con `-ss` y mirarlos con `read_file` antes de entregar.
