import bpy, sys, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cam = bpy.data.objects.get('Camera') or bpy.context.scene.camera
cam.location = (380, 2480, 560)
cam.data.lens = 48
# 朝向：看向南岸
import mathutils
tgt = mathutils.Vector((120, -620, 90))
d = tgt - cam.location
rot = d.to_track_quat('-Z', 'Y').to_euler()
cam.rotation_euler = rot
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2400, 1000, 100
sc.render.film_transparent = False
out = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else os.path.join(ROOT,'out/renders/panorama_south.png')
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
