#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_stadium

CFG = {
  "id": "28",
  "name": "海心沙看台",
  "short": "HXS",
  "file": "28_海心沙看台_40m.blend",
  "height": 40,
  "rx": 80,
  "ry": 50,
  "loc": [
    0,
    500
  ]
}

build_stadium(CFG)
