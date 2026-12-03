#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "31",
  "name": "珠江投资大厦",
  "short": "ZJI",
  "file": "31_珠江投资大厦_150m.blend",
  "height": 150,
  "floors": 35,
  "base_w": 36,
  "base_d": 32,
  "top_w": 30,
  "top_d": 27,
  "shape": "chamfer",
  "podium_w": 50,
  "podium_d": 44,
  "podium_h": 10,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 4.2,
  "lit_ratio": 0.12,
  "cols": 6,
  "seed": 311,
  "tint": [
    0.012,
    0.03,
    0.046
  ],
  "loc": [
    -900,
    1500
  ]
}

build_office(CFG)
