import bpy, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCENE=os.path.join(ROOT,'out','广州塔_珠江_CBD_超级精细版_全量街区_终版.blend')
OUTDIR=os.path.join(ROOT,'out','renders','_final_tiles'); os.makedirs(OUTDIR,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SCENE)
sc=bpy.context.scene; sc.camera=bpy.data.objects['Camera_Hero']
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.resolution_x=3200; sc.render.resolution_y=2000; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-0.15
sc.render.use_border=True; sc.render.use_crop_to_border=True
for i,(x0,x1,y0,y1) in enumerate([(0,.5,0,.5),(.5,1,0,.5),(0,.5,.5,1),(.5,1,.5,1)]):
    sc.render.border_min_x=x0; sc.render.border_max_x=x1; sc.render.border_min_y=y0; sc.render.border_max_y=y1
    sc.render.filepath=os.path.join(OUTDIR,f'tile_{i}.png')
    bpy.ops.render.render(write_still=True)
    print('TILE_DONE',i,sc.render.filepath)
print('ALL_TILES_DONE')
