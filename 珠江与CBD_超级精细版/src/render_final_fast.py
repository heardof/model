import bpy, os, math
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道.blend'))
sc=bpy.context.scene
# use world physical sky; remove opaque painted sky dome
for name in ('Sky_Dome',):
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o,do_unlink=True)
# dark ground
m=bpy.data.materials.get('Land_Base_Mat')
if m and m.use_nodes:
    n=m.node_tree.nodes.get('Principled BSDF')
    if n:
        n.inputs['Base Color'].default_value=(0.022,0.026,0.021,1)
        n.inputs['Roughness'].default_value=0.88
# restage light
def set_light(name,energy,color=None):
    o=bpy.data.objects.get(name)
    if o and o.type=='LIGHT':
        o.data.energy=energy
        if color: o.data.color=color
set_light('Dusk_Key',1500000,(1.0,0.58,0.32))
set_light('Dusk_Fill',1600000,(0.34,0.54,1.0))
set_light('Dusk_Rim',1200000,(1.0,0.30,0.18))
o=bpy.data.objects.get('Dusk_Sun')
if o: o.data.energy=2.2; o.data.color=(1.0,0.55,0.30)
# water richer
for wname in ('Pearl_Water','Pearl_River_Water'):
    w=bpy.data.materials.get(wname)
    if w and w.use_nodes:
        n=w.node_tree.nodes.get('Principled BSDF')
        if n:
            n.inputs['Base Color'].default_value=(0.010,0.030,0.040,1)
            n.inputs['Roughness'].default_value=0.055
            n.inputs['Metallic'].default_value=0.25
# camera
cam=bpy.data.objects['Camera_Hero']
cam.location=(980,-1380,360)
from mathutils import Vector
cam.rotation_euler=(Vector((-30,850,290))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=52
sc.camera=cam
sc.cycles.samples=20
sc.render.resolution_x=900; sc.render.resolution_y=563
sc.render.filepath=os.path.join(ROOT,'out','renders','_final_test.png')
bpy.ops.render.render(write_still=True)
print('TEST_DONE')
