import bpy, math
from mathutils import Vector
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True
s.render.resolution_x=720; s.render.resolution_y=960; s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'; s.view_settings.exposure=-0.2
w=bpy.data.worlds['Sky']; nt=w.node_tree
sky=next(n for n in nt.nodes if n.type=='TEX_SKY')
sky.sun_elevation=math.radians(28); sky.sun_rotation=math.radians(135); sky.dust_density=1.4
bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs['Strength'].default_value=.52
sun=bpy.data.objects.get('Sun'); sun.data.energy=3.2
for name,en in [('Key_soft',1.4e6),('Fill_soft',1.0e6),('Rim_soft',1.2e6),('Base_fill_warm',1.3e6),('Base_fill_cool',0.8e6)]:
    o=bpy.data.objects.get(name)
    if o: o.data.energy=en
m=bpy.data.materials.get('Ground'); bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(.30,.32,.33,1)
m=bpy.data.materials.get('Concrete'); bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(.55,.55,.52,1)
s.camera=bpy.data.objects['Camera_hero']
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/daylight_preview.png'
bpy.ops.render.render(write_still=True)
