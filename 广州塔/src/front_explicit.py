import bpy, math
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True
s.render.resolution_x=720; s.render.resolution_y=960; s.render.resolution_percentage=100
d=bpy.data.cameras.new('FrontExplicit'); d.lens=40; d.sensor_fit='VERTICAL'
o=bpy.data.objects.new('FrontExplicit',d); bpy.context.collection.objects.link(o); s.camera=o
o.location=(0,-1020,300); o.rotation_euler=(math.radians(90),0,0)
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/front_explicit.png'
bpy.ops.render.render(write_still=True)
