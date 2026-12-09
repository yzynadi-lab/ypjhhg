#!/usr/bin/env python3
"""Ajusta la voz a 70 s, alinea subtítulos a las pausas reales y escribe timings/SRT.

No modifica el wav original: la versión acelerada se guarda en /tmp y se usa al codificar.
"""
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parent
DUR = 70.0
LEAD = 0.40          # el gancho entra a los 0.40 s
TAIL = 0.45          # margen antes del corte final
MAX_ATEMPO = 1.30
PAUSA_MAX = 0.30

CLAVES = {
    1: ["GASLIGHTING", "SEÑAL", "MEMORIA", "PERDÓN", "MANIPULADO", "PRUEBAS", "AÍSLA",
        "EXAGERAS", "LOGROS", "CARÁCTER"],
    2: ["ÁRBOLES", "PLÁTANOS", "FRUTILLAS", "RAYO", "PULPOS", "MIEL", "VENUS", "OXFORD",
        "BACTERIAS", "GALAXIA"],
    3: ["PRIMER", "COHERENCE", "CASA LOBO", "THE FALL", "EL TOPO", "CULTO", "CINE",
        "PELÍCULAS", "JODOROWSKY"],
    4: ["NOTEBOOKLM", "PERPLEXITY", "WHISPER", "STABLE DIFFUSION", "SUNO", "GRATIS",
        "COMET", "LEGALES", "CÓDIGO"],
    5: ["BTS", "BLACKPINK", "TWICE", "EXO", "GIRLS", "DEBUT", "DEBUTARON", "K-POP",
        "INTEGRANTES"],
    6: ["1959", "CARPA", "NUEVE", "IRRESISTIBLE", "EXPEDICIONES", "MONTAÑAS", "CUERPOS",
        "SOVIÉTICA", "AVALANCHAS"],
    7: ["PING PONG", "KAIBA", "DENNOU COIL", "TATAMI", "PLANETES", "TEXHNOLYZE", "HAIBANE",
        "ANIMES", "RECUERDOS"],
}


def leer_wav(path):
    with wave.open(str(path)) as w:
        fr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    return fr, data


def envolvente(data, fr, paso=0.02):
    win = int(fr * paso)
    n = len(data) // win
    return np.abs(data[:n * win].reshape(n, win)).max(axis=1), paso


VACIAS = {"para", "porque", "aunque", "cuando", "donde", "desde", "hasta", "entre",
          "sobre", "también", "siempre", "nunca", "todos", "todas", "todo", "esta",
          "este", "esto", "esos", "esas", "otra", "otro", "otras", "otros", "ellos",
          "ella", "ellas", "ellos", "usted", "tiene", "tienen", "puede", "pueden",
          "hace", "hacen", "sido", "estar", "están", "estaba", "había", "además",
          "mientras", "tampoco", "porqué", "seguro", "primero", "muchos", "muchas"}


def _cortar_largo(palabras, tope=9):
    """Parte una cláusula larga en dos por una conjunción, sin dejar mitades cortas."""
    if len(palabras) <= tope:
        return [" ".join(palabras)]
    uniones = {"y", "o", "que", "pero", "sino", "porque", "cuando", "aunque", "mientras",
               "de", "del", "con", "en", "a", "al", "para", "por", "sin", "sobre", "entre",
               "desde", "hasta", "como", "su", "sus", "tu", "tus", "el", "la", "los", "las"}
    mejor, dist = None, 10 ** 6
    for i, w in enumerate(palabras):
        if i < 2 or len(palabras) - i < 2:
            continue
        if w.lower() in uniones:
            d = abs(i - len(palabras) / 2)
            if d < dist:
                mejor, dist = i, d
    if mejor is None:
        mejor = len(palabras) // 2
    izq, der = palabras[:mejor], palabras[mejor:]
    return [" ".join(izq), " ".join(der)]


def frases(texto):
    """Bloques de subtítulo por cláusula real (coma, dos puntos, punto), 4-9 palabras."""
    texto = re.sub(r"\s+", " ", texto.strip())
    clausulas = re.split(r"(?<=[.:;?!])\s+|(?<=,)\s+", texto)
    piezas = []
    for c in clausulas:
        c = c.strip()
        if not c:
            continue
        piezas.extend(_cortar_largo(c.split(" ")))
    # evita bloques que terminan en conector ("... SENSIBLE O"): se pasa al siguiente
    colgantes = {"y", "o", "que", "de", "del", "con", "en", "a", "al", "por", "para",
                 "su", "sus", "tu", "tus", "el", "la", "los", "las", "un", "una", "es"}
    for i in range(len(piezas) - 1):
        palabras = piezas[i].split(" ")
        while palabras and palabras[-1].lower() in colgantes and len(palabras) > 3:
            piezas[i + 1] = palabras[-1] + " " + piezas[i + 1]
            palabras = palabras[:-1]
        piezas[i] = " ".join(palabras)
    # fusiona bloques demasiado cortos con el siguiente o el anterior
    fusion = []
    for i, p in enumerate(piezas):
        n = len(p.split(" "))
        if n <= 3 and i + 1 < len(piezas) and len(piezas[i + 1].split(" ")) + n <= 9:
            piezas[i + 1] = p + " " + piezas[i + 1]
            continue
        if n <= 2 and fusion:
            fusion[-1] = fusion[-1] + " " + p
            continue
        fusion.append(p)
    return fusion


def lineas(texto, ancho=21):
    """1-3 líneas equilibradas; nunca corta una palabra."""
    t = texto.strip()
    if len(t) <= ancho:
        return [t]
    palabras = t.split(" ")
    if len(t) <= 52:
        mejor, mejor_d = None, 10 ** 9
        for k in range(1, len(palabras)):
            a, b = " ".join(palabras[:k]), " ".join(palabras[k:])
            d = abs(len(a) - len(b))
            if d < mejor_d:
                mejor, mejor_d = (a, b), d
        return list(mejor)
    k = math.ceil(len(palabras) / 3)
    partes = [" ".join(palabras[i:i + k]) for i in range(0, len(palabras), k)]
    if len(partes) > 3:
        partes = [" ".join(palabras[:len(palabras) // 2]), " ".join(palabras[len(palabras) // 2:])]
    return partes


def clave(trozo, n):
    up = trozo.upper()
    for k in CLAVES.get(n, []):
        if k in up:
            i = up.index(k)
            return up[i:i + len(k)]
    candidatas = [p.upper() for p in re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]{8,}", trozo)
                  if p.lower() not in VACIAS]
    return (max(candidatas, key=len) if candidatas else None)


def pausas(env, paso, umbral):
    quieto = env < umbral
    runs, i = [], 0
    while i < len(quieto):
        if quieto[i]:
            j = i
            while j < len(quieto) and quieto[j]:
                j += 1
            if (j - i) * paso >= 0.11:
                runs.append(((i + j) / 2 * paso, (j - i) * paso))
            i = j
        else:
            i += 1
    return runs


def main():
    serie = json.loads((HERE / "serie.json").read_text(encoding="utf-8"))
    ff = None
    for v in serie["videos"]:
        carpeta = RAIZ / v["carpeta"]
        wav = carpeta / "voz.wav"
        fr, data = leer_wav(wav)
        env, paso = envolvente(data, fr)
        umbral = max(280.0, env.max() * 0.045)
        act = np.where(env > umbral)[0]
        ini, fin = act[0] * paso, (act[-1] + 1) * paso
        bruto = fin - ini
        objetivo = DUR - LEAD - TAIL
        atempo = bruto / objetivo
        atempo = max(0.86, min(MAX_ATEMPO, atempo))
        # si aun así no entra, se acortan las pausas (no se acelera más la voz)
        sobra = bruto / atempo - objetivo
        if ff is None:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        wav_sp = Path(f"/tmp/voz_{v['slug']}_speed.wav")

        def codificar(filtro, destino):
            subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav),
                            "-filter:a", filtro, "-ac", "1", "-ar", "44100", str(destino)], check=True)
            fr_tmp, d_tmp = leer_wav(destino)
            env_tmp, paso_tmp = envolvente(d_tmp, fr_tmp)
            u_tmp = max(280.0, env_tmp.max() * 0.045)
            act_tmp = np.where(env_tmp > u_tmp)[0]
            return (act_tmp[-1] - act_tmp[0] + 1) * paso_tmp

        base_filtro = f"atempo={atempo:.6f}"
        codificar(base_filtro, wav_sp)
        dur_sp = codificar(base_filtro, wav_sp)
        cap_usado = None
        if dur_sp > objetivo + 0.05:
            # acorta solo las pausas, lo mínimo necesario (mayor tope que entre en 70 s)
            for cap in (0.70, 0.62, 0.55, 0.48, 0.42, 0.36, 0.30, 0.26, 0.22, 0.18, 0.14, 0.10):
                filtro = base_filtro + f",silenceremove=stop_periods=-1:stop_duration={cap:.2f}:stop_threshold=-36dB"
                d_try = codificar(filtro, wav_sp)
                cap_usado = cap
                if d_try <= objetivo + 0.05:
                    break
            dur_sp = d_try
        # recorta el silencio inicial del wav acelerado
        fr2, d2 = leer_wav(wav_sp)
        env2, paso2 = envolvente(d2, fr2)
        u2 = max(280.0, env2.max() * 0.045)
        act2 = np.where(env2 > u2)[0]
        t_ini = act2[0] * paso2
        wav_limpio = Path(f"/tmp/voz_{v['slug']}_final.wav")
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_sp),
                        "-af", f"atrim=start={t_ini:.3f},asetpts=PTS-STARTPTS", "-ac", "1",
                        "-ar", "44100", str(wav_limpio)], check=True)

        fr3, d3 = leer_wav(wav_limpio)
        env3, paso3 = envolvente(d3, fr3)
        u3 = max(280.0, env3.max() * 0.045)
        act3 = np.where(env3 > u3)[0]
        habla = (act3[-1] + 1) * paso3
        pausas_reales = pausas(env3, paso3, u3)

        chunks = frases(v["guion"])
        total_chars = sum(len(c) for c in chunks)
        bounds, acum = [], 0
        for c in chunks[:-1]:
            acum += len(c)
            t = LEAD + habla * acum / total_chars
            # ajuste a la pausa más cercana (±0.45 s)
            cerca = min(pausas_reales, key=lambda p: abs(p[0] - (t - LEAD))) if pausas_reales else None
            if cerca and abs(cerca[0] - (t - LEAD)) < 0.45:
                t = LEAD + cerca[0]
            bounds.append(t)
        # monotonía y duración mínima
        for i in range(1, len(bounds)):
            bounds[i] = max(bounds[i], bounds[i - 1] + 0.55)
        fin_habla = LEAD + habla
        tiempos = [LEAD] + bounds + [min(DUR - 0.2, fin_habla + 0.06)]
        tiempos[0] = round(LEAD, 2)

        cues = []
        for i, c in enumerate(chunks):
            t0, t1 = tiempos[i], tiempos[i + 1]
            if t1 - t0 < 0.55:
                t1 = t0 + 0.55
            cues.append({
                "t0": round(t0, 2), "t1": round(min(t1, DUR), 2),
                "lineas": lineas(c), "hl": clave(c, v["n"]),
                "texto": c,
            })
        # sin solapamientos
        for i in range(len(cues) - 1):
            if cues[i]["t1"] > cues[i + 1]["t0"]:
                cues[i]["t1"] = round(cues[i + 1]["t0"] - 0.01, 2)
        # Formato que consume overlay_subs_reel_hd.py: lista de ventanas.
        planos = []
        for c in cues:
            texto = "\n".join(c["lineas"]).upper()
            hl = c["hl"].upper() if c["hl"] else None
            if hl and hl not in texto:
                hl = None
            planos.append({"start": c["t0"], "end": c["t1"], "text": texto, "hl": hl})
        (carpeta / "timings.json").write_text(json.dumps(planos, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
        # SRT
        def ts(x):
            h = int(x // 3600)
            m = int((x % 3600) // 60)
            s = int(x % 60)
            ms = int(round((x - int(x)) * 1000))
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        srt = []
        for i, c in enumerate(cues, 1):
            srt.append(f"{i}\n{ts(c['t0'])} --> {ts(c['t1'])}\n" + "\n".join(c["lineas"]) + "\n")
        (carpeta / "subtitulos.srt").write_text("\n".join(srt), encoding="utf-8")
        (carpeta / "audio_meta.json").write_text(json.dumps({
            "atempo": round(atempo, 6), "delay_ms": int(round(LEAD * 1000)),
            "bruto_s": round(bruto, 2), "habla_final_s": round(habla, 2),
            "cues": len(cues), "wav_final": str(wav_limpio), "pausa_max": cap_usado}, ensure_ascii=False, indent=2),
            encoding="utf-8")
        print(f"{v['slug']:12s} bruto={bruto:6.2f}s atempo={atempo:.4f} habla={habla:6.2f}s "
              f"cues={len(cues):2d} pausas={len(pausas_reales)}")


if __name__ == "__main__":
    main()
