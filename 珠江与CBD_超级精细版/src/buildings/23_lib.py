#!/usr/bin/env python3
# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cultural_lib import build_library

CFG = {
  "id": "23",
  "name": "广州图书馆",
  "short": "LIB",
  "file": "23_广州图书馆_100m.blend",
  "height": 100,
  "floors": 10,
  "loc": [
    300,
    1850
  ]
}

build_library(CFG)
