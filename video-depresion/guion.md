# No es flojera — Guion (10 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** skill `/animacion_nijima` — 3D chibi suave estilo reel (cabeza esférica, pelo casco, torso negro, habitación de pared azul/cama morada) con **nube de lluvia sobre la cabeza** que se abre cuando habla de tratamiento.

## Método (Onizuka, resumen)

- **Gancho que contradice** en la primera frase (<10 palabras): «La depresión no es debilidad.»
- **Término a repetir:** **enfermedad** (y su contraparte visual: **tratamiento**).
- **Remate que enseña:** «No es pereza ni tristeza pasajera: tiene tratamiento.»
- **Final que vuelve al gancho:** «Mándaselo a quien dice que es flojera» — flojera ↔ debilidad/pereza del gancho.
- **Duración:** 23 palabras ≈ 10 s con `atempo` leve.

## Texto narrado (23 palabras)

> La depresión no es debilidad: es una enfermedad. No es pereza ni tristeza pasajera: tiene tratamiento. Mándaselo a quien dice que es flojera.

## Momentos

| # | Palabra que dispara | Qué se ve |
|---|---|---|
| 1 | «no es debilidad» | Chibi sentado en la cama, encorvado, ojos caídos y boca triste; nube gris sobre su cabeza lloviendo sobre él |
| 2 | «tiene tratamiento» | La nube se parte en dos y abre un sol; él levanta la cabeza, cejas y boca pasan de tristes a sonrientes |
| 3 | «es flojera» | Erguido y sonriente con el sol; las gotas cesan y la nube se desvanece — vuelve al gancho («no es flojera») |

## Fuentes

- Organización Mundial de la Salud, «Depresión»: la depresión es una enfermedad común y **tratable**; no es una debilidad personal. Fecha de corte: diciembre 2026. (Sin cifras en el guion para no arriesgar datos.)

## Notas de producción

- Render `render_depresion.py` (copia de `animacion_nijima/scripts/render_chibi_3d.py`): misma escena y rig, con **boca triste (`sad`) y cejas `sad`** añadidos, estado de ánimo constante (encorvado) y capa de **nube + gotas + sol** por frame.
- Coreografía: nube lluviosa 0 → «tiene tratamiento» parte la nube (0,8 s) y sonríe → final sin nube.
- Subtítulos: caja roja en **ENFERMEDAD** y **TRATAMIENTO**.

## Autoevaluación

9/10 — gancho <10 palabras que contradice una creencia («no es debilidad»), término memorable (enfermedad), remate que enseña (es tratable), cierre «Mándaselo a quien…» que vuelve al gancho (flojera), frases cortas de tú, sin anunciar, sin cifras dudosas.
