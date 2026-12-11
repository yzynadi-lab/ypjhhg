#!/usr/bin/env bash
# Entorno de render 3D — sin sudo, sin CDNs bloqueados (solo npm + PyPI).
# Idempotente: se puede ejecutar más de una vez.
set -e

echo "==> Preparando /tmp/render (deps de Node)"
mkdir -p /tmp/render
cd /tmp/render
[ -f package.json ] || npm init -y >/dev/null 2>&1
npm i puppeteer-core @sparticuz/chromium three >/dev/null 2>&1

echo "==> Extrayendo librerías del runtime al2023 (libnss3, libnspr4, ...)"
node -e "
const { inflate } = require('@sparticuz/chromium');
const fs = require('fs');
if (fs.existsSync('/tmp/al2023/lib/libnspr4.so')) { console.log('ya presentes'); }
else { inflate('/tmp/render/node_modules/@sparticuz/chromium/bin/al2023.tar.br').then(p => console.log('libs en', p)); }
"

echo "==> Instalando ffmpeg (binario dentro del wheel de PyPI)"
pip install --user --break-system-packages imageio-ffmpeg >/dev/null 2>&1 \
  || pip install --user imageio-ffmpeg >/dev/null 2>&1 \
  || pip install imageio-ffmpeg >/dev/null 2>&1

echo "==> Copiando three.js al código de la escena (si hace falta)"
if [ -d codigo ] && [ ! -f codigo/vendor/three.module.js ]; then
  mkdir -p codigo/vendor
  cp /tmp/render/node_modules/three/build/three.module.js /tmp/render/node_modules/three/build/three.core.js codigo/vendor/
fi

FFMPEG="$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')"
echo
echo "Listo. ffmpeg en: $FFMPEG"
echo "Próximos pasos:"
echo "  1) python3 -m http.server 8001 --bind 0.0.0.0 --directory codigo   # o la carpeta de tu escena"
echo "  2) bash herramientas/renderizar.sh 'http://localhost:8001/index.html?capture=1' salida.mp4"
