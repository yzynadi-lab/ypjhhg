#!/usr/bin/env python3
"""Resuelve una Cuenta 1–7 y registra su identidad sin alterar el catálogo."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def seleccionar(cuenta):
    """Acepta 1, '1' o 'Cuenta 1'. Rechaza ausencia, ambigüedad e IDs no válidos."""
    if isinstance(cuenta, bool) or not isinstance(cuenta, (int, str)):
        raise ValueError('Indica una cuenta del 1 al 7.')
    match = re.fullmatch(r'(?:cuenta\s*)?([1-7])', str(cuenta).strip(), re.IGNORECASE)
    if not match:
        raise ValueError('Cuenta no válida: usa Cuenta 1 hasta Cuenta 7.')
    numero = int(match.group(1))
    perfiles = json.loads((ROOT / 'perfiles.json').read_text(encoding='utf-8'))
    if [p['id'] for p in perfiles] != list(range(1, 8)):
        raise ValueError('Catálogo incompleto o con cuentas duplicadas.')
    perfil = deepcopy(perfiles[numero - 1])
    referencia = ROOT / perfil['referencia']
    if hashlib.sha256(referencia.read_bytes()).hexdigest() != perfil['referencia_sha256']:
        raise ValueError('La referencia aprobada cambió: revisa el catálogo antes de producir.')
    return perfil


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cuenta', required=True, help='Número 1–7 o Cuenta N')
    ap.add_argument('--salida', type=Path, help='personaje.json nuevo dentro del proyecto del video')
    args = ap.parse_args()
    try:
        perfil = seleccionar(args.cuenta)
    except ValueError as error:
        ap.error(str(error))
    salida = json.dumps({'catalogo': 'animacion_nijima/cuentas', 'version': 1,
                         'personaje': perfil}, ensure_ascii=False, indent=2) + '\n'
    if args.salida:
        # Exclusivo: no sobrescribir asignaciones de proyectos ya existentes.
        with args.salida.open('x', encoding='utf-8') as archivo:
            archivo.write(salida)
    else:
        print(salida, end='')


if __name__ == '__main__':
    main()
