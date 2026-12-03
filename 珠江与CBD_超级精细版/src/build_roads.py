import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from road_lib import build_road
roads=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'roads.json')))
for i,cfg in enumerate(roads):
    cfg=dict(cfg); cfg['seed']=i+41
    build_road(cfg)
print('ROADS_DONE',len(roads))
