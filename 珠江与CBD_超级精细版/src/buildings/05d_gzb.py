#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "05d",
  "name": "广州银行大厦",
  "short": "GZB",
  "file": "05d_广州银行大厦_268m.blend",
  "height": 267.8,
  "floors": 57,
  "base_w": 38,
  "base_d": 40,
  "top_w": 30,
  "top_d": 31,
  "shape": "chamfer",
  "podium_w": 54,
  "podium_d": 52,
  "podium_h": 13,
  "crown": "stepped",
  "fins": True,
  "fin_spacing": 5.0,
  "lit_ratio": 0.12,
  "cols": 7,
  "seed": 54,
  "tint": [
    0.012,
    0.03,
    0.046
  ],
  "stone": [
    0.34,
    0.33,
    0.29
  ],
  "loc": [
    650,
    1750
  ]
}

build_office(CFG)
