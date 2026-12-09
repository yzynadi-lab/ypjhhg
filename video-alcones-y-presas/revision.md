# Registro de revisión — 2026-12-08

## Vuelta 1: cuatro fotogramas ampliados ×2

Revisados con visor los frames 0, 140, 204 y 372; recorte (30,325)–(690,980), ampliado a 1320×1310 en `/tmp`.

Hallazgos: las plumas quedaban ocultas por el volumen del ala; el mechón original estaba recortado por el sprite; la paloma se acercaba demasiado a la cabeza del observador.

Correcciones: plumas alargadas y separadas, margen superior para mechón, trayectoria más alta. Inicio sin parpadeo.

## Vuelta 2: mismos cuatro fotogramas ampliados ×2

Revisados nuevamente: ojos dentro de la cara, siluetas de alas distinguibles de la cola, pequeñas patas replegadas, sombra y pies apoyados. Render completo de 384 frames a 1440×2560 reducido por LANCZOS a 720×1280.

## Vuelta 3: video codificado

Primera revisión del MP4 mostró aproximación excesiva de ambas aves durante la evasión: se cambió la paloma a una trayectoria alta hacia la derecha, separada del halcón. Se renderizó nuevamente toda la escena 2.

La comprobación de actividad de audio detectó un desplazamiento temporal en la primera pasada: se corrigieron PTS después de atempo y después de adelay. `voz-final.wav` dura exactamente 16 s; actividad medida del AAC final: 0,40–15,62 s. Aceleración 1,056579×, menor que 1,30.

## Entrega final verificada

Archivo: **halcones-y-presas-16s.mp4**.

- 16,000 s, 384 frames, 720×1280, 24 fps, H.264 High / yuv420p, AAC LC 44,1 kHz mono.
- Las tres fotos cambian en 119/120, 239/240 y 359/360; diferencias medias >10 en cada recuadro.
- Las fotos no cambian en los cortes de escena 143/144 y 287/288; diferencias <3 por compresión.
- Fotogramas extraídos del MP4 usando `-ss` después de `-i`: 0,24,119,120,143,144,204,239,240,287,288,359,360,383. Todos revisados en cuatro paneles de comparación.
- Mayúsculas bold, borde negro y caja roja; posición de subtítulos y=1000, sin cubrir caras. Se conserva el silencio de inicio y final.
- 12 fotografías diferentes de páginas individuales de Pexels, licencia consultada; referencias presentes todo el video.
- Audio AAC idéntico, bit a bit, antes y después del montaje fotográfico.
- 13 pruebas de la skill aprobadas. Ningún recurso anterior modificado.

Las codificaciones intermedias se conservan con nombres separados. El ZIP no contiene MP4 ni cachés. Las imágenes temporales de revisión permanecen solo en `/tmp`.
