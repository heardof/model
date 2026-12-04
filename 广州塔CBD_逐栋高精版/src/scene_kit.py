"""单体渲染通用场景：天空、日光、补光、远景剪影、相机、输出。"""
import bpy, math, random
from mathutils import Vector
import hero_mat as HM

def world_gradient(strength=1.0, horizon=(0.55, 0.33, 0.18), mid=(0.20, 0.19, 0.22), zenith=(0.03, 0.055, 0.13), zmax=0.42, horizon_pos=0.0, mid_pos=0.20):
    w = bpy.data.worlds.new('HeroWorld'); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.2
    mr.inputs['From Max'].default_value = 1.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position = horizon_pos; e[0].color = (*horizon, 1)
    e[1].position = mid_pos; e[1].color = (*mid, 1)
    e2 = ramp.color_ramp.elements.new(0.72); e2.color = (*zenith, 1)
    e3 = ramp.color_ramp.elements.new(1.0); e3.color = (zenith[0]*0.55, zenith[1]*0.6, zenith[2]*0.9, 1)
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

def sun(energy=4.0, elev=26, az=-42, color=(1.0, 0.72, 0.48), angle=2.5):
    d = bpy.data.lights.new('Sun', 'SUN'); d.energy = energy; d.color = color
    d.angle = math.radians(angle)
    o = bpy.data.objects.new('Sun', d); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(az))
    return o

def area(name, loc, target, energy, color, size, glossy=True):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color
    d.shape = 'RECTANGLE'; d.size = size[0]; d.size_y = size[1]
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_glossy = glossy
    return o

def ground(size=4000, color=(0.045, 0.050, 0.042), z=-0.6):
    m = HM.pbr('Kit_Ground', color, rough=0.9, bump=0.35, bump_scale=6)
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    o = bpy.context.active_object; o.name = 'Kit_Ground'; o.data.materials.append(m)
    return o

def backdrop(cx=0, cy=900, span=2600, seed=3, height=140):
    """远景城市剪影，避免背景空。"""
    rr = random.Random(seed)
    mpal = [HM.pbr('Kit_City', (0.175, 0.180, 0.195), rough=0.9, metal=0.0, bevel=0.0),
            HM.pbr('Kit_CityB', (0.30, 0.26, 0.22), rough=0.9, metal=0.0, bevel=0.0),
            HM.pbr('Kit_CityC', (0.24, 0.27, 0.30), rough=0.9, metal=0.0, bevel=0.0),
            HM.pbr('Kit_CityD', (0.36, 0.30, 0.22), rough=0.9, metal=0.0, bevel=0.0),
            HM.pbr('Kit_CityE', (0.28, 0.22, 0.19), rough=0.9, metal=0.0, bevel=0.0)]
    glow = HM.lit('Kit_CityGlow', (1.0, 0.74, 0.46), 1.4)
    verts = []; faces = []; gverts = []; gfaces = []
    import bmesh
    for i in range(46):
        x = cx + rr.uniform(-span / 2, span / 2)
        y = cy + rr.uniform(-260, 260)
        w = rr.uniform(30, 80); d = rr.uniform(30, 80)
        h = rr.uniform(30, height)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2 - 0.5))
        o = bpy.context.active_object; o.scale = (w, d, h); o.data.materials.append(mpal[rr.randrange(len(mpal))])
        o.name = 'BD%02d' % i
        for k in range(3, int(h // 8)):
            if rr.random() < 0.18:
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y - d / 2 - 0.2, k * 6))
                g = bpy.context.active_object; g.scale = (w * 0.7, 0.4, 1.6); g.data.materials.append(glow)
                g.name = 'BDG%02d_%d' % (i, k)

def camera(loc, target, lens=55, sensor=36, name='HeroCam'):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_width = sensor
    d.clip_start = 0.5; d.clip_end = 30000
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o

def settings(W, H, samples=120, exposure=0.15, look='AgX - Medium High Contrast', mist=None):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.resolution_x = W; sc.render.resolution_y = H
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = look
    sc.view_settings.exposure = exposure
    if mist:
        start, depth, haze, strength = mist
        w = sc.world
        w.mist_settings.start = start
        w.mist_settings.depth = depth
        w.mist_settings.falloff = 'QUADRATIC'
        sc.view_layers[0].use_pass_mist = True
        sc.use_nodes = True
        nt = sc.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        rl = nt.nodes.new('CompositorNodeRLayers')
        mv = nt.nodes.new('CompositorNodeMapValue')
        mv.inputs['Value'].default_value = strength
        mix = nt.nodes.new('CompositorNodeMixRGB')
        mix.blend_type = 'MIX'
        mix.inputs[2].default_value = (*haze, 1)
        comp = nt.nodes.new('CompositorNodeComposite')
        nt.links.new(rl.outputs['Mist'], mv.inputs['Value'])
        nt.links.new(mv.outputs['Value'], mix.inputs['Fac'])
        nt.links.new(rl.outputs['Image'], mix.inputs[1])
        nt.links.new(mix.outputs[0], comp.inputs['Image'])
