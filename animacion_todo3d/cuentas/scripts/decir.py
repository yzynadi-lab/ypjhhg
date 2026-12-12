#!/usr/bin/env python3
"""decir.py — Fish Audio TTS con rotación automática de claves.

Lee las claves de `.env` (formato FISH_KEY_1..N, o claves sueltas sk-… una por
línea). Prueba en orden y, si una falla (400, 401, 402 sin crédito, 403, 429
rate limit), pasa a la siguiente sin cortar el trabajo.

Uso:
    python3 scripts/decir.py "texto" --cuenta 3 -o audio/x.mp3
    python3 scripts/decir.py "texto" --voz <reference_id> -o audio/x.wav
    python3 scripts/decir.py --voces            # tabla cuenta -> voz
    python3 scripts/decir.py --estado           # salud de las claves
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://api.fish.audio"
ROOT = Path(__file__).resolve().parent.parent
AQUI = Path(__file__).resolve().parent
VOCES = ROOT / "voces_cuentas.json"

# Códigos que NO se arreglan reintentando con la misma clave.
ROTAR = {400, 401, 402, 403, 429, 500, 502, 503, 504}


# ------------------------------------------------------------------ config
def cargar_env() -> dict:
    """Devuelve dict del entorno leído de .env (sin pisar variables ya definidas)."""
    datos: dict[str, str] = {}
    for cand in (AQUI / ".env", AQUI.parent / ".env", Path.cwd() / ".env"):
        if not cand.exists():
            continue
        for linea in cand.read_text(encoding="utf-8").replace("\r", "").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#"):
                continue
            if "=" in linea:
                k, v = linea.split("=", 1)
                datos.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            elif linea.startswith("sk-"):
                datos.setdefault(f"FISH_KEY_{len(claves_de(datos)) + 1}", linea)
        break
    return datos


def claves_de(datos: dict) -> list[str]:
    """Claves FISH_KEY_* ordenadas numéricamente, más las FISH_API_KEY."""
    pares = []
    for k, v in datos.items():
        if not v:
            continue
        if k == "FISH_API_KEY":
            pares.append((0, v))
        elif k.startswith("FISH_KEY_"):
            suf = k.split("_")[-1]
            if suf.isdigit():
                pares.append((int(suf), v))
    pares.sort()
    vistas, salida = set(), []
    for _, v in pares:
        if v not in vistas:
            vistas.add(v)
            salida.append(v)
    return salida


def env_actual() -> dict:
    datos = cargar_env()
    for k, v in os.environ.items():
        if k == "FISH_API_KEY" or k.startswith("FISH_KEY_"):
            datos[k] = v
    return datos


def claves() -> list[str]:
    return claves_de(env_actual())


def modelo() -> str:
    return env_actual().get("FISH_MODELO", "s2.1-pro-free")


# ------------------------------------------------------------------ red
def pedir(url: str, datos: bytes | None, cab: dict[str, str]) -> bytes:
    req = urllib.request.Request(url, data=datos, headers=cab,
                                 method="POST" if datos else "GET")
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def intentar(url: str, datos: bytes | None, cab_extra: dict[str, str]) -> tuple[bytes | None, str | None, int]:
    """Prueba todas las claves. Devuelve (cuerpo, error, índice de clave usada)."""
    lista = claves()
    if not lista:
        sys.exit("No hay claves. Poné FISH_KEY_1=... en el .env (ver .env.example).")
    ultimo = "sin intentos"
    for i, k in enumerate(lista):
        cab = {"Authorization": f"Bearer {k}", **cab_extra}
        try:
            return pedir(url, datos, cab), None, i + 1
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace")[:300]
            ultimo = f"clave #{i + 1}: HTTP {e.code} {cuerpo}"
            if e.code in ROTAR:
                continue
            break
        except urllib.error.URLError as e:
            ultimo = f"clave #{i + 1}: sin conexión ({e.reason})"
            time.sleep(0.4)
            continue
    return None, ultimo, 0


# ------------------------------------------------------------------ tts
def tts(texto: str, salida: str, voz: str | None, mod: str, velocidad: float) -> None:
    cuerpo: dict = {
        "text": texto,
        "normalize": True,
        "format": "mp3" if salida.endswith(".mp3") else "wav",
    }
    if voz:
        cuerpo["reference_id"] = voz
    if velocidad != 1.0:
        cuerpo["prosody"] = {"speed": velocidad}

    audio, err, usada = intentar(f"{BASE}/v1/tts", json.dumps(cuerpo).encode(),
                                 {"Content-Type": "application/json", "model": mod})
    if err:
        sys.exit(f"Fallaron todas las claves -> {err}")

    Path(salida).parent.mkdir(parents=True, exist_ok=True)
    Path(salida).write_bytes(audio)
    nota = ""
    if salida.endswith(".wav") and arreglar_wav(salida):
        nota = " (header WAV corregido)"
    print(f"Listo: {salida}  {len(audio) / 1024:.0f} KB  · clave #{usada}{nota}")


def arreglar_wav(path: str) -> bool:
    """Fish devuelve WAV con tamaños 0xFFFFFFxx; se reescriben RIFF y data."""
    import struct
    try:
        d = Path(path).read_bytes()
        if d[:4] != b"RIFF" or d[8:12] != b"WAVE":
            return False
        i = d.find(b"data")
        if i < 0:
            return False
        p = bytearray(d)
        p[4:8] = struct.pack("<I", len(d) - 8)
        p[i + 4:i + 8] = struct.pack("<I", len(d) - (i + 8))
        Path(path).write_bytes(bytes(p))
        return True
    except Exception:
        return False


# ------------------------------------------------------------------ voces
def catalogo() -> dict:
    return json.loads(VOCES.read_text(encoding="utf-8"))


def voz_de_cuenta(cuenta: str) -> dict:
    cat = catalogo()
    clave = str(cuenta).strip().lower().replace("cuenta", "").strip()
    for c in cat["cuentas"]:
        if str(c["cuenta"]) == clave:
            return c
    raise SystemExit(f"Cuenta no válida: {cuenta}. Usá 1..{len(cat['cuentas'])}.")


def listar_voces() -> None:
    cat = catalogo()
    print(f"{'Cuenta':<8}{'Nombre de la voz':<22}{'reference_id':<36}Idioma")
    for c in cat["cuentas"]:
        print(f"{c['cuenta']:<8}{c['voz_nombre']:<22}{c['reference_id']:<36}{c.get('idioma', 'es')}")


def estado() -> None:
    lista = claves()
    print(f"Claves configuradas: {len(lista)} · modelo por defecto: {modelo()}")
    vivas = 0
    for i, k in enumerate(lista, 1):
        try:
            pedir(f"{BASE}/model?self=true&page_size=1", None, {"Authorization": f"Bearer {k}"})
            vivas += 1
            print(f"  #{i:<3} OK")
        except urllib.error.HTTPError as e:
            print(f"  #{i:<3} HTTP {e.code}")
        except Exception as e:
            print(f"  #{i:<3} {type(e).__name__}")
    print(f"Vivas: {vivas}/{len(lista)}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Fish Audio TTS con rotación de claves")
    ap.add_argument("texto", nargs="?", default="")
    ap.add_argument("-o", "--salida", default="audio/prueba.mp3")
    ap.add_argument("-c", "--cuenta", default=None, help="Cuenta 1–7: usa su personaje y su voz")
    ap.add_argument("-v", "--voz", default=None, help="reference_id suelto")
    ap.add_argument("-m", "--modelo", default=None)
    ap.add_argument("-s", "--velocidad", type=float, default=1.0)
    ap.add_argument("--voces", action="store_true", help="tabla cuenta -> voz")
    ap.add_argument("--estado", action="store_true", help="salud de las claves")
    a = ap.parse_args()

    if a.voces:
        return listar_voces()
    if a.estado:
        return estado()
    if not a.texto:
        sys.exit('Falta el texto. Ej: decir.py "hola" --cuenta 3 -o audio/x.mp3')

    voz = a.voz
    if a.cuenta and not voz:
        voz = voz_de_cuenta(a.cuenta)["reference_id"]
    tts(a.texto, a.salida, voz, a.modelo or modelo(), a.velocidad)


if __name__ == "__main__":
    main()
