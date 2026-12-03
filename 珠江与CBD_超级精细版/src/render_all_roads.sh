#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
python3 - <<'PY' > /tmp/road_list.txt
import json
for r in json.load(open('src/roads.json')):
    print(f"{r['id']}\t{r['name']}\t{r['length']}\t{r['width']}\t{r['file']}")
PY
while IFS=$'\t' read -r id name length width file; do
  [ -z "$id" ] && continue
  for mode in detail overview; do
    out="out/renders/roads/${id}_${name}_${mode}.png"
    if [ -s "$out" ]; then echo "SKIP $out"; continue; fi
    echo "== $id $name $mode"
    /home/user/.local/bin/blender -b -P src/render_road.py -- "out/models/roads/$file" "$out" "$length" "$width" "$mode" >"out/rlog_road_${id}_${mode}.log" 2>&1
    if grep -q ROAD_RENDERED "out/rlog_road_${id}_${mode}.log"; then echo "DONE $out"; else echo "FAIL $out"; fi
  done
done < /tmp/road_list.txt
echo ALL_ROADS_RENDER_DONE
