#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "30",
  "name": "高德置地春广场",
  "short": "GTS",
  "file": "30_高德置地春广场_160m.blend",
  "height": 160,
  "floors": 30,
  "base_w": 40,
  "base_d": 35,
  "top_w": 34,
  "top_d": 30,
  "shape": "chamfer",
  "podium_w": 62,
  "podium_d": 52,
  "podium_h": 16,
  "crown": "stepped",
  "fins": True,
  "fin_spacing": 5.0,
  "lit_ratio": 0.13,
  "cols": 7,
  "seed": 301,
  "tint": [
    0.016,
    0.032,
    0.044
  ],
  "loc": [
    -350,
    2400
  ]
}

build_office(CFG)
