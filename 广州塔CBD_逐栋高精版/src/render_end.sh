#!/bin/bash
cd "$(dirname "$0")/.."
for f in lt; do
  echo "[$f] $(date +%H:%M:%S)"
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- 1000 1400 72 "out/renders/$f.png" >> "out/render_$f.log" 2>&1
done
for f in library museum opera stadium; do
  echo "[$f] $(date +%H:%M:%S)"
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- 1400 933 72 "out/renders/$f.png" >> "out/render_$f.log" 2>&1
done
echo ALLDONE $(date +%H:%M:%S)
