import bpy, sys, os
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
W, H, S, out = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]
sc = bpy.context.scene; cam = sc.camera
cam.data.type = 'PERSP'; cam.data.lens = 60; cam.data.clip_end = 80000
loc = Vector((2600, -5200, 3100)); tgt = Vector((-100, 1200, 80))
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
# 中央英雄图用低日照，拉长阴影
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        o.data.energy = 4.8; o.data.angle = 1.3
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.cycles.samples = S; sc.cycles.use_denoising = False
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
print('RENDERED', out)
