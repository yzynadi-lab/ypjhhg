#!/usr/bin/env python3
"""Empaqueta cada video en un ZIP con fuentes, guion y proyecto (sin el MP4)."""
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
INCLUIR = ["README.md", "guion.md", "fuentes.md", "verificacion.json", "personaje.json",
           "escenas.json", "momentos.json", "timings.json", "subtitulos.srt",
           "audio_meta.json", "referencias.json"]


def main():
    serie = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
    for v in serie["videos"]:
        carpeta = RAIZ / v["carpeta"]
        destino = carpeta / f"proyecto-cuenta-{v['n']}.zip"
        faltan = [n for n in INCLUIR if not (carpeta / n).is_file()]
        if faltan:
            print(f"c{v['n']}: faltan {faltan}")
            continue
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
            for n in INCLUIR:
                z.write(carpeta / n, f"cuenta-{v['n']}/{n}")
            for f in sorted((carpeta / "referencias").glob("*.jpg")):
                z.write(f, f"cuenta-{v['n']}/referencias/{f.name}")
        print(f"c{v['n']} {destino.name} {destino.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    main()
