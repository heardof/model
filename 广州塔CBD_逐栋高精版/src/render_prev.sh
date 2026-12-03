#!/bin/bash
set -e
cd "$(dirname "$0")/.."
for f in ifc ctf citic prt gs lt; do
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- 380 500 22 "out/renders/_p_$f.png" >/dev/null 2>&1
  echo "done $f"
done
for f in library museum opera stadium; do
  /home/user/.local/bin/blender -b "out/models/$f.blend" -P src/render_one.py -- 500 333 22 "out/renders/_p_$f.png" >/dev/null 2>&1
  echo "done $f"
done
