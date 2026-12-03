"""06 — Compose the individually modelled towers, the Pearl River and the
existing Canton Tower into one real-coordinate scene, with dusk lighting and cameras.
"""
import bpy, os, sys, math
from mathutils import Vector

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
MODELS = os.path.join(OUT, 'out/models')

# ------------------------------------------------------------------ open base scene
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'out/广州塔_珠江与CBD_场景.blend'))
sc = bpy.context.scene

# ------------------------------------------------------------------ remove old procedural massing / water / bridges / lights / cameras
KILL_PREFIXES = (
    'IFC_', 'CTF_', 'CITIC_', 'PearlRiverTower_', 'LeatopPlaza_', 'RF_', 'GuangzhouBank_',
    'CBD_', 'Liede_', 'Haixin_', 'Pearl_', 'Bank_', 'Promenade_', 'RiverLamp_', 'Haixinsha_',
    'Tree', 'Camera_', 'Sun_', 'City_Fill', 'Tower_Fill', 'Practical_', 'Sky_Dome',
)
old_city = []
for o in list(sc.objects):
    if o.name.startswith(KILL_PREFIXES):
        # keep the CantonTower collection objects (they use Chinese names, no collision)
        bpy.data.objects.remove(o, do_unlink=True)

# Remove old collections that may still hold objects (except CantonTower)
for c in list(bpy.data.collections):
    if c.name == 'CantonTower':
        continue
    if len(c.objects) == 0 and c.name not in ('Scene Collection',):
        bpy.data.collections.remove(c)

# ------------------------------------------------------------------ append detail models
def append_collection(blend_path, coll_name):
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        if coll_name not in data_from.collections:
            # find the first non-empty collection
            names = list(data_from.collections)
            if not names:
                raise RuntimeError('no collections in ' + blend_path)
            coll_name = names[0]
        data_to.collections = [coll_name]
    coll = data_to.collections[0]
    sc.collection.children.link(coll)
    return coll

def place_root(root_name, loc):
    e = bpy.data.objects.get(root_name)
    if e is None:
        print('WARN root not found', root_name)
        return
    e.location = loc
    e.hide_render = False
    e.hide_viewport = False

# towers: real coordinate offsets from the Canton Tower site origin
ifc = append_collection(os.path.join(MODELS, '01_西塔_IFC_440m.blend'), 'IFC_West_Tower')
place_root('IFC_West_Root', (-92.4, 1255.5, 0.0))
ctf = append_collection(os.path.join(MODELS, '02_东塔_CTF_530m.blend'), 'CTF_East_Tower')
place_root('CTF_East_Root', (167.0, 1248.2, 0.0))
citic = append_collection(os.path.join(MODELS, '03_中信广场_390m.blend'), 'CITIC_Plaza')
place_root('CITIC_Root', (29.3, 3943.0, 0.0))

sec = [
    ('05a_珠江城大厦_309m.blend', '05a_珠江城大厦_309m', '05a_珠江城大厦_309m_Root', (-350.0, 1500.0, 0.0)),
    ('05b_利通广场_303m.blend', '05b_利通广场_303m', '05b_利通广场_303m_Root', (500.0, 1450.0, 0.0)),
    ('05c_富力中心_268m.blend', '05c_富力中心_268m', '05c_富力中心_268m_Root', (-600.0, 1300.0, 0.0)),
    ('05d_广州银行大厦_267m.blend', '05d_广州银行大厦_267m', '05d_广州银行大厦_267m_Root', (650.0, 1750.0, 0.0)),
]
for fname, cname, root_name, loc in sec:
    append_collection(os.path.join(MODELS, fname), cname)
    place_root(root_name, loc)

river = append_collection(os.path.join(MODELS, '04_珠江岸线与桥梁.blend'), 'Pearl_River_Embankment')
place_root('Pearl_River_Root', (0.0, 0.0, 0.0))

# ------------------------------------------------------------------ background city: darker, quieter
for m in bpy.data.materials:
    if m.name.startswith('City_Glass_') or m.name.startswith('City_Concrete_'):
        if not m.use_nodes:
            continue
        bsdf = m.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            # Emission Strength is driven by a Math node in the procedural facade;
            # change that node (setting the socket default does nothing while linked).
            es = bsdf.inputs.get('Emission Strength')
            if es is not None and es.is_linked:
                src = es.links[0].from_node
                if src.type == 'MATH' and len(src.inputs) > 1:
                    src.inputs[1].default_value = 0.035
            if 'Roughness' in bsdf.inputs:
                bsdf.inputs['Roughness'].default_value = 0.58

# ------------------------------------------------------------------ lighting: dusk
# remove any old sun/fill left (prefix kill handled most, ensure no Sky_Dome)
for o in list(sc.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o, do_unlink=True)

sun_d = bpy.data.lights.new('Sunset_Key', 'SUN')
sun_d.energy = 0.55
sun_d.color = (1.0, 0.56, 0.30)
sun_d.angle = math.radians(1.6)
sun = bpy.data.objects.new('Sunset_Key', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(82), 0, math.radians(-48))

fill_d = bpy.data.lights.new('CBD_Sky_Fill', 'AREA')
fill_d.energy = 9000
fill_d.shape = 'DISK'
fill_d.size = 2200
fill_d.color = (0.52, 0.68, 0.95)
fill = bpy.data.objects.new('CBD_Sky_Fill', fill_d)
sc.collection.objects.link(fill)
fill.location = (-300, -1300, 700)
fill.rotation_euler = (math.radians(58), 0, math.radians(-12))

tower_fill_d = bpy.data.lights.new('Tower_Warm_Fill', 'AREA')
tower_fill_d.energy = 8000
tower_fill_d.shape = 'DISK'
tower_fill_d.size = 380
tower_fill_d.color = (1.0, 0.52, 0.24)
tower_fill = bpy.data.objects.new('Tower_Warm_Fill', tower_fill_d)
sc.collection.objects.link(tower_fill)
tower_fill.location = (0, -420, 260)
tower_fill.rotation_euler = (math.radians(72), 0, 0)

# plaza practicals
for i, (x, y) in enumerate([(-40, 120), (-40, -100), (40, 120), (40, -100), (760, 300), (760, 600)]):
    ld = bpy.data.lights.new(f'Plaza_{i}', 'POINT')
    ld.energy = 2600
    ld.color = (1.0, 0.52, 0.24)
    ld.shadow_soft_size = 1.5
    lo = bpy.data.objects.new(f'Plaza_{i}', ld)
    sc.collection.objects.link(lo)
    lo.location = (x, y, 7)

# ------------------------------------------------------------------ sky dome (explicit twilight gradient)
old_sky = bpy.data.objects.get('Sky_Dome')
if old_sky:
    bpy.data.objects.remove(old_sky, do_unlink=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=24000, location=(0, 0, 0))
sky = bpy.context.object
sky.name = 'Sky_Dome'
sky.visible_shadow = False
sky.visible_diffuse = False
sky.visible_glossy = False
sky.visible_transmission = False
sm = bpy.data.materials.get('Sky_Dome_Mat_Final')
if sm is None:
    sm = bpy.data.materials.new('Sky_Dome_Mat_Final'); sm.use_nodes = True
sn = sm.node_tree.nodes; sl = sm.node_tree.links; sn.clear()
sout = sn.new('ShaderNodeOutputMaterial'); sout.location = (420, 0)
em = sn.new('ShaderNodeEmission'); em.location = (240, 0); em.inputs['Strength'].default_value = 0.62
tc = sn.new('ShaderNodeTexCoord'); tc.location = (-560, 0)
sep = sn.new('ShaderNodeSeparateXYZ'); sep.location = (-360, 0)
cr = sn.new('ShaderNodeValToRGB'); cr.location = (-120, 0); cr.color_ramp.interpolation = 'EASE'
cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.14, 0.075, 0.055, 1)
cr.color_ramp.elements[1].position = 0.485; cr.color_ramp.elements[1].color = (0.66, 0.26, 0.10, 1)
e2 = cr.color_ramp.elements.new(0.52); e2.color = (0.93, 0.45, 0.20, 1)
e3 = cr.color_ramp.elements.new(0.565); e3.color = (0.34, 0.30, 0.32, 1)
e4 = cr.color_ramp.elements.new(0.64); e4.color = (0.06, 0.10, 0.18, 1)
e5 = cr.color_ramp.elements.new(0.82); e5.color = (0.010, 0.020, 0.045, 1)
sl.new(tc.outputs['Generated'], sep.inputs['Vector'])
sl.new(sep.outputs['Z'], cr.inputs['Fac'])
sl.new(cr.outputs['Color'], em.inputs['Color'])
# camera-ray-only sky: never contributes illumination to the city
lp = sn.new('ShaderNodeLightPath'); lp.location = (240, 230)
tr = sn.new('ShaderNodeBsdfTransparent'); tr.location = (240, -230)
mix = sn.new('ShaderNodeMixShader'); mix.location = (400, 0)
sl.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
sl.new(tr.outputs['BSDF'], mix.inputs[1])
sl.new(em.outputs['Emission'], mix.inputs[2])
sl.new(mix.outputs['Shader'], sout.inputs['Surface'])
sky.data.materials.append(sm)

# ------------------------------------------------------------------ world / color
if sc.world is None:
    sc.world = bpy.data.worlds.new('Final_World')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get('Background')
if bg:
    bg.inputs['Color'].default_value = (0.008, 0.016, 0.030, 1)
    bg.inputs['Strength'].default_value = 0.15

# ------------------------------------------------------------------ cameras
def add_cam(name, loc, target, lens=50):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.sensor_fit = 'HORIZONTAL'
    cd.clip_start = 0.5
    cd.clip_end = 60000
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

# low, wide riverfront skyline: tower left, IFC/CTF centre, CITIC background right
hero = add_cam('Camera_Skyline_Final', (1420, -1840, 410), (10, 920, 255), lens=50)
# second angle: from the water, lower and closer
low = add_cam('Camera_Riverfront_Final', (620, -760, 105), (0, 850, 260), lens=38)
# central CBD axis with towers
cbd = add_cam('Camera_CBD_Axis', (-260, -500, 140), (0, 1350, 280), lens=45)
sc.camera = hero

# ------------------------------------------------------------------ render settings
sc.render.resolution_x = 3200
sc.render.resolution_y = 2000
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.color_depth = '8'
sc.cycles.samples = 48
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.01
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 4
sc.cycles.transmission_bounces = 4
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.12
sc.render.film_transparent = False
sc.render.filepath = os.path.join(OUT, 'out/renders/广州塔_珠江_CBD_全景_3200x2000.png')

# ------------------------------------------------------------------ save
path = os.path.join(OUT, 'out/广州塔_珠江_CBD_精细版.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
print('COMPOSED_SAVED', path)
print('OBJECTS', len(sc.objects))
