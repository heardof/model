"""Render the 3200x2000 hero in two halves; then combine outside Blender."""
import bpy, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
s.camera=bpy.data.objects['Camera_Hero']
s.render.engine='CYCLES'
s.render.resolution_x=3200
s.render.resolution_y=2000
s.render.resolution_percentage=100
s.cycles.samples=56
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=0.006
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.use_border=True
s.render.use_crop_to_border=True
for half,(a,b) in enumerate([(0.0,0.5),(0.5,1.0)]):
    s.render.border_min_x=a; s.render.border_max_x=b
    s.render.border_min_y=0.0; s.render.border_max_y=1.0
    s.render.filepath=os.path.join(ROOT,'out/renders',f'_hero_super_{half}.png')
    bpy.ops.render.render(write_still=True)
    print('HERO_HALF_DONE',half)
