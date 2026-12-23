#!/usr/bin/env bash
# Vuelve a crear el video completo desde cero. Requisitos: node, python3, ffmpeg y Chromium para Playwright.
#   npm install && pip install numpy scipy soundfile pyloudnorm
set -euo pipefail
cd "$(dirname "$0")"
node server.js & SRV=$!
trap 'kill $SRV' EXIT
sleep 1
# 2650 cuadros a 30 fps, en 3 procesos (render.js salta los que ya existen)
node render.js frames 0 890 & A=$!
node render.js frames 890 1790 & B=$!
node render.js frames 1790 2650 & C=$!
wait $A; wait $B; wait $C
node cover.js salida 0
python3 audio/sfx.py; python3 audio/musica.py; python3 audio/mezcla.py
mkdir -p salida
ffmpeg -y -framerate 30 -i frames/f_%05d.jpg \
  -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -preset medium -crf 22 -x264-params "aq-mode=3:aq-strength=0.9:deblock=-1,-1" -maxrate 12M -bufsize 24M \
  -profile:v high -level 4.2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv salida/video.mp4
for v in mix:avion_tiktok mix_sin_musica:avion_tiktok_sin_musica; do
  ffmpeg -y -i salida/video.mp4 -i "audio/${v%%:*}.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "salida/${v##*:}.mp4"
done
