#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_youth

CFG = {
  "id": "26",
  "name": "广州市第二少年宫",
  "short": "YTH",
  "file": "26_广州市第二少年宫_46m.blend",
  "height": 46,
  "floors": 6,
  "loc": [
    -500,
    2250
  ]
}

build_youth(CFG)
