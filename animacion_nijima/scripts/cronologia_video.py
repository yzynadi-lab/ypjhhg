#!/usr/bin/env python3
"""Planifica escenas de 6 s y grupos de 3 imágenes de 5 s a 24 fps.

Uso: python3 cronologia_video.py --duracion 20
La salida JSON sirve para adaptar el timeline del render y el manifiesto de fotos.
Un corte solo ocurre antes del final, nunca en el instante final del video.
"""
import argparse
import json
import math

FPS = 24
ESCENA_S = 6
FOTOS_S = 5


def planificar(duracion):
    if isinstance(duracion, bool) or not isinstance(duracion, (int, float)) or not math.isfinite(duracion) or duracion <= 0:
        raise ValueError("La duración debe ser un número positivo")
    frames = round(duracion * FPS)
    if frames <= 0 or abs(frames / FPS - duracion) > 1e-6:
        raise ValueError("La duración debe corresponder a un número entero de frames a 24 fps")

    def intervalos(paso):
        return [{"inicio_frame": i, "fin_frame_exclusivo": min(i + paso, frames),
                 "inicio_s": i / FPS, "fin_s": min(i + paso, frames) / FPS}
                for i in range(0, frames, paso)]

    escenas = intervalos(ESCENA_S * FPS)
    fotos = intervalos(FOTOS_S * FPS)
    return {"duracion_s": duracion, "fps": FPS, "frames": frames,
            "cortes_escena_s": [x["inicio_s"] for x in escenas[1:]],
            "cambios_tres_fotos_s": [x["inicio_s"] for x in fotos[1:]],
            "escenas": escenas, "intervalos_fotos": fotos}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--duracion", type=float, required=True, help="Segundos de duración final")
    args = ap.parse_args()
    print(json.dumps(planificar(args.duracion), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
