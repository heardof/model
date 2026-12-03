import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
# recreate front camera exactly like preview script
data=bpy.data.cameras.new('F'); data.lens=40; data.sensor_fit='VERTICAL'
obj=bpy.data.objects.new('F',data); bpy.context.collection.objects.link(obj)
obj.location=(0,-1020,300); obj.rotation_euler=(Vector((0,0,300))-Vector((0,-1020,300))).to_track_quat('-Z','Y').to_euler()
s.camera=obj
for z in [0,300,450,600]:
    v=world_to_camera_view(s,obj,Vector((0,0,z)))
    print(z,v.x,v.y,v.z)
print('rot',obj.rotation_euler)
print('res',s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)
