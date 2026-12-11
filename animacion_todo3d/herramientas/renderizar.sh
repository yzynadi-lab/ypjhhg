#!/usr/bin/env bash
# Renderiza una escena 3D (?capture=1) a MP4 en un solo comando.
# Uso: ./renderizar.sh <url-con-capture=1> <salida.mp4> [dir_frames]
set -e

URL="${1:?Uso: renderizar.sh <url?capture=1> <salida.mp4> [dir_frames]}"
OUT="${2:?Falta el MP4 de salida}"
FRAMES="${3:-/tmp/render/frames3d}"
TOOLS_DIR="$(cd "$(dirname "$0")" && pwd)"

cd /tmp/render
node "$TOOLS_DIR/capture3d.js" "$URL" "$FRAMES"

FFMPEG="$(python3 -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')"
"$FFMPEG" -y -framerate 30 -i "$FRAMES"/f_%04d.png \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart "$OUT"

echo "--- verificación ---"
"$FFMPEG" -i "$OUT" 2>&1 | grep -E "Duration|Stream" || true
echo "Listo: $OUT"
