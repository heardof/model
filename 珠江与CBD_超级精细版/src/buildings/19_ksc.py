#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "19",
  "name": "合景科盛广场",
  "short": "KSC",
  "file": "19_合景科盛广场_168m.blend",
  "height": 168,
  "floors": 38,
  "base_w": 36,
  "base_d": 32,
  "top_w": 30,
  "top_d": 27,
  "shape": "chamfer",
  "podium_w": 52,
  "podium_d": 46,
  "podium_h": 11,
  "crown": "flat",
  "fins": True,
  "fin_spacing": 4.5,
  "lit_ratio": 0.12,
  "cols": 6,
  "seed": 191,
  "tint": [
    0.012,
    0.028,
    0.044
  ],
  "loc": [
    -550,
    2800
  ]
}

build_office(CFG)
