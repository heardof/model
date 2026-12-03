#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_residential

CFG = {
  "id": "17",
  "name": "广州海航威斯汀酒店",
  "short": "WST",
  "file": "17_海航威斯汀_175m.blend",
  "height": 174.9,
  "floors": 40,
  "base_w": 34,
  "base_d": 26,
  "podium_h": 9,
  "seed": 171,
  "tint": [
    0.02,
    0.04,
    0.05
  ],
  "stone": [
    0.52,
    0.48,
    0.4
  ],
  "loc": [
    400,
    2800
  ]
}

build_residential(CFG)
