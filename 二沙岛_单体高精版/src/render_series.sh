#!/bin/bash
cd "$(dirname "$0")/.."
B=/home/user/.local/bin/blender
W=1600; H=1067; S=96
render() {
  n=$1; out=$2
  echo "START $n $(date +%H:%M:%S)"
  $B -b out/models/$n.blend -P src/render_one.py -- $W $H $S "out/renders/$out" >out/final_$n.log 2>&1
  echo "DONE $n $(date +%H:%M:%S)"
}
render star   "01_星海音乐厅_1600x1067.png"
render museum "02_广东美术馆_1600x1067.png"
render sport  "03_二沙岛体育公园_1600x1067.png"
render villa_a "04_别墅A型_1600x1067.png"
render villa_b "05_别墅B型_1600x1067.png"
render apartment "06_宏城花园公寓_1600x1067.png"
echo ALL_DONE
