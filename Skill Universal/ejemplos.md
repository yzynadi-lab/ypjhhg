# Ejemplos: los videos ya hechos con esta skill

Los cinco primeros ejemplos son históricos y pueden no cumplir las reglas actuales de fotos cada 5 s y escenas cada 6 s. No copiarlos sin adaptar su timeline.

Rama de referencia: `arena/0d479fcb-ypjhhg` (los links raw siguen funcionando mientras exista la rama).

| # | Título | Duración | Estilo / receta | Script | Carpeta |
|---|---|---|---|---|---|
| 1 | ¿Qué es el amor? | 10 s | Corazón 3D low-poly que rota y late | `scripts/render_corazon_3d.py` | `video-que-es-el-amor/` |
| 2 | El amor camina así | 15 s | Personajes 2D articulados (mujer y hombre se encuentran y caminan de la mano) | `scripts/render_personajes_2d.py` | `video-amor-caminando/` |
| 3 | Tu cocodrilo no está dormido | 30 s | Cocodrilos 2D + guardián y visitantes (método Onizuka completo, con fuentes) | `scripts/render_cocodrilos_2d.py` | `video-cocodrilos-zoo/` |
| 4 | Tu caballo no corre por miedo | 10 s | Flat vector 2D con rigging (yegua y potro, salto del arroyo) | `scripts/render_caballo_flat_vector_rigging.py` | `video-caballos/` |
| 5 | Tu paloma no camina: vuela | 10 s | **Flat vector HD con rigging completo** (render directo 720×1280, plaza al amanecer con fuente animada, 4 palomas, vuelo con alas articuladas) | `scripts/render_palomas_flat_vector_hd.py` | `video-palomas/` |

Links directos (patrón: `https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/0d479fcb-ypjhhg/<ruta>`):

- Video 1: `video-que-es-el-amor.zip` · `video-que-es-el-amor/que-es-el-amor.mp4`
- Video 2: `video-amor-caminando.zip` · `video-amor-caminando/amor-caminando.mp4`
- Video 3: `video-cocodrilos-zoo.zip` · `video-cocodrilos-zoo/cocodrilos-en-el-zoologico.mp4`
- Video 4: `video-caballos.zip` · `video-caballos/caballos.mp4`
- Video 5: `video-palomas.zip` · `video-palomas/palomas.mp4`

## Qué aprender de cada uno

- **Video 1** — el pipeline mínimo viable: malla 3D por código + voz + subtítulos en 10 s. Lección: sacar los contornos de triángulos (`lecciones.md` §13).
- **Video 2** — rig de personas caminando + historia en 3 actos (separados → encuentro → juntos). Lección: pies apoyados (§6) y `--text-y` debajo de los pies (§4).
- **Video 3** — el método Onizuka aplicado entero: gancho que contradice, remates, cadena de preguntas, término (*tercer párpado*), `momentos.json`, fuentes citadas y autoevaluación. Lección: sincronizar el clímax visual con su frase (§2).
- **Video 4** — flat vector con rigging animal: fases de galope por par de patas, pose de salto interpolada, crin/cola con onda propia. Lección: orden de dibujo potro/yegua (§7) y agua después de sombras (§8).
- **Video 5** — la 2ª generación: render directo HD sin upscale, paleta cálida de amanecer, fuente animada, parallax + paneo, viñeta; rig de ave completo (vaivén de cabeza, picoteo, alas de 2 segmentos con primarias pliegue→batir→planeo, patas que se repliegan en vuelo). Lecciones: ala sobre el lomo y no sobre la cola (§20), patas cortas en vuelo (§21), separar voladores en el cruce (§22), sincronía por palabra (§23), medir actividad real de la voz (§24). **Este es el estándar a imitar en videos nuevos.**

## Variaciones naturales para un próximo video

- Mismo rig, otro animal: perro galopando, jirafa caminando, elefante bebé siguiendo a la madre.
- Personaje con poses (como el perro de Onizuka): guardián/niña que reacciona (señala, se sorprende) en momentos clave.
- Serie con el mismo formato: «Tu <animal> no …: …» + término a repetir, 10–30 s por episodio.
- Combinar recetas: animales flat vector + humanos articulados en la misma escena (el video 3 ya lo hace).

## Referencias de la actualización

- Si está presente en la rama, `video-caballos-duenos/` muestra 20 s con cortes a **6, 12 y 18 s**, 3D chibi, render directo con SS 2× y movimientos. Es anterior a la regla de superponer fotos.
- Si está presente, `video-gatos-amarillos/` muestra dos grupos de tres fotos a **0–5 y 5–10 s**, con fuentes y un montaje posterior al video base. Ese encargo concreto cortaba también la escena a 5 s; para producciones nuevas la regla general de escena es **6 s**, salvo instrucción distinta.
- La referencia que acompaña siempre a esta skill es `imagenes_superpuesta_oficial.png`. Para futuras producciones no se depende de que esos videos o sus MP4 temporales sigan disponibles: usar el script general `scripts/agregar_imagenes_referenciales.py` y el procedimiento actual.
