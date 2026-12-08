# Tu auto no corre: pelea con el aire — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** flat vector 2D con rigging (render directo 720×1280, estándar 2ª generación) **con sobreposición de fotos reales oficiales** al estilo Onizuka: tarjetas con foto de Wikimedia Commons + crédito de autor y licencia en pantalla.

## Método (Onizuka, versión corta — ver `Skill Universal/guion-onizuka.md`)

- **Gancho que contradice** (<10 palabras): «Tu auto no corre: pelea con el aire.»
- **Término a repetir**: **aire** («pelea con el aire» aparece dos veces).
- **Remate que enseña**: «Liso como una gota» (la forma aerodinámica, con el Volkswagen XL1 en pantalla).
- **Final que vuelve al gancho**: «Pelea con el aire» cierra el video ya visto en pantalla.
- Autoevaluación 1–10: detiene 9 · entiende 10 · divierte 8 · se queda 9 · se lleva algo nuevo 9 → promedio 9.

## Texto narrado (29 palabras)

> Tu auto no corre: pelea con el aire. A cien por hora, la mitad de su fuerza va contra el viento. Liso como una gota. Pelea con el aire.

## Momentos

| # | Palabra que dispara | Qué se ve |
|---|---|---|
| 1 | «aire» | Auto dibujado (flat vector riggeado) viajando por la ruta; líneas de viento en contra |
| 2 | «mitad» | **Sobreposición foto real:** Toyota Prius 2004 (Wikimedia Commons) con crédito en pantalla, mientras el viento se intensifica |
| 3 | «gota» | **Sobreposición foto real:** Volkswagen XL1, el auto-gota (Wikimedia Commons) con crédito en pantalla |
| 4 | «Pelea con el aire» | El auto acelera: fondo más rápido, viento a full, cierre |

## Fuentes (ver `fuentes.md` para el detalle completo)

- Dato central: a ~100 km/h la resistencia aerodinámica es cerca de la mitad de la resistencia total contra la que trabaja el motor (AutoExpert, 2025); otros análisis la estiman en ~60 % de la potencia a esa velocidad (CATI). Fecha de corte: 2026-12-08.
- Foto Prius: «Prius2004.JPG», Kowloonese, CC BY-SA 3.0, Wikimedia Commons.
- Foto XL1: «Volkswagen_XL1.jpg», Thomas Wolf, CC BY-SA 3.0 DE, Wikimedia Commons.

## Notas de producción

- Escena dibujada por código (`render_autos.py`): auto de perfil con ruedas que giran (radios), rebote y cabeceo sutiles, rutas con parallax (montañas, guardarraíl, postes, árboles), líneas de viento que golpean el auto y aumentan con la narración.
- Las fotos se muestran en tarjetas con borde y sombra, animadas (entran con zoom suave + fade), con título y crédito de autor/licencia en la barra inferior — formato de sobreposición estilo Onizuka.
- Sin cifras dudosas: «la mitad» es la cota conservadora entre las fuentes citadas.
