#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
python3 - <<'PY' > /tmp/road_jobs.txt
import json
for r in json.load(open('src/roads.json')):
    for mode in ('detail','overview'):
        print(f"{r['id']}\t{r['name']}\t{r['length']}\t{r['width']}\t{r['file']}\t{mode}")
PY
cat /tmp/road_jobs.txt | xargs -P 6 -d '\n' -I{} bash -c '
IFS=$'"'"'\t'"'"' read -r id name length width file mode <<< "{}"
out="out/renders/roads/${id}_${name}_${mode}.png"
if [ -s "$out" ]; then echo "SKIP $out"; exit 0; fi
echo "START $id $mode"
/home/user/.local/bin/blender -b -P src/render_road_std.py -- "out/models/roads/$file" "$out" "$length" "$width" "$mode" >"out/rlog_road_${id}_${mode}.log" 2>&1
if grep -q ROAD_RENDERED "out/rlog_road_${id}_${mode}.log"; then echo "DONE $out"; else echo "FAIL $out"; fi
'
echo ALL_ROADS_DONE
