import bpy, os, sys, math
from mathutils import Vector
sc=bpy.context.scene
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(0.02,0.035,0.06,1); bg.inputs['Strength'].default_value=0.5
sd=bpy.data.lights.new('S','SUN'); sd.energy=2.2; sd.color=(1.0,.62,.34); sd.angle=math.radians(1.5)
so=bpy.data.objects.new('S',sd); sc.collection.objects.link(so); so.rotation_euler=(math.radians(78),0,math.radians(-35))
fd=bpy.data.lights.new('F','AREA'); fd.energy=20000; fd.size=1200; fd.color=(.55,.72,1.0)
fo=bpy.data.objects.new('F',fd); sc.collection.objects.link(fo); fo.location=(0,-900,400); fo.rotation_euler=(math.radians(60),0,0)
cd=bpy.data.cameras.new('C'); cd.lens=35; cd.sensor_width=36; cd.clip_start=.5; cd.clip_end=50000
co=bpy.data.objects.new('C',cd); sc.collection.objects.link(co); sc.camera=co
co.location=(520,-620,80); target=(0,430,25)
co.rotation_euler=(Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=1280; sc.render.resolution_y=760; sc.render.resolution_percentage=100
sc.cycles.samples=10; sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0.7
sc.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD/out/renders/models/04_river_check.png'
bpy.ops.render.render(write_still=True)
