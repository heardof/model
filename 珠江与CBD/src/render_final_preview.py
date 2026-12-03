import bpy, os
s=bpy.context.scene
s.render.resolution_x=1100; s.render.resolution_y=688; s.render.resolution_percentage=100
s.cycles.samples=10; s.cycles.use_denoising=True
s.render.image_settings.file_format='PNG'
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD/out/final_preview.png'
bpy.ops.render.render(write_still=True)
