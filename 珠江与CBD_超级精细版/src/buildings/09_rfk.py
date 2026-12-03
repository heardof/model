#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "09",
  "name": "富力盈凯广场",
  "short": "RFK",
  "file": "09_富力盈凯广场_296m.blend",
  "height": 296.2,
  "floors": 66,
  "base_w": 42,
  "base_d": 40,
  "top_w": 34,
  "top_d": 32,
  "shape": "notch",
  "podium_w": 58,
  "podium_d": 52,
  "podium_h": 14,
  "crown": "stepped",
  "twist": 6,
  "fins": True,
  "fin_spacing": 4.0,
  "lit_ratio": 0.14,
  "cols": 7,
  "seed": 91,
  "tint": [
    0.014,
    0.03,
    0.042
  ],
  "loc": [
    -500,
    1600
  ]
}

build_office(CFG)
