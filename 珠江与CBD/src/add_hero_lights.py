import bpy, os, math
from mathutils import Vector
OUT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,'out/广州塔_珠江_CBD_精细版.blend'))
sc=bpy.context.scene

def area(name, loc, target, size, energy, color=(1.0,.72,.46)):
    d=bpy.data.lights.new(name,'AREA'); d.energy=energy; d.shape='DISK'; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o

area('IFC_Flood', (-92,1480,120), (-92,1255,300), 260, 14000, (1.0,.78,.55))
area('CTF_Flood', (167,1500,160), (167,1248,320), 300, 16000, (1.0,.72,.50))
area('CITIC_Flood', (29,3730,150), (29,3943,240), 260, 9000, (1.0,.76,.52))
area('Riverfront_Fill', (80,-300,120), (0,500,100), 500, 6000, (.55,.72,1.0))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'out/广州塔_珠江_CBD_精细版.blend'))
print('HERO_LIGHTS')
