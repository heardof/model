#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_residential

CFG = {
  "id": "16",
  "name": "富力丽思卡尔顿酒店",
  "short": "RIT",
  "file": "16_富力丽思卡尔顿_180m.blend",
  "height": 180,
  "floors": 40,
  "base_w": 36,
  "base_d": 26,
  "podium_h": 10,
  "seed": 161,
  "tint": [
    0.028,
    0.042,
    0.05
  ],
  "stone": [
    0.48,
    0.41,
    0.32
  ],
  "loc": [
    -700,
    2100
  ]
}

build_residential(CFG)
