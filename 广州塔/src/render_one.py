import bpy, os
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower'
OUT=os.path.join(ROOT,'out','renders')
WHICH=os.environ.get('WHICH','hero')
SAMPLES={'hero':56,'waist':24,'crown':24}[WHICH]
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.device='CPU'
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=0.004
s.cycles.use_denoising=True
s.cycles.max_bounces=8; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=4; s.cycles.transmission_bounces=8
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='8'
s.render.resolution_x=3200; s.render.resolution_y=4800; s.render.resolution_percentage=100
s.render.use_persistent_data=True

def make_cam(name, loc, target, lens):
    c=bpy.data.cameras.new(name); c.lens=lens; c.sensor_fit='VERTICAL'; c.clip_start=0.5; c.clip_end=3000
    o=bpy.data.objects.new(name,c); bpy.data.collections['Cameras'].objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
hero=bpy.data.objects.get('Camera_hero')
waist=make_cam('Camera_waist_final',(180,-260,285),(0,0,285),100)
crown=make_cam('Camera_crown_final',(230,-330,490),(0,0,520),55)
cams={'hero':hero,'waist':waist,'crown':crown}
paths={
 'hero':'广州塔_1比1_黄昏主图_3200x4800.png',
 'waist':'广州塔_1比1_腰身细节_3200x4800.png',
 'crown':'广州塔_1比1_塔冠细节_3200x4800.png',
}
s.camera=cams[WHICH]
s.cycles.samples=SAMPLES
s.render.filepath=os.path.join(OUT,paths[WHICH])
bpy.ops.render.render(write_still=True)
print('RENDER_ONE_DONE',WHICH,SAMPLES)
