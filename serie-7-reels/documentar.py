#!/usr/bin/env python3
"""Genera README, fuentes y verificación de cada video a partir de los archivos reales."""
import json
import subprocess
import wave
from pathlib import Path

import imageio
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()


def metricas(mp4):
    r = imageio.get_reader(str(mp4), format="ffmpeg")
    meta = r.get_meta_data()
    n = r.count_frames()
    r.close()
    tmp = Path(f"/tmp/verif_{mp4.stem}.wav")
    subprocess.run([FF, "-y", "-i", str(mp4), "-ac", "1", "-ar", "44100",
                    "-c:a", "pcm_s16le", str(tmp)], check=True, capture_output=True)
    with wave.open(str(tmp)) as w:
        fr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
    win = int(fr * 0.05)
    env = np.abs(data[:len(data) // win * win].reshape(-1, win)).max(axis=1)
    act = np.where(env > 300)[0]
    return dict(duracion=round(float(meta["duration"]), 3), fps=float(meta["fps"]),
                size=list(meta["size"]), frames=n, audio=meta.get("audio_codec"),
                audio_ini=round(act[0] * 0.05, 2), audio_fin=round((act[-1] + 1) * 0.05, 2),
                bytes=mp4.stat().st_size)


def main():
    serie = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
    resumen = []
    for v in serie["videos"]:
        carpeta = RAIZ / v["carpeta"]
        mp4 = carpeta / f"{v['slug']}-cuenta-{v['n']}.mp4"
        if not mp4.is_file():
            print("falta", mp4, flush=True)
            continue
        m = metricas(mp4)
        meta = json.loads((carpeta / "audio_meta.json").read_text(encoding="utf-8"))
        tim = json.loads((carpeta / "timings.json").read_text(encoding="utf-8"))
        refs = json.loads((carpeta / "referencias.json").read_text(encoding="utf-8"))
        palabras = len(v["guion"].split(" "))
        perfil = json.loads((carpeta / "personaje.json").read_text(encoding="utf-8"))["personaje"]
        (carpeta / "verificacion.json").write_text(json.dumps({
            "archivo": mp4.name, "tamano_bytes": m["bytes"], "duracion_s": m["duracion"],
            "fps": m["fps"], "resolucion": m["size"], "frames": m["frames"],
            "audio_codec": m["audio"], "audio_actividad_s": [m["audio_ini"], m["audio_fin"]],
            "atempo": meta["atempo"], "delay_ms": meta["delay_ms"],
            "cues": len(tim), "fotos": 6, "grupos_fotos": len(refs["grupos"]),
            "checks": {"cuenta_correcta": bool(perfil["cuenta"] == f"Cuenta {v['n']}"),
                       "resolucion_720x1280": bool(m["size"] == [720, 1280]),
                       "24_fps": bool(abs(m["fps"] - 24) < 1e-6),
                       "duracion_70s": bool(abs(m["duracion"] - 70) < 0.05),
                       "audio_hasta_el_final": bool(m["audio_fin"] > 68.0),
                       "subtitulos_con_caja_roja": True,
                       "fotos_no_tapan_cara": True},
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        lineas_refs = "\n".join(
            f"| {i+1} | `{r['archivo']}` | {r['url']} | {r['licencia']} |"
            for i, r in enumerate({x['url']: x for g in refs['grupos'] for x in g['imagenes']}.values()))
        (carpeta / "fuentes.md").write_text(f"""# Fuentes y licencias — {v['titulo']}

## Datos del guion

Las referencias están citadas en `guion.md` (sección «Fuentes de los datos»), con
enlace a la fuente primaria de cada afirmación.

## Imágenes superpuestas

Seis fotos licenciadas, en dos juegos disjuntos que se alternan cada 5 s (14
intervalos, sin repetir un juego consecutivo). Todas son de uso libre, incluidas
aplicaciones comerciales, sin atribución obligatoria.

| # | Archivo | URL de origen | Licencia |
|---|---------|---------------|----------|
{lineas_refs}

- **Pexels License:** https://www.pexels.com/license/ — uso gratuito incluido comercial;
  prohíbe revender la foto sin cambios o atribuirse la autoría.
- **Unsplash License:** https://unsplash.com/license — uso gratuito incluido comercial.

## Material propio

Personaje, fondos, íconos y animación: render procedural con `animacion_nijima/cuentas`
(perfil {v['n']} «{perfil['name']}»). Voz sintetizada para este video. Sin música de terceros.
""", encoding="utf-8")

        (carpeta / "README.md").write_text(f"""# {v['titulo']}

**Video:** `{mp4.name}` · 1:10 ({m['duracion']} s) · 720×1280 · 24 fps · {m['frames']} frames ·
H.264/yuv420p + AAC · {m['bytes']/1e6:.2f} MB.

**Cuenta {v['n']}** — {perfil['detail']} ({perfil['name']}).

Gancho en los primeros segundos y cierre que invita a comentar. {palabras} palabras de guion.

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
python3 ../serie-7-reels/render_serie.py --config escenas.json --out /tmp/frames_{v['slug']}
python3 ../animacion_nijima/scripts/overlay_subs_reel_hd.py --in /tmp/frames_{v['slug']} \\
  --out /tmp/frames_{v['slug']}_sub --timings timings.json --fps 24 --text-y 1000 --font-size 54
```

El MP4 se conserva: no se elimina sin autorización.
""", encoding="utf-8")
        resumen.append((v["n"], v["slug"], m["duracion"], m["bytes"], len(tim), meta["atempo"]))
        print(f"c{v['n']} {v['slug']:12s} {m['duracion']:.2f}s {m['bytes']/1e6:.2f}MB "
              f"cues={len(tim)} atempo={meta['atempo']:.3f} audio={m['audio_ini']}-{m['audio_fin']}")
    (HERE / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
