import bpy, math, os, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import (reset_scene,new_collection,add_root,material,mat_concrete,mat_metal,
                        mat_stone,mat_lit,mat_cool_lit,mat_red,Builder)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'out','models')

def _cables(b, top, anchors, r=0.22, steel=None):
    for ax,ay in anchors:
        b.beam((top[0],top[1],top[2]), (ax,ay,top[2]-2), w=r, h=r)

def build_bridge(cfg):
    reset_scene(); sc=bpy.context.scene
    coll=new_collection('Bridge_'+cfg['id']); L0=list(cfg.get('loc',(0,0,0))); root=add_root('BridgeRoot_'+cfg['id'],coll,(L0[0],L0[1],0))
    L=cfg['L']; W=cfg['W']; kind=cfg['kind']; deckz=cfg.get('deckz',8.0); H=cfg.get('H',70)
    road=material('Bridge_Asphalt',(0.045,0.046,0.043),rough=.92)
    walk=material('Bridge_Walk',(0.34,0.31,0.24),rough=.8)
    steel=mat_metal('Bridge_Steel',(0.55,0.58,0.60)); steel.roughness=.32
    conc=mat_concrete('Bridge_Concrete',(0.28,0.27,0.24))
    cable=mat_metal('Bridge_Cable',(0.72,0.72,0.68)); cable.metallic=.3; cable.roughness=.4
    white=material('Bridge_White',(0.72,0.70,0.64),rough=.5)
    warm=mat_lit('Bridge_Lamp',strength=5)
    red=mat_red('Bridge_NavRed',strength=9)
    # deck slab + girders
    b=Builder('Deck_Slab',conc); b.box(0,0,deckz-1.4,L,W,1.4); b.build(coll, root)
    b=Builder('Roadway',road); b.box(0,0,deckz, L-8, W-8, .08); b.build(coll, root)
    for s in (-1,1):
        b=Builder('Walk_'+str(s),walk); b.box(0,s*(W/2-3.2),deckz+.08,L,5.0,.12); b.build(coll, root)
        # railing posts
        posts=Builder('Rail_'+str(s),steel)
        for i in range(int(L//6)+1):
            x=-L/2+i*6
            posts.box(x,s*(W/2-1.2),deckz+.72,.14,.14,1.35)
        posts.box(0,s*(W/2-1.2),deckz+1.38,L,.18,.12)
        posts.box(0,s*(W/2-1.2),deckz+.55,L,.12,.08)
        posts.build(coll, root)
        # lamps every 40m
        lamps=Builder('LampPosts_'+str(s),steel)
        bulbs=Builder('LampBulbs_'+str(s),warm)
        for i in range(int(L//40)+1):
            x=-L/2+i*40
            lamps.box(x,s*(W/2-1.8),deckz+.08,.22,.22,7.0)
            bulbs.box(x,s*(W/2-2.1),deckz+7.0,.6,.5,.25)
        lamps.build(coll, root); bulbs.build(coll, root)
    # lane marks
    b=Builder('Lane_Dash',material('Bridge_WhiteLine',(0.72,0.72,0.64),rough=.7))
    for i in range(int(L//12)):
        x=-L/2+6+i*12
        for off in (-4.5,0,4.5):
            b.box(x,off,deckz+.09,5.0,.14,.012)
    b.build(coll, root)
    # median / barrier
    b=Builder('Median',conc); b.box(0,0,deckz+.1,L,.8,.55); b.build(coll, root)
    # piers
    n=cfg.get('piers',5)
    for i in range(n):
        x=-L/2+L*(i+.5)/n
        for s in (-1,1):
            b=Builder('Pier_%d_%d'%(i,s),conc)
            b.box(x,s*W*.28,-4.0,3.2,3.2,deckz-1.4+4.0)
            b.box(x,s*W*.28,-4.0,6.2,5.4,1.0)  # caisson cap
            b.build(coll, root)
        b=Builder('PierCap_%d'%i,conc); b.box(x,0,deckz-2.2,3.0,W+4,1.0); b.build(coll, root)
        # fenders / nav lights
        b=Builder('NavLight_%d'%i,red); b.box(x,0,deckz-3.4,.25,.25,.3); b.build(coll, root)
    # expansion joints
    b=Builder('Joints',steel)
    for x in (-L/2+L*.25, -L/2+L*.5, -L/2+L*.75):
        b.box(x,0,deckz+.02,.18,W-8,.06)
    b.build(coll, root)
    # approaches
    for s in (-1,1):
        b=Builder('Approach_'+str(s),conc)
        b.box(s*(L/2+34),0,-0.2,68,W+10,deckz+.6)  # abutment block; simplified
        b.build(coll, root)
    # superstructure
    if kind=='cable':
        for tx in (-L*.22,L*.22):
            for s in (-1,1):
                b=Builder('Pylon_%s_%d'%(tx,s),white)
                b.box(tx,s*(W/2+1.0),deckz-2.0,2.2,2.2,H)
                b.box(tx,s*(W/2+1.0),deckz+H-2,4.0,3.2,4.0)
                b.build(coll, root)
            b=Builder('PylonBeam_%s'%tx,white); b.box(tx,0,deckz+H-16,W+8,1.5,2.2); b.build(coll, root)
            # cables to deck anchors on both sides, fans
            anchors=[]
            for i in range(8):
                ax=tx + (-1 if tx<0 else 1)*(8+i*12)
                anchors += [(ax, W/2-2),(ax, -(W/2-2))]
            b=Builder('Cables_%s'%tx,cable)
            _cables(b,(tx,0,deckz+H-2),anchors,r=.18)
            b.build(coll, root)
    elif kind=='arch':
        b=Builder('ArchRibs',white)
        for s in (-1,1):
            # polyline arch above deck
            n=14
            for i in range(n):
                t0=i/n; t1=(i+1)/n
                x0=-L/2+2+L*t0; x1=-L/2+2+L*t1
                z0=deckz+2+math.sin(math.pi*t0)*(H-deckz-2)
                z1=deckz+2+math.sin(math.pi*t1)*(H-deckz-2)
                b.beam((x0,s*(W/2-2.5),z0),(x1,s*(W/2-2.5),z1),w=1.3,h=1.6)
        b.build(coll, root)
    elif kind=='beam':
        # plate girders under deck
        b=Builder('Girders',steel)
        for off in (-W*.32,0,W*.32):
            b.box(0,off,deckz-2.5,L-20,1.4,1.2)
        b.build(coll, root)
    print('BRIDGE_BUILT',cfg['id'],kind,'objects',len(bpy.data.objects))
    path=os.path.join(OUT,cfg['file']); bpy.ops.wm.save_as_mainfile(filepath=path)
    print('BRIDGE_SAVED',path)
    return path

if __name__=='__main__':
    cfgs=[
      dict(id='04d',name='广州大桥',kind='beam',L=680,W=30,deckz=9,H=20,piers=5,loc=(1500,80),rot=90,file='04d_广州大桥.blend'),
      dict(id='04e',name='海印大桥',kind='cable',L=760,W=34,deckz=9,H=88,piers=4,loc=(-1600,80),rot=90,file='04e_海印大桥.blend'),
    ]
    for c in cfgs: build_bridge(c)
