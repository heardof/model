#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_stadium

CFG = {
  "id": "27",
  "name": "天河体育中心",
  "short": "STA",
  "file": "27_天河体育中心_60m.blend",
  "height": 60,
  "rx": 110,
  "ry": 80,
  "loc": [
    0,
    3500
  ]
}

build_stadium(CFG)
