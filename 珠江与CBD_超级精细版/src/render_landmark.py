"""render_landmark.py — 桥梁/车站的侧视检查图。"""
import bpy, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[-2:]
src, out = args[0], args[1]
os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 16
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x = 1200
s.render.resolution_y = 800
s.render.image_settings.file_format = 'PNG'
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
s.view_settings.exposure = 0.2

mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type == 'MESH':
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
center = (mins + maxs) / 2
sx, sy, sz = maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z
D = max(sx, sy, sz, 10)
if '有轨电车' in src or '04c' in src:
    D = min(D, 300)
ground_z = mins.z - 0.5

# water + ground
bpy.ops.mesh.primitive_plane_add(size=D * 6, location=(center.x, center.y, ground_z))
g = bpy.context.object; g.name = 'Check_Ground'
gm = bpy.data.materials.new('Check_Ground_Mat'); gm.use_nodes = True
gb = gm.node_tree.nodes.get('Principled BSDF')
gb.inputs['Base Color'].default_value = (0.20, 0.19, 0.17, 1); gb.inputs['Roughness'].default_value = 0.7
g.data.materials.append(gm)
bpy.ops.mesh.primitive_plane_add(size=D * 6, location=(center.x, center.y, ground_z + 0.15))
w = bpy.context.object; w.name = 'Check_Water'
wm = bpy.data.materials.new('Check_Water_Mat'); wm.use_nodes = True
wb = wm.node_tree.nodes.get('Principled BSDF')
wb.inputs['Base Color'].default_value = (0.006, 0.020, 0.025, 1)
wb.inputs['Roughness'].default_value = 0.08; wb.inputs['Metallic'].default_value = 0.2
w.data.materials.append(wm)

# world
world = bpy.data.worlds.new('W'); s.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
outn = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(10); sky.sun_rotation = math.radians(120)
bg.inputs['Strength'].default_value = 0.4
nt.links.new(sky.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], outn.inputs['Surface'])

def area(name, loc, energy, color, size):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.location = loc
    o.rotation_euler = (center - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

area('Key', (center.x + D, center.y - D * 0.4, center.z + sz + D * 0.3), 500000, (1, .8, .6), D * 0.7)
area('Fill', (center.x - D, center.y - D * 0.2, center.z + sz * 0.5), 300000, (.5, .7, 1), D * 0.9)
area('Rim', (center.x, center.y + D, center.z + sz * 0.8), 400000, (1, .45, .3), D * 0.8)
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 2.2; sun.color = (1, .65, .4)
so = bpy.data.objects.new('Sun', sun); s.collection.objects.link(so)
so.rotation_euler = (math.radians(60), 0, math.radians(125))

# choose camera: long axis Y -> east side; long axis X -> south side
cd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cd); s.collection.objects.link(cam); s.camera = cam
cd.lens = 48; cd.clip_start = 0.1; cd.clip_end = 8000
if sy > sx * 1.5:
    loc = center + Vector((D * 1.15, -D * 0.35, sz * 0.5 + D * 0.12))
else:
    loc = center + Vector((D * 0.35, -D * 1.15, sz * 0.5 + D * 0.12))
cam.location = loc
cam.rotation_euler = (center - loc).to_track_quat('-Z', 'Y').to_euler()
s.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
