#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
while IFS= read -r f; do
  [ -z "$f" ] && continue
  base="${f%.blend}"
  out="out/renders/models/final_${base}.png"
  if [ -s "$out" ]; then echo "SKIP $base"; continue; fi
  echo "== $base"
  /home/user/.local/bin/blender -b -P src/render_model_hero.py -- "out/models/$f" "$out" 28 1200 1500 >"out/flog_${base}.log" 2>&1
  if grep -q HERO_RENDERED "out/flog_${base}.log"; then echo "DONE $base"; else echo "FAIL $base"; fi
done < src/model_files_remaining.txt
echo ALL_MODELS_FAST_DONE
