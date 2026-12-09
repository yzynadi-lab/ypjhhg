# Checklist de entrega (marcar todo antes de responder)

## Bloqueo por cuenta (cuentas-v2)

- [ ] Cuenta pedida coincide con `personaje.json`; no se tomó la de un video anterior.
- [ ] JPG aprobado abierto, constructor disponible y renderer conectado al perfil correcto.
- [ ] Frame de escena real aprobado ANTES de render largo; no basta la ficha estática.
- [ ] Cabello, ropa, colores y accesorios comprobados en al menos cuatro frames del MP4 final.
- [ ] Si es Cuenta 3: melena oscura + campera violeta + remera clara; NO personaje original.
- [ ] Si faltan recursos, no se entrega un personaje sustituto; se pide el paquete completo.


## Guion
- [ ] Gancho <10 palabras que contradice una creencia, en la primera frase
- [ ] Remate que enseña cada 8–10 s; cadena de preguntas; término a repetir definido
- [ ] Final vuelve al gancho (visible) + cierre «Mándaselo a quien…»
- [ ] Conteo de palabras acorde a la duración (~3,4/s ya acelerada; 10 s≈34, 15 s≈50, 30 s≈100)
- [ ] Autoevaluación 1–10 escrita en `guion.md` (nada por debajo de 9 sin reescribir)
- [ ] Datos con fuente citada y fecha de corte; sin cifras dudosas; sin anunciar («Dato curioso» fuera)
- [ ] `momentos.json` con un momento por idea, palabra exacta, protagonista que cambia de estado

## Animación
- [ ] Frames clave mirados con `read_file` (inicio / mitad / clímax / final): nada tapado, cortado ni flotando
- [ ] Pies/cascos apoyados en el suelo en los frames de contacto; sombras suaves bajo los personajes
- [ ] Cada movimiento es lo que esa cosa hace en la vida real en ese momento (nada de adorno que no tiene que ver)
- [ ] El clímax visual (salto, caza, encuentro) cae dentro de la ventana de su frase en `timings.json`

## Voz y subtítulos
- [ ] Voz generada con `voice_id` elegido en este chat (`add_voice` si es chat nuevo)
- [ ] Duración cruda medida; `atempo` calculado y ≤ ~1,35 (si no, guion recortado y voz regenerada)
- [ ] `timings.json` + `subtitulos.srt` generados desde la duración real; última frase hasta DUR−0,3
- [ ] Subtítulos quemados con `--text-y` debajo de los pies; ninguna línea cortada en los bordes

## Encode y verificación
- [ ] MP4: duración exacta pedida, 720×1280, 24 fps, audio AAC (verificado con ffmpeg -i)
- [ ] Frames extraídos **del MP4 final** mirados: subtítulo legible, escena correcta, nada tapado

## Entrega descargable
- [ ] Carpeta `video-<tema>/` completa (guion, momentos, script, voz, srt, timings, MP4) y `.zip` en la raíz
- [ ] Commit + push **solo a la rama de la sesión**; zip verificado en GitHub con `gh api …/contents/…` (size > 0)
- [ ] Links raw entregados: zip, carpeta y MP4 (el visor no descarga .zip: no alcanza con `present_file`)
- [ ] MP4 presentado en el visor para preview inmediato
- [ ] Mensaje de entrega con: título, duración, qué se ve por escena, specs verificadas y qué trae la carpeta
