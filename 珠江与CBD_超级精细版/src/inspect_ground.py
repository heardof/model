import bpy,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道.blend'))
objs=[]
for o in bpy.data.objects:
    if o.type=='MESH':
        dims=o.dimensions
        if dims.x>500 or dims.y>500:
            mats=[m.name for m in o.data.materials]
            objs.append((round(dims.x),round(dims.y),round(dims.z),o.name,mats))
for x in sorted(objs,key=lambda a:-a[0]*a[1])[:15]: print(x)
print('WORLD',bpy.context.scene.world.name if bpy.context.scene.world else None)
