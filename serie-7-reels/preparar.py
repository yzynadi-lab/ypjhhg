#!/usr/bin/env python3
"""Prepara los 7 proyectos: personaje.json (cuenta), guion.md, momentos.json y escenas.json.

No renderiza ni genera audio: solo deja cada carpeta lista y verificable.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
SERIE = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
FPS = 24
CORTE = 6

FUENTES = {
    1: [
        ("APA — «Gaslighting» en el diccionario de psicología", "https://dictionary.apa.org/gaslighting"),
        ("APA — Tácticas de manipulación en relaciones", "https://www.apa.org/topics/stress/relationships"),
        ("NIMH — Señales de abuso emocional", "https://www.nimh.nih.gov/health/topics/child-and-adolescent-mental-health"),
    ],
    2: [
        ("NASA Science — Venus (día más largo que su año)", "https://science.nasa.gov/venus/"),
        ("NOAA — Temperatura de un rayo", "https://www.weather.gov/safety/lightning"),
        ("University of Oxford — Historia de la universidad", "https://www.ox.ac.uk/about/organisation/history"),
        ("Smithsonian — Miel comestible en tumbas egipcias", "https://www.si.edu/"),
        ("PNAS — Proporción de bacterias y células humanas", "https://www.pnas.org/doi/10.1371/journal.pbio.1002533"),
    ],
    3: [
        ("Primer (2004) — ficha de la película", "https://en.wikipedia.org/wiki/Primer_(film)"),
        ("Coherence (2013) — ficha de la película", "https://en.wikipedia.org/wiki/Coherence_(film)"),
        ("La casa lobo (2018) — ficha de la película", "https://en.wikipedia.org/wiki/The_Wolf_House"),
        ("The Fall (2006) — ficha de la película", "https://en.wikipedia.org/wiki/The_Fall_(2006_film)"),
        ("El topo (1970) — ficha de la película", "https://en.wikipedia.org/wiki/El_Topo"),
    ],
    4: [
        ("NotebookLM — producto oficial de Google", "https://notebooklm.google.com/"),
        ("Perplexity — buscador con fuentes", "https://www.perplexity.ai/"),
        ("OpenAI Whisper — repositorio de código abierto", "https://github.com/openai/whisper"),
        ("ComfyUI + Stable Diffusion — repositorio", "https://github.com/comfyanonymous/ComfyUI"),
        ("Suno — generación de música", "https://suno.com/"),
    ],
    5: [
        ("BTS — debut 13/06/2013 (Big Hit)", "https://ibighit.com/bts/eng/"),
        ("BLACKPINK — debut 08/08/2016 (YG)", "https://www.ygfamily.com/"),
        ("TWICE — debut 20/10/2015 (JYP)", "https://twice.jype.com/"),
        ("EXO — debut 2012 (SM)", "https://www.smtown.com/"),
        ("Girls' Generation — debut 2007 (SM)", "https://www.smtown.com/"),
    ],
    6: [
        ("Britannica — incidente del paso Dyatlov", "https://www.britannica.com/event/Dyatlov-Pass-incident"),
        ("Investigación oficial soviética de 1959 (resumen documentado)", "https://en.wikipedia.org/wiki/Dyatlov_Pass_incident"),
        ("Informe de la expedición de 2019 (Nature/Communications Earth & Environment)", "https://www.nature.com/articles/s43247-021-00124-8"),
    ],
    7: [
        ("Ping Pong the Animation (2014)", "https://en.wikipedia.org/wiki/Ping_Pong_(TV_series)"),
        ("Kaiba (2008)", "https://en.wikipedia.org/wiki/Kaiba"),
        ("Dennou Coil (2007)", "https://en.wikipedia.org/wiki/Denn%C5%8D_Coil"),
        ("The Tatami Galaxy (2010)", "https://en.wikipedia.org/wiki/The_Tatami_Galaxy"),
        ("Planetes (2003)", "https://en.wikipedia.org/wiki/Planetes"),
        ("Texhnolyze (2003)", "https://en.wikipedia.org/wiki/Texhnolyze"),
        ("Haibane Renmei (2002)", "https://en.wikipedia.org/wiki/Haibane_Renmei"),
    ],
}


def escenas_de(video, duracion):
    total = math.ceil(duracion / CORTE)
    out = []
    tintes = [(1.0, 1.0, 1.0), (1.03, 0.99, 1.05), (0.98, 1.01, 0.97)]
    centros = (360, 348, 372, 356)
    for i in range(total):
        t0 = i * CORTE
        t1 = min(duracion, (i + 1) * CORTE)
        out.append({
            "i": i, "t0": t0, "t1": t1,
            "bg": video["bgs"][i % len(video["bgs"])],
            "icon": video["iconos"][i % len(video["iconos"])],
            "icon2": video["iconos"][(i + 2) % len(video["iconos"])],
            "icon3": video["iconos"][(i + 1) % len(video["iconos"])] if i % 3 == 2 else None,
            "accion": video["acciones"][i % len(video["acciones"])],
            "zoom": 1.04 + 0.03 * (i % 3),
            "dx": 0.05 if i % 2 else -0.05,
            "dy": 0.0,
            "tint": tintes[i % 3],
            "centro_x": centros[i % len(centros)],
        })
    return out


def main():
    creados = []
    for v in SERIE["videos"]:
        carpeta = RAIZ / v["carpeta"]
        carpeta.mkdir(exist_ok=True)
        # personaje.json con el selector oficial (valida sha256 de la referencia)
        subprocess.run([sys.executable, str(RAIZ / "animacion_nijima" / "cuentas" / "seleccionar.py"),
                        "--cuenta", str(v["n"]), "--salida", str(carpeta / "personaje.json")], check=True)
        perfil = json.loads((carpeta / "personaje.json").read_text(encoding="utf-8"))["personaje"]
        escenas = escenas_de(v, SERIE["duracion"])
        (carpeta / "escenas.json").write_text(json.dumps({
            "slug": v["slug"], "titulo": v["titulo"], "duracion": SERIE["duracion"],
            "fps": FPS, "cuenta": v["n"], "perfil": perfil, "escenas": escenas,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        palabras = len(re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ'’]+", v["guion"]))
        (carpeta / "momentos.json").write_text(json.dumps({
            "duracion": SERIE["duracion"],
            "cortes_escena_s": [e["t0"] for e in escenas],
            "cambios_fotos_s": [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65],
            "escenas": [{"n": e["i"] + 1, "t0": e["t0"], "t1": e["t1"], "fondo": e["bg"],
                         "accion": e["accion"], "icono": e["icon"]} for e in escenas],
            "cuenta": v["n"],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        fuentes = "\n".join(f"- [{t}]({u})" for t, u in FUENTES[v["n"]])
        (carpeta / "guion.md").write_text(f"""# {v['titulo']}

**Cuenta {v['n']}** · 1:10 (70 s) · {palabras} palabras · español.

## Guion completo

{v['guion']}

## Estructura

- **Gancho (0–6 s):** primera frase, sin presentación previa.
- **Desarrollo (6–60 s):** un punto por escena, corte cada 6 s.
- **Cierre (60–70 s):** invitación explícita a comentar.

## Fuentes de los datos

{fuentes}

Las imágenes superpuestas son de Pexels y Unsplash (licencias libres); detalle y
licencias en `referencias.json` y `fuentes.md`.
""", encoding="utf-8")
        creados.append((v["n"], v["carpeta"], palabras))
    for n, c, p in creados:
        print(f"Cuenta {n}: {c} ({p} palabras)")


if __name__ == "__main__":
    main()
