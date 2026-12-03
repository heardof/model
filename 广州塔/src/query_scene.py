import bpy
from mathutils import Vector
s=bpy.context.scene
tower=bpy.data.collections['CantonTower']
pts=[]
for o in tower.objects:
    if o.type in {'MESH','CURVE'}:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
print('TOWER_BBOX',mn,mx,'SIZE',mx-mn)
print('OBJECTS',len(tower.objects))
mesh=sum(len(o.data.vertices) for o in tower.objects if o.type=='MESH')
print('MESH_VERTS',mesh)
print('CURVES',sum(1 for o in tower.objects if o.type=='CURVE'))
print('TOTAL_OBJECTS_ALL',len(bpy.data.objects))
# selected key object bboxes
for name in ['外筒_24根钢柱','外筒_46道环梁','外筒_1104根斜撑','天线_顶端航空灯','塔冠_顶板']:
 o=bpy.data.objects.get(name); print(name, o.type if o else None, len(o.data.splines) if o and o.type=='CURVE' else (len(o.data.vertices) if o else 0))
