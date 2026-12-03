import bpy, os
ROOT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower'
# select tower + site only
bpy.ops.object.select_all(action='DESELECT')
for cname in ('CantonTower','Site'):
    col=bpy.data.collections.get(cname)
    if col:
        for o in col.objects:
            o.select_set(True)
# convert curves to meshes in selected set (duplicates stay in this temp session)
curves=[o for o in bpy.context.selected_objects if o.type=='CURVE']
for o in curves:
    bpy.context.view_layer.objects.active=o
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
# deselect ground? keep site for base
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'out','广州塔_1比1模型_网格版.blend'))
bpy.ops.export_scene.gltf(
    filepath=os.path.join(ROOT,'out','广州塔_1比1模型.glb'),
    export_format='GLB', use_selection=True, export_apply=True,
    export_yup=True, export_materials='EXPORT', export_cameras=False, export_lights=False
)
print('GLB export done', sum(1 for o in bpy.data.objects if o.type=='MESH'))
