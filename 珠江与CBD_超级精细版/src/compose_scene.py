"""compose_scene.py — 把逐栋模型、珠江、新桥、有轨电车站合成一个新场景。

原则：
- 不保留任何 Bldg_/Far_ 程序化体量块；
- 每栋楼来自独立 .blend，独立 collection 与 Root；
- 桥梁/车站独立 .blend，按真实位置摆放；
- 场景只保留地形、江面、广场、道路、绿化与这 34 栋建筑。
"""
import bpy
import math
import os
import sys
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT
BASE = os.path.join(ROOT, 'out', 'base_with_tower.blend')
MODELS = os.path.join(ROOT, 'out', 'models')

bpy.ops.wm.open_mainfile(filepath=BASE)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

# ---------- 1. remove procedural city + old secondary towers + old bridges
for c in list(bpy.data.collections):
    if c.name.startswith(('05a_', '05b_', '05c_', '05d_')):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)

for o in list(bpy.data.objects):
    n = o.name
    if n.startswith(('Bldg_', 'Far_', 'RoadLight_', 'City_Window_Dots', 'Haixin_Bridge', 'Liede_Bridge')) or n == 'Jinsui_Road':
        bpy.data.objects.remove(o, do_unlink=True)

# clear old lights and cameras; new dusk rig is authored below
for o in list(bpy.data.objects):
    if o.type in {'LIGHT', 'CAMERA'}:
        bpy.data.objects.remove(o, do_unlink=True)

# ---------- 2. append every individually-built building
def append_collection(path, coll_name, loc, root_name=None, z=None):
    if not os.path.exists(path):
        print('MISSING', path)
        return None
    with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
        data_to.collections = [c for c in data_from.collections if c == coll_name]
    if not data_to.collections:
        # fallback: choose first collection that is not a nested utility collection
        print('NO_COLL', coll_name, path)
        return None
    c = data_to.collections[0]
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    root = None
    for o in c.objects:
        if o.type == 'EMPTY' and o.parent is None:
            root = o
            break
    if root is None and root_name:
        root = bpy.data.objects.get(root_name)
    if root is not None:
        root.location = (loc[0], loc[1], 0.0 if z is None else z)
    return c

# core towers already in base; do not duplicate
CORE = {'00', '01', '02', '03'}
# new towers / civic
manifest = [
    # id, file, loc, collection name
    ('05a', '05a_珠江城大厦_310m.blend', (-350, 1500)),
    ('05b', '05b_利通广场_303m.blend', (500, 1450)),
    ('05c', '05c_富力中心_243m.blend', (-600, 1300)),
    ('05d', '05d_广州银行大厦_268m.blend', (650, 1750)),
    ('06', '06_广晟国际大厦_360m.blend', (-650, 2360)),
    ('07', '07_越秀金融大厦_309m.blend', (-300, 1900)),
    ('08', '08_广发证券大厦_308m.blend', (300, 2200)),
    ('09', '09_富力盈凯广场_296m.blend', (-500, 1600)),
    ('10', '10_粤海金融中心_284m.blend', (450, 2000)),
    ('11', '11_高德置地冬广场_283m.blend', (-200, 2600)),
    ('12', '12_天盈广场东塔_270m.blend', (800, 2100)),
    ('13', '13_凯华国际中心_253m.blend', (-800, 2700)),
    ('14', '14_合景国际金融广场_200m.blend', (-250, 2050)),
    ('15', '15_侨鑫国际金融中心_200m.blend', (250, 2400)),
    ('16', '16_富力丽思卡尔顿_180m.blend', (-700, 2100)),
    ('17', '17_海航威斯汀_175m.blend', (400, 2800)),
    ('18', '18_广州W酒店_170m.blend', (650, 2500)),
    ('19', '19_合景科盛广场_168m.blend', (-550, 2800)),
    ('20', '20_保利国际广场_160m.blend', (900, 3000)),
    ('21', '21_大都会广场_182m.blend', (-800, 3000)),
    ('22', '22_中石化大厦_180m.blend', (-950, 2200)),
    ('23', '23_广州图书馆_100m.blend', (300, 1850)),
    ('24', '24_广东省博物馆_48m.blend', (500, 2000)),
    ('25', '25_广州大剧院_40m.blend', (-350, 1950)),
    ('26', '26_广州市第二少年宫_46m.blend', (-500, 2250)),
    ('27', '27_天河体育中心_60m.blend', (0, 3500)),
    ('28', '28_海心沙看台_40m.blend', (0, 500)),
    ('29', '29_天汇广场西塔_180m.blend', (850, 1700)),
    ('30', '30_高德置地春广场_160m.blend', (-350, 2400)),
    ('31', '31_珠江投资大厦_150m.blend', (-900, 1500)),
]
for bid, fn, loc in manifest:
    append_collection(os.path.join(MODELS, fn), bid, loc, root_name=bid + '_Root')

# ---------- 3. river bridges and tram station
append_collection(os.path.join(MODELS, '04a_海心桥_488m.blend'), 'Haixin_Bridge',
                  (-140, 399), root_name='Haixin_Bridge_Root')
append_collection(os.path.join(MODELS, '04b_猎德大桥_480m.blend'), 'Liede_Bridge',
                  (820, 466), root_name='Liede_Bridge_Root')
append_collection(os.path.join(MODELS, '04c_广州塔有轨电车站.blend'), 'Canton_Tram_Station',
                  (0, 150), root_name='Canton_Tram_Root')

# ---------- 3b. context fabric buildings (190 individually built .blend)
fabric = json.load(open(os.path.join(ROOT, 'src', 'fabric.json')))
for cfg in fabric:
    append_collection(os.path.join(MODELS, 'fabric', cfg['file']), cfg['id'], cfg['loc'])
print('FABRIC_APPENDED', len(fabric))

# ---------- 3c. additional real bridges: Guangzhou Bridge / Haiyin Bridge
append_collection(os.path.join(MODELS, '04d_广州大桥.blend'), 'Bridge_04d', (0, 0))
append_collection(os.path.join(MODELS, '04e_海印大桥.blend'), 'Bridge_04e', (0, 0))

# ---------- 3d. 268 individually-built trees / shrubs / lawns
with bpy.data.libraries.load(os.path.join(MODELS, 'City_Vegetation.blend'), link=False) as (data_from, data_to):
    data_to.collections = [c for c in data_from.collections if c == 'City_Vegetation']
if data_to.collections:
    c = data_to.collections[0]
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    print('VEGETATION_APPENDED', len(c.objects))

# ---------- 4. roads, axis boulevard, trees, lamps
# material helper
def mat(name, color, rough=0.6, metal=0.0, emis=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = 4.0
    return m

asphalt = mat('New_Asphalt', (0.035, 0.038, 0.044), 0.72)
sidewalk = mat('New_Sidewalk', (0.30, 0.28, 0.25), 0.62)
grass = mat('New_Grass', (0.03, 0.075, 0.045), 0.82)
tree_trunk = mat('New_Tree_Trunk', (0.09, 0.045, 0.02), 0.8)
tree_leaf = mat('New_Tree_Leaf', (0.02, 0.06, 0.035), 0.78)
lamp_warm = mat('New_Lamp_Warm', (0.9, 0.58, 0.28), 0.4, emis=(1.0, 0.55, 0.18))

def add_box(name, x, y, z, sx, sy, sz, material):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.dimensions = (sx, sy, sz)
    o.location = (x, y, z + sz / 2)
    o.data.materials.append(material)
    return o

def add_tree(x, y, h=12):
    # trunk
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.28, depth=h * 0.55,
                                        location=(x, y, h * 0.28))
    t = bpy.context.object
    t.name = 'New_Tree_Trunk'
    t.data.materials.append(tree_trunk)
    # canopy, 2 flattened ico spheres
    for k, (dz, scale) in enumerate([(h * 0.55, 1.0), (h * 0.72, 0.7)]):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=h * 0.25 * scale,
                                              location=(x, y, dz))
        c = bpy.context.object
        c.name = 'New_Tree_Canopy'
        c.scale.z = 0.85
        c.data.materials.append(tree_leaf)

# riverfront promenade / tram grass already in station model; independent roads appended below
add_box('New_Riverfront_Promenade', 0, 170, 0.05, 1500, 16, 0.12, sidewalk)

# 18 independent, individually-built street models.
# Every road is its own collection + root; placement uses its own loc / rot.
roads_path = os.path.join(ROOT, 'src', 'roads.json')
road_cfg = json.load(open(roads_path))
road_dir = os.path.join(MODELS, 'roads')

def append_road(cfg):
    path = os.path.join(road_dir, cfg['file'])
    if not os.path.exists(path):
        print('MISSING_ROAD', path)
        return
    with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
        data_to.collections = [c for c in data_from.collections if c == cfg['id']]
    if not data_to.collections:
        print('NO_ROAD_COLL', cfg['id'], path)
        return
    c = data_to.collections[0]
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    root = None
    for o in c.objects:
        if o.type == 'EMPTY' and o.parent is None:
            root = o
            break
    if root is None:
        root = bpy.data.objects.get(cfg['id'] + '_Root')
    if root is not None:
        root.location = (cfg['loc'][0], cfg['loc'][1], 0.0)
        root.rotation_euler = (0, 0, math.radians(cfg['rot']))
        root.name = cfg['id'] + '_' + cfg['name'] + '_Root'
    print('ROAD_APPENDED', cfg['id'], cfg['name'], cfg['loc'], cfg['rot'])

for cfg in road_cfg:
    append_road(cfg)

# Final-scene optimization: each road is still authored as its own independent collection,
# but merge its street furniture into one mesh for rendering memory. Source .blend stays intact.
def join_road_meshes(coll):
    meshes = [o for o in coll.objects if o.type == 'MESH']
    if len(meshes) <= 1:
        return
    for o in bpy.data.objects:
        o.select_set(False)
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    try:
        bpy.ops.object.join()
        meshes[0].name = coll.name + '_StreetMesh'
    except Exception as e:
        print('JOIN_FAIL', coll.name, e)
    for o in bpy.data.objects:
        o.select_set(False)

for cfg in road_cfg:
    c = bpy.data.collections.get(cfg['id'])
    if c:
        join_road_meshes(c)
        print('ROAD_JOINED', cfg['id'], len(c.objects))

# ---------- 5. remove leftover empty building collections / purge
for c in list(bpy.data.collections):
    if c.name.startswith(('Bldg_', 'Far_', '05a_', '05b_', '05c_', '05d_')):
        bpy.data.collections.remove(c)

# ---------- 6. dusk lighting
world = bpy.data.worlds.new('Guangzhou_Dusk_World')
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
outn = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(6.5)
sky.sun_rotation = math.radians(115)
sky.air_density = 1.4
sky.dust_density = 2.2
bg.inputs['Color'].default_value = (1, 1, 1, 1)
bg.inputs['Strength'].default_value = 0.40
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], outn.inputs['Surface'])

def add_area(name, loc, target, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.color = color
    d.shape = 'DISK'
    d.size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

from mathutils import Vector
# broad warm key from the south-west, matching sunset
add_area('Dusk_Key', (-1600, -2300, 1000), (0, 900, 220), 2600000, (1.0, 0.70, 0.44), 950)
add_area('Dusk_Fill', (1700, -900, 700), (0, 1200, 220), 1200000, (0.45, 0.62, 1.0), 1100)
add_area('Dusk_Rim', (400, 2600, 800), (0, 1200, 300), 1500000, (1.0, 0.42, 0.28), 600)

sun = bpy.data.lights.new('Dusk_Sun', 'SUN')
sun.energy = 3.0
sun.color = (1.0, 0.64, 0.42)
sun.angle = math.radians(3.5)
so = bpy.data.objects.new('Dusk_Sun', sun)
scene.collection.objects.link(so)
so.rotation_euler = (math.radians(78), math.radians(2), math.radians(115))

# water: dark teal reflective
land_mat = bpy.data.materials.get('Land_Base_Mat')
if land_mat and land_mat.use_nodes:
    lb = land_mat.node_tree.nodes.get('Principled BSDF')
    if lb:
        lb.inputs['Base Color'].default_value = (0.040, 0.048, 0.038, 1)
        lb.inputs['Roughness'].default_value = 0.82

water = bpy.data.materials.get('Pearl_River_Water') or bpy.data.materials.get('Pearl_Water')
if water and water.use_nodes:
    b = water.node_tree.nodes.get('Principled BSDF')
    if b:
        b.inputs['Base Color'].default_value = (0.008, 0.025, 0.032, 1)
        b.inputs['Roughness'].default_value = 0.075
        b.inputs['Metallic'].default_value = 0.15

# ---------- 7. distant low hills (not buildings)
hillmat = mat('Far_Hills_Material', (0.035, 0.048, 0.055), 0.9)
for i, (y, sx, sy, sz) in enumerate([(4600, 2600, 500, 260), (5200, 3200, 600, 200)]):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1,
                                          location=(0, y, -30))
    h = bpy.context.object
    h.name = f'Far_Hills_{i}'
    h.scale = (sx, sy, sz)
    h.data.materials.append(hillmat)

# ---------- 8. cameras
def camera(name, loc, target, lens=50):
    d = bpy.data.cameras.new(name)
    c = bpy.data.objects.new(name, d)
    scene.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.lens = lens
    d.clip_start = 0.1
    d.clip_end = 20000
    return c

camera('Camera_Hero', (1180, -1740, 430), (-40, 1020, 280), 50)
camera('Camera_CBD_Axis', (-250, -600, 145), (0, 1700, 280), 45)
camera('Camera_Haixin', (330, -520, 95), (-120, 360, 70), 35)
camera('Camera_Tram', (560, -170, 52), (180, 300, 45), 35)
camera('Camera_Liede', (1380, -450, 190), (820, 500, 100), 42)
camera('Camera_Aerial', (1400, -1500, 820), (0, 1200, 200), 42)
scene.camera = bpy.data.objects['Camera_Hero']

# render settings
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_x = 3200
scene.render.resolution_y = 2000
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = -0.25

# validation: no procedural blocks remain
bad = [o.name for o in bpy.data.objects if o.name.startswith('Bldg_') or (o.name.startswith('Far_') and not o.name.startswith('Far_Hills'))]
print('PROCEDURAL_BLOCKS', len(bad), bad[:5])
print('OBJECTS', len(bpy.data.objects), 'MESHES', sum(1 for o in bpy.data.objects if o.type == 'MESH'))
print('COLLECTIONS', len(bpy.data.collections))
print('BUILDINGS_IN_SCENE', len([o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.endswith('_Root')]))

path = os.path.join(ROOT, 'out', '广州塔_珠江_CBD_超级精细版_逐栋与街道.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
print('COMPOSED', path)
