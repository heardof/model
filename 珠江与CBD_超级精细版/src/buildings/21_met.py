#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "21",
  "name": "大都会广场",
  "short": "MET",
  "file": "21_大都会广场_182m.blend",
  "height": 182,
  "floors": 45,
  "base_w": 42,
  "base_d": 34,
  "top_w": 34,
  "top_d": 28,
  "shape": "chamfer",
  "podium_w": 60,
  "podium_d": 50,
  "podium_h": 14,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 5.0,
  "lit_ratio": 0.14,
  "cols": 7,
  "seed": 211,
  "tint": [
    0.016,
    0.03,
    0.04
  ],
  "loc": [
    -800,
    3000
  ]
}

build_office(CFG)
