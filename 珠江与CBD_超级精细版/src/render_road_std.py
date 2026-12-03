import bpy, sys, os, math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
src,out,length,width=args[0],args[1],float(args[2]),float(args[3])
mode=args[4] if len(args)>4 else 'overview'
bpy.ops.wm.open_mainfile(filepath=src)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.samples=28; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_x=1200; s.render.resolution_y=675; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-0.1
# ground
bpy.ops.mesh.primitive_plane_add(size=max(6000,length*3),location=(0,0,-0.5))
g=bpy.context.object; m=bpy.data.materials.new('RoadCheckGround'); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(0.035,0.032,0.03,1); b.inputs['Roughness'].default_value=0.9; g.data.materials.append(m)
# world dusk
w=bpy.data.worlds.new('RoadWorld'); s.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); outn=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground'); sky=nt.nodes.new('ShaderNodeTexSky'); sky.sky_type='NISHITA'; sky.sun_elevation=math.radians(7); sky.sun_rotation=math.radians(100); bg.inputs['Strength'].default_value=0.45; nt.links.new(sky.outputs['Color'],bg.inputs['Color']); nt.links.new(bg.outputs['Background'],outn.inputs['Surface'])
def area(name,loc,target,e,c,sz):
 d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.color=c; d.size=sz; o=bpy.data.objects.new(name,d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('Key',(-length*0.22,-width*1.8,80), (0,0,0), 500000*(max(1,length/1800)), (1,.80,.58), 220)
area('Fill',(length*0.3,-width*0.8,50), (0,0,0), 220000*(max(1,length/1800)), (.45,.65,1), 180)
area('Rim',(length*0.05,width*2.0,45), (0,0,0), 250000*(max(1,length/1800)), (1,.45,.3), 180)
sun=bpy.data.lights.new('Sun','SUN'); sun.energy=2.4; sun.angle=math.radians(4); so=bpy.data.objects.new('Sun',sun); s.collection.objects.link(so); so.rotation_euler=(math.radians(55),math.radians(8),math.radians(35))
# camera
cd=bpy.data.cameras.new('RoadCam'); cam=bpy.data.objects.new('RoadCam',cd); s.collection.objects.link(cam); s.camera=cam
if mode == 'detail':
    # pedestrian-level street view at the bus-stop block, with trees/lamps/shopfronts in foreground
    cam.location=(-length*0.20-10, -width*0.72, 2.6)
    tgt=(-length*0.20+190, 0, 4.5)
    cd.lens=28
else:
    cam.location=(-length*0.22, -width*1.2, max(20,length*0.035))
    tgt=(0,0,2.0)
    cd.lens=38
cam.rotation_euler=(Vector(tgt)-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
cd.clip_end=12000
s.render.filepath=out; os.makedirs(os.path.dirname(out),exist_ok=True)
bpy.ops.render.render(write_still=True); print('ROAD_RENDERED',out)
