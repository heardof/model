#!/bin/bash
cd "$(dirname "$0")/.."
B=/home/user/.local/bin/blender
render() {
  n=$1; out=$2
  [ -f "out/renders/$out" ] && echo "SKIP $n" && return
  echo "START $n $(date +%H:%M:%S)"
  $B -b out/models/$n.blend -P src/render_one.py -- 1600 1067 96 "out/renders/$out" >out/final_$n.log 2>&1
  echo "DONE $n $(date +%H:%M:%S)"
}
render villa_a "04_别墅A型_1600x1067.png"
render villa_b "05_别墅B型_1600x1067.png"
render apartment "06_宏城花园公寓_1600x1067.png"
echo REST_DONE
