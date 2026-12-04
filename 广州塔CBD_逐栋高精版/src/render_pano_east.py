import bpy, sys, os, mathutils
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cam = bpy.data.objects.get('Camera') or bpy.context.scene.camera
cam.location = (620, -3450, 660)
cam.data.lens = 42
tgt = mathutils.Vector((2150, -900, 120))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 3000, 1000
sc.render.filepath = os.path.join(ROOT, 'out/renders/panorama_east.png')
bpy.ops.render.render(write_still=True)
print('RENDERED', sc.render.filepath)
