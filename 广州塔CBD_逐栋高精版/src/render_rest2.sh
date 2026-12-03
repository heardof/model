#!/bin/bash
cd "$(dirname "$0")/.."
declare -A SZ
SZ[citic]="1000 1400"; SZ[prt]="1000 1400"; SZ[gs]="1000 1400"; SZ[lt]="1000 1400"
SZ[library]="1400 933"; SZ[museum]="1400 933"; SZ[opera]="1400 933"; SZ[stadium]="1400 933"
for f in ctf citic prt gs lt library museum opera stadium; do
  read w h <<< "${SZ[$f]:-1000 1400}"
  echo "[$f] start $(date +%H:%M:%S)"
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- $w $h 72 "out/renders/${f}.png" >> "out/render_$f.log" 2>&1
  echo "[$f] done $(date +%H:%M:%S)"
done
echo ALLDONE $(date +%H:%M:%S)
