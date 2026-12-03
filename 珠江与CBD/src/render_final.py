import bpy, os
OUT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
s=bpy.context.scene
s.camera=bpy.data.objects.get('Camera_Skyline_Final')
s.render.resolution_x=3200; s.render.resolution_y=2000; s.render.resolution_percentage=100
s.cycles.samples=48; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.01
s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='8'
s.render.filepath=os.path.join(OUT,'out/renders/广州塔_珠江_CBD_全景_3200x2000.png')
bpy.ops.render.render(write_still=True)
print('FINAL_RENDER_DONE')
