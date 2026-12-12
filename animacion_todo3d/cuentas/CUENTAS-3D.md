# Cuentas — contrato obligatorio para «Animación todo 3D» (Estilo 2)

**Versión: `cuentas-3d-v1`.** Copia viva de la regla de cuentas de la Skill Universal
(`CUENTAS.md` / `skill-cuentas-9`), adaptada al estilo 3D por código (three.js).
El sistema original **no se modifica**: esto es una réplica funcional.

## Las 9 cuentas (tabla única de verdad)

Cada cuenta tiene **personaje fijo** (rig 3D), **voz fija** (Fish Audio) y **@usuario de marca de agua**.
Si un pedido dice «video para la cuenta N», se usan esas tres cosas de N, sin excepciones.

| Cuenta | Personaje (identidad fija) | Voz Fish Audio | reference_id | Marca de agua |
|---|---|---|---|---|
| 1 | Castaño corto con mechón, remera negra, pantalón oscuro | Mexicano | `0cb0b358bb9b48b4a0572ec6e3a98429` | @frederrico.nachel |
| 2 | Rulos negros, anteojos redondos, buzo mostaza | mexicano | `b0e04de04f6e4ace8deee82fa6d121e5` | @quinfue0 |
| 3 | **Melena oscura hasta los hombros, raya al costado, campera violeta, remera clara** (NUNCA el original) | EL MEXICANO | `c8b0e05177e6472793f4ef7e12865052` | @reflepirt |
| 4 | Rubio hacia arriba, campera de jean, remera marfil | HOMBRE MEXICANO | `bdc692a77e0a4a13b285d8b945c1dc04` | @mendayuj |
| 5 | Pelirrojo ondulado, pecas, remera verde, pantalón beige | Bangchan | `4682ff4c3f664d8ba8f75103c690fc29` | @ramirbl |
| 6 | Rodete oscuro, aros pequeños, suéter bordó | misterio ESP | `87b1bf937e604e728cd07431314e30ec` | @cfrondg |
| 7 | Canoso, barba corta, camisa azul con mangas dobladas | Seungmin | `b4b9921b320549d484ac1d67523a4bd0` | @kanzik67 |
| 8 | Melena y barba castañas, túnica clara con banda roja | Jesus la biblia | `dd6d9c37129d41aaa558809dbd48c701` | @fediaria01 |
| 9 | Melena blanca alborotada, bigote, traje marrón, chaleco y pizarra E=mc² | Lo que dijo Einstein meme | `11050782d6c14347a5ec077850c59083` | @randeke |

Los nombres de las voces se respetan **exactamente** como están escritos. Los `reference_id`
son de Fish Audio (modelo `s2.1-pro-free`). Detalle completo en `voces_cuentas.json`.

## Personajes 3D (reconstruidos en el estilo de este paquete)

- `perfiles3d.json` → los 9 perfiles con colores exactos (`hair`, `skin`, `shirt`, `pants`,
  `shoes`, `accent`), peinado (`style`), atuendo (`outfit`) y accesorios
  (`glasses`, `freckles`, `earrings`, `beard`, `mustache`, `prop`).
- `codigo/personajes3d.js` → `makePersonaje(perfil)` construye el rig 3D completo
  (mismo estilo de juguete que `Un paseo en el parque`: cápsulas, esferas, sombras suaves).
- `codigo/personajes3d.html?cuenta=N` → preview del personaje N.
- `ejemplo/personajes/cuenta-01.png … cuenta-09.png` → previews renderizados de las 9 cuentas.
- `jpg/01…09` → JPG de referencia aprobado de cada cuenta (identidad visual a respetar).

**Regla de identidad:** los colores de ropa/pelo y los accesorios son identidad fija.
Se pueden cambiar poses, expresiones, movimiento y entorno; NUNCA la identidad.
La Cuenta 3 es melena oscura + campera violeta (nunca el original de remera negra).

## Voz (Fish Audio)

- `cuentas/scripts/decir.py` → TTS con rotación de claves. `--estado` (salud),
  `--voces` (tabla), `decir.py "texto" --cuenta N -o audio/x.mp3`.
- Las claves van en `cuentas/.env` (copiarlo desde la carpeta `fish` de Drive).
  **Nunca** mostrar valores, incluirlo en ZIPs, commits ni subirlo a sitios compartidos.
  Ver `.env.example` para el formato (`FISH_KEY_1…FISH_KEY_31`, `FISH_MODELO=s2.1-pro-free`).
- `atempo` objetivo ≤ 1.30, nunca > 1.35.

## Marca de agua (valores fijados por el usuario — NO cambiar sin permiso)

Se quema el `@usuario` de la cuenta sobre el MP4 final, después de subtítulos y fotos.
`cuentas/scripts/marca_agua.py --cuenta N --video base.mp4 --salida final.mp4`.

| Parámetro | Valor |
|---|---|
| Tamaño | escala 7 = 32 px en 720×1280 |
| Opacidad | 0.62 |
| Salto de posición | cada 3.6 s |
| Fade | 12 % del tramo |
| Posiciones | 40 sorteadas con semilla 5 |
| Zonas prohibidas | franja de fotos (arriba, y < 24.5 %) y subtítulos (abajo, y y > 84.5 %) |
| Repetición mínima | no repite posición a menos de 0.18 × ancho |

Si el pedido no dice qué cuenta: preguntar UNA sola vez. Nunca inventar un @usuario
ni entregar un video sin marca.

## Puerta de control (antes de un render largo)

1. Resolver la cuenta indicada (1–9). Fuera de rango o ambigua → preguntar.
2. Cargar el perfil de `perfiles3d.json` y abrir el JPG de referencia de esa cuenta.
3. Construir el personaje con `makePersonaje(perfil)` (prohibido usar el personaje
   de ejemplo con otros colores y decir que es otra cuenta).
4. Renderizar un frame de prueba del personaje real y compararlo con el JPG
   (pelo, prenda, paleta, accesorios). Si no coincide → corregir antes del render largo.
5. Voz de la cuenta N (`decir.py --cuenta N`), subtítulos sincronizados con el audio real,
   marca de agua `@usuario` de N, revisión de ≥4 frames del MP4 final contra el JPG.
