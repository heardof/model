import bpy
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=64; s.cycles.use_denoising=True
s.render.resolution_x=1440; s.render.resolution_y=2160; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'
s.camera=bpy.data.objects['Camera_hero']
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/check_hero.png'
bpy.ops.render.render(write_still=True)
