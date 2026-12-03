import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabric_lib import build_fabric
cfg=json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'src','fabric.json')))[0]
build_fabric(cfg)
