import bpy, math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import reset_scene,new_collection,add_root,material,mat_lit,Builder

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'out','models','City_Vegetation.blend')
rnd=random.Random(20261203)

MAT={}
def mm(name,base,rough=.8,metal=0.0):
    if name not in MAT: MAT[name]=material(name,base,rough=rough,metallic=metal)
    return MAT[name]

def ensure_coll(name):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c

def link(o,coll):
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)
    return o

def ico(loc,scale,mat,rot=(0,0,0),sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc,rotation=rot)
    o=bpy.context.object; o.scale=scale; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def cyl(loc,radius,depth,mat,rot=(0,0,0),verts=8):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def join_tree(objs,name,loc):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.join()
    o=bpy.context.object; o.name=name
    o.location=loc
    return o

def build_banyan(name,loc,h,seed):
    r=random.Random(seed); trunk=mm('Tree_Trunk_Banyan',(0.10,0.070,0.040),.9)
    leaf=[mm('Tree_Leaf_Dark',(0.018,0.050,0.018),.85),mm('Tree_Leaf_Mid',(0.030,0.075,0.025),.85),mm('Tree_Leaf_Warm',(0.055,0.090,0.030),.85)]
    objs=[cyl((0,0,h*.42),max(.35,h/35),h*.84,trunk,verts=10)]
    # buttress roots
    for i in range(5):
        a=i*2*math.pi/5; objs.append(ico((math.cos(a)*h*.045,math.sin(a)*h*.045,h*.10),(.25,.25,h*.14),trunk,sub=1))
    for i in range(5):
        a=i*2*math.pi/5+0.3
        objs.append(cyl((math.cos(a)*h*.05,math.sin(a)*h*.05,h*.74),.12,h*.42,trunk,rot=(math.radians(12),math.radians(20),a),verts=6))
    # broad multi-lobed umbrella
    for i in range(7):
        a=i*2*math.pi/7+0.2; rr=h*(.16+r.random()*.16)
        objs.append(ico((math.cos(a)*h*.10,math.sin(a)*h*.10,h*(.70+r.random()*.13)),(rr*1.45,rr*1.10,rr*.42),r.choice(leaf),rot=(0,0,a),sub=2))
    return join_tree(objs,name,loc)

def build_kapok(name,loc,h,seed):
    r=random.Random(seed); trunk=mm('Tree_Trunk_Kapok',(0.12,0.075,0.042),.85)
    leaf=[mm('Tree_Leaf_Kapok',(0.045,0.085,0.028),.8),mm('Tree_Leaf_Kapok2',(0.060,0.100,0.034),.8)]
    objs=[cyl((0,0,h*.48),max(.32,h/38),h*.96,trunk,verts=9)]
    for i in range(6):
        a=i*2*math.pi/6+0.1
        objs.append(cyl((math.cos(a)*h*.06,math.sin(a)*h*.06,h*.72),.10,h*.38,trunk,rot=(math.radians(18),math.radians(14),a),verts=6))
    for i in range(5):
        a=i*2*math.pi/5; rr=h*.13
        objs.append(ico((math.cos(a)*h*.08,math.sin(a)*h*.08,h*(.86+r.random()*.08)),(rr*1.2,rr*1.0,rr*.55),r.choice(leaf),rot=(0,0,a),sub=2))
    # red kapok blossoms
    blossom=mm('Tree_Kapok_Flower',(0.55,0.035,0.025),.7)
    for i in range(18):
        a=r.random()*2*math.pi; rad=h*(.08+r.random()*.13)
        objs.append(ico((math.cos(a)*rad,math.sin(a)*rad,h*(.80+r.random()*.16)),(.09,.09,.09),blossom,sub=1))
    return join_tree(objs,name,loc)

def build_palm(name,loc,h,seed):
    r=random.Random(seed); trunk=mm('Tree_Trunk_Palm',(0.14,0.10,0.06),.9)
    frond=mm('Tree_Palm_Frond',(0.030,0.095,0.028),.75)
    objs=[cyl((0,0,h*.5),max(.22,h/55),h,trunk,verts=8)]
    # crown fan
    for i in range(12):
        a=i*2*math.pi/12 + r.random()*.2; tilt=math.radians(35+r.random()*25); length=h*.36
        # elongated flattened ico rotated around trunk
        loc=(math.cos(a)*length*.55, math.sin(a)*length*.55, h*.95)
        objs.append(ico(loc,(length*.75,.16,.055),frond,rot=(tilt,0,a),sub=1))
    # crown core
    objs.append(ico((0,0,h*.95),(.45,.45,.35),frond,sub=2))
    return join_tree(objs,name,loc)

def build_sweetgum(name,loc,h,seed):
    r=random.Random(seed); trunk=mm('Tree_Trunk_Sweetgum',(0.12,0.085,0.05),.85)
    leaf=[mm('Tree_Leaf_Sweet',(0.025,0.080,0.032),.82),mm('Tree_Leaf_Sweet2',(0.040,0.095,0.038),.82)]
    objs=[cyl((0,0,h*.42),max(.25,h/45),h*.84,trunk,verts=8)]
    for i in range(3):
        a=i*2*math.pi/3
        objs.append(cyl((math.cos(a)*h*.06,math.sin(a)*h*.06,h*.64),.09,h*.4,trunk,rot=(math.radians(14),math.radians(12),a),verts=6))
    for i in range(5):
        a=i*2*math.pi/5; rr=h*(.15+r.random()*.08)
        objs.append(ico((math.cos(a)*h*.07,math.sin(a)*h*.07,h*(.70+r.random()*.14)),(rr*.9,rr*.8,rr*.65),r.choice(leaf),rot=(0,0,a),sub=2))
    return join_tree(objs,name,loc)

def build_shrub(name,loc,h,seed):
    r=random.Random(seed); leaf=mm('Tree_Shrub',(0.030,0.075,0.026),.9)
    objs=[]
    for i in range(4):
        a=i*2*math.pi/4+0.3; rr=h*(.35+r.random()*.15)
        objs.append(ico((math.cos(a)*h*.18,math.sin(a)*h*.18,h*.55),(rr,rr,r.random()*.2+h*.3),leaf,rot=(0,0,a),sub=2))
    return join_tree(objs,name,loc)

BUILDERS={'banyan':build_banyan,'kapok':build_kapok,'palm':build_palm,'sweetgum':build_sweetgum,'shrub':build_shrub}

def main():
    reset_scene(); coll=new_collection('City_Vegetation')
    # lawns / green beds as flat low boxes
    lawn=mm('Tree_Lawn',(0.035,0.060,0.025),1.0)
    for nm,cx,cy,rx,ry in [('花城广场草坪',0,1050,300,180),('海心沙草坪',0,380,220,105),('珠江公园草坪',1100,1100,170,170),('磨碟沙公园草坪',480,-1100,130,130),('会展公园草坪',1250,650,120,90),('二沙岛草坪',-1200,470,160,70)]:
        b=Builder(nm,lawn); b.box(cx,cy,0.01,rx*2,ry*2,.05); b.build(coll)
    # load existing positions to avoid collisions
    import json
    roads=json.load(open(os.path.join(ROOT,'src','roads.json')))
    man=json.load(open(os.path.join(ROOT,'src','manifest.json')))
    fab=json.load(open(os.path.join(ROOT,'src','fabric.json')))
    lms=[(m['loc'][0],m['loc'][1],70) for m in man]+[(m['loc'][0],m['loc'][1],28) for m in fab]
    def road_hit(x,y):
        for rr in roads:
            lx,ly=rr['loc']; half=rr['width']/2+8
            if rr['rot']==0:
                if abs(y-ly)<half and abs(x-lx)<rr['length']/2+10: return True
            else:
                if abs(x-lx)<half and abs(y-ly)<rr['length']/2+10: return True
        return False
    def lm_hit(x,y):
        for lx,ly,rad in lms:
            if (x-lx)**2+(y-ly)**2 < rad*rad: return True
        return False
    parks=[
      ('花城广场',0,1050,330,200,62,['sweetgum','palm','banyan','kapok']),
      ('海心沙',0,380,260,115,42,['palm','sweetgum','banyan']),
      ('珠江公园',1100,1100,190,190,38,['banyan','kapok','sweetgum','palm']),
      ('磨碟沙公园',480,-1100,150,140,30,['sweetgum','palm','banyan']),
      ('会展公园',1250,650,130,90,22,['palm','sweetgum']),
      ('二沙岛',-1200,470,180,70,24,['sweetgum','banyan','palm']),
      ('珠江新城绿轴',0,1740,65,260,26,['palm','sweetgum']),
      ('海珠湖',0,-1500,240,120,24,['banyan','sweetgum','kapok']),
    ]
    count=0; typecount={}
    for park,cx,cy,rx,ry,n,species in parks:
        tries=0; made=0
        while made<n and tries<n*12:
            tries+=1
            x=cx+(rnd.random()*2-1)*rx; y=cy+(rnd.random()*2-1)*ry
            if road_hit(x,y) or lm_hit(x,y): continue
            sp=species[made%len(species)]
            if sp=='shrub': h=rnd.uniform(1.2,2.6)
            elif sp=='palm': h=rnd.uniform(9,16)
            elif sp=='banyan': h=rnd.uniform(11,18)
            elif sp=='kapok': h=rnd.uniform(12,19)
            else: h=rnd.uniform(8,14)
            count+=1; made+=1; typecount[sp]=typecount.get(sp,0)+1
            name='Tree_%s_%03d_%s'%(park,count,sp)
            o=BUILDERS[sp](name,(x,y,0),h,20000+count)
            link(o,coll); o['species']=sp; o['height']=round(h,2)
    # hedges around key plazas
    for nm,cx,cy,w,d in [('花城广场绿篱',0,870,340,8),('海心沙绿篱',0,300,260,6),('珠江公园绿篱',1100,985,180,8)]:
        b=Builder(nm,mm('Tree_Hedge',(0.028,0.070,0.024),.95)); b.box(cx,cy,0.6,w,d,1.2); b.build(coll)
    # scattered street shrubs extra
    for i in range(18):
        x=rnd.uniform(-500,600); y=rnd.uniform(700,1400)
        if road_hit(x,y) or lm_hit(x,y): continue
        o=build_shrub('Tree_Shrub_%03d'%i,(x,y,0),rnd.uniform(1.4,2.4),21000+i); link(o,coll)
    bpy.context.scene['tree_count']=count
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print('TREES_DONE',count,typecount,'objects',len(bpy.data.objects),OUT)

if __name__=='__main__': main()
