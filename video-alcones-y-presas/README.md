# Halcones y presas

Video vertical de 16,000 s, 720×1280, 24 fps (384 fotogramas), H.264/yuv420p y AAC mono 44,1 kHz. Voz en español. Animación chibi de sombreado procedural por normales, adaptada por copia del ejemplo Nijima `render_ejemplo_nube_sol.py`. No es una simulación física ni un proyecto Blender.

## Entrega

- **`halcones-y-presas-16s.mp4`**: versión final revisada.
- `halcones-y-presas.mp4` y `halcones-y-presas-final.mp4`: codificaciones intermedias de revisión, conservadas para no sobrescribir un video ya creado. No son la versión recomendada.
- El ZIP contiene el proyecto, sin ningún MP4; el video se descarga por separado.
- No se borra ninguno de los MP4 salvo autorización expresa del usuario. No se han tocado proyectos anteriores.

## Relojes independientes

|Elemento|Intervalos|
|---|---|
|Escenas|0–6, 6–12, 12–16 s|
|Grupos de 3 fotografías|0–5, 5–10, 10–15, 15–16 s|

Fotos grandes a pequeñas, izquierda a derecha; base común y=242. Rectángulos oficiales: (14,62,268,180), (306,108,196,134), (532,130,158,112). El montaje fotográfico se hace después del video base y conserva el audio AAC.

## Contenido

- `render_halcones.py`: core Nijima copiado + coreografía, fondos y aves; supersampling 2× / LANCZOS.
- `overlay_subs_reel_hd.py`, `agregar_imagenes_referenciales.py`: ayudantes copiados de la skill.
- `voz-original.wav`, `voz-final.wav`: muestra original y voz final procesada a 16 s. `voz.wav` conserva una pasada intermedia de revisión; no se usa en la entrega.
- `guion.md`, `momentos.json`, `cronologia.json`, `timings.json`, `subtitulos.srt`.
- `referencias/`: doce fotos y referencia oficial de disposición.
- `referencias.json`, `fuentes.md`: fuentes, autores, licencias y fechas.
- `verificacion.json`, `revision.md`: controles técnicos y revisión visual.

## Reproducir (Linux, Python 3.11+)

```bash
python3 -m pip install -r requirements.txt
python3 reproducir.py --salida mi-nuevo-video.mp4
```

Requiere DejaVu Sans Bold en `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` (o ajustar `FONT` en el render y `--font` en el ayudante de subtítulos). El ejecutable FFmpeg viene con imageio-ffmpeg. El script genera los fotogramas y paneles en un directorio temporal `/tmp`, y rechaza sobrescribir la ruta de salida. Se reutiliza la voz WAV incluida, sin volver a llamar al servicio TTS.

Uso de fotos sujeto a Pexels License; consultar `fuentes.md`. Los recursos se incluyen para reproducir este video, no para redistribuirlos como banco de imágenes.
