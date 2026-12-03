import bpy, math
from mathutils import Vector
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True
s.render.resolution_x=720; s.render.resolution_y=960; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'
def cam(name, loc, target, lens):
    data=bpy.data.cameras.new(name); data.lens=lens; data.sensor_fit='VERTICAL'
    obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj)
    obj.location=loc; obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return obj
front=cam('Cam_front_preview',(0,-1020,300),(0,0,300),40)
waist=cam('Cam_waist_preview',(180,-260,285),(0,0,285),120)
crown=cam('Cam_crown_preview',(230,-330,490),(0,0,520),55)
for c,path in [(bpy.data.objects['Camera_hero'],'preview_hero'),(front,'preview_front'),(waist,'preview_waist'),(crown,'preview_crown')]:
    s.camera=c; s.render.filepath=f'/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/{path}.png'; bpy.ops.render.render(write_still=True)
