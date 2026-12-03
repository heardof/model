import bpy, sys, os
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
cam_name,out_path,resx,resy,samples=args[0],args[1],int(args[2]),int(args[3]),int(args[4])
scene=bpy.context.scene
scene.camera=bpy.data.objects[cam_name]
scene.render.engine='CYCLES'
scene.cycles.samples=samples
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_x=resx
scene.render.resolution_y=resy
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-0.15
scene.render.filepath=out_path
os.makedirs(os.path.dirname(out_path),exist_ok=True)
bpy.ops.render.render(write_still=True)
print('RENDERED',out_path)
