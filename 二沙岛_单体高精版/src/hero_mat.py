"""高规格材质系统：全局 bevel 圆角 + 程序化微表面 + 玻璃粗糙度扰动。"""
import bpy

def _tree(name):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree

def pbr(name, base, rough=0.55, metal=0.0, emission=None, strength=0.0,
        bevel=0.035, bump=0.0, bump_scale=18.0, alpha=1.0, transmission=0.0,
        coat=0.0, aniso=0.0, color2=None, color_scale=1.0, color_detail=3.0):
    m, nt = _tree(name)
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['IOR'].default_value = 1.45
    bsdf.inputs['Alpha'].default_value = alpha
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = strength
    if coat:
        bsdf.inputs['Coat Weight'].default_value = coat
    if color2 is not None:
        ctex = nt.nodes.new('ShaderNodeTexNoise')
        ctex.inputs['Scale'].default_value = color_scale
        ctex.inputs['Detail'].default_value = color_detail
        ctex.inputs['Roughness'].default_value = 0.55
        cmix = nt.nodes.new('ShaderNodeMixRGB')
        cmix.blend_type = 'MIX'
        cmix.inputs['Color1'].default_value = (*base, 1.0)
        cmix.inputs['Color2'].default_value = (*color2, 1.0)
        nt.links.new(ctex.outputs['Fac'], cmix.inputs['Fac'])
        nt.links.new(cmix.outputs['Color'], bsdf.inputs['Base Color'])
    normal = None
    if bump > 0:
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 8.0
        tex.inputs['Roughness'].default_value = 0.6
        bmp = nt.nodes.new('ShaderNodeBump')
        bmp.inputs['Strength'].default_value = bump
        bmp.inputs['Distance'].default_value = 0.06
        nt.links.new(tex.outputs['Fac'], bmp.inputs['Height'])
        normal = bmp
    if bevel > 0:
        bev = nt.nodes.new('ShaderNodeBevel')
        bev.samples = 8
        bev.inputs['Radius'].default_value = bevel
        if normal is not None:
            mix = nt.nodes.new('ShaderNodeMixRGB')
            mix.blend_type = 'MIX'; mix.inputs['Fac'].default_value = 0.55
            nt.links.new(bev.outputs['Normal'], mix.inputs['Color1'])
            nt.links.new(normal.outputs['Normal'], mix.inputs['Color2'])
            nt.links.new(mix.outputs['Color'], bsdf.inputs['Normal'])
        else:
            nt.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
    elif normal is not None:
        nt.links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m

def glass(name, base=(0.085, 0.110, 0.130), rough=0.07, tint=(0.030, 0.045, 0.060), glow=0.8):
    """幕墙玻璃：低粗糙、带轻微粗糙度噪声，避免死板镜面。"""
    m, nt = _tree(name)
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    bsdf.inputs['Metallic'].default_value = 0.45
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['IOR'].default_value = 1.52
    bsdf.inputs['Emission Color'].default_value = (*tint, 1.0)
    bsdf.inputs['Emission Strength'].default_value = glow
    tex = nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 42.0
    tex.inputs['Detail'].default_value = 4.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.01, 0.01, 0.01, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.18, 0.18, 0.18, 1)
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Roughness'])
    bev = nt.nodes.new('ShaderNodeBevel'); bev.samples = 6; bev.inputs['Radius'].default_value = 0.02
    nt.links.new(bev.outputs['Normal'], bsdf.inputs['Normal'])
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return m

def lit(name, color=(1.0, 0.72, 0.40), strength=6.0, base=(0.6, 0.45, 0.28)):
    return pbr(name, base, rough=0.45, emission=color, strength=strength, bevel=0.01)
