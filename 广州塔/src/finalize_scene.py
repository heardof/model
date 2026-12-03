import bpy, os
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower'
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,'out','广州塔_1比1模型.blend'))
s=bpy.context.scene
def ensure_cam(name, loc, target, lens):
    o=bpy.data.objects.get(name)
    if o is None:
        c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_fit='VERTICAL'; c.clip_start=0.5; c.clip_end=3000
        o=bpy.data.objects.new(name,c); bpy.data.collections['Cameras'].objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
hero=bpy.data.objects.get('Camera_hero')
ensure_cam('Camera_waist_final',(180,-260,285),(0,0,285),100)
ensure_cam('Camera_crown_final',(230,-330,490),(0,0,520),55)
s.camera=hero
s.render.engine='CYCLES'; s.cycles.device='CPU'
s.render.resolution_x=3200; s.render.resolution_y=4800; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='8'
s.cycles.samples=56; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.004; s.cycles.use_denoising=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'out','广州塔_1比1模型_成品.blend'))
print('FINAL_BLEND_SAVED')
