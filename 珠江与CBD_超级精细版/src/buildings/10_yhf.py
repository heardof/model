#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from city_lib import build_office

CFG = {
  "id": "10",
  "name": "粤海金融中心",
  "short": "YHF",
  "file": "10_粤海金融中心_284m.blend",
  "height": 283.9,
  "floors": 59,
  "base_w": 40,
  "base_d": 40,
  "top_w": 32,
  "top_d": 32,
  "shape": "round",
  "podium_w": 56,
  "podium_d": 52,
  "podium_h": 13,
  "crown": "stepped",
  "fins": True,
  "fin_spacing": 5.0,
  "lit_ratio": 0.12,
  "cols": 7,
  "seed": 101,
  "tint": [
    0.012,
    0.028,
    0.048
  ],
  "loc": [
    450,
    2000
  ]
}

build_office(CFG)
