# Tu caballo también te reconoce

**Duración:** 20 segundos · **Formato:** vertical 9:16, 720 × 1280, 24 fps.
**Estilo:** `/animacion_nijima`: chibi de cabeza esférica, pelo castaño y torso negro, luz suave, sombreado por normales y render directo a 2× con reducción LANCZOS. Subtítulos blancos en mayúsculas, contorno negro y palabra clave con caja roja.

## Narración (46 palabras)

> Tu caballo no solo te escucha: también te reconoce. Aprende tu voz y tus gestos. Con cada cuidado y cada paseo, construyen confianza. Porque un vínculo no se impone: se gana con paciencia, paso a paso. Juntos forman un gran equipo. Mándaselo a quien ama caballos.

**Idea:** empezar con el reconocimiento, volverlo visible en cuidados y paseo, y cerrar con el vínculo como trabajo compartido. Término memorable: **confianza**. El guion evita equiparar la impronta con cualquier vínculo y no presenta una postura corporal aislada como prueba de afecto.

## Cuatro planos, con cortes cada seis segundos

| Tiempo | Plano | Acción |
|---|---|---|
| 0–6 s | Establo cálido | La persona cuida al caballo; él orienta las orejas, parpadea y se acerca. |
| 6–12 s | Potrero de día | Paseo montado: el caballo avanza con las patas articuladas, la crin y la cola en movimiento. |
| 12–18 s | Potrero al atardecer | La persona abraza al caballo; este baja la cabeza hacia ella. |
| 18–20 s | Primer plano de cierre | Cambio de encuadre: caballo y persona juntos miran al frente durante la invitación a compartir. |

Los cortes son duros y ocurren exactamente en **6, 12 y 18 segundos**. Los momentos de la voz y las entradas de subtítulos están en `voz_produccion.json` y `timings.json`; el SRT deriva de las mismas ventanas.

## Fuentes y matices

- Proops y McComb, *Cross-modal individual recognition in domestic horses extends to familiar humans*, Proceedings of the Royal Society B (2012), DOI [10.1098/rspb.2012.0626](https://doi.org/10.1098/rspb.2012.0626): los caballos del estudio asociaron voces y personas conocidas. [Texto completo](https://pmc.ncbi.nlm.nih.gov/articles/PMC3385734/).
- *Exploring the induction and measurement of positive affective state in equines through a personality-centred lens*, Scientific Reports (2025), DOI [10.1038/s41598-025-98034-8](https://doi.org/10.1038/s41598-025-98034-8): las respuestas a interacciones positivas varían entre individuos; el contacto no demuestra por sí solo un estado emocional.

Fecha de consulta: 8 de diciembre de 2026. «Construyen confianza» es un mensaje narrativo sobre el cuidado, no una promesa de comportamiento para todos los caballos.

## Producción

- Personajes y movimiento: copia adaptada de `animacion_nijima/scripts/render_chibi_3d.py`; esfera por normales, torso con degradado, brazos en cápsula y caballo articulado. Fondos creados para este video y cacheados como elementos de escena.
- Voz en español: seis frases con la misma voz, normalizadas y unidas con pausas cortas. Actividad medida, ajuste `atempo` y desplazamiento documentados en `voz_produccion.json`.
- Subtítulos: copia adaptada de `overlay_subs_reel.py`, `--text-y 1000`, con palabra clave en rojo.
- Evaluación: gancho 9/10; claridad 9/10; imagen y progresión 9/10; cierre compartible 9/10. Se prioriza precisión sobre una afirmación sentimental presentada como hecho.
