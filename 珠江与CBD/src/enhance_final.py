import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import Builder, mat_lit

OUT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'out/广州塔_珠江_CBD_精细版.blend'))
sc=bpy.context.scene

# warm window dots on the procedural background city
rnd=random.Random(20261203)
mat=mat_lit('City_Window_Dots', color=(1.0,0.52,0.22), strength=2.2)
b=Builder('City_Window_Dots', mat)
count=0
for o in sc.objects:
    if not o.name.startswith('Bldg_') or o.type!='MESH':
        continue
    # world bbox
    cs=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=Vector((min(p.x for p in cs),min(p.y for p in cs),min(p.z for p in cs)))
    mx=Vector((max(p.x for p in cs),max(p.y for p in cs),max(p.z for p in cs)))
    w=mx.x-mn.x; d=mx.y-mn.y; h=mx.z-mn.z
    if h<6 or w<4 or d<4: continue
    # one or two dots on an east/west/south/north face
    for k in range(2 if h>35 else 1):
        z=mn.z + h*(0.45+0.4*rnd.random())
        side=rnd.randrange(4)
        if side==0:
            x=mx.x+0.12; y=mn.y+d*rnd.uniform(.15,.85); sx=.10; sy=rnd.uniform(1.2,2.6)
        elif side==1:
            x=mn.x-0.12; y=mn.y+d*rnd.uniform(.15,.85); sx=.10; sy=rnd.uniform(1.2,2.6)
        elif side==2:
            x=mn.x+w*rnd.uniform(.15,.85); y=mn.y-0.12; sx=rnd.uniform(1.2,2.6); sy=.10
        else:
            x=mn.x+w*rnd.uniform(.15,.85); y=mx.y+0.12; sx=rnd.uniform(1.2,2.6); sy=.10
        b.box(x,y,z,sx,sy,1.0)
        count+=1
b.build(sc.collection, root=None)
print('DOTS',count)

# stronger river water
w=bpy.data.materials.get('Pearl_Water')
if w and w.use_nodes:
    bs=w.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Emission Strength'].default_value=0.75
        bs.inputs['Roughness'].default_value=0.045

# brighter promenade/bridge lamps
for m in bpy.data.materials:
    if m.name in ('River_Lamp','River_Cool_Lamp'):
        bs=m.node_tree.nodes.get('Principled BSDF')
        if bs: bs.inputs['Emission Strength'].default_value=14.0

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'out/广州塔_珠江_CBD_精细版.blend'))
print('ENHANCED')
