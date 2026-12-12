#!/usr/bin/env python3
"""marca_agua.py — marca de agua por cuenta con saltos de posición.

Lee `cuentas_marca_de_agua.json` (regla marca_de_agua_saltos) y quema el @usuario
de la cuenta pedida sobre el MP4 ya terminado, sin tocar el audio.

Reglas del JSON (por defecto):
  tamano_escala 7   -> 0.7 x (6.4% del lado corto del video) ≈ 32 px en 720x1280
  opacidad 0.62
  periodo_salto_segundos 3.6   (cambia de lugar cada 3.6 s)
  fade_proporcion 0.12         (fundido de entrada/salida de cada aparición)
  posiciones: 40 sorteadas con semilla 5, sin repetir la anterior ni tapar
              la franja de fotos (y<260) ni el bloque de subtítulos (y>1080).

Uso:
    python3 scripts/marca_agua.py --cuenta 4 --video in.mp4 --salida out.mp4
    python3 scripts/marca_agua.py --texto "@mendayuj" --video in.mp4 --salida out.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ffmpeg() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def cargar_regla() -> dict:
    return json.loads((ROOT / "cuentas_marca_de_agua.json").read_text(encoding="utf-8"))


def usuario_de_cuenta(cuenta: str) -> str:
    regla = cargar_regla()
    clave = str(cuenta).strip().lower().replace("cuenta", "").strip()
    for c in regla["cuentas"]:
        if str(c["numero"]) == clave:
            return c["usuario"]
    raise SystemExit(f"Cuenta no válida: {cuenta} (usa 1..{len(regla['cuentas'])})")


def tamano_fuente(w: int, h: int, escala: int) -> int:
    """Escala 10 = 6.4% del lado corto (~46 px en 720x1280); escala 7 = 70% de eso."""
    base = 0.064 * min(w, h)
    px = base * (escala / 10.0)
    return max(12, int(round(px)))


def posiciones(w: int, h: int, texto: str, fuente: ImageFont.FreeTypeFont, estilo: dict) -> list[tuple[int, int]]:
    """Sorteo determinista de posiciones que no se pisan entre sí ni con fotos/subs."""
    rnd = random.Random(int(estilo.get("semilla_posiciones", 5)))
    caja = fuente.getbbox(texto)
    tw, th = caja[2] - caja[0], caja[3] - caja[1]
    margen = int(0.035 * w)
    y_min, y_max = int(0.245 * h), int(0.845 * h)   # debajo de las fotos, encima de subtítulos
    x_min, x_max = margen, w - tw - margen
    salida: list[tuple[int, int]] = []
    intentos = 0
    while len(salida) < int(estilo.get("cantidad_posiciones_sorteadas", 40)) and intentos < 4000:
        intentos += 1
        x = rnd.randint(x_min, max(x_min, x_max))
        y = rnd.randint(y_min, y_max)
        if salida:
            px, py = salida[-1]
            if math.hypot(x - px, y - py) < 0.18 * w:      # no repetir zona contigua
                continue
        if any(math.hypot(x - qx, y - qy) < 0.16 * w for qx, qy in salida[:-1]):
            continue
        salida.append((x, y))
    return salida


def main() -> None:
    ap = argparse.ArgumentParser(description="Marca de agua por cuenta con saltos")
    ap.add_argument("--cuenta", default=None, help="1–9: usa su @usuario del JSON")
    ap.add_argument("--texto", default=None, help="@usuario suelto")
    ap.add_argument("--video", required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--escala", type=int, default=None, help="sobrescribe tamano_escala del JSON")
    ap.add_argument("--opacidad", type=float, default=None, help="sobrescribe opacidad del JSON")
    a = ap.parse_args()

    if not a.texto and not a.cuenta:
        sys.exit("Indicá --cuenta N o --texto @usuario")
    texto = a.texto or usuario_de_cuenta(a.cuenta)
    regla = cargar_regla()
    estilo = dict(regla["estilo_marca"])
    if a.escala:
        estilo["tamano_escala"] = a.escala
    if a.opacidad is not None:
        estilo["opacidad"] = a.opacidad

    # geometría del video
    salida_ff = subprocess.run([ffmpeg(), "-i", a.video], capture_output=True, text=True).stderr
    w = h = None
    for linea in salida_ff.splitlines():
        if "Video:" in linea and "x" in linea:
            for tok in linea.split(","):
                tok = tok.strip()
                if "x" in tok and tok.split("x")[0].isdigit() and tok.split("x")[-1].isdigit():
                    w, h = int(tok.split("x")[0]), int(tok.split("x")[-1])
                    break
            if w:
                break
    if not w:
        sys.exit("No pude leer la resolución del video")
    dur = 0.0
    for linea in salida_ff.splitlines():
        if "Duration:" in linea:
            hh, mm, ss = linea.split("Duration:")[1].split(",")[0].strip().split(":")
            dur = int(hh) * 3600 + int(mm) * 60 + float(ss)
            break

    px = tamano_fuente(w, h, int(estilo.get("tamano_escala", 7)))
    fuente = ImageFont.truetype(FONT, px)
    caja = fuente.getbbox(texto)
    tw, th = caja[2] - caja[0], caja[3] - caja[1]
    puntos = posiciones(w, h, texto, fuente, estilo)
    if not puntos:
        sys.exit("No se pudieron sortear posiciones")

    opacidad = float(estilo.get("opacidad", 0.62))
    periodo = float(estilo.get("periodo_salto_segundos", 3.6))
    fade = float(estilo.get("fade_proporcion", 0.12)) * periodo
    total = int(round(dur * a.fps))

    # una capa PNG por tramo de aparición
    tramos = []
    t = 0.0
    k = 0
    while t < dur - 1e-6:
        fin = min(dur, t + periodo)
        tramos.append((t, fin, puntos[k % len(puntos)]))
        t = fin
        k += 1

    capas = []
    tmp = Path("/tmp") / "marca_agua"
    tmp.mkdir(parents=True, exist_ok=True)
    for i, (t0, t1, (x, y)) in enumerate(tramos):
        capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(capa)
        # contorno negro suave + relleno blanco translúcido
        alpha = int(255 * opacidad)
        dr.text((x, y), texto, font=fuente, fill=(255, 255, 255, alpha),
                stroke_width=max(1, px // 12), stroke_fill=(0, 0, 0, int(alpha * 0.75)))
        p = tmp / f"marca_{i:03d}.png"
        capa.save(p)
        capas.append((p, t0, t1))

    # filter_complex: overlay por tramo con fundido
    entradas = ["-i", a.video]
    for p, _, _ in capas:
        # -loop 1 mantiene la capa viva durante todo el clip; sin esto solo existe en t=0
        entradas += ["-loop", "1", "-framerate", str(a.fps), "-t", f"{dur:.3f}", "-i", str(p)]
    filtros = []
    prev = "[0:v]"
    for i, (p, t0, t1) in enumerate(capas, start=1):
        a_in = t0
        a_out = max(a_in, t1 - fade)
        etiqueta = f"[v{i}]"
        # setpts desplaza la capa para que su reloj interno empiece en t0; si no,
        # el fade de cada tramo se agota mucho antes de su turno.
        filtros.append(
            f"[{i}:v]format=rgba,setpts=PTS+{t0:.3f}/TB,"
            f"fade=in:st={a_in:.3f}:d={fade:.3f}:alpha=1,"
            f"fade=out:st={a_out:.3f}:d={fade:.3f}:alpha=1[m{i}]"
        )
        filtros.append(
            f"{prev}[m{i}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'{etiqueta}"
        )
        prev = etiqueta
    cadena = ";".join(filtros)

    cmd = [ffmpeg(), "-y", *entradas, "-filter_complex", cadena,
           "-map", prev, "-map", "0:a?", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-preset", "medium", "-crf", str(a.crf), "-c:a", "copy",
           # limita la salida a la duración del video base: las capas con setpts
           # (desplazadas a t0) si no, estiran el clip varios segundos de más.
           "-t", f"{dur:.3f}",
           "-movflags", "+faststart", a.salida]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg falló:\n" + r.stderr[-1200:])

    print(f"Marca «{texto}» ({px} px, opacidad {opacidad:.2f}) · {len(capas)} posiciones "
          f"· salto cada {periodo:g} s · {dur:g} s de video -> {a.salida}")


if __name__ == "__main__":
    main()
