# La máscara del mexicano — Octavio Paz

**Video final:** `mascara-mexicano-paz-70s.mp4` · 70,000 s · 720×1280 · 24 fps · 1680 frames · H.264/yuv420p + AAC.

Gancho exacto del encargo dentro de los primeros cuatro segundos. Interpretación de «Máscaras mexicanas» en *El laberinto de la soledad*, con distinción explícita entre tesis literaria, gancho y aplicación contemporánea.

## Estilo y montaje

- Core chibi Nijima copiado del ejemplo original: cabeza por normales, torso sombreado, brazos en cápsula. Animación procedural, no archivo Blender.
- Render 1440×2560 y reducción LANCZOS a 720×1280, sin upscale.
- 12 escenas: cambios a 6,12,18,24,30,36,42,48,54,60 y 66 s.
- Subtítulos uppercase bold, contorno negro y caja roja sobre palabras clave, y=1000.
- Tres fotos arriba, de mayor a menor y alineadas por la base, cambian cada 5 s. Hay 12 fotos licenciadas en cuatro conjuntos que reaparecen como motivos: 14 intervalos, 42 apariciones, sin repetición entre intervalos consecutivos. No se presentan como 42 fotografías diferentes.
- Las máscaras fotografiadas son venecianas y se usan solo como metáfora visual; no documentan una tradición mexicana. Los libros fotografiados son genéricos.
- Voz española; sin música añadida.

## Proyecto

`guion.md`: narración, atribución y fuentes literarias. `momentos.json` / `cronologia.json`: escenas y acciones. `timings.json` / `subtitulos.srt`: subtítulos. `audio/`: nueve tomas originales. `voz.wav`: mezcla final. `voz_produccion.json`: duraciones y velocidades medidas. `referencias/`, `referencias.json`, `fuentes.md`: recursos visuales, autores y licencias. `revision.md` / `verificacion.json`: revisión técnica y visual.

El ZIP excluye todos los MP4 y cachés; el video se descarga aparte. **Conservar el MP4: no eliminar sin autorización.** Ningún video o recurso previo se reemplaza.

## Reproducir

Linux + Python 3.11+, DejaVu Sans Bold instalada en `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`.

```bash
python3 -m pip install -r requirements.txt
python3 reproducir.py --salida mi-nuevo-video.mp4
```

La salida debe ser una ruta nueva. Fotogramas y paneles se crean solo en un directorio `/tmp/paz_*`. Se reutiliza el WAV final, sin nuevas llamadas TTS. `preparar_audio.py` permite reconstruir el WAV a partir de las tomas, pero rechaza sobrescribir el existente.
