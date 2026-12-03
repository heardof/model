import bpy, os
OUT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
s=bpy.context.scene
s.camera=bpy.data.objects.get('Camera_Skyline_Final')
s.render.resolution_x=3200; s.render.resolution_y=2000; s.render.resolution_percentage=100
s.cycles.samples=48; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.01
s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='8'
s.render.use_border=True; s.render.use_crop_to_border=True

# left half
s.render.border_min_x=0.0; s.render.border_max_x=0.5
s.render.border_min_y=0.0; s.render.border_max_y=1.0
s.render.filepath=os.path.join(OUT,'out/renders/_half_left.png')
bpy.ops.render.render(write_still=True)
print('LEFT_DONE')

# right half
s.render.border_min_x=0.5; s.render.border_max_x=1.0
s.render.filepath=os.path.join(OUT,'out/renders/_half_right.png')
bpy.ops.render.render(write_still=True)
print('RIGHT_DONE')
