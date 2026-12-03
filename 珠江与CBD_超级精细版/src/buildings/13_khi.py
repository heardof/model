#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "13",
  "name": "凯华国际中心",
  "short": "KHI",
  "file": "13_凯华国际中心_253m.blend",
  "height": 252.6,
  "floors": 53,
  "base_w": 40,
  "base_d": 38,
  "top_w": 31,
  "top_d": 29,
  "shape": "chamfer",
  "podium_w": 58,
  "podium_d": 52,
  "podium_h": 14,
  "crown": "stepped",
  "fins": True,
  "fin_spacing": 4.8,
  "lit_ratio": 0.11,
  "cols": 7,
  "seed": 131,
  "tint": [
    0.01,
    0.026,
    0.044
  ],
  "loc": [
    -800,
    2700
  ]
}

build_office(CFG)
