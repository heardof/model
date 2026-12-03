import bpy, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道.blend'))
sc=bpy.context.scene
sc.camera=bpy.data.objects['Camera_Hero']
sc.render.resolution_x=1800; sc.render.resolution_y=1125
sc.cycles.samples=28
sc.cycles.use_denoising=True
sc.render.filepath=os.path.join(ROOT,'out','renders','超级精细版_预览_1800x1125.png')
bpy.ops.render.render(write_still=True)
print('PREVIEW_DONE')
