import bpy, bmesh, math, random, os
from mathutils import Vector

ROOT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
TOWER_BLEND='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/广州塔_1比1模型.blend'
OUT=os.path.join(ROOT,'out')
os.makedirs(os.path.join(OUT,'renders'),exist_ok=True)

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
scene.render.engine='CYCLES'; scene.cycles.device='CPU'

# ---------- import Canton Tower (tower collection only) ----------
with bpy.data.libraries.load(TOWER_BLEND, link=False) as (data_from, data_to):
    data_to.collections=['CantonTower']
for c in data_to.collections:
    scene.collection.children.link(c)
tower_col= bpy.data.collections.get('CantonTower')
for o in tower_col.objects:
    o.hide_render=False
print('IMPORTED_TOWER_OBJECTS',len(tower_col.objects))

# ---------- helpers ----------
def mat_simple(name, color, metallic=0.0, rough=0.5, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Metallic'].default_value=metallic
    b.inputs['Roughness'].default_value=rough
    if emission:
        b.inputs['Emission Color'].default_value=(*emission,1)
        b.inputs['Emission Strength'].default_value=strength
    return m

def mat_building(name, tint=(0.55,0.62,0.68), window_scale=0.28, emission_strength=1.2, concrete=False):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links; nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial'); out.location=(520,0)
    bsdf=nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location=(250,0)
    links.new(bsdf.outputs['BSDF'],out.inputs['Surface'])
    tex=nodes.new('ShaderNodeTexCoord'); tex.location=(-520,0)
    mp=nodes.new('ShaderNodeMapping'); mp.location=(-330,0)
    mp.inputs['Scale'].default_value=(window_scale,window_scale,window_scale)
    links.new(tex.outputs['Object'],mp.inputs['Vector'])
    brick=nodes.new('ShaderNodeTexBrick'); brick.location=(-140,100)
    brick.inputs['Scale'].default_value=1.0
    brick.inputs['Mortar Size'].default_value=0.012
    brick.inputs['Brick Width'].default_value=1.0
    brick.inputs['Row Height'].default_value=1.0
    brick.offset=0.5; brick.offset_frequency=2
    brick.inputs['Color1'].default_value=(0.015,0.025,0.04,1)
    brick.inputs['Color2'].default_value=(0.07,0.11,0.16,1)
    brick.inputs['Mortar'].default_value=(0.004,0.006,0.008,1)
    links.new(mp.outputs['Vector'],brick.inputs['Vector'])
    # facade base color
    mix=nodes.new('ShaderNodeMixRGB'); mix.location=(60,220); mix.blend_type='MULTIPLY'; mix.inputs['Fac'].default_value=0.7
    mix.inputs['Color1'].default_value=(*tint,1)
    links.new(brick.outputs['Color'],mix.inputs['Color2'])
    links.new(mix.outputs['Color'],bsdf.inputs['Base Color'])
    # window emission
    em=nodes.new('ShaderNodeEmission'); em.location=(250,240)
    em.inputs['Color'].default_value=(1.0,0.68,0.35,1)
        # use object random to vary facade emission
    oi=nodes.new('ShaderNodeObjectInfo'); oi.location=(-330,360)
    mul=nodes.new('ShaderNodeMath'); mul.location=(-140,360); mul.operation='MULTIPLY'; mul.inputs[1].default_value=1.4
    links.new(oi.outputs['Random'],mul.inputs[0])
    # window emission only in brick cells, warm windows
    gate=nodes.new('ShaderNodeMath'); gate.location=(-330,520); gate.operation='SUBTRACT'; gate.inputs[0].default_value=1.0
    links.new(brick.outputs['Fac'],gate.inputs[1])
    gm=nodes.new('ShaderNodeMath'); gm.location=(-140,460); gm.operation='MULTIPLY'
    links.new(gate.outputs[0],gm.inputs[0]); links.new(oi.outputs['Random'],gm.inputs[1])
    emul=nodes.new('ShaderNodeMath'); emul.location=(110,360); emul.operation='MULTIPLY'; emul.inputs[1].default_value=emission_strength
    links.new(gm.outputs[0],emul.inputs[0]); links.new(emul.outputs[0],bsdf.inputs['Emission Strength'])
    bsdf.inputs['Emission Color'].default_value=(1.0,0.56,0.24,1)
    # base color also gets slight warm/cool variation from object
    tintmix=nodes.new('ShaderNodeMixRGB'); tintmix.location=(250,120); tintmix.blend_type='MIX'; tintmix.inputs['Fac'].default_value=0.18
    links.new(mix.outputs['Color'],tintmix.inputs['Color1'])
    tintmix.inputs['Color2'].default_value=(0.25,0.30,0.34,1)
    links.new(tintmix.outputs['Color'],bsdf.inputs['Base Color'])
    bsdf.inputs['Metallic'].default_value=0.35
    bsdf.inputs['Roughness'].default_value=0.22 if not concrete else 0.62
    if concrete:
        bsdf.inputs['Metallic'].default_value=0.0
    return m

CITY_GLASS=[mat_building(f'City_Glass_{i}',tint=(0.20+0.04*i,0.30+0.03*i,0.38+0.04*i),window_scale=0.30+0.03*i,emission_strength=0.8+0.15*i) for i in range(4)]
CITY_CONCRETE=[mat_building(f'City_Concrete_{i}',tint=(0.48+0.05*i,0.45+0.04*i,0.40+0.03*i),window_scale=0.24+0.02*i,emission_strength=0.5,concrete=True) for i in range(3)]
HERO_GLASS=mat_building('Hero_Glass',tint=(0.20,0.28,0.34),window_scale=0.20,emission_strength=2.2)
HERO_GLASS_DARK=mat_building('Hero_Glass_Dark',tint=(0.08,0.12,0.16),window_scale=0.18,emission_strength=1.1)
WHITE_FRAME=mat_simple('Facade_White',(0.72,0.76,0.78),metallic=0.6,rough=0.32)
STEEL=mat_simple('Steel',(0.55,0.60,0.64),metallic=0.85,rough=0.28)
CONCRETE=mat_simple('Concrete',(0.36,0.35,0.32),rough=0.78)
LAND=mat_simple('Land_Base_Mat',(0.10,0.085,0.07),rough=0.82)
STONE=mat_simple('Bank_Stone',(0.44,0.44,0.40),rough=0.72)
ASPHALT=mat_simple('Asphalt',(0.045,0.052,0.058),rough=0.62)
GRASS=mat_simple('Grass',(0.035,0.09,0.045),rough=0.9)
GREEN_DARK=mat_simple('Green_Dark',(0.018,0.05,0.025),rough=0.9)
WARM=mat_simple('Warm_Light',(0.9,0.55,0.25),emission=(1.0,0.52,0.2),strength=8.0)
COOL=mat_simple('Cool_Light',(0.25,0.45,0.7),emission=(0.25,0.55,1.0),strength=7.0)
RED_LIGHT=mat_simple('Red_Light',(0.8,0.1,0.08),emission=(1.0,0.04,0.02),strength=9.0)

# water material
water=bpy.data.materials.new('Pearl_River_Water'); water.use_nodes=True
nt=water.node_tree; nodes=nt.nodes; links=nt.links
bsdf=nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value=(0.008,0.025,0.04,1)
bsdf.inputs['Metallic'].default_value=0.0
bsdf.inputs['Roughness'].default_value=0.055
bsdf.inputs['IOR'].default_value=1.333
tex=nodes.new('ShaderNodeTexCoord'); tex.location=(-700,-200)
mp=nodes.new('ShaderNodeMapping'); mp.location=(-520,-200); mp.inputs['Scale'].default_value=(0.015,0.025,0.015)
links.new(tex.outputs['Object'],mp.inputs['Vector'])
noise=nodes.new('ShaderNodeTexNoise'); noise.location=(-320,-200); noise.inputs['Scale'].default_value=0.9; noise.inputs['Detail'].default_value=5; noise.inputs['Roughness'].default_value=0.6
links.new(mp.outputs['Vector'],noise.inputs['Vector'])
bump=nodes.new('ShaderNodeBump'); bump.location=(60,-240); bump.inputs['Strength'].default_value=0.28; bump.inputs['Distance'].default_value=0.35
links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
# subtle blue emission to keep water readable at dusk
bsdf.inputs['Emission Color'].default_value=(0.01,0.03,0.06,1); bsdf.inputs['Emission Strength'].default_value=0.55

# ---------- geometry helpers ----------
def add_prism(name,cx,cy,z0,sx,sy,h,taper=1.0,chamfer=0.0,mat=CONCRETE,bevel=0.0,rot=0.0,shade_smooth=False):
    a=sx/2.0; b=sy/2.0; ch=min(chamfer,a,b)
    pts=[(-a+ch,-b),(a-ch,-b),(a,-b+ch),(a,b-ch),(a-ch,b),(-a+ch,b),(-a,b-ch),(-a,-b+ch)]
    bm=bmesh.new()
    bot=[]; top=[]
    for x,y in pts:
        bot.append(bm.verts.new((x,y,z0)))
    for x,y in pts:
        top.append(bm.verts.new((x*taper,y*taper,z0+h)))
    bm.verts.ensure_lookup_table()
    n=len(pts)
    for i in range(n):
        j=(i+1)%n
        bm.faces.new((bot[i],bot[j],top[j],top[i]))
    bm.faces.new(tuple(reversed(bot)))
    bm.faces.new(tuple(top))
    bm.normal_update()
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.update()
    o=bpy.data.objects.new(name,me); scene.collection.objects.link(o)
    o.location=(cx,cy,0); o.rotation_euler[2]=rot
    o.data.materials.append(mat)
    if shade_smooth:
        for p in o.data.polygons: p.use_smooth=True
    if bevel>0:
        m=o.modifiers.new('Bevel', 'BEVEL'); m.width=bevel; m.segments=2
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def add_box(name,cx,cy,z0,sx,sy,h,mat=CONCRETE,bevel=0.0):
    return add_prism(name,cx,cy,z0,sx,sy,h,taper=1.0,chamfer=0.0,mat=mat,bevel=bevel)

def add_roof(name,cx,cy,z,sx,sy,h,mat=WHITE_FRAME):
    return add_box(name,cx,cy,z,sx,sy,h,mat)

def add_cyl(name,cx,cy,z0,r,h,mat=STEEL,verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=(cx,cy,z0+h/2))
    o=bpy.context.object; o.name=name; o.data.materials.append(mat)
    return o

def add_cone(name,cx,cy,z0,r1,r2,h,mat=STEEL,verts=16):
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=h,location=(cx,cy,z0+h/2))
    o=bpy.context.object; o.name=name; o.data.materials.append(mat)
    return o

def add_curve(name,pts,bevel=0.2,mat=STEEL,resolution=2):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=bevel; cu.bevel_resolution=resolution
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(p[0],p[1],p[2],1)
    o=bpy.data.objects.new(name,cu); scene.collection.objects.link(o); o.data.materials.append(mat)
    return o

def add_tree(cx,cy,s=1.0):
    # trunk + low-poly canopy, joined into one mesh object
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=0.35*s,depth=3.5*s,location=(cx,cy,1.75*s))
    trunk=bpy.context.object; trunk.data.materials.append(CONCRETE)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=3.2*s,location=(cx,cy,5.3*s))
    can=bpy.context.object; can.data.materials.append(GREEN_DARK)
    # join
    bpy.context.view_layer.objects.active=trunk; can.select_set(True); trunk.select_set(True)
    bpy.ops.object.join(); trunk.name='Tree'; return trunk

def add_tree_row(name,x0,y0,x1,y1,n,scale=1.0):
    for i in range(n):
        t=i/(n-1) if n>1 else 0
        add_tree(x0+(x1-x0)*t,y0+(y1-y0)*t,scale)

def add_emissive_beads(name,pts,r=0.35,mat=WARM):
    for i,(x,y,z) in enumerate(pts):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=r,location=(x,y,z))
        o=bpy.context.object; o.name=f'{name}_{i:03d}'; o.data.materials.append(mat)

# ---------- river geometry ----------
def river_center(x): return 400.0 + 78.0*math.sin(x/1800.0) + 32.0*math.sin(x/700.0+0.35)
def river_south(x): return river_center(x)-210.0
def river_north(x): return river_center(x)+210.0

# ground / land
bpy.ops.mesh.primitive_plane_add(size=12000,location=(0,0,-0.08))
o=bpy.context.object; o.name='Land_Base'; o.data.materials.append(LAND)

# water strip mesh
bm=bmesh.new(); rows=240
xs=[-5000+10000*i/rows for i in range(rows+1)]
for x in xs:
    bm.verts.new((x,river_south(x),0.55)); bm.verts.new((x,river_north(x),0.55))
bm.verts.ensure_lookup_table()
for i in range(rows):
    a=i*2; b=a+1; c=a+2; d=a+3
    bm.faces.new((bm.verts[a],bm.verts[b],bm.verts[d],bm.verts[c]))
me=bpy.data.meshes.new('Pearl_River'); bm.to_mesh(me); bm.free(); me.update()
water_obj=bpy.data.objects.new('Pearl_River',me); scene.collection.objects.link(water_obj); water_obj.data.materials.append(water)

# banks / walls / promenade
for side in ['south','north']:
    pts=[]
    for x in xs:
        y=river_south(x) if side=='south' else river_north(x)
        pts.append((x,y))
    # wall
    bm=bmesh.new()
    bot=[]; top=[]
    for x,y in pts:
        bot.append(bm.verts.new((x,y,0.0))); top.append(bm.verts.new((x,y,2.2)))
    bm.verts.ensure_lookup_table()
    for i in range(len(pts)-1):
        bm.faces.new((bot[i],bot[i+1],top[i+1],top[i]))
    bm.normal_update(); me=bpy.data.meshes.new('Bank_'+side); bm.to_mesh(me); bm.free(); me.update()
    bo=bpy.data.objects.new('Bank_'+side,me); scene.collection.objects.link(bo); bo.data.materials.append(STONE)
    # promenade at 20m strip
    bm=bmesh.new(); inner=[]; outer=[]
    off=-18 if side=='south' else 18
    for x,y in pts:
        yy=y+off
        inner.append(bm.verts.new((x,yy,2.4))); outer.append(bm.verts.new((x,yy+(18 if side=='south' else -18),2.4)))
    bm.verts.ensure_lookup_table()
    for i in range(len(pts)-1):
        bm.faces.new((inner[i],outer[i],outer[i+1],inner[i+1]))
    bm.normal_update(); me=bpy.data.meshes.new('Promenade_'+side); bm.to_mesh(me); bm.free(); me.update()
    po=bpy.data.objects.new('Promenade_'+side,me); scene.collection.objects.link(po); po.data.materials.append(ASPHALT)
    # promenade lamps every 60m
    lamp_pts=[]
    for x in range(-4200,4201,60):
        lamp_pts.append((x,(river_south(x) if side=='south' else river_north(x))+(12 if side=='south' else -12),4.5))
    add_emissive_beads('RiverLamp_'+side,lamp_pts,0.32,WARM)

# Haixinsha island
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1,depth=1.2,location=(-520,430,0.6))
island=bpy.context.object; island.name='Haixinsha_Island'; island.scale=(330,105,1); island.data.materials.append(GRASS)
# island stadium
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1,depth=0.35,location=(-520,430,1.25))
stad=bpy.context.object; stad.name='Haixinsha_Stadium'; stad.scale=(85,55,1); stad.data.materials.append(WHITE_FRAME)
add_roof('Haixinsha_Roof',-520,430,1.55,180,115,0.8,WHITE_FRAME)
# island trees
for i in range(12):
    add_tree(-760+i*40,390+20*math.sin(i),1.0)

# ---------- tower plaza ----------
bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=155,depth=1.4,location=(0,0,0.7))
plaza=bpy.context.object; plaza.name='Tower_Plaza'; plaza.data.materials.append(STONE)
add_roof('Tower_Plaza_Ring',0,0,1.35,310,310,0.25,WHITE_FRAME)
# plaza radial spokes omitted; ring light
for r in [110,145]:
    pts=[(r*math.cos(2*math.pi*i/96),r*math.sin(2*math.pi*i/96),1.6) for i in range(97)]
    add_curve(f'Tower_Plaza_Ring_{r}',pts,bevel=0.18,mat=WARM)
# south-bank low city + road

# ---------- city generation ----------
random.seed(20261203)
reserved=[(-92,1255,120),(167,1248,125),(29,3943,120),(0,0,190),(-350,1500,85),(500,1450,85),(-600,1300,90),(650,1750,90)]
def is_reserved(x,y,r=0):
    for rx,ry,rr in reserved:
        if (x-rx)**2+(y-ry)**2 < (rr+r)**2: return True
    return False

def height_north(x,y):
    core=math.exp(-((x-30)**2/(900**2)+(y-1300)**2/(900**2)))
    base=18+95*core*random.uniform(.55,1.25)
    if 700<y<1900 and -750<x<750: base+=random.uniform(10,70)
    return max(12,base)

building_count=0
# north bank CBD and city
for y in range(700,4600,86):
    for x in range(-1500,1501,86):
        if abs(x)<120 and y<2550: continue
        if y>2600 and abs(x)<300: continue
        if is_reserved(x,y,18): continue
        if random.random()<0.24: continue
        sx=random.uniform(24,54); sy=random.uniform(22,48)
        h=height_north(x,y)
        if y>2700: h=min(h,45)
        m=random.choice(CITY_GLASS+CITY_CONCRETE)
        add_prism(f'Bldg_N_{building_count:04d}',x,y,0.1,sx,sy,h,taper=random.uniform(.88,.98),chamfer=random.uniform(0.5,3.0),mat=m)
        building_count+=1
# south bank low city
for y in range(-2200,120,78):
    for x in range(-1800,1801,78):
        if is_reserved(x,y,10): continue
        if random.random()<0.18: continue
        sx=random.uniform(24,55); sy=random.uniform(20,46)
        h=random.uniform(8,34) + (18 if abs(x)<500 and y<0 else 0)
        m=random.choice(CITY_GLASS+CITY_CONCRETE)
        add_prism(f'Bldg_S_{building_count:04d}',x,y,0.1,sx,sy,h,taper=random.uniform(.9,.99),chamfer=1.0,mat=m)
        building_count+=1
print('CITY_BUILDINGS',building_count)

# central green axis and CBD landscape
add_roof('Huacheng_Square',0,1550,0.28,220,1500,0.25,GRASS)
add_roof('Huacheng_Square_Water',0,900,0.3,40,500,0.2,water)
for yy in range(760,2400,80):
    add_tree(-135,yy,1.25); add_tree(135,yy,1.25)
# Opera house low curved mass
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=(-420,790,1.0))
op=bpy.context.object; op.name='Opera_House'; op.scale=(70,50,9); op.data.materials.append(WHITE_FRAME)
# museum boxes near axis
add_prism('Museum_A',-430,960,0.2,80,70,18,chamfer=5,mat=CONCRETE)
add_prism('Museum_B',430,960,0.2,80,70,18,chamfer=5,mat=CONCRETE)

# roads
def add_road(name,cx,cy,sx,sy):
    add_box(name,cx,cy,0.25,sx,sy,0.12,ASPHALT)
add_road('Huacheng_Ave',0,1230,2600,28)
add_road('Jinsui_Road',0,800,2600,24)
for yy in [700,1000,1500,1850,2200]:
    add_road(f'CBD_EW_{yy}',0,yy,2400,24)
for xx in [-700,-300,350,750]:
    add_road(f'CBD_NS_{xx}',xx,1400,24,3400)
add_road('South_Ave',0,-500,3000,28)
# lane lights, sparse
beads=[]
for yy in [700,1000,1500,1850,2200]:
    for x in range(-1100,1101,120): beads.append((x,yy+0.2,0.5))
for xx in [-700,-300,350,750]:
    for y in range(700,2600,180): beads.append((xx,y,0.5))
add_emissive_beads('RoadLight',beads,0.18,WARM)

# ---------- hero high-rises ----------
def hero_tower_west():
    # Guangzhou IFC / West Tower: 440 m, chamfered square, tapering
    add_prism('IFC_West_Main',-92,1255,0.1,46,46,420,taper=0.92,chamfer=5.0,mat=HERO_GLASS,bevel=0.8,shade_smooth=True)
    add_prism('IFC_West_Crown',-92,1255,420,42.5,42.5,20,taper=0.84,chamfer=4.0,mat=HERO_GLASS,bevel=0.4)
    add_roof('IFC_West_Roof',-92,1255,440,36,36,0.8,WHITE_FRAME)
    # corner fins
    for x,y in [(-23,-23),(23,-23),(23,23),(-23,23)]:
        add_box(f'IFC_Fin_{x}_{y}',-92+x,1255+y,0,1.0,1.0,438,WHITE_FRAME)
    # podium
    add_prism('IFC_West_Podium',-92,1255,0.0,100,100,18,chamfer=8,mat=CONCRETE)
    add_roof('IFC_West_Podium_Roof',-92,1255,18,104,104,0.5,WHITE_FRAME)

def hero_tower_east():
    # CTF Finance Centre / East Tower: 530 m, stepped square massing
    add_prism('CTF_East_Base',167,1248,0.1,60,60,180,taper=0.96,chamfer=5,mat=HERO_GLASS_DARK,bevel=0.7)
    add_prism('CTF_East_Mid',167,1248,180,56,56,180,taper=0.94,chamfer=5,mat=HERO_GLASS,bevel=0.5)
    add_prism('CTF_East_Upper',167,1248,360,50,50,140,taper=0.88,chamfer=4,mat=HERO_GLASS,bevel=0.4)
    add_prism('CTF_East_Crown',167,1248,500,44,44,30,taper=0.72,chamfer=4,mat=HERO_GLASS,bevel=0.3)
    add_roof('CTF_East_Roof',167,1248,530,34,34,0.9,WHITE_FRAME)
    # crown fins and red beacon
    for x,y in [(-18,-18),(18,-18),(18,18),(-18,18)]:
        add_box(f'CTF_Fin_{x}_{y}',167+x,1248+y,500,1.2,1.2,30,WHITE_FRAME)
    add_cyl('CTF_Beacon',167,1248,530,0.7,3.5,RED_LIGHT)
    add_prism('CTF_Podium',167,1248,0,120,110,22,chamfer=9,mat=CONCRETE)
    add_roof('CTF_Podium_Roof',167,1248,22,124,114,0.5,WHITE_FRAME)

def hero_citic():
    # CITIC Plaza: 322 m roof, twin antennas to 390 m
    add_prism('CITIC_Main',29,3943,0.1,46,46,322,taper=0.97,chamfer=3,mat=HERO_GLASS,bevel=0.6)
    add_roof('CITIC_Roof',29,3943,322,42,42,2.0,WHITE_FRAME)
    # twin antennas
    for x in [-9,9]:
        add_cyl(f'CITIC_Antenna_{x}',29+x,3943,324,0.9,66,STEEL)
        add_cyl(f'CITIC_AntennaTip_{x}',29+x,3943,390,0.45,2.0,RED_LIGHT)
    # side wings / lower mass
    add_prism('CITIC_Wing_W',-34,3943,0,30,60,120,chamfer=4,mat=CITY_CONCRETE[0])
    add_prism('CITIC_Wing_E',92,3943,0,30,60,120,chamfer=4,mat=CITY_CONCRETE[1])

hero_tower_west(); hero_tower_east(); hero_citic()

# secondary named towers (heights 260-310m) approximated in CBD
# Pearl River Tower, Leatop, R&F, Guangzhou Bank
def secondary_tower(name,x,y,h,sx,sy,mat):
    add_prism(name+'_Main',x,y,0.1,sx,sy,h*.78,taper=.93,chamfer=4,mat=mat,bevel=.4)
    add_prism(name+'_Crown',x,y,h*.78,sx*.82,sy*.82,h*.22,taper=.55,chamfer=3,mat=mat,bevel=.2)
    add_roof(name+'_Roof',x,y,h,sx*.5,sy*.5,.6,WHITE_FRAME)
secondary_tower('PearlRiverTower',-350,1500,309,42,38,HERO_GLASS)
secondary_tower('LeatopPlaza',500,1450,303,40,36,HERO_GLASS_DARK)
secondary_tower('RF_Center',-600,1300,268,44,40,CITY_GLASS[2])
secondary_tower('GuangzhouBank',650,1750,267,38,42,CITY_GLASS[1])
secondary_tower('CBD_Tower_1',-30,1750,230,36,34,CITY_GLASS[3])
secondary_tower('CBD_Tower_2',260,1950,210,42,38,CITY_CONCRETE[2])


# distant low-rise skyline to soften horizon
for x in range(-3000,3001,120):
    for y in range(4400,6200,160):
        if random.random()<0.35: continue
        h=random.uniform(12,55)
        add_prism(f'Far_{x}_{y}',x,y,0.1,random.uniform(35,70),random.uniform(35,70),h,chamfer=1.0,mat=random.choice(CITY_CONCRETE))

# ---------- bridges ----------
def bridge_at(x,name,arch_h=86,deck_w=24):
    ys=river_south(x)-30; yn=river_north(x)+30
    add_box(name+'_Deck',x,(ys+yn)/2,4.5,deck_w,yn-ys,.9,CONCRETE)
    # approach ramps
    add_box(name+'_RampS',x,ys-60,2.2,deck_w,120,.6,CONCRETE)
    add_box(name+'_RampN',x,yn+60,2.2,deck_w,120,.6,CONCRETE)
    # arch curve in y-z plane
    pts=[]
    for i in range(31):
        t=i/30; y=ys+(yn-ys)*t; z=4.5+arch_h*math.sin(math.pi*t)**0.85
        pts.append((x,y,z))
    add_curve(name+'_Arch',pts,bevel=1.4,mat=WHITE_FRAME,resolution=3)
    # arch second rail (slightly x offset)
    add_curve(name+'_Arch2',[(p[0]+3,p[1],p[2]) for p in pts],bevel=0.8,mat=STEEL,resolution=2)
    # cables
    for i in range(1,10):
        t=i/10; y=ys+(yn-ys)*t; z=4.5+arch_h*math.sin(math.pi*t)**0.85
        add_curve(f'{name}_Cable_{i}',[(x,y,z),(x,y,4.9)],bevel=0.09,mat=STEEL,resolution=1)
    # deck lights
    bp=[(x,ys+(yn-ys)*i/40,5.1) for i in range(41)]
    add_emissive_beads(name+'_Lamp',bp,0.22,WARM)
bridge_at(820,'Liede_Bridge',96,26)
bridge_at(-140,'Haixin_Bridge',64,14)


# ---------- sky dome (explicit gradient, avoids flat world) ----------
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=20000, location=(0,0,0))
sky=bpy.context.object; sky.name='Sky_Dome'
sky.visible_shadow=False
sky.visible_diffuse=False; sky.visible_glossy=False; sky.visible_transmission=False
sm=bpy.data.materials.new('Sky_Dome_Mat'); sm.use_nodes=True
sn=sm.node_tree.nodes; sl=sm.node_tree.links; sn.clear()
sout=sn.new('ShaderNodeOutputMaterial'); sout.location=(400,0)
em=sn.new('ShaderNodeEmission'); em.location=(220,0); em.inputs['Strength'].default_value=0.55
tc=sn.new('ShaderNodeTexCoord'); tc.location=(-500,0)
sep=sn.new('ShaderNodeSeparateXYZ'); sep.location=(-300,0)
cr=sn.new('ShaderNodeValToRGB'); cr.location=(-100,0); cr.color_ramp.interpolation='EASE'
cr.color_ramp.elements[0].position=0.44; cr.color_ramp.elements[0].color=(0.20,0.10,0.06,1)
cr.color_ramp.elements[1].position=0.495; cr.color_ramp.elements[1].color=(0.80,0.33,0.12,1)
e2=cr.color_ramp.elements.new(0.53); e2.color=(0.95,0.55,0.28,1)
e3=cr.color_ramp.elements.new(0.57); e3.color=(0.30,0.32,0.38,1)
e4=cr.color_ramp.elements.new(0.64); e4.color=(0.06,0.12,0.24,1)
e5=cr.color_ramp.elements.new(0.80); e5.color=(0.008,0.02,0.05,1)
sl.new(tc.outputs['Generated'],sep.inputs['Vector'])
sl.new(sep.outputs['Z'],cr.inputs['Fac'])
sl.new(cr.outputs['Color'],em.inputs['Color']); sl.new(em.outputs['Emission'],sout.inputs['Surface'])
sky.data.materials.append(sm)

# ---------- lighting / sky ----------
world=bpy.data.worlds.new('Dusk_World'); scene.world=world; world.use_nodes=True
wn=world.node_tree.nodes; wl=world.node_tree.links; wn.clear()
wout=wn.new('ShaderNodeOutputWorld'); wout.location=(500,0)
tc=wn.new('ShaderNodeTexCoord'); tc.location=(-500,0)
sep=wn.new('ShaderNodeSeparateXYZ'); sep.location=(-300,0)
mr=wn.new('ShaderNodeMapRange'); mr.location=(-160,0)
mr.inputs['From Min'].default_value=-1.0; mr.inputs['From Max'].default_value=1.0
cr=wn.new('ShaderNodeValToRGB'); cr.location=(0,0)
cr.color_ramp.interpolation='EASE'
cr.color_ramp.elements[0].position=0.30; cr.color_ramp.elements[0].color=(0.55,0.23,0.10,1)
cr.color_ramp.elements[1].position=0.47; cr.color_ramp.elements[1].color=(0.95,0.44,0.18,1)
e2=cr.color_ramp.elements.new(0.58); e2.color=(0.12,0.20,0.34,1)
e3=cr.color_ramp.elements.new(0.78); e3.color=(0.015,0.03,0.07,1)
bg=wn.new('ShaderNodeBackground'); bg.location=(250,0); bg.inputs['Strength'].default_value=0.10
wl.new(tc.outputs['Normal'],sep.inputs['Vector'])
wl.new(sep.outputs['Z'],mr.inputs['Value'])
wl.new(mr.outputs['Result'],cr.inputs['Fac'])
wl.new(cr.outputs['Color'],bg.inputs['Color']); wl.new(bg.outputs['Background'],wout.inputs['Surface'])

sun_data=bpy.data.lights.new('Sun_Dusk','SUN'); sun_data.energy=1.15; sun_data.angle=math.radians(1.2); sun_data.color=(1.0,0.55,0.30)
sun=bpy.data.objects.new('Sun_Dusk',sun_data); scene.collection.objects.link(sun); sun.rotation_euler=(math.radians(84),0,math.radians(-45))

# large fill over river/CBD
fill_data=bpy.data.lights.new('City_Fill','AREA'); fill_data.energy=22000; fill_data.shape='DISK'; fill_data.size=1800; fill_data.color=(0.55,0.72,1.0)
fill=bpy.data.objects.new('City_Fill',fill_data); scene.collection.objects.link(fill); fill.location=(0,-1800,900)
fill.rotation_euler=(math.radians(55),0,math.radians(0))
# tower warm fill
tower_fill_data=bpy.data.lights.new('Tower_Fill','AREA'); tower_fill_data.energy=2500; tower_fill_data.shape='DISK'; tower_fill_data.size=300; tower_fill_data.color=(1.0,0.55,0.28)
tf=bpy.data.objects.new('Tower_Fill',tower_fill_data); scene.collection.objects.link(tf); tf.location=(0,-450,280)
tf.rotation_euler=(math.radians(70),0,0)

# street lamps actual point lights only near tower plaza / bridge, 6
for i,(x,y) in enumerate([(-40,120),(-40,-100),(40,120),(40,-100),(1080,300),(1080,600)]):
    ld=bpy.data.lights.new(f'Practical_{i}','POINT'); ld.energy=2200; ld.color=(1.0,0.55,0.28); ld.shadow_soft_size=1.2
    lo=bpy.data.objects.new(f'Practical_{i}',ld); scene.collection.objects.link(lo); lo.location=(x,y,6)

# ---------- cameras ----------
def add_cam(name,loc,target,lens=55,sensor=36):
    c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_width=sensor; c.sensor_fit='HORIZONTAL'; c.clip_start=.5; c.clip_end=50000
    o=bpy.data.objects.new(name,c); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
hero=add_cam('Camera_Skyline',(1400,-1800,390),(0,850,230),52)
river=add_cam('Camera_Riverfront',(480,-520,70),(0,700,220),38)
scene.camera=hero

# ---------- render settings ----------
scene.render.resolution_x=3200; scene.render.resolution_y=2000; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGB'; scene.render.image_settings.color_depth='8'
scene.cycles.samples=48; scene.cycles.use_adaptive_sampling=True; scene.cycles.adaptive_threshold=0.01
scene.cycles.use_denoising=True; scene.cycles.max_bounces=5; scene.cycles.diffuse_bounces=3; scene.cycles.glossy_bounces=3; scene.cycles.transmission_bounces=4
scene.render.use_persistent_data=True
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=0.30
scene.render.filepath=os.path.join(OUT,'renders','广州塔_珠江CBD_主图_3200x2000.png')
scene.render.film_transparent=False

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'广州塔_珠江与CBD_场景.blend'))
print('SCENE_SAVED',building_count)
