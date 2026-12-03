"""render_model_hero.py — 单栋模型超级精细定妆照。
每栋独立打开、独立打光、独立相机；按包围盒自动取景，主体约占画面 78%。
用法:
  blender -b -P src/render_model_hero.py -- model.blend out.png [samples] [W] [H]
"""
import bpy, math, os, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv=sys.argv
args=argv[argv.index('--')+1:] if '--' in argv else argv[-2:]
blend_path,out_path=args[0],args[1]
samples=int(args[2]) if len(args)>2 else 60
W=int(args[3]) if len(args)>3 else 1600
H=int(args[4]) if len(args)>4 else 2000
os.makedirs(os.path.dirname(out_path),exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend_path)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=0.008
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.film_transparent=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0.0

# bbox
mins=Vector((1e9,1e9,1e9)); maxs=Vector((-1e9,-1e9,-1e9))
for o in bpy.data.objects:
    if o.type=='MESH':
        for c in o.bound_box:
            w=o.matrix_world@Vector(c)
            mins.x=min(mins.x,w.x); mins.y=min(mins.y,w.y); mins.z=min(mins.z,w.z)
            maxs.x=max(maxs.x,w.x); maxs.y=max(maxs.y,w.y); maxs.z=max(maxs.z,w.z)
overall_h=max(maxs.z-mins.z,1.0)
# Main architectural volume: ignore site trees / paving / lamps / furniture for framing.
furniture=('Tree','Lamp','Light','Bench','Bollard','Sign','Plate','Paving','Path','Lawn','Hedge','Shrub','Planter','Rail','Fence','Site','Ground','Step','Stair','Ramp')
main_mins=Vector((1e9,1e9,1e9)); main_maxs=Vector((-1e9,-1e9,-1e9))
for o in bpy.data.objects:
    if o.type!='MESH': continue
    if any(k in o.name for k in furniture): continue
    zs=[(o.matrix_world@Vector(c)).z for c in o.bound_box]
    oh=max(zs)-min(zs)
    if oh < overall_h*0.28: continue
    for c in o.bound_box:
        w=o.matrix_world@Vector(c)
        main_mins.x=min(main_mins.x,w.x); main_mins.y=min(main_mins.y,w.y); main_mins.z=min(main_mins.z,w.z)
        main_maxs.x=max(main_maxs.x,w.x); main_maxs.y=max(main_maxs.y,w.y); main_maxs.z=max(main_maxs.z,w.z)
if main_mins.x>1e8:
    main_mins,main_maxs=mins,maxs
center=(main_mins+main_maxs)/2
size=max(main_maxs.x-main_mins.x,main_maxs.y-main_mins.y,main_maxs.z-main_mins.z,10.0)
height=main_maxs.z-main_mins.z
width=main_maxs.x-main_mins.x
depth=main_maxs.y-main_mins.y

# ground / plinth
bpy.ops.mesh.primitive_plane_add(size=max(size*6,500),location=(center.x,center.y,mins.z-0.35))
ground=bpy.context.object; ground.name='Hero_Ground'
gmat=bpy.data.materials.new('Hero_Ground_Mat'); gmat.use_nodes=True
gb=gmat.node_tree.nodes.get('Principled BSDF'); gb.inputs['Base Color'].default_value=(0.035,0.034,0.031,1); gb.inputs['Roughness'].default_value=0.82
ground.data.materials.append(gmat)

# world dusk
world=bpy.data.worlds.new('Hero_World'); sc.world=world; world.use_nodes=True; nt=world.node_tree; nt.nodes.clear()
outn=nt.nodes.new('ShaderNodeOutputWorld'); bg=nt.nodes.new('ShaderNodeBackground'); sky=nt.nodes.new('ShaderNodeTexSky')
sky.sky_type='NISHITA'; sky.sun_elevation=math.radians(7.0); sky.sun_rotation=math.radians(118); sky.air_density=1.3; sky.dust_density=1.9
bg.inputs['Strength'].default_value=0.42; nt.links.new(sky.outputs['Color'],bg.inputs['Color']); nt.links.new(bg.outputs['Background'],outn.inputs['Surface'])

# lights
def area(name,loc,target,e,c,sz):
    d=bpy.data.lights.new(name,'AREA'); d.energy=e; d.color=c; d.shape='DISK'; d.size=sz
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
D=max(size,height)
area('Hero_Key',(center.x+D*0.9,center.y-D*1.1,center.z+height*0.8),(center.x,center.y,center.z+height*0.35),32000*(D/100)**2,(1.0,0.80,0.58),D*1.2)
area('Hero_Fill',(center.x-D*1.15,center.y-D*0.3,center.z+height*0.45),(center.x,center.y,center.z+height*0.25),16000*(D/100)**2,(0.45,0.64,1.0),D*1.7)
area('Hero_Rim',(center.x+D*0.2,center.y+D*1.2,center.z+height*0.9),(center.x,center.y,center.z+height*0.45),30000*(D/100)**2,(1.0,0.46,0.28),D*1.0)
sun=bpy.data.lights.new('Hero_Sun','SUN'); sun.energy=2.5; sun.color=(1.0,0.67,0.45); sun.angle=math.radians(3.5)
so=bpy.data.objects.new('Hero_Sun',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(57),math.radians(8),math.radians(35))

# camera fit
cd=bpy.data.cameras.new('Hero_Cam'); cam=bpy.data.objects.new('Hero_Cam',cd); sc.collection.objects.link(cam); sc.camera=cam
cd.lens=55; cd.sensor_fit='VERTICAL'; cd.clip_start=0.1; cd.clip_end=10000
dirv=Vector((0.62,-0.82,0.14)).normalized()
target=Vector((center.x,center.y,(mins.z+maxs.z)/2))
dist=max(height*1.8,width*1.4,depth*1.4,60)
corners=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box[:8]]
# filter only near model bbox to avoid ground; use bbox corners
corners=[Vector((x,y,z)) for x in (main_mins.x,main_maxs.x) for y in (main_mins.y,main_maxs.y) for z in (mins.z,maxs.z)]
for it in range(16):
    cam.location=center+dirv*dist
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    ndc=[world_to_camera_view(sc,cam,c) for c in corners]
    xmin=min(p.x for p in ndc); xmax=max(p.x for p in ndc); ymin=min(p.y for p in ndc); ymax=max(p.y for p in ndc)
    ext=max(xmax-xmin,ymax-ymin)
    if ext>0.82 or xmin<0.05 or xmax>0.95 or ymin<0.04 or ymax>0.96:
        dist*=1.18
    elif ext<0.68:
        dist*=0.88
    else:
        break
cam.location=center+dirv*dist
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=out_path
bpy.ops.render.render(write_still=True)
print('HERO_RENDERED',out_path,'dist',round(dist,1),'extent_fit_iter',it)
