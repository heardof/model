import bpy, math
from mathutils import Vector
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True
s.render.resolution_x=700; s.render.resolution_y=700; s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
cam_d=bpy.data.cameras.new('InspectTop'); cam_d.lens=85; cam_d.sensor_fit='VERTICAL'
cam=bpy.data.objects.new('InspectTop',cam_d); bpy.context.collection.objects.link(cam); s.camera=cam
cam.location=(170,-240,470); target=Vector((0,0,485)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/top_inspect.png'
bpy.ops.render.render(write_still=True)
