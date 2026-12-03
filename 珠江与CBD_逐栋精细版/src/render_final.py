"""Render the 3200x2000 hero in two halves (avoids the denoiser OOM seen at full width)."""
import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = bpy.context.scene
s.camera = bpy.data.objects['Camera_Hero']
s.render.engine = 'CYCLES'
s.render.resolution_x = 3200
s.render.resolution_y = 2000
s.render.resolution_percentage = 100
s.cycles.samples = 48
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.01
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
s.render.use_border = True
s.render.use_crop_to_border = True

s.render.border_min_x = 0.0
s.render.border_max_x = 0.5
s.render.border_min_y = 0.0
s.render.border_max_y = 1.0
s.render.filepath = os.path.join(ROOT, 'out/renders/_hero_left.png')
bpy.ops.render.render(write_still=True)
print('LEFT_DONE')

s.render.border_min_x = 0.5
s.render.border_max_x = 1.0
s.render.filepath = os.path.join(ROOT, 'out/renders/_hero_right.png')
bpy.ops.render.render(write_still=True)
print('RIGHT_DONE')
