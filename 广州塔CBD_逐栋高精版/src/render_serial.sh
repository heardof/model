#!/bin/bash
cd "$(dirname "$0")/.."
set -u
declare -A SZ
SZ[ifc]="1000 1400"; SZ[ctf]="1000 1400"; SZ[citic]="1000 1400"
SZ[prt]="1000 1400"; SZ[gs]="1000 1400"; SZ[lt]="1000 1400"
SZ[library]="1400 933"; SZ[museum]="1400 933"; SZ[opera]="1400 933"; SZ[stadium]="1400 933"
i=0
for f in ifc ctf citic prt gs lt library museum opera stadium; do
  i=$((i+1))
  read w h <<< "${SZ[$f]}"
  echo "[$i/10] $f ${w}x${h} start $(date +%H:%M:%S)"
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- $w $h 72 "out/renders/${f}.png" >> out/render_$f.log 2>&1
  echo "[$i/10] $f done $(date +%H:%M:%S)"
done
echo ALLDONE $(date +%H:%M:%S)
