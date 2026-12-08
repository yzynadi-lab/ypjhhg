# Revisión de producción — 2026-12-08

## Iteración visual 1

Se renderizaron 12 fotogramas clave (uno por escena). Se revisaron los frames 48, 792, 1200 y 1644 recortados y ampliados ×2 a 1360×1190, además de tres paneles con los doce encuadres. Se revisó también un panel de las doce fotos.

Hallazgos corregidos:
- Los párpados semicerrados del ejemplo heredado dejaban parches rectangulares de piel. Se usaron ojos abiertos con cejas y boca tristes, manteniendo parpadeo natural.
- El escudo rozaba la boca en la escena de la pared. Se bajó hasta el torso.
- La respuesta «estoy bien» aparecía demasiado pronto. Se sincronizó a 34,73 s, inmediatamente antes de la frase vocal.
- La expresión triste reaparecía antes de terminar la frase sonriente: se retrasó a 35,60 s.
- El rótulo de la escena de alegría ahora cambia a «Otras, es un escudo» junto con la narración.

## Iteración visual 2

Re-render y revisión ampliada de los mismos cuatro fotogramas. Pies apoyados, cabezas sombreadas por normales y máscaras separadas de los ojos cuando no están deliberadamente delante del rostro. El primer plano usa una máscara tapando el rostro por intención narrativa. Los reflejos y props son representaciones simbólicas, no una simulación óptica o física.

## Video final

- `mascara-mexicano-paz-70s.mp4`, 70,000 s exactos, 1680 frames, 720×1280 a 24 fps.
- H.264 High / yuv420p; AAC LC mono a 44100 Hz.
- Gancho hablado completo en los primeros cuatro segundos: actividad medida 0,06–3,92 s.
- Actividad global del AAC: 0,06–69,50 s. Atempo máximo 1,30×.
- Audio AAC idéntico bit a bit al del video base antes de superponer las fotos.
- Se extrajeron 52 fotogramas del MP4 con `-ss` después de `-i` y se revisaron en siete paneles: inicio, gancho, cierre y ambos lados de **todos** los cambios de escena y fotografía.
- Pruebas de píxeles confirman que cambian los tres recuadros en cada múltiplo de 5 s; los cortes de escena no cambian las fotos fuera de esa cadencia. Los múltiplos de 30 s cambian ambos elementos por coincidencia matemática.
- Subtítulos legibles, sin salir de bordes, mayúsculas y caja roja. La sincronía se verifica a nivel de frase por pausas de la señal, no se afirma alineación fonética certificada.
- 13 pruebas de la skill aprobadas.

## Atribución editorial

Gancho identificado como interpretación, no cita literal. La narración matiza explícitamente la generalización nacional. El ejemplo de mensajes y el cierre de confianza son aplicaciones actuales originales, no frases de Paz. Fotos y cubierta ilustrativas, no documentos biográficos.

Todos los paneles/fotogramas de revisión se mantienen solo en `/tmp`. ZIP sin MP4 ni cachés. MP4 final conservado. Ningún recurso anterior eliminado o reemplazado.
