#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_residential

CFG = {
  "id": "29",
  "name": "天汇广场西塔",
  "short": "TKW",
  "file": "29_天汇广场西塔_180m.blend",
  "height": 180,
  "floors": 45,
  "base_w": 36,
  "base_d": 27,
  "podium_h": 10,
  "seed": 291,
  "tint": [
    0.022,
    0.038,
    0.05
  ],
  "stone": [
    0.46,
    0.42,
    0.35
  ],
  "loc": [
    850,
    1700
  ]
}

build_residential(CFG)
