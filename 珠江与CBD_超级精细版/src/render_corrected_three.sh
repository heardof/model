#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
for pair in "00_广州塔_600m:final_00_广州塔_600m" "02_东塔_CTF_530m:final_02_东塔_CTF_530m" "03_中信广场_390m:final_03_中信广场_390m"; do
  model="${pair%%:*}"; out="${pair##*:}"
  echo "== $model"
  /home/user/.local/bin/blender -b -P src/render_model_hero.py -- "out/models/${model}.blend" "out/renders/models/${out}.png" 28 1200 1500 >"out/rlog_${model}.log" 2>&1
  grep -q HERO_RENDERED "out/rlog_${model}.log" && echo "DONE $out" || echo "FAIL $out"
done
echo CORRECTED_THREE_DONE
