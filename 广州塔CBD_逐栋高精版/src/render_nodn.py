import bpy, sys, os
argv = sys.argv[sys.argv.index('--') + 1:]
W, H, S, out = int(argv[0]), int(argv[1]), int(argv[2]), argv[3]
sc = bpy.context.scene
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.cycles.samples = S
sc.cycles.use_denoising = False
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
