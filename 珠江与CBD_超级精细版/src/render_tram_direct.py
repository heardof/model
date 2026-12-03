import bpy,sys,os,math
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'out/renders/models/_tram_direct.png'
bpy.ops.wm.open_mainfile(filepath='out/models/04c_广州塔有轨电车站.blend')
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_x=1200; s.render.resolution_y=800; s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0.5
# world simple
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True
nt=w.node_tree; nt.nodes.clear(); outn=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(0.55,0.65,0.78,1); bg.inputs[1].default_value=1.0; nt.links.new(bg.outputs[0],outn.inputs[0])
# ground
bpy.ops.mesh.primitive_plane_add(size=600,location=(300,150,-0.2))
g=bpy.context.object; m=bpy.data.materials.new('g'); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(0.08,0.08,0.07,1); g.data.materials.append(m)
# lights
def area(name,loc,e,c,sz):
 d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.color=c; d.size=sz; o=bpy.data.objects.new(name,d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((320,150,8))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('Key',(500,-100,120),500000,(1,.85,.65),100)
area('Fill',(100,-100,60),250000,(.5,.7,1),100)
area('Rim',(300,450,80),300000,(1,.5,.3),100)
# camera
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); s.collection.objects.link(cam); s.camera=cam
cam.location=(330,-160,45); cam.rotation_euler=(Vector((320,150,8))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); cd.lens=50
s.render.filepath=out; bpy.ops.render.render(write_still=True); print('RENDERED',out)
