#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_museum

CFG = {
  "id": "24",
  "name": "广东省博物馆",
  "short": "MUS",
  "file": "24_广东省博物馆_48m.blend",
  "height": 48,
  "floors": 5,
  "loc": [
    500,
    2000
  ]
}

build_museum(CFG)
