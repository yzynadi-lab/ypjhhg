# Checklist de entrega (marcar todo antes de responder)

## Guion
- [ ] Gancho <10 palabras que contradice una creencia, en la primera frase
- [ ] Remate que enseña cada 8–10 s; cadena de preguntas; término a repetir definido
- [ ] Final vuelve al gancho (visible) + cierre «Mándaselo a quien…»
- [ ] Conteo de palabras acorde a la duración (~3,4/s ya acelerada; 10 s≈34, 15 s≈50, 30 s≈100)
- [ ] Autoevaluación 1–10 escrita en `guion.md` (nada por debajo de 9 sin reescribir)
- [ ] Datos con fuente citada y fecha de corte; sin cifras dudosas; sin anunciar («Dato curioso» fuera)
- [ ] `momentos.json` con un momento por idea, palabra exacta, protagonista que cambia de estado

## Animación
- [ ] Render directo 720×1280 (estándar 2ª generación; sin upscale blando)
- [ ] Frames clave mirados con `read_file` (inicio / mitad / clímax / cruce / final): nada tapado, cortado ni flotando; en vuelo: ala distinguible de la cola y patas replegadas
- [ ] Pies/cascos apoyados en el suelo en los frames de contacto; sombras suaves bajo los personajes
- [ ] Cada movimiento es lo que esa cosa hace en la vida real en ese momento (nada de adorno que no tiene que ver)
- [ ] El clímax visual (salto, caza, encuentro) cae dentro de la ventana de su frase en `timings.json`

## Voz y subtítulos
- [ ] Voz generada con `voice_id` elegido en este chat (`add_voice` si es chat nuevo)
- [ ] Duración cruda **y actividad real** medidas (sin contar silencios del wav); `atempo` ≤ ~1,30 (si pasa de ~1,35, guion recortado y voz regenerada)
- [ ] `timings.json` + `subtitulos.srt` generados desde la duración real; última frase hasta DUR−0,3
- [ ] Subtítulos quemados con `--text-y` debajo de los pies; ninguna línea cortada en los bordes

## Encode y verificación
- [ ] MP4: duración exacta pedida, 720×1280, 24 fps, audio AAC (verificado con ffmpeg -i)
- [ ] Frames extraídos **del MP4 final** mirados: subtítulo legible, escena correcta, nada tapado

## Entrega descargable
- [ ] Carpeta `video-<tema>/` completa (guion, momentos, script, voz, srt, timings) y `.zip` en la raíz (sin `__pycache__` y **sin el MP4**)
- [ ] **MP4 subido a la carpeta en git** (solo el archivo) para el link raw de descarga — pendiente de eliminar cuando el usuario confirme (salvo «guárdalo como ejemplo»)
- [ ] `git fetch` antes del push; si el remoto avanzó, rebase (nunca force-push)
- [ ] Commit + push **solo a la rama de trabajo**; zip y MP4 verificados en GitHub con `gh api …/contents/…` (size > 0)
- [ ] Links raw entregados: zip, carpeta y **MP4 (descarga)** (el visor no descarga .zip: no alcanza con `present_file`)
- [ ] MP4 presentado con `present_file` para preview en el visor
- [ ] Mensaje de entrega con: título, duración, qué se ve por escena, specs verificadas, links y **recordatorio de eliminar el MP4 tras la descarga confirmada**
