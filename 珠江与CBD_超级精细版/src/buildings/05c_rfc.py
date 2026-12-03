#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "05c",
  "name": "富力中心",
  "short": "RFC",
  "file": "05c_富力中心_243m.blend",
  "height": 243.0,
  "floors": 54,
  "base_w": 46,
  "base_d": 40,
  "top_w": 34,
  "top_d": 30,
  "shape": "chamfer",
  "podium_w": 66,
  "podium_d": 52,
  "podium_h": 16,
  "crown": "flat",
  "fins": True,
  "fin_spacing": 6.0,
  "lit_ratio": 0.13,
  "cols": 7,
  "seed": 53,
  "tint": [
    0.014,
    0.028,
    0.042
  ],
  "stone": [
    0.38,
    0.35,
    0.3
  ],
  "loc": [
    -600,
    1300
  ]
}

build_office(CFG)
