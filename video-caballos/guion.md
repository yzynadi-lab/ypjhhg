# Tu caballo no corre por miedo — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** animación flat vector 2D con rigging — caballos dibujados por código con patas articuladas en dos segmentos (cadera–rodilla, hombro–codo), crin y cola animadas, ciclo de galope completo.

## Método (versión corta de Onizuka, `skills/video-explicativo/SKILL.md`)

- **Gancho que contradice** en la primera frase (<10 palabras): «Tu caballo no corre por miedo: corre por alegría.»
- **Remate que enseña** al final: «con la crin al viento» — el término a repetir es **crin**.
- **Una idea por frase**, frases cortas, de tú, sin anunciar lo que viene.
- **Momentos** (`momentos.json`): un momento por idea; un protagonista (la yegua) que cambia de estado (galopa → salta → sigue), con el potro siguiéndola.
- **Duración**: 26 palabras ≈ 10 s con `atempo` leve sobre la voz de la plataforma.

## Texto narrado (26 palabras)

> Tu caballo no corre por miedo: corre por alegría. Galopa por el campo, salta el arroyo y sigue a su mamá, con la crin al viento.

## Momentos

| # | Palabra que dispara | Qué se ve (flat vector 2D con rigging) |
|---|---|---|
| 1 | «corre por alegría» | Yegua y potro galopando a la derecha; patas articuladas en ciclo de galope, crin y cola al viento, fondo con parallax |
| 2 | «salta el arroyo» | La yegua salta el arroyo del sendero (patas recogidas/extended en el aire); el potro salta justo detrás |
| 3 | «crin al viento» | Siguen galopando juntos hacia la derecha; la crin se mueve con el galope |

## Notas de producción

- Rigging 2D por código (`render_caballos.py`): cada pata tiene cadera/hombro → rodilla → casco, con fases de galope (delanteras juntas, traseras desfasadas), cuerpo con pitch y suspensión, cuello/cabeza con balanceo, crin y cola con onda propia.
- Fondo flat con parallax en capas (montañas, colinas, árboles, cerco, flores) que se desplaza según la velocidad del galope.
- Sin cifras ni datos duros que citar: comportamientos generales observables (el potro sigue a la madre, el salto del arroyo).
