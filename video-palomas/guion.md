# Tu paloma no camina: vuela — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** flat vector 2D con rigging, render directo a 720×1280 (sin upscale), paleta cálida de amanecer, plaza con fuente, parallax y paneo suave de cámara al despegar.

## Método (Onizuka, versión corta — ver `skill/guion-onizuka.md`)

- **Gancho que contradice** (<10 palabras): «Tu paloma no camina: vuela.»
- **Término a repetir**: **vaivén** (el movimiento de cabeza al caminar).
- **Remate que enseña**: «Camina, pica y vuela» (el ciclo completo en el cierre).
- **Final que vuelve al gancho**: la última frase repite el ciclo del gancho, ya visto en pantalla.
- Autoevaluación 1–10: detiene 9 · entiende 10 · divierte 8 · se queda 9 · se lleva algo nuevo 9 → promedio 9.

## Texto narrado (30 palabras)

> Tu paloma no camina: vuela. En la plaza busca migas con la cabeza en vaivén, y si algo la asusta, abre las alas y se va. Camina, pica y vuela.

## Momentos

| # | Palabra que dispara | Qué se ve (flat vector 2D con rigging) |
|---|---|---|
| 1 | «vuela» | Paloma heroína caminando en la plaza con el vaivén de cabeza; compañeras picoteando migas |
| 2 | «vaivén» | Primer plano de la caminata: cabeza en vaivén, patitas articuladas paso a paso |
| 3 | «abre las alas» | Se agacha, despliega las alas (rig de dos segmentos) y despega |
| 4 | «se va» | Vuela en diagonal con otra paloma, aleteo completo, hacia el sol |
| 5 | «Camina, pica y vuela» | Planeo final con las alas abiertas; la que quedó sigue picoteando en la plaza |

## Notas de producción

- Rig completo por código (`render_palomas.py`): cuerpo inclinable, cabeza con vaivén y picoteo, alas articuladas (hombro–codo–muñeca con plumas primarias) que se pliegan/despliegan, cola en abanico, patas de dos segmentos con dedos.
- Cuello tornasolado (verde/violeta) y ojos rojos, como las palomas reales de plaza.
- Fondo: fuente con chorros animados, skyline, árboles, farolas, adoquines en perspectiva; paneo de cámara al despegar y viñeta suave.
- Sin cifras ni datos duros: comportamiento observable de palomas de plaza (caminan con vaivén, pican migas, vuelan si se asustan).
