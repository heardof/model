#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "11",
  "name": "高德置地冬广场南塔",
  "short": "GTD",
  "file": "11_高德置地冬广场_283m.blend",
  "height": 282.8,
  "floors": 47,
  "base_w": 44,
  "base_d": 36,
  "top_w": 39,
  "top_d": 31,
  "shape": "chamfer",
  "podium_w": 72,
  "podium_d": 52,
  "podium_h": 18,
  "crown": "stepped",
  "fins": True,
  "fin_spacing": 6.0,
  "lit_ratio": 0.13,
  "cols": 7,
  "seed": 111,
  "tint": [
    0.02,
    0.034,
    0.045
  ],
  "loc": [
    -200,
    2600
  ]
}

build_office(CFG)
