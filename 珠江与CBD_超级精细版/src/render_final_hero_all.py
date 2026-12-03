import bpy, os, math
from mathutils import Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_逐栋与街道.blend'))
sc=bpy.context.scene
for name in ('Sky_Dome',):
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o,do_unlink=True)
# ground darker
m=bpy.data.materials.get('Land_Base_Mat')
if m and m.use_nodes:
    n=m.node_tree.nodes.get('Principled BSDF')
    if n:
        n.inputs['Base Color'].default_value=(0.020,0.026,0.020,1); n.inputs['Roughness'].default_value=0.9
# light restage
def set_light(name,energy,color=None):
    o=bpy.data.objects.get(name)
    if o and o.type=='LIGHT':
        o.data.energy=energy
        if color: o.data.color=color
set_light('Dusk_Key',1400000,(1.0,0.55,0.30))
set_light('Dusk_Fill',1700000,(0.32,0.52,1.0))
set_light('Dusk_Rim',1000000,(1.0,0.28,0.15))
o=bpy.data.objects.get('Dusk_Sun')
if o: o.data.energy=2.0; o.data.color=(1.0,0.52,0.28)
# water
for wname in ('Pearl_Water','Pearl_River_Water'):
    w=bpy.data.materials.get(wname)
    if w and w.use_nodes:
        n=w.node_tree.nodes.get('Principled BSDF')
        if n:
            n.inputs['Base Color'].default_value=(0.010,0.030,0.040,1)
            n.inputs['Roughness'].default_value=0.055
            n.inputs['Metallic'].default_value=0.25
# larger tree crowns (real canopy scale), object origins at trunks
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('Tree_') and not any(k in o.name for k in ('Lawn','Hedge')):
        o.scale=(1.55,1.55,1.28)
# camera
cam=bpy.data.objects['Camera_Hero']
cam.location=(980,-1380,360)
cam.rotation_euler=(Vector((-30,850,300))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=52
sc.camera=cam
sc.cycles.samples=40
sc.cycles.use_denoising=True
sc.render.resolution_x=2300; sc.render.resolution_y=1437
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-0.15
# save the final authored scene
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_全量街区_终版.blend'))
sc.render.filepath=os.path.join(ROOT,'out','renders','广州塔_珠江_CBD_全量街区_超级精细版_2300x1437.png')
bpy.ops.render.render(write_still=True)
print('FINAL_HERO_DONE')
