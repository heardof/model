#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_opera

CFG = {
  "id": "25",
  "name": "广州大剧院",
  "short": "OPR",
  "file": "25_广州大剧院_40m.blend",
  "height": 40,
  "floors": 5,
  "loc": [
    -350,
    1950
  ]
}

build_opera(CFG)
