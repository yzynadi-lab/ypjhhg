#!/usr/bin/env python3
"""Actor Nijima por cuenta explícita. Sin fallback a Cuenta 1.

Genera una prueba de identidad/expresión, NO un video ni todas las acciones del guion.
"""
import argparse
import json
import math
from pathlib import Path
import tempfile

from seleccionar import seleccionar
from render_modelos import character

EXPRESIONES = {
    'sonrisa': ('neutral', 'rel'),
    'neutral': ('flat', 'rel'),
    'triste': ('sad', 'sad'),
    'sorpresa': ('o', 'up'),
}


def validar_manifiesto(cuenta, manifiesto):
    """Verifica parámetros de producción, no inspecciona los píxeles de un MP4."""
    esperado = seleccionar(cuenta)
    datos = json.loads(Path(manifiesto).read_text(encoding='utf-8'))
    if datos.get('personaje') != esperado:
        raise ValueError('El manifiesto no coincide con la cuenta pedida y su identidad aprobada.')
    return esperado


def actor(*, cuenta, t=0.0, expresion='sonrisa'):
    """Sprite RGBA; cuenta es obligatoria. Usa pelo, ropa y accesorios del perfil.

    Incluye expresiones y parpadeo; integrar poses y acciones con las capas del
    constructor en el renderer de la escena. No usar como sustituto de toda la
    animación. Las cuentas no se infieren del tema, la voz ni el número de frame.
    """
    perfil = seleccionar(cuenta)
    if expresion not in EXPRESIONES:
        raise ValueError('Expresión no soportada.')
    if not math.isfinite(t) or t < 0:
        raise ValueError('Tiempo de animación inválido.')
    boca, cejas = EXPRESIONES[expresion]
    ojos = 'closed' if (t + 0.7) % 3.8 < 0.14 else 'open'
    return character(perfil, ojos=ojos, boca=boca, cejas=cejas)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cuenta', required=True)
    ap.add_argument('--manifiesto', type=Path, required=True)
    ap.add_argument('--expresion', choices=EXPRESIONES, default='sonrisa')
    args = ap.parse_args()
    try:
        perfil = validar_manifiesto(args.cuenta, args.manifiesto)
        imagen = actor(cuenta=args.cuenta, expresion=args.expresion)
    except (ValueError, OSError) as error:
        ap.error(str(error))
    out = Path(tempfile.mkdtemp(prefix=f"cuenta-{perfil['id']}-prueba-", dir='/tmp')) / 'actor.png'
    imagen.save(out)
    print(out)


if __name__ == '__main__':
    main()
