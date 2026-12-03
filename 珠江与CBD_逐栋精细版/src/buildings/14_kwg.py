#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "14",
  "name": "合景国际金融广场",
  "short": "KWG",
  "file": "14_合景国际金融广场_200m.blend",
  "height": 200,
  "floors": 39,
  "base_w": 36,
  "base_d": 34,
  "top_w": 29,
  "top_d": 27,
  "shape": "chamfer",
  "podium_w": 52,
  "podium_d": 48,
  "podium_h": 12,
  "crown": "flat",
  "fins": True,
  "fin_spacing": 4.5,
  "lit_ratio": 0.13,
  "cols": 6,
  "seed": 141,
  "tint": [
    0.014,
    0.028,
    0.04
  ],
  "loc": [
    -250,
    2050
  ]
}

build_office(CFG)
