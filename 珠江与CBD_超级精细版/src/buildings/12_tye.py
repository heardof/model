#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "12",
  "name": "天盈广场东塔",
  "short": "TYE",
  "file": "12_天盈广场东塔_270m.blend",
  "height": 270,
  "floors": 60,
  "base_w": 36,
  "base_d": 34,
  "top_w": 30,
  "top_d": 28,
  "shape": "chamfer",
  "podium_w": 50,
  "podium_d": 45,
  "podium_h": 12,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 4.2,
  "lit_ratio": 0.12,
  "cols": 6,
  "seed": 121,
  "tint": [
    0.014,
    0.03,
    0.046
  ],
  "loc": [
    800,
    2100
  ]
}

build_office(CFG)
