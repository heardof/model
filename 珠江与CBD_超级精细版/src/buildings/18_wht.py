#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "18",
  "name": "广州W酒店",
  "short": "WHT",
  "file": "18_广州W酒店_170m.blend",
  "height": 169.5,
  "floors": 38,
  "base_w": 36,
  "base_d": 34,
  "top_w": 30,
  "top_d": 28,
  "shape": "ellipse",
  "podium_w": 54,
  "podium_d": 48,
  "podium_h": 10,
  "crown": "taper",
  "twist": 8,
  "fins": True,
  "fin_spacing": 3.5,
  "lit_ratio": 0.16,
  "cols": 8,
  "seed": 181,
  "tint": [
    0.018,
    0.038,
    0.046
  ],
  "loc": [
    650,
    2500
  ]
}

build_office(CFG)
