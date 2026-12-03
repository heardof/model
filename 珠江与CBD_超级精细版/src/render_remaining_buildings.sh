#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
render() {
  model="$1"; out="$2"; name="$3"
  if [ -s "$out" ] && [ "$out" -nt "$model" ]; then echo "SKIP $out"; return; fi
  echo "== $name"
  /home/user/.local/bin/blender -b -P src/render_model_hero.py -- "$model" "$out" 28 1200 1500 >"out/rlog_${name}.log" 2>&1
  if grep -q HERO_RENDERED "out/rlog_${name}.log"; then echo "DONE $out"; else echo "FAIL $out"; fi
}
render "out/models/29_天汇广场西塔_180m.blend" "out/renders/models/final_29_天汇广场西塔_180m.png" "b29"
render "out/models/30_高德置地春广场_160m.blend" "out/renders/models/final_30_高德置地春广场_160m.png" "b30"
render "out/models/31_珠江投资大厦_150m.blend" "out/renders/models/final_31_珠江投资大厦_150m.png" "b31"
render "out/models/00_广州塔_600m.blend" "out/renders/models/final_00_广州塔_600m.png" "b00"
render "out/models/02_东塔_CTF_530m.blend" "out/renders/models/final_02_东塔_CTF_530m.png" "b02"
render "out/models/03_中信广场_390m.blend" "out/renders/models/final_03_中信广场_390m.png" "b03"
echo ALL_BUILDINGS_DONE
