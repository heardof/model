import bpy,sys,os,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src,out,cx,cy,cz,tx,ty,tz,lens=args[0],args[1],float(args[2]),float(args[3]),float(args[4]),float(args[5]),float(args[6]),float(args[7]),float(args[8])
bpy.ops.wm.open_mainfile(filepath=src)
s=bpy.context.scene
# hide giant site ground for framing, add own ground
for o in list(bpy.data.objects):
 if o.type=='MESH' and ('场地' in o.name or 'Site' in o.name or 'Ground' in o.name) and max(o.dimensions)>800:
  o.hide_render=True
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_x=900; s.render.resolution_y=1200; s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0.1
# ground
bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,-0.6))
g=bpy.context.object; m=bpy.data.materials.new('CheckGround'); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(0.13,0.13,0.12,1); b.inputs['Roughness'].default_value=0.8; g.data.materials.append(m)
# world
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); outn=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground'); sky=nt.nodes.new('ShaderNodeTexSky'); sky.sky_type='NISHITA'; sky.sun_elevation=math.radians(9); sky.sun_rotation=math.radians(130); bg.inputs['Strength'].default_value=0.45; nt.links.new(sky.outputs['Color'],bg.inputs['Color']); nt.links.new(bg.outputs['Background'],outn.inputs['Surface'])
def area(name,loc,e,c,sz):
 d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.color=c; d.size=sz; o=bpy.data.objects.new(name,d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((tx,ty,tz))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('Key',(cx*1.2,cy-100,cz+300),120000,(1,.82,.6),300)
area('Fill',(-cx*1.2,cy-50,cz+180),60000,(.5,.7,1),300)
area('Rim',(cx*0.6,cy+300,cz+350),90000,(1,.5,.3),250)
sun=bpy.data.lights.new('Sun','SUN'); sun.energy=2.4; sun.angle=math.radians(4); so=bpy.data.objects.new('Sun',sun); s.collection.objects.link(so); so.rotation_euler=(math.radians(55),math.radians(5),math.radians(35))
cd=bpy.data.cameras.new('Cam'); cam=bpy.data.objects.new('Cam',cd); s.collection.objects.link(cam); s.camera=cam
cam.location=(cx,cy,cz); cam.rotation_euler=(Vector((tx,ty,tz))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.clip_end=8000
s.render.filepath=out; bpy.ops.render.render(write_still=True); print('RENDERED',out)
