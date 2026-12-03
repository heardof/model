import bpy
from mathutils import Vector
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
for z in [50,150,250,300,350,450]:
  origin=Vector((0,-1020,z))
  direction=Vector((0,1,0))
  hit,loc,norm,idx,obj,mat = s.ray_cast(deps,origin,direction,distance=2000)
  print(z,hit, obj.name if obj else None, tuple(round(v,1) for v in loc))
