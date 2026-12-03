#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "05a",
  "name": "珠江城大厦",
  "short": "PRT",
  "file": "05a_珠江城大厦_310m.blend",
  "height": 309.6,
  "floors": 71,
  "base_w": 44,
  "base_d": 42,
  "top_w": 35,
  "top_d": 33,
  "shape": "chamfer",
  "podium_w": 60,
  "podium_d": 48,
  "podium_h": 14,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 5.5,
  "turbine": True,
  "turbines": True,
  "lit_ratio": 0.14,
  "cols": 8,
  "seed": 51,
  "tint": [
    0.01,
    0.04,
    0.04
  ],
  "stone": [
    0.3,
    0.35,
    0.33
  ],
  "loc": [
    -350,
    1500
  ]
}

build_office(CFG)
