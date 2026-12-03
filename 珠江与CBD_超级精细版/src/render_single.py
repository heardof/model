"""render_single.py — 给单栋 .blend 拍一张可检查的 3/4 视角图。

用法：
  blender -b -P src/render_single.py -- out/models/xx.blend out/renders/models/xx_check.png
"""
import bpy
import math
import os
import sys
from mathutils import Vector

argv = sys.argv
if '--' in argv:
    args = argv[argv.index('--') + 1:]
else:
    args = argv[-2:]
blend_path, out_path = args[0], args[1]
os.makedirs(os.path.dirname(out_path), exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 14
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = 0.0

# bounding box of all meshes
mins = Vector((1e9, 1e9, 1e9))
maxs = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type == 'MESH':
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
center = (mins + maxs) / 2
size = max(maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z, 10)
height = maxs.z - mins.z

# ground
bpy.ops.mesh.primitive_plane_add(size=size * 4, location=(center.x, center.y, mins.z - 0.3))
ground = bpy.context.object
ground.name = 'Check_Ground'
m = bpy.data.materials.new('Check_GroundMat')
m.use_nodes = True
bsdf = m.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.14, 0.14, 0.13, 1)
bsdf.inputs['Roughness'].default_value = 0.7
ground.data.materials.append(m)

# world: dusk sky
world = bpy.data.worlds.new('Check_World') if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
outn = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(9)
sky.sun_rotation = math.radians(130)
sky.air_density = 1.0
sky.dust_density = 1.6
bg.inputs['Color'].default_value = (1, 1, 1, 1)
bg.inputs['Strength'].default_value = 0.45
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], outn.inputs['Surface'])

# key / fill / rim lights
def area(name, loc, energy, color, size_):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.color = color
    d.shape = 'DISK'
    d.size = size_
    ob = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    # point at center
    direction = center - Vector(loc)
    ob.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return ob

D = size
area('Check_Key', (center.x + D * 0.8, center.y - D * 1.0, center.z + height * 0.75),
     22000 * (D / 100.0) ** 2, (1.0, 0.84, 0.64), D * 1.2)
area('Check_Fill', (center.x - D * 1.0, center.y - D * 0.4, center.z + height * 0.45),
     12000 * (D / 100.0) ** 2, (0.55, 0.70, 1.0), D * 1.6)
area('Check_Rim', (center.x + D * 0.3, center.y + D * 1.1, center.z + height * 0.9),
     26000 * (D / 100.0) ** 2, (1.0, 0.55, 0.34), D * 1.0)

# sun
s = bpy.data.lights.new('Check_Sun', 'SUN')
s.energy = 2.2
s.angle = math.radians(4)
so = bpy.data.objects.new('Check_Sun', s)
bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(54), math.radians(8), math.radians(35))

# camera 3/4
cam_data = bpy.data.cameras.new('Check_Camera')
cam = bpy.data.objects.new('Check_Camera', cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam
cam_data.lens = 52
cam_data.clip_start = 0.1
cam_data.clip_end = 8000
dist = max(D * 1.5, height * 2.4)
loc = center + Vector((dist * 0.72, -dist * 0.95, height * 0.28 + 8))
cam.location = loc
cam.rotation_euler = (center - loc).to_track_quat('-Z', 'Y').to_euler()

scene.render.filepath = out_path
bpy.ops.render.render(write_still=True)
print('RENDERED', out_path)
