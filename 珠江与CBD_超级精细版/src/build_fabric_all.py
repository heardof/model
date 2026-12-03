import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fabric_lib import build_fabric
cfgs=json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'src','fabric.json')))
for i,cfg in enumerate(cfgs):
    if i % 20 == 0: print('PROGRESS',i,len(cfgs))
    build_fabric(cfg)
print('FABRIC_ALL_DONE',len(cfgs))
