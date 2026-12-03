import bpy, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_全量街区_终版.blend'))
sc=bpy.context.scene; sc.camera=bpy.data.objects['Camera_Hero']
sc.cycles.samples=48
sc.render.resolution_x=1800; sc.render.resolution_y=1125
sc.render.filepath=os.path.join(ROOT,'out','renders','广州塔_珠江_CBD_全量街区_超级精细版_1800x1125_48s.png')
bpy.ops.render.render(write_still=True)
print('FINAL_1800_DONE')
