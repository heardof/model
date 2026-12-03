import bpy
s=bpy.context.scene
print('CAMS',[(o.name, tuple(round(v,2) for v in o.location)) for o in bpy.data.objects if o.type=='CAMERA'])
print('RES',s.render.resolution_x,s.render.resolution_y,'SAMPLES',s.cycles.samples,'ACTIVE',s.camera.name if s.camera else None)
print('OBJECTS',len(bpy.data.objects))
print('BRACE_ATTR',bpy.data.objects.get('外筒_1104根斜撑').get('brace_count') if bpy.data.objects.get('外筒_1104根斜撑') else None)
