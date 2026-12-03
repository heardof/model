#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "06",
  "name": "广晟国际大厦",
  "short": "GSI",
  "file": "06_广晟国际大厦_360m.blend",
  "height": 360,
  "floors": 60,
  "base_w": 46,
  "base_d": 44,
  "top_w": 36,
  "top_d": 34,
  "shape": "chamfer",
  "podium_w": 64,
  "podium_d": 58,
  "podium_h": 16,
  "crown": "spire",
  "spire_h": 48,
  "fins": True,
  "fin_spacing": 4.2,
  "lit_ratio": 0.1,
  "cols": 7,
  "seed": 61,
  "stone": [
    0.55,
    0.49,
    0.38
  ],
  "tint": [
    0.02,
    0.035,
    0.042
  ],
  "loc": [
    -650,
    2360
  ]
}

build_office(CFG)
