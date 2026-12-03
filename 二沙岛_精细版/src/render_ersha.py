import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
cam_name, W, H, samples, out = argv[0], int(argv[1]), int(argv[2]), int(argv[3]), argv[4]
sc = bpy.context.scene
sc.camera = bpy.data.objects[cam_name]
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.cycles.samples = samples
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
