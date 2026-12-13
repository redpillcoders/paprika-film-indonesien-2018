#!/bin/sh
# Prolog-Rohschnitt (stumm, 1280x720, 24 fps): Chinatown -> Bar -> Türme/Karte -> Anflug -> Übergang Zeichnung->Real -> Schiff real 0-55 s.
# Gezeichnete Szenen tragen unten links „Rekonstrukció“ (AIV-001). Der Übergang wird von 3,04 s auf 2,5 s gestaucht
# (erstes und letztes Bild bleiben erhalten). Der echte Clip bekommt nur die DJI-LUT (wie das letzte Bild des Übergangs), kein Look.
# Die Naht Übergang->Real wird mit 6 Bildern (0,25 s) überblendet: das generierte Schlussbild weicht in der Textur leicht vom echten Bild ab.
# Aufruf: sh scripts/prolog_rohschnitt.sh <karten_vorspann.mp4> <ausgabe.mp4>   (im Repo-Hauptordner)
set -e
FLUG="$1"; OUT="$2"; V=08_vfx/prolog
F="fps=24,scale=1280:720:flags=lanczos,setsar=1,format=yuv420p"
L="drawtext=fontfile=assets/fonts/BarlowCondensed-SemiBold.ttf:text='Rekonstrukció':fontsize=26:fontcolor=white@0.85:borderw=2:bordercolor=black@0.6:x=36:y=h-58"
ffmpeg -y -v error \
  -i $V/il-01j/il-01j_anim_t1.mp4 -i $V/il-01k/il-01k_anim_t2.mp4 -i "$FLUG" -i $V/il-01l/il-01l_anim_t1.mp4 \
  -i $V/uebergang-2-3/morph_t1.mp4 -t 55 -i 05_proxies/album/20180531_131049.proxy.mp4 \
  -filter_complex "[0:v]$F,$L[a];[1:v]$F,$L[b];[2:v]$F[c];[3:v]$F,$L[d];\
[4:v]setpts=PTS*2.5/3.0417,$F[e];[5:v]lut3d=07_grade/luts/dji_mavicpro1_dlog_to_rec709.cube,$F[f];\
[e][f]xfade=transition=fade:duration=0.25:offset=2.25[ef];[a][b][c][d][ef]concat=n=5:v=1:a=0[v]" -map "[v]" -an -c:v libx264 -preset medium -crf 20 -movflags +faststart "$OUT"
