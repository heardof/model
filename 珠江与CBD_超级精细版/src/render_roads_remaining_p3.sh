#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
python3 - <<'PY' > /tmp/road_overview_jobs.txt
import json
for r in json.load(open('src/roads.json')):
    print(f"{r['id']}\t{r['name']}\t{r['length']}\t{r['width']}\t{r['file']}")
PY
cat /tmp/road_overview_jobs.txt | xargs -P 3 -d '\n' -I{} bash -c '
IFS=$'"'"'\t'"'"' read -r id name length width file <<< "{}"
out="out/renders/roads/${id}_${name}_overview.png"
if [ -s "$out" ]; then echo "SKIP $out"; exit 0; fi
echo "START $id"
/home/user/.local/bin/blender -b -P src/render_road_std.py -- "out/models/roads/$file" "$out" "$length" "$width" overview >"out/rlog_road_${id}_overview.log" 2>&1
grep -q ROAD_RENDERED "out/rlog_road_${id}_overview.log" && echo "DONE $out" || echo "FAIL $out"
'
echo ALL_ROAD_OVERVIEWS_DONE
