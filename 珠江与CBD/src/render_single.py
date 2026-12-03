"""Quick studio check render for a single building .blend."""
import bpy, os, sys, math
from mathutils import Vector

argv = sys.argv
args = argv[argv.index('--') + 1:] if '--' in argv else []
blend = args[0]
out = args[1]
w = int(args[2]) if len(args) > 2 else 1100
h = int(args[3]) if len(args) > 3 else 1400
samples = int(args[4]) if len(args) > 4 else 12

# scene is already loaded by blender <file> -P
sc = bpy.context.scene
# compute bbox of mesh objects
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in sc.objects:
    if o.type == 'MESH':
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, p.x); mn.y = min(mn.y, p.y); mn.z = min(mn.z, p.z)
            mx.x = max(mx.x, p.x); mx.y = max(mx.y, p.y); mx.z = max(mx.z, p.z)
if mn.x > 1e8:
    raise SystemExit('no mesh')
center = (mn + mx) / 2
height = mx.z - mn.z
width = max(mx.x - mn.x, mx.y - mn.y)

# world: simple twilight
world = bpy.data.worlds.new('Check_World'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.035, 0.055, 0.085, 1)
bg.inputs['Strength'].default_value = 0.45

# ground
bpy.ops.mesh.primitive_plane_add(size=max(width, height) * 4, location=(center.x, center.y, mn.z - 0.05))
g = bpy.context.object
m = bpy.data.materials.new('Check_Ground'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.045, 0.05, 0.055, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.55
g.data.materials.append(m)

# lights
sun_d = bpy.data.lights.new('Key', 'SUN'); sun_d.energy = 2.4; sun_d.color = (1.0, 0.72, 0.5); sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('Key', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(62), 0, math.radians(-48))
# area fill from camera side
fd = bpy.data.lights.new('Fill', 'AREA'); fd.energy = width * height * 1.2; fd.size = max(width, 80) * 1.2; fd.color = (0.55, 0.7, 1.0)
fill = bpy.data.objects.new('Fill', fd); sc.collection.objects.link(fill)
fill.location = (center.x - width * 1.5, center.y - height * 0.4, mn.z + height * 0.55)
fill.rotation_euler = (math.radians(65), 0, math.radians(-25))

# camera: 3/4 view from south-east
dist = max(height * 1.75, width * 4.0)
cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 55; cam_d.sensor_width = 36; cam_d.clip_start = 0.5; cam_d.clip_end = 20000
cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam)
cam.location = (center.x + dist * 0.55, center.y - dist, mn.z + height * 0.42)
target = (center.x, center.y, mn.z + height * 0.48)
cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

# render
sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.45
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
