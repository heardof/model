import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ersha_lib as E
from detail_lib import reset_scene, new_collection, add_root, material
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD-超级精细版/out/models'

reset_scene()
sc = bpy.context.scene

E.terrain(); E.roads(); E.star_hall(); E.art_museum(); E.sports_park(); E.villas(); E.apartments(); E.trees(); E.tennis_pier(); E.island_park(); E.bridges()

# ---- backdrop skyline: Canton Tower + IFC + CTF + CITIC
def append_model(fn, coll_name, loc):
    path = os.path.join(SRC, fn)
    if not os.path.exists(path):
        print('MISSING', path); return
    with bpy.data.libraries.load(path, link=False) as (df, dt):
        dt.collections = [c for c in df.collections if c == coll_name]
    if not dt.collections:
        print('NO_COLL', coll_name, path); return
    c = dt.collections[0]
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    root = None
    for o in c.objects:
        if o.type == 'EMPTY' and o.parent is None:
            root = o; break
    if root:
        root.location = (loc[0], loc[1], 0)

append_model('00_广州塔_600m.blend', 'CantonTower', (0, -520))
append_model('01_西塔_IFC_440m.blend', 'IFC_West_Tower', (-92.4, 1255.5))
append_model('02_东塔_CTF_530m.blend', 'CTF_East_Tower', (180, 1150))
append_model('03_中信广场_390m.blend', 'CITIC_Plaza', (120, 2900))

# ---- consolidate heavy collections
def join_coll(name):
    c = bpy.data.collections.get(name)
    if not c: return
    meshes = [o for o in c.objects if o.type == 'MESH']
    if len(meshes) <= 1: return
    for o in bpy.data.objects: o.select_set(False)
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    try:
        bpy.ops.object.join()
        meshes[0].name = name + '_Merged'
    except Exception as e:
        print('JOIN_FAIL', name, e)
    for o in bpy.data.objects: o.select_set(False)

for cname in ('ER_Trees', 'ER_Villas', 'ER_Roads', 'ER_Terrain', 'ER_Apartments'):
    join_coll(cname)

# ---- world / lighting
world = bpy.data.worlds.new('ER_World'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.35
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.15
mr.inputs['From Max'].default_value = 1.0
ramp = nt.nodes.new('ShaderNodeValToRGB')
els = ramp.color_ramp.elements
els[0].position = 0.0;  els[0].color = (0.42, 0.24, 0.13, 1)
els[1].position = 0.10; els[1].color = (0.34, 0.21, 0.14, 1)
e2 = ramp.color_ramp.elements.new(0.22); e2.color = (0.16, 0.14, 0.16, 1)
e3 = ramp.color_ramp.elements.new(0.50); e3.color = (0.045, 0.075, 0.155, 1)
e4 = ramp.color_ramp.elements.new(1.0);  e4.color = (0.012, 0.025, 0.070, 1)
nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

def area(name, loc, target, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    try: o.visible_glossy = False
    except Exception: pass
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

area('ER_Key', (-2900, -900, 900), (-1200, 500, 0), 3000000, (1.0, 0.76, 0.52), 1100)
area('ER_Fill', (-200, -900, 600), (-1200, 480, 0), 1800000, (0.40, 0.58, 1.0), 1300)
area('ER_Rim', (-1500, 1500, 600), (-1200, 480, 60), 1200000, (1.0, 0.48, 0.30), 700)
area('ER_CityFill', (-500, -2400, 1000), (100, 900, 250), 12000000, (0.60, 0.68, 0.90), 2600)
sun = bpy.data.lights.new('ER_Sun', 'SUN'); sun.energy = 4.2; sun.color = (1.0, 0.70, 0.46); sun.angle = math.radians(3)
so = bpy.data.objects.new('ER_Sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(64), math.radians(4), math.radians(-42))

# ---- cameras
def cam(name, loc, target, lens):
    d = bpy.data.cameras.new(name); c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.lens = lens; d.clip_start = 0.1; d.clip_end = 20000
    return c

cam('ER_Hero', (-2350, 170, 470), (-1230, 585, 55), 26)
cam('ER_HeroTower', (520, -1300, 300), (-1200, 520, 80), 32)
cam('ER_Sport', (-520, 230, 170), (-790, 650, 8), 30)
cam('ER_Park', (-300, 400, 90), (-520, 690, 8), 35)
cam('ER_Xinghai', (-1470, 420, 44), (-1755, 615, 24), 40)
cam('ER_Museum', (-860, 400, 62), (-1160, 625, 16), 40)
cam('ER_Promenade', (-1620, 330, 3), (-1320, 700, 26), 24)
sc.camera = bpy.data.objects['ER_Hero']

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.render.resolution_x = 2400; sc.render.resolution_y = 1500
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.35

print('OBJECTS', len(bpy.data.objects), 'MESHES', sum(1 for o in bpy.data.objects if o.type == 'MESH'))
path = os.path.join(ROOT, 'out', '二沙岛_精细版.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
print('SAVED', path)
