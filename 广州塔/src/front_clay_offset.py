import bpy, math
s=bpy.context.scene
m=bpy.data.materials.new('Clay'); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(.8,.8,.8,1); bs.inputs['Roughness'].default_value=.5
s.view_layers[0].material_override=m
s.render.engine='CYCLES'; s.cycles.samples=8; s.cycles.use_denoising=True
s.render.resolution_x=720; s.render.resolution_y=960; s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
d=bpy.data.cameras.new('F'); d.lens=40; d.sensor_fit='VERTICAL'
o=bpy.data.objects.new('F',d); bpy.context.collection.objects.link(o); s.camera=o
o.location=(50,-1020,300); o.rotation_euler=(math.radians(90),0,0)
s.render.filepath='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/front_clay.png'
bpy.ops.render.render(write_still=True)
