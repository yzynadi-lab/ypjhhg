# 5 señales de que alguien te está manipulando con gaslighting

**Video:** `gaslighting-cuenta-1.mp4` · 1:10 (70.0 s) · 720×1280 · 24 fps · 1680 frames ·
H.264/yuv420p + AAC · 4.23 MB.

**Cuenta 1** — Mechón castaño · Remera negra (EL ORIGINAL).

Gancho en los primeros segundos y cierre que invita a comentar. 173 palabras de guion.

## Montaje

- Render directo a 1440×2560 con supersampling 2× y reducción LANCZOS a 720×1280.
- Escena nueva cada 6 s, con los fondos del tema alternados, cámara fija por escena y
  gestos distintos en cada bloque; cierre de 4 s.
- Gestos por escena: señalar, contar, presentar, abrir brazos, pensar, advertir y festejar,
  según el tema. Respiración, balanceo y parpadeo continuos.
- Subtítulos en mayúsculas, negrita, contorno negro y caja roja en la palabra clave, y=1000.
- Seis fotos arriba, de mayor a menor y alineadas por la base, que cambian de juego cada 5 s
  (reloj independiente de los cortes de escena).
- Voz española; sin música.

## Archivos

`guion.md` (guion y fuentes de datos) · `momentos.json` (escenas y relojes) ·
`timings.json` / `subtitulos.srt` (subtítulos) · `referencias/`, `referencias.json`,
`fuentes.md` (fotos y licencias) · `escenas.json` (configuración del motor
`serie-7-reels/render_serie.py`) · `audio_meta.json` (atempo y delay) ·
`verificacion.json` (métricas del MP4).

## Reproducir

```bash
python3 ../serie-7-reels/render_serie.py --config escenas.json --out /tmp/frames_gaslighting
python3 ../animacion_nijima/scripts/overlay_subs_reel_hd.py --in /tmp/frames_gaslighting \
  --out /tmp/frames_gaslighting_sub --timings timings.json --fps 24 --text-y 1000 --font-size 54
```

El MP4 se conserva: no se elimina sin autorización.
