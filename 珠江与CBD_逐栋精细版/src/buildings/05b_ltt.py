#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "05b",
  "name": "利通广场",
  "short": "LTT",
  "file": "05b_利通广场_303m.blend",
  "height": 302.7,
  "floors": 64,
  "base_w": 42,
  "base_d": 44,
  "top_w": 34,
  "top_d": 35,
  "shape": "chamfer",
  "podium_w": 58,
  "podium_d": 56,
  "podium_h": 12,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 4.5,
  "lit_ratio": 0.12,
  "cols": 7,
  "seed": 52,
  "tint": [
    0.012,
    0.026,
    0.04
  ],
  "stone": [
    0.36,
    0.36,
    0.32
  ],
  "loc": [
    500,
    1450
  ]
}

build_office(CFG)
