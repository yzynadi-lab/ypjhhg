#!/usr/bin/env python3
"""Empaqueta todas las entradas juntas; conserva cada ZIP anterior por hash."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVOS = ['skills-cuentas-v2.zip', 'Skill Universal.zip', 'Skill Universal-cuentas.zip',
            'animacion_nijima.zip', 'animacion_nijima-cuentas.zip', 'skill.zip']


def main():
    files = [ROOT / n for n in ['AGENTS.md', 'README.md', 'CUENTAS.md', 'herramientas/empaquetar_skills.py']]
    for folder in ['Skill Universal', 'skill', 'animacion_nijima']:
        files.extend(f for f in sorted((ROOT / folder).rglob('*'))
                     if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ['.pyc', '.mp4', '.zip'])
    files.sort()
    manifest = {'version': 'cuentas-v2', 'autocontenido': True,
                'entradas': ['Skill Universal/SKILL.md', 'skill/SKILL.md', 'animacion_nijima/SKILL.md'],
                'sha256': {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}}
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as arc:
        for f in files:
            # Fechas fijas para builds repetibles sin cambios de contenido.
            info = zipfile.ZipInfo(str(f.relative_to(ROOT)), (2026, 12, 8, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            arc.writestr(info, f.read_bytes())
        info = zipfile.ZipInfo('VERSION_SKILLS.json', (2026, 12, 8, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        arc.writestr(info, json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    data = stream.getvalue()
    with zipfile.ZipFile(io.BytesIO(data)) as arc:
        assert arc.testzip() is None
        for filename, expected in manifest['sha256'].items():
            assert hashlib.sha256(arc.read(filename)).hexdigest() == expected
    for name in ARCHIVOS:
        dest = ROOT / name
        if dest.exists() and dest.read_bytes() != data:
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            backup = ROOT / 'versiones-anteriores-skills' / 'por-hash' / digest / name
            # No duplicar si ya está preservado en el respaldo de esta migración.
            old = ROOT / 'versiones-anteriores-skills' / 'pre-cuentas-v2' / name
            if not old.exists() or old.read_bytes() != dest.read_bytes():
                backup.parent.mkdir(parents=True, exist_ok=True)
                if backup.exists():
                    assert backup.read_bytes() == dest.read_bytes()
                else:
                    shutil.copy2(dest, backup)
        dest.write_bytes(data)
    print(f'{len(files)} archivos + manifiesto, {len(data)} bytes por paquete. Seis nombres sincronizados.')


if __name__ == '__main__':
    main()
