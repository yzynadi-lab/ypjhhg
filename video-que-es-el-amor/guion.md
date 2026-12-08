# ¿Qué es el amor? — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.

## Texto narrado

> ¿Qué es el amor? Es sentir hogar en otra persona. Es elegir cuidarla, escucharla y quedarse, incluso en los días difíciles.

## Escenas

| Tiempo real | Visual | Narración / subtítulo |
|---|---|---|
| 0,40–1,61 s | Corazón 3D (modelado por código) girando suavemente sobre fondo cálido con partículas | «¿Qué es el amor?» |
| 1,61–4,03 s | El corazón late (pulso) mientras gira | «Es sentir hogar en otra persona.» |
| 4,03–9,80 s | El corazón completa el giro y queda de frente, con brillo central | «Es elegir cuidarla, escucharla y quedarse, incluso en los días difíciles.» |

> La voz sintetizada duraba 10,53 s; se aceleró un 15 % (`atempo=1.15`) para entrar en los 10 s exactos del video. Los tiempos salen de la duración real del audio (`timings.json` / `subtitulos.srt`).

## Notas de producción

- El corazón es una malla 3D generada por código (`render.py`): contorno paramétrico inflado en volumen, rotación y pulsación programadas, render por software con sombreado plano.
- La voz se sintetiza por líneas para poder medir la duración real de cada frase y sincronizar los subtítulos (`subtitulos.srt`) con la narración.
- Los tiempos exactos de subtítulos se calculan desde la duración real del audio y quedan en `subtitulos.srt`.
