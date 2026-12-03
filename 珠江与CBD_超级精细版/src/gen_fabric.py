import json, math, random, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
roads=json.load(open(os.path.join(ROOT,'src','roads.json')))
manifest=json.load(open(os.path.join(ROOT,'src','manifest.json')))
rnd=random.Random(202612031)
landmarks=[(m['loc'][0],m['loc'][1]) for m in manifest]

def road_conflict(x,y):
    for r in roads:
        lx,ly=r['loc']; w=r['width']; half=w/2+22
        if r['rot']==0:
            if abs(y-ly)<half and abs(x-lx)<r['length']/2+60: return True
        else:
            if abs(x-lx)<half and abs(y-ly)<r['length']/2+60: return True
    return False

def landmark_conflict(x,y,r=80):
    for lx,ly in landmarks:
        if (x-lx)**2+(y-ly)**2 < r*r: return True
    return False

# grid cells; remove river band and road corridors; collect candidates
cand=[]
for x in range(-1700,1701,115):
    for y in range(-1650,3551,120):
        if -320 < y < 300:   # Pearl River / tower island
            continue
        if road_conflict(x,y) or landmark_conflict(x,y): continue
        # keep 2.2 km radius-ish around tower; CBD axis extends north
        if math.hypot(x,y) > 3800: continue
        cand.append((x,y))
rnd.shuffle(cand)
selected=cand[:190]
# make south bank and CBD balanced: shuffle already; enforce at least 40 south / 40 north
south=[p for p in selected if p[1]<0]
north=[p for p in selected if p[1]>300]
print('CAND',len(cand),'SEL',len(selected),'SOUTH',len(south),'NORTH',len(north))
cfgs=[]
for i,(x,y) in enumerate(selected):
    if y<0:
        typ=rnd.choice(['shop','shop','resid','mixed'])
        h=rnd.choice([12,15,18,21,24,28,32,36])
    elif y<800:
        typ=rnd.choice(['shop','mixed','office','hotel'])
        h=rnd.choice([18,21,24,30,36,42])
    elif y<1450:
        typ=rnd.choice(['mixed','office','resid','hotel'])
        h=rnd.choice([24,30,36,42,48,55,65])
    elif y<2350:
        typ=rnd.choice(['office','hotel','resid','mixed'])
        h=rnd.choice([36,42,48,55,62,72,85,95])
    else:
        typ=rnd.choice(['office','resid','hotel'])
        h=rnd.choice([42,48,55,62,72,85,100])
    floors=max(3, int(h/3.4))
    if typ=='shop': w=rnd.uniform(14,24); d=rnd.uniform(12,20)
    elif typ=='resid': w=rnd.uniform(26,46); d=rnd.uniform(16,28)
    elif typ=='hotel': w=rnd.uniform(24,38); d=rnd.uniform(20,30)
    elif typ=='mixed': w=rnd.uniform(24,40); d=rnd.uniform(18,28)
    else: w=rnd.uniform(30,52); d=rnd.uniform(24,42)
    wall=rnd.choice([(0.22,0.21,0.19),(0.30,0.27,0.22),(0.16,0.20,0.22),(0.28,0.24,0.20),(0.20,0.22,0.20),(0.35,0.33,0.29)])
    glass=rnd.choice([(0.012,0.022,0.034),(0.020,0.030,0.045),(0.010,0.030,0.030),(0.030,0.022,0.018)])
    cfgs.append({
      'id':f'F{i+1:03d}','name':{'shop':'街区商铺','resid':'街区住宅','office':'街区办公','hotel':'街区酒店','mixed':'街区综合'}[typ],
      'file':f'F{i+1:03d}_{typ}_{int(h)}m.blend',
      'type':typ,'height':h,'floors':floors,'w':round(w,1),'d':round(d,1),
      'wall':wall,'glass':glass,'seed':2000+i,'loc':[x,y],'rot':rnd.choice([0,90])
    })
json.dump(cfgs,open(os.path.join(ROOT,'src','fabric.json'),'w'),ensure_ascii=False,indent=1)
print('FABRIC_CONFIGS',len(cfgs))
print('first',cfgs[0]); print('last',cfgs[-1])
