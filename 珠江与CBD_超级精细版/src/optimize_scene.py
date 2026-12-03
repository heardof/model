"""Merge each independent road collection's street furniture into one mesh,
then save the final scene. Source road .blend files remain untouched."""
import bpy, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道.blend')
bpy.ops.wm.open_mainfile(filepath=src)
for c in list(bpy.data.collections):
    if not c.name.startswith('R'):
        continue
    meshes=[o for o in c.objects if o.type=='MESH']
    if len(meshes)<=1: continue
    for o in bpy.data.objects: o.select_set(False)
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    try:
        bpy.ops.object.join()
        meshes[0].name=c.name+'_StreetMesh'
        print('JOINED',c.name,'left',len(c.objects))
    except Exception as e:
        print('JOIN_FAIL',c.name,e)
    for o in bpy.data.objects: o.select_set(False)
print('FINAL_OBJECTS',len(bpy.data.objects),'MESHES',sum(1 for o in bpy.data.objects if o.type=='MESH'))
out=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道_优化版.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED',out)
