# Revisión técnica y visual

Revisión hecha sobre fotogramas extraídos del MP4 final (no sobre los PNG intermedios), ampliando caras, manos y la franja de fotos. Cada defecto encontrado se corrigió y se volvió a renderizar antes de codificar.

## Identidad del personaje (Cuenta 3)

- Melena oscura con raya al costado, campera violeta con bolsillos y tiradores crema, remera clara, pantalón oscuro, zapatillas blancas: coincide con `animacion_nijima/cuentas/jpg/03-melena-violeta.jpg`.
- El render consume `personaje.json` (perfil 3, sha256 `7901b1b4…`), sin valores por defecto de otro perfil.
- Revisado en zoom ×2 sobre caras en 1 s, 8 s, 15 s y 19 s, y en los cuatro cortes de escena. Sin cambios de peinado, ropa ni proporción entre escenas.

## Defectos encontrados y corregidos

| # | Defecto | Corrección |
|---|---------|------------|
| 1 | Mano del saludo quedaba detrás del pelo y la cabeza | Brazo abierto hacia afuera: mano en (332+16·sen, 158), codo en (330, 228) |
| 2 | Los granos del «esparcido» caían debajo de las piernas del personaje, no en la zona de los patos | Barrido acortado de 326 a 224 px y velocidad de salida aumentada: los granos aterrizan entre x≈127 y 327, sobre los patos |
| 3 | La pose de inclinación era indistinguible de la pose base | Nuevas articulaciones de alcance hacia abajo, inclinación de 10°, cabeza 8 px más baja y asentimiento extra; ojos «half» al 60 % del gesto |
| 4 | La mano izquierda de «brazos abiertos» se escondía detrás del pelo | Ambas manos a altura del pecho, siguiendo la captura de referencia |
| 5 | Corazón de cierre quedaba tapado por el cuerpo | Reubicado en (548, 548) |
| 6 | Troncos de árbol dibujados encima de la banda de agua en la escena de los patitos | Los árboles se dibujan antes del agua y con base en y=440 |
| 7 | Árboles de la escena 2 flotaban en el cielo | Base corregida a y=540, antes del estanque |
| 8 | `NameError: b` y ruta de import rota (`sys.path`) | `b = bob` en `pose_at`; `sys.path` apunta a `animacion_nijima/cuentas` |
| 9 | Dos fotos del set eran oscuras o de bajo contraste en 158×112 | Se reemplazaron por tomas más luminosas (mujer alimentando aves y hembra con patitos) |

Falsas alarmas revisadas: los «puntos blancos» del césped son los brillos de ojo de los patos y de las zapatillas, no artefactos.

## Subtítulos

- Mayúsculas, negrita, contorno negro y caja roja sobre la palabra clave; `y=1000`.
- Ancho máximo medido: 592 px de 640 permitidos; los saltos de línea se probaron con PIL antes de fijarlos en `timings.json`.
- 9 bloques sincronizados con las pausas reales del audio final: 0.40–2.55, 2.98–5.16, 5.60–7.23, 7.58–9.89, 10.40–11.84, 12.27–13.44, 13.52–15.23, 15.62–17.49, 17.76–19.48 s.
- Ningún subtítulo queda tapado por las fotos ni por las manos del personaje.

## Audio

- Voz única en español, sin música. Aceleración `atempo=1.28125` (por debajo del límite 1.35) y retardo de 361 ms para que el gancho entre a los 0.40 s.
- Actividad medida en el MP4 final: 0.40–19.60 s; no hay huecos internos mayores a 0.40 s. Silencios de frase entre 0.20 y 0.50 s, coherentes con el corte de subtítulos.

## Montaje

- 20.00 s exactos, 480 frames, 720×1280, 24 fps, H.264/yuv420p + AAC.
- Render a 1440×2560 con supermuestreo 2× y reducción LANCZOS: sin bordes duros ni aliasing en el contorno del personaje.
- Cortes de escena en 6, 12 y 18 s; cambios de set de fotos en 5, 10 y 15 s. Se verificó en pares de frames 4.95/5.05, 9.95/10.05, 11.95/12.05, 14.95/15.05 y 17.95/18.05 s: los dos relojes son independientes y nunca se pisan.
- Los tres paneles respetan el layout oficial: mayor a la izquierda (268×180), mediano (196×134) y menor a la derecha (158×112), alineados por la base en y=242, borde negro fino. No tapan la cara (centro de cabeza en y≈658).

## Notas menores aceptadas

- Las nubes del fondo se ven en los huecos entre fotos, como en la referencia `imagenes_superpuesta_oficial.png`. No se agregó ningún fondo artificial.
- El pato del estanque se mueve con un bob suave; no hay simulación de agua, es estilización chibi.
