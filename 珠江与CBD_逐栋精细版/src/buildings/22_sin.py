#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "22",
  "name": "中石化大厦",
  "short": "SIN",
  "file": "22_中石化大厦_180m.blend",
  "height": 180,
  "floors": 40,
  "base_w": 40,
  "base_d": 36,
  "top_w": 32,
  "top_d": 29,
  "shape": "chamfer",
  "podium_w": 58,
  "podium_d": 50,
  "podium_h": 12,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 4.6,
  "lit_ratio": 0.11,
  "cols": 7,
  "seed": 221,
  "tint": [
    0.01,
    0.026,
    0.042
  ],
  "loc": [
    -950,
    2200
  ]
}

build_office(CFG)
