#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "08",
  "name": "广发证券大厦",
  "short": "GFS",
  "file": "08_广发证券大厦_308m.blend",
  "height": 308,
  "floors": 58,
  "base_w": 43,
  "base_d": 41,
  "top_w": 35,
  "top_d": 34,
  "shape": "chamfer",
  "podium_w": 62,
  "podium_d": 54,
  "podium_h": 14,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 5.0,
  "lit_ratio": 0.11,
  "cols": 7,
  "seed": 81,
  "tint": [
    0.012,
    0.03,
    0.052
  ],
  "loc": [
    300,
    2200
  ]
}

build_office(CFG)
