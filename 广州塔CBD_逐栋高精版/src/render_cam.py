"""按指定相机渲染已合成场景
用法：blender -b <blend> -P src/render_cam.py -- W H samples out cx cy cz tx ty tz lens
"""
import bpy, sys, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
W, H, samples, out = int(args[0]), int(args[1]), int(args[2]), args[3]
loc = (float(args[4]), float(args[5]), float(args[6]))
tgt = (float(args[7]), float(args[8]), float(args[9]))
lens = float(args[10])

sc = bpy.context.scene
cam = sc.camera
cam.location = loc
d = Vector(tgt) - Vector(loc)
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = lens
sc.render.resolution_x = W
sc.render.resolution_y = H
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = out
sc.cycles.samples = samples
sc.cycles.use_denoising = True
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
