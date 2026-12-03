#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "15",
  "name": "侨鑫国际金融中心",
  "short": "CKI",
  "file": "15_侨鑫国际金融中心_200m.blend",
  "height": 200,
  "floors": 45,
  "base_w": 38,
  "base_d": 36,
  "top_w": 33,
  "top_d": 31,
  "shape": "round",
  "podium_w": 54,
  "podium_d": 50,
  "podium_h": 12,
  "crown": "taper",
  "fins": True,
  "fin_spacing": 3.8,
  "lit_ratio": 0.12,
  "cols": 8,
  "seed": 151,
  "tint": [
    0.012,
    0.026,
    0.04
  ],
  "loc": [
    250,
    2400
  ]
}

build_office(CFG)
