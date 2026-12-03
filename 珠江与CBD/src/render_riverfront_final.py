import bpy, os
OUT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
s=bpy.context.scene
s.camera=bpy.data.objects.get('Camera_Riverfront_Final')
s.render.resolution_x=2400; s.render.resolution_y=1350; s.render.resolution_percentage=100
s.cycles.samples=32; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.01; s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='8'
s.render.filepath=os.path.join(OUT,'out/renders/广州塔_珠江_CBD_江岸视角_2400x1350.png')
bpy.ops.render.render(write_still=True)
print('RIVERFRONT_DONE')
