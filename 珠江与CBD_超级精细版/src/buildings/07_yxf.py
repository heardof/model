#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "07",
  "name": "越秀金融大厦",
  "short": "YXF",
  "file": "07_越秀金融大厦_309m.blend",
  "height": 309.4,
  "floors": 68,
  "base_w": 44,
  "base_d": 42,
  "top_w": 34,
  "top_d": 32,
  "shape": "notch",
  "podium_w": 60,
  "podium_d": 56,
  "podium_h": 14,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 4.6,
  "lit_ratio": 0.13,
  "cols": 8,
  "seed": 71,
  "tint": [
    0.01,
    0.025,
    0.042
  ],
  "loc": [
    -300,
    1900
  ]
}

build_office(CFG)
