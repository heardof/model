import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
loc = tuple(float(v) for v in a[0:3]); tgt = tuple(float(v) for v in a[3:6]); lens=float(a[6])
W,H,S,out = int(a[7]), int(a[8]), int(a[9]), a[10]
cam = bpy.context.scene.camera
cam.location = loc
cam.data.lens = lens
cam.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc = bpy.context.scene
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.cycles.samples=S
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
