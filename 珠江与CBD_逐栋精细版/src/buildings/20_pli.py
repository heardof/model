#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "20",
  "name": "保利国际广场",
  "short": "PLI",
  "file": "20_保利国际广场_160m.blend",
  "height": 160,
  "floors": 32,
  "base_w": 38,
  "base_d": 34,
  "top_w": 32,
  "top_d": 29,
  "shape": "chamfer",
  "podium_w": 55,
  "podium_d": 48,
  "podium_h": 11,
  "crown": "flat",
  "fins": True,
  "fin_spacing": 4.2,
  "lit_ratio": 0.12,
  "cols": 7,
  "seed": 201,
  "tint": [
    0.012,
    0.03,
    0.042
  ],
  "loc": [
    900,
    3000
  ]
}

build_office(CFG)
