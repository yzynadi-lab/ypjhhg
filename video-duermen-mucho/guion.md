# Cansado de dormir — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** 3D chibi suave al estilo de las capturas de Instagram del usuario — cabeza esférica grande con pelo castaño tipo casco y mechón, torso negro redondeado, brazos delgados de piel, sombreado suave tipo Blender (luz cálida, sombras blandas), habitación con pared azul, cama con manta morada y piso de madera. Subtítulos bold blancos con contorno negro y **resaltado en rojo** en la palabra clave (como en la referencia).

## Método (Onizuka, resumen)

- **Gancho que contradice** en la primera frase (<10 palabras): «Dormir doce horas y seguir cansado no es pereza.»
- **Término a repetir:** **apnea**.
- **Remate que enseña:** «Pausas al respirar cortan el sueño profundo.» (en la apnea el cuerpo se despierta para respirar y el sueño se fragmenta.)
- **Final que vuelve al gancho:** «Mándaselo a quien duerme mucho» — y el personaje se vuelve a dormir igual que al inicio (el video cierra en bucle).
- **Duración:** 24 palabras ≈ 10 s. La primera versión (33 palabras) exigía `atempo` 1,60 y la segunda (25) 1,35 — el límite de la skill es ~1,30 (nunca >1,35 → recortar y regenerar); se recortó hasta 24 y la voz se regeneró.

## Texto narrado (24 palabras)

> Dormir doce horas y seguir cansado no es pereza: puede ser apnea. Pausas al respirar cortan el sueño profundo. Mándaselo a quien duerme mucho.

## Momentos

| # | Palabra que dispara | Qué se ve |
|---|---|---|
| 1 | «no es pereza» | Personaje durmiendo en la cama, manta morada subiendo y bajando con la respiración, «Zzz» flotando |
| 2 | «puede ser apnea» | La alarma de la mesita suena, se sobresalta, se sienta bostezando con los brazos estirados hacia arriba |
| 3 | «cortan el sueño profundo» | Sentado en la cama, se le cae la cabeza (se duerme parado) y se despierta de un salto; cabecea dos veces |
| 4 | «Mándaselo a quien» | Se tira de nuevo, jala la manta, se tapa y vuelve a dormir con «Zzz» — cierra en el gancho |

## Fuentes

- Mayo Clinic, «Apnea obstructiva del sueño»: ronquidos fuertes, pausas en la respiración y sueño no reparador pese a pasar toda la noche en cama. Fecha de corte: diciembre 2026.

## Notas de producción

- Render `render_sueno.py` (patrón HD 2ª generación: directo 720×1280 @24 fps, 240 frames, supersampling 2× + LANCZOS para que no se vea pixelado) con sombreado por normales (numpy) en la cabeza esférica.
- Coreografía sincronizada por palabra: alarma + sobresaltado en «apnea», cabeceos en «cortan el sueño profundo», vuelta a la cama en «Mándaselo a quien».
- Subtítulos con resaltado rojo en la palabra clave («APNEA») al estilo de la referencia (`overlay_subs_reel.py`).

## Autoevaluación

9/10 — gancho <10 palabras que contradice una creencia, término memorable (apnea), remate que enseña, cierre «Mándaselo a quien…», frases cortas de tú, sin anunciar, una idea por frase.
