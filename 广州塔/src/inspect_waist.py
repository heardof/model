import bpy, math
from mathutils import Vector
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True
s.render.resolution_x=1100; s.render.resolution_y=800; s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
cam_d=bpy.data.cameras.new('InspectWaist'); cam_d.lens=85; cam_d.sensor_fit='VERTICAL'
cam=bpy.data.objects.new('InspectWaist',cam_d); bpy.context.collection.objects.link(cam); s.camera=cam
cam.location=(180,-260,285); target=Vector((0,0,280)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/waist_inspect.png'
bpy.ops.render.render(write_still=True)
