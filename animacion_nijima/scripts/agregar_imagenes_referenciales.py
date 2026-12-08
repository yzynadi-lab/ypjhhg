#!/usr/bin/env python3
"""Superpone tres imágenes de referencia al video terminado, cambiándolas cada 5 s.

Manifiesto JSON: {"duracion": 10, "grupos": [{"imagenes": [{"archivo":
"referencias/01.jpg", "url": "https://...", "licencia": "...",
"centrado": [0.5, 0.5]}, ... tres elementos]}, ...]}.
Las rutas de imagen son relativas al directorio del manifiesto. Se necesitan
ceil(duración/5) grupos: el último puede cubrir menos de 5 segundos.
Los paneles se generan en /tmp; no se modifica ni se sustituye el video base.
"""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image, ImageDraw, ImageOps

W, H, FPS = 720, 1280, 24
INTERVALO = 5
# Medidas sobre el lienzo de 720x1280, como en imagenes_superpuesta_oficial.png.
# Las tres bases terminan en y=242; borde negro incluido.
LAYOUT = ((14, 62, 268, 180), (306, 108, 196, 134), (532, 130, 158, 112))


def cargar_manifiesto(path):
    """Valida duración, fuentes, licencias y tres imágenes nuevas por intervalo."""
    path = Path(path).resolve()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("El manifiesto debe ser un objeto JSON")
    dur = data.get("duracion")
    if isinstance(dur, bool) or not isinstance(dur, (int, float)) or not math.isfinite(dur) or dur <= 0:
        raise ValueError("'duracion' debe ser un número de segundos positivo")
    frames = round(dur * FPS)
    if frames <= 0 or abs(frames / FPS - dur) > 1e-6:
        raise ValueError("La duración debe corresponder a un número entero de frames a 24 fps")
    grupos = data.get("grupos")
    necesarios = (frames + INTERVALO * FPS - 1) // (INTERVALO * FPS)
    if not isinstance(grupos, list) or len(grupos) != necesarios:
        raise ValueError(f"Se necesitan {necesarios} grupos de 3 imágenes para {dur:g} s")

    salida = []
    hashes_anteriores, urls_anteriores = set(), set()
    for numero, grupo in enumerate(grupos, 1):
        fotos = grupo.get("imagenes") if isinstance(grupo, dict) else None
        if not isinstance(fotos, list) or len(fotos) != 3:
            raise ValueError(f"El grupo {numero} debe tener exactamente 3 imágenes")
        preparados, hashes, urls = [], set(), set()
        for posicion, foto in enumerate(fotos, 1):
            if not isinstance(foto, dict):
                raise ValueError(f"Grupo {numero}, imagen {posicion}: se esperaba un objeto")
            nombre, url, licencia = foto.get("archivo"), foto.get("url"), foto.get("licencia")
            if not isinstance(nombre, str) or not nombre.strip():
                raise ValueError(f"Grupo {numero}, imagen {posicion}: falta 'archivo'")
            if not isinstance(url, str) or urlparse(url).scheme not in ("http", "https") or not urlparse(url).netloc:
                raise ValueError(f"Grupo {numero}, imagen {posicion}: falta una URL de fuente válida")
            if not isinstance(licencia, str) or not licencia.strip():
                raise ValueError(f"Grupo {numero}, imagen {posicion}: falta la licencia")
            centro = foto.get("centrado", [0.5, 0.5])
            if (not isinstance(centro, list) or len(centro) != 2 or
                    any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0 <= v <= 1 for v in centro)):
                raise ValueError(f"Grupo {numero}, imagen {posicion}: 'centrado' debe contener dos números entre 0 y 1")
            archivo = (path.parent / nombre).resolve()
            if not archivo.is_file():
                raise FileNotFoundError(f"No existe la imagen: {archivo}")
            hasher = hashlib.sha256()
            with archivo.open("rb") as fd:
                for bloque in iter(lambda: fd.read(1024 * 1024), b""):
                    hasher.update(bloque)
            digest = hasher.hexdigest()
            # Una fuente puede tener diferentes tamaños descargados: comparar también URL.
            if digest in hashes or url in urls:
                raise ValueError(f"El grupo {numero} repite una imagen o fuente dentro del grupo")
            if digest in hashes_anteriores or url in urls_anteriores:
                raise ValueError(f"La imagen {posicion} del grupo {numero} repite una imagen o fuente del grupo anterior")
            with Image.open(archivo) as imagen:
                imagen.verify()
            hashes.add(digest)
            urls.add(url)
            preparados.append((archivo, tuple(centro)))
        salida.append(preparados)
        hashes_anteriores, urls_anteriores = hashes, urls
    return float(dur), salida


def crear_panel(grupo):
    """Devuelve un panel RGBA: fotos de mayor a menor, todo lo demás transparente."""
    panel = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    for (archivo, centro), (x, y, ancho, alto) in zip(grupo, LAYOUT):
        with Image.open(archivo) as original:
            foto = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),
                                (ancho, alto), method=Image.Resampling.LANCZOS,
                                centering=centro)
        panel.paste(foto.convert("RGBA"), (x, y))
        ImageDraw.Draw(panel).rectangle((x, y, x + ancho - 1, y + alto - 1),
                                        outline=(18, 17, 16, 255), width=2)
    return panel


def guardar_paneles(grupos, directorio):
    directorio = Path(directorio).resolve()
    # La comprobación con parents evita aceptar /tmp-algo o un symlink fuera de /tmp.
    if Path("/tmp") not in directorio.parents:
        raise ValueError("Los paneles intermedios deben guardarse en una carpeta dentro de /tmp")
    directorio.mkdir(parents=True, exist_ok=True)
    rutas = []
    for indice, grupo in enumerate(grupos, 1):
        ruta = directorio / f"panel_{indice:03d}.png"
        crear_panel(grupo).save(ruta)
        rutas.append(ruta)
    return rutas


def comprobar_video(video, duracion):
    import imageio.v2 as imageio

    reader = imageio.get_reader(str(video), format="ffmpeg")
    try:
        meta = reader.get_meta_data()
        frames = reader.count_frames()
    finally:
        reader.close()
    if tuple(meta.get("size", ())) != (W, H):
        raise ValueError(f"El video base debe ser {W}x{H}, no {meta.get('size')}")
    if abs(float(meta.get("fps", 0)) - FPS) > 0.01:
        raise ValueError(f"El video base debe tener {FPS} fps")
    if frames != round(duracion * FPS):
        raise ValueError(f"El video base tiene {frames} frames; se requieren {round(duracion * FPS)}")
    if abs(float(meta.get("duration", 0)) - duracion) > 1 / FPS + 0.001:
        raise ValueError("La duración del video base no coincide con la del manifiesto")
    return meta


def montar(video, salida, duracion, paneles, ffmpeg=None):
    """Aplica los grupos al MP4 ya terminado; conserva AAC si ya lo contiene."""
    import imageio_ffmpeg

    video, salida = Path(video).resolve(), Path(salida).resolve()
    if not video.is_file():
        raise FileNotFoundError(f"No existe el video base: {video}")
    if video == salida:
        raise ValueError("El archivo de salida debe ser distinto del video base")
    if salida.suffix.lower() != ".mp4":
        raise ValueError("La salida debe terminar en .mp4")
    meta = comprobar_video(video, duracion)
    ffmpeg = ffmpeg or imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y", "-i", str(video)]
    for ruta in paneles:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-i", str(ruta)]
    filtros = ["[0:v]setpts=PTS-STARTPTS[v0]"]
    for i in range(len(paneles)):
        inicio, fin = i * INTERVALO, min((i + 1) * INTERVALO, duracion)
        filtros.append(f"[v{i}][{i+1}:v]overlay=x=0:y=0:enable='gte(t,{inicio:g})*lt(t,{fin:g})'[v{i+1}]")
    filtros.append(f"[v{len(paneles)}]format=yuv420p[vfinal]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "[vfinal]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
    if meta.get("audio_codec") == "aac":
        cmd += ["-c:a", "copy"]
    else:
        cmd += ["-c:a", "aac", "-b:a", "160k"]
    # Si falla el encode, no dejamos un MP4 parcial en el repositorio.
    with tempfile.TemporaryDirectory(prefix="reel_montaje_", dir="/tmp") as tmp:
        temporal = Path(tmp) / "montaje.mp4"
        subprocess.run(cmd + ["-t", f"{duracion:g}", "-movflags", "+faststart", str(temporal)], check=True)
        comprobar_video(temporal, duracion)  # validar la salida antes de publicarla
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(temporal, salida)
    return salida


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifiesto", required=True, help="JSON con duración, archivos, URLs y licencias")
    ap.add_argument("--video", help="Video base ya terminado, 720x1280 a 24 fps")
    ap.add_argument("--salida", help="MP4 final, distinto del video base")
    ap.add_argument("--paneles", help="Directorio de revisión dentro de /tmp")
    ap.add_argument("--solo-paneles", action="store_true", help="Preparar paneles sin codificar video")
    ap.add_argument("--ffmpeg", help="Ruta opcional al binario ffmpeg")
    args = ap.parse_args()
    if args.solo_paneles and not args.paneles:
        ap.error("--solo-paneles requiere --paneles dentro de /tmp")
    if not args.solo_paneles and (not args.video or not args.salida):
        ap.error("Para montar se necesitan --video y --salida")
    duracion, grupos = cargar_manifiesto(args.manifiesto)
    if args.paneles:
        paneles = guardar_paneles(grupos, args.paneles)
        for ruta in paneles:
            print(ruta, flush=True)
        if not args.solo_paneles:
            print(montar(args.video, args.salida, duracion, paneles, args.ffmpeg), flush=True)
    else:
        with tempfile.TemporaryDirectory(prefix="reel_paneles_", dir="/tmp") as temporal:
            paneles = guardar_paneles(grupos, temporal)
            print(montar(args.video, args.salida, duracion, paneles, args.ffmpeg), flush=True)


if __name__ == "__main__":
    main()
