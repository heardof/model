#!/usr/bin/env python3
"""
Canton Tower — 1:1 parametric reconstruction.
All dimensions in metres, Z up, tower axis at world origin.

Coordinate basis:
  -10 m  base ellipse: 80 x 60 m
  278.8 m waist ellipse: 27.5 x 20.65 m
  450 m  roof ellipse: 54 x 40.5 m
  600 m  antenna tip
The facade is a ruled/twisted elliptic lattice: 24 steel columns,
46 ring beams, 1104 diagonal braces.
"""

import bpy
import bmesh
import math
import os
import json
from mathutils import Vector

ROOT = "/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower"
OUT = os.path.join(ROOT, "out")
RENDER_DIR = os.path.join(OUT, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

# --------------------------------------------------------------------------
# Scene bootstrap
# --------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 8
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = 0.55
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

# Collections
tower_col = bpy.data.collections.new('CantonTower')
ground_col = bpy.data.collections.new('Site')
light_col = bpy.data.collections.new('Lighting')
cam_col = bpy.data.collections.new('Cameras')
for c in (tower_col, ground_col, light_col, cam_col):
    scene.collection.children.link(c)

# --------------------------------------------------------------------------
# Materials
# --------------------------------------------------------------------------
def material(name, color, metallic=0.0, roughness=0.45, transmission=0.0,
             emission=None, emission_strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    def setin(key, val):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = val
    setin('Base Color', (*color, 1.0))
    setin('Metallic', metallic)
    setin('Roughness', roughness)
    setin('IOR', 1.45)
    setin('Transmission Weight', transmission)
    setin('Coat Weight', coat)
    if emission is not None:
        setin('Emission Color', (*emission, 1.0))
        setin('Emission Strength', emission_strength)
    return m

MAT_STEEL = material('Steel_white', (0.64, 0.70, 0.76), metallic=0.72, roughness=0.28)
MAT_STEEL_EDGE = material('Steel_edge', (0.78, 0.81, 0.84), metallic=0.62, roughness=0.24)
MAT_STEEL_DARK = material('Steel_dark', (0.23, 0.27, 0.30), metallic=0.72, roughness=0.34)
MAT_GLASS = material('Glass_dark', (0.035, 0.085, 0.105), metallic=0.45, roughness=0.10, transmission=0.15)
MAT_GLASS_BAND = material('Glass_band', (0.030, 0.070, 0.085), metallic=0.35, roughness=0.16, transmission=0.24)
MAT_CONCRETE = material('Concrete', (0.50, 0.52, 0.52), roughness=0.58)
MAT_CONCRETE_LIGHT = material('Concrete_light', (0.56, 0.58, 0.56), roughness=0.62)
MAT_GROUND = material('Ground', (0.18, 0.21, 0.24), roughness=0.36, metallic=0.07)
MAT_RED = material('Aviation_red', (0.55, 0.035, 0.025), metallic=0.4, roughness=0.38)
MAT_WHITE = material('White_paint', (0.84, 0.86, 0.87), metallic=0.15, roughness=0.42)
MAT_CAPSULE = material('Capsule_glass', (0.62, 0.74, 0.78), metallic=0.18, roughness=0.08, transmission=0.40,
                    emission=(1.0, 0.52, 0.25), emission_strength=0.85)
MAT_WARM = material('Warm_light', (0.8, 0.35, 0.12), metallic=0.1, roughness=0.4,
                    emission=(1.0, 0.30, 0.06), emission_strength=3.0)
MAT_LIGHT_RED = material('Red_light', (0.9, 0.02, 0.01), emission=(1.0, 0.012, 0.005), emission_strength=12.0, roughness=0.3)

# --------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------
def link(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

def make_curve(name, splines, bevel, mat, cyclic=False, bevel_res=1):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 1
    cu.bevel_depth = bevel
    cu.bevel_resolution = bevel_res
    cu.fill_mode = 'FULL'
    cu.use_fill_caps = True
    for pts in splines:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (q[0], q[1], q[2], 1.0)
        sp.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, cu)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

def make_tube_mesh(name, paths, radii, mat, sides=8, caps=True):
    verts, faces = [], []
    for path, rads in zip(paths, radii):
        if isinstance(rads, (int, float)):
            rads = [rads] * len(path)
        base = len(verts)
        for p, r in zip(path, rads):
            # horizontal ring; adequate for near-vertical tower members
            for s in range(sides):
                a = 2 * math.pi * s / sides
                verts.append((p[0] + r * math.cos(a), p[1] + r * math.sin(a), p[2]))
        n = len(path)
        for j in range(n - 1):
            for s in range(sides):
                s2 = (s + 1) % sides
                v0 = base + j * sides + s
                v1 = base + j * sides + s2
                v2 = base + (j + 1) * sides + s2
                v3 = base + (j + 1) * sides + s
                faces.append((v0, v1, v2, v3))
        if caps:
            # end caps
            for end, zsign in ((0, -1), (n - 1, 1)):
                center = len(verts)
                p = path[end]
                verts.append((p[0], p[1], p[2] + zsign * 0.001))
                for s in range(sides):
                    s2 = (s + 1) % sides
                    if end == 0:
                        faces.append((base + s2, base + s, center))
                    else:
                        faces.append((base + end * sides + s, base + end * sides + s2, center))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

def ellipse_points(a, b, z, phi, n=96, clockwise=False):
    pts = []
    for k in range(n):
        ang = 2 * math.pi * k / n
        if clockwise:
            ang = -ang
        pts.append((a * math.cos(ang + phi), b * math.sin(ang + phi), z))
    return pts

def shell_mesh(name, z0, z1, a, b, phi, mat, segments=64, levels=12, inset=1.0):
    """Closed-ish elliptical side surface (no caps)."""
    verts, faces = [], []
    for j in range(levels + 1):
        z = z0 + (z1 - z0) * j / levels
        # a,b,phi are callable or constants
        aa = a(z) if callable(a) else a
        bb = b(z) if callable(b) else b
        pp = phi(z) if callable(phi) else phi
        for k in range(segments):
            ang = 2 * math.pi * k / segments
            verts.append((aa * inset * math.cos(ang + pp),
                          bb * inset * math.sin(ang + pp), z))
    for j in range(levels):
        for k in range(segments):
            k2 = (k + 1) % segments
            v0 = j * segments + k
            v1 = j * segments + k2
            v2 = (j + 1) * segments + k2
            v3 = (j + 1) * segments + k
            faces.append((v0, v1, v2, v3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

def ellipse_disc(name, a, b, z, thickness, mat, segments=96, phi=0.0, center=(0, 0)):
    """Flat elliptical disc with thickness."""
    verts, faces = [], []
    for side, zz in ((0, z), (1, z + thickness)):
        # boundary
        for k in range(segments):
            ang = 2 * math.pi * k / segments
            verts.append((center[0] + a * math.cos(ang + phi),
                          center[1] + b * math.sin(ang + phi), zz))
    n = segments
    # side quads
    for k in range(segments):
        k2 = (k + 1) % n
        faces.append((k, k2, n + k2, n + k))
    # top/bottom ngon-ish fans with center
    for side in (0, 1):
        c = len(verts)
        verts.append((center[0], center[1], z + thickness * side))
        for k in range(n):
            k2 = (k + 1) % n
            if side == 0:
                faces.append((c, k2, k))
            else:
                faces.append((c, n + k, n + k2))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

def make_prism_mesh(name, points, radius, height, mat, sides=8):
    verts, faces = [], []
    for p in points:
        base = len(verts)
        for dz in (-height / 2, height / 2):
            for s in range(sides):
                a = 2 * math.pi * s / sides
                verts.append((p[0] + radius * math.cos(a), p[1] + radius * math.sin(a), p[2] + dz))
        for s in range(sides):
            s2 = (s + 1) % sides
            faces.append((base + s, base + s2, base + sides + s2, base + sides + s))
        faces.append(tuple(base + s for s in range(sides - 1, -1, -1)))
        faces.append(tuple(base + sides + s for s in range(sides)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

def spiral_ribbon(name, z0, z1, turns, a, b, width, mat, steps=240, thick=0.12):
    verts, faces = [], []
    for k in range(steps + 1):
        u = k / steps
        z = z0 + (z1 - z0) * u
        ang = 2 * math.pi * turns * u
        # radial ribbon around core
        for r in (a, a + width):
            for zz in (z, z + thick):
                verts.append((r * math.cos(ang), b * math.sin(ang), zz))
    # faces between inner/outer strips and thickness
    for k in range(steps):
        base0 = k * 8
        base1 = (k + 1) * 8
        # top face: indices [inner z+, outer z+] => 1,5? layout r then z
        # layout: r0 z0, r0 z1, r1 z0, r1 z1 for each k -> 4 per step not 8
    # rebuild simpler layout
    verts = []
    for k in range(steps + 1):
        u = k / steps
        z = z0 + (z1 - z0) * u
        ang = 2 * math.pi * turns * u
        p0 = (a * math.cos(ang), b * math.sin(ang), z)
        p1 = ((a + width) * math.cos(ang), (b + width) * math.sin(ang), z)
        p2 = (p0[0], p0[1], z + thick)
        p3 = (p1[0], p1[1], z + thick)
        verts.extend([p0, p1, p2, p3])
    for k in range(steps):
        b0 = k * 4
        b1 = (k + 1) * 4
        # top/bottom/side faces
        faces.append((b0 + 2, b0 + 3, b1 + 3, b1 + 2))  # top
        faces.append((b0 + 0, b1 + 0, b1 + 1, b0 + 1))  # bottom
        faces.append((b0 + 0, b0 + 2, b1 + 2, b1 + 0))  # inner side
        faces.append((b0 + 1, b1 + 1, b1 + 3, b0 + 3))  # outer side
    # end caps
    faces.append((0, 1, 3, 2))
    last = steps * 4
    faces.append((last + 2, last + 3, last + 1, last + 0))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(); mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    tower_col.objects.link(obj)
    return obj

# --------------------------------------------------------------------------
# Tower profile
# --------------------------------------------------------------------------
Z_BASE = -10.0
Z_TOP = 450.0
Z_WAIST = 278.8
T_WAIST = (Z_WAIST - Z_BASE) / (Z_TOP - Z_BASE)

A_BASE, B_BASE = 80.0 / 2.0, 60.0 / 2.0          # 40, 30
A_WAIST, B_WAIST = 27.5 / 2.0, 20.65 / 2.0       # 13.75, 10.325
A_TOP, B_TOP = 54.0 / 2.0, 40.5 / 2.0            # 27, 20.25
TWIST = math.radians(135.0)                      # upper ellipse relative to base, official 135°

def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)

def profile(t):
    """Return z,a,b,phi for t in [0,1] over -10..450."""
    t = max(0.0, min(1.0, t))
    z = Z_BASE + (Z_TOP - Z_BASE) * t
    if t <= T_WAIST:
        u = t / T_WAIST
        s = smoothstep(u)
        a = A_BASE + (A_WAIST - A_BASE) * s
        b = B_BASE + (B_WAIST - B_BASE) * s
    else:
        u = (t - T_WAIST) / (1.0 - T_WAIST)
        s = smoothstep(u)
        a = A_WAIST + (A_TOP - A_WAIST) * s
        b = B_WAIST + (B_TOP - B_WAIST) * s
    # rotation increases continuously; linear in t keeps columns close to ruled lines
    phi = TWIST * t
    return z, a, b, phi

def prof_z(z):
    t = (z - Z_BASE) / (Z_TOP - Z_BASE)
    return profile(t)

# 46 ring levels, force exact waist level
LEVELS = [j / 45.0 for j in range(46)]
waist_idx = min(range(len(LEVELS)), key=lambda i: abs(LEVELS[i] - T_WAIST))
LEVELS[waist_idx] = T_WAIST
# ensure exact top/base
LEVELS[0] = 0.0
LEVELS[-1] = 1.0
LEVEL_DATA = [profile(t) for t in LEVELS]

RING_N = 24
RING_PTS = []
for z, a, b, phi in LEVEL_DATA:
    pts = []
    for i in range(RING_N):
        ang = 2 * math.pi * i / RING_N + phi
        pts.append((a * math.cos(ang), b * math.sin(ang), z))
    RING_PTS.append(pts)

# --------------------------------------------------------------------------
# 24 steel columns (outer lattice)
# --------------------------------------------------------------------------
column_paths = []
column_radii = []
for i in range(RING_N):
    path = [RING_PTS[j][i] for j in range(len(LEVEL_DATA))]
    column_paths.append(path)
    column_radii.append([0.95 - 0.37 * (j / (len(LEVEL_DATA) - 1)) for j in range(len(LEVEL_DATA))])
make_tube_mesh('外筒_24根钢柱', column_paths, column_radii, MAT_STEEL, sides=10)

# --------------------------------------------------------------------------
# 46 ring beams
# --------------------------------------------------------------------------
ring_splines = []
for z, a, b, phi in LEVEL_DATA:
    ring_splines.append(ellipse_points(a, b, z, phi, n=96))
rings_obj = make_curve('外筒_46道环梁', ring_splines, 0.32, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)

# --------------------------------------------------------------------------
# 1104 diagonal braces: one per bay per ring gap + 24 extra at waist
# --------------------------------------------------------------------------
diag_splines = []
for j in range(len(LEVEL_DATA) - 1):
    for i in range(RING_N):
        if (j + i) % 2 == 0:
            p1 = RING_PTS[j][i]
            p2 = RING_PTS[j + 1][(i + 1) % RING_N]
        else:
            p1 = RING_PTS[j][(i + 1) % RING_N]
            p2 = RING_PTS[j + 1][i]
        diag_splines.append([p1, p2])
# extra opposite diagonals at the waist gap: 24 -> exactly 1104
for i in range(RING_N):
    p1 = RING_PTS[waist_idx][(i + 1) % RING_N]
    p2 = RING_PTS[waist_idx + 1][i]
    diag_splines.append([p1, p2])
make_curve('外筒_1104根斜撑', diag_splines, 0.145, MAT_STEEL_EDGE, bevel_res=1)
# welded node collars at each column/ring intersection
node_pts = [p for ring in RING_PTS for p in ring]
make_prism_mesh('外筒_节点连接板', node_pts, 0.24, 0.34, MAT_STEEL_DARK, sides=8)


# --------------------------------------------------------------------------
# Core tube: reinforced-concrete/glass core, 14 x 17 m
# --------------------------------------------------------------------------
CORE_A, CORE_B = 17.0 / 2.0, 14.0 / 2.0
core_obj = shell_mesh('核心筒_17x14m', -10.0, 454.0, CORE_A, CORE_B, 0.0,
                      MAT_GLASS, segments=72, levels=36, inset=1.0)
# core horizontal floor bands
core_bands = []
for k in range(31):
    z = -8 + k * 14.8
    core_bands.append(ellipse_points(CORE_A + 0.08, CORE_B + 0.08, z, 0.0, n=64))
make_curve('核心筒_楼层环带', core_bands, 0.075, MAT_STEEL_DARK, cyclic=True, bevel_res=1)
# core vertical mullions
core_mullions = []
for i in range(16):
    ang = 2 * math.pi * i / 16
    p0 = (CORE_A * math.cos(ang), CORE_B * math.sin(ang), -10)
    p1 = (CORE_A * math.cos(ang), CORE_B * math.sin(ang), 454)
    core_mullions.append([p0, p1])
make_curve('核心筒_竖向线条', core_mullions, 0.055, MAT_STEEL_EDGE, bevel_res=1)
# exposed tower base: 24 steel shoes and an elliptical foundation collar
t_ground = (0.0 - Z_BASE) / (Z_TOP - Z_BASE)
zg, ag, bg, phig = profile(t_ground)
base_shoes = []
for i in range(RING_N):
    ang = 2 * math.pi * i / RING_N + phig
    base_shoes.append((ag * math.cos(ang), bg * math.sin(ang), 0.62))
make_prism_mesh('塔基_24个柱脚', base_shoes, 1.35, 0.70, MAT_STEEL_DARK, sides=10)
foundation = []
for k in range(128):
    ang = 2 * math.pi * k / 128
    foundation.append(((ag + 1.0) * math.cos(ang), (bg + 1.0) * math.sin(ang), 0.30))
make_curve('塔基_基础环梁', [foundation], 0.42, MAT_CONCRETE, cyclic=True, bevel_res=2)

# internal spiral skywalk, 325 -> 488 m
spiral_ribbon('内部_螺旋云梯', 325.0, 450.0, 3.2, CORE_A + 1.0, CORE_B + 1.0,
              1.35, MAT_STEEL_EDGE, steps=300, thick=0.10)
# its outer handrail (a thin white line)
sky_rail = []
for k in range(301):
    u = k / 300
    z = 325.0 + (450.0 - 325.0) * u
    ang = 2 * math.pi * 3.2 * u
    sky_rail.append(((CORE_A + 1.0 + 1.35) * math.cos(ang),
                     (CORE_B + 1.0 + 1.35) * math.sin(ang), z + 1.05))
make_curve('内部_螺旋云梯扶手', [sky_rail], 0.055, MAT_STEEL_EDGE, bevel_res=1)


# --------------------------------------------------------------------------
# Five closed functional zones + top function band
# --------------------------------------------------------------------------
ZONES = [
    (0.0, 32.0),
    (84.0, 116.0),
    (147.0, 168.0),
    (334.0, 355.0),
    (407.0, 433.0),
    (450.0, 454.0),
]
zone_rims = []
for idx, (z0, z1) in enumerate(ZONES):
    # radius interpolation function for shell
    def aa(z, z0=z0, z1=z1):
        return prof_z(z)[1]
    def bb(z, z0=z0, z1=z1):
        return prof_z(z)[2]
    def pp(z, z0=z0, z1=z1):
        return prof_z(z)[3]
    shell_mesh(f'功能区_{idx+1}_幕墙', z0, z1, aa, bb, pp, MAT_GLASS_BAND,
               segments=72, levels=max(2, int((z1 - z0) / 8)), inset=0.93)
    # white perimeter rims at both edges, slightly larger than glass
    for zz in (z0, z1):
        _, a, b, phi = prof_z(zz)
        zone_rims.append(ellipse_points(a + 0.10, b + 0.10, zz, phi, n=96))
make_curve('功能区_环形边框', zone_rims, 0.22, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)
# subtle warm interior edges behind the glass zones
warm_zone_rings = []
for idx, (z0, z1) in enumerate(ZONES):
    for zz in (z0 + 0.35, z1 - 0.35):
        _, a, b, phi = prof_z(zz)
        warm_zone_rings.append(ellipse_points(a * 0.86, b * 0.86, zz, phi, n=96))
make_curve('功能区_暖色灯带', warm_zone_rings, 0.055, MAT_WARM, cyclic=True, bevel_res=1)

# base lobby warm ring
lobby_warm = []
for k in range(128):
    ang = 2 * math.pi * k / 128
    lobby_warm.append((43.9 * math.cos(ang), 33.9 * math.sin(ang), 0.95))
make_curve('塔基_裙房暖色灯带', [lobby_warm], 0.065, MAT_WARM, cyclic=True, bevel_res=1)


# vertical mullions on closed zones
zone_mullions = []
for z0, z1 in ZONES:
    for i in range(24):
        ang = 2 * math.pi * i / 24
        for zz in (z0, z1):
            _, a, b, phi = prof_z(zz)
            ang2 = ang + phi
            p = (a * 0.93 * math.cos(ang2), b * 0.93 * math.sin(ang2), zz)
            if zz == z0:
                p0 = p
            else:
                p1 = p
        zone_mullions.append([p0, p1])
make_curve('功能区_竖向幕墙分格', zone_mullions, 0.045, MAT_STEEL_EDGE, bevel_res=1)

# --------------------------------------------------------------------------
# Crown, roof deck, ferris wheel
# --------------------------------------------------------------------------
# Roof deck at 450 m
ellipse_disc('塔顶_450m平台', A_TOP + 1.2, B_TOP + 1.2, 450.0, 0.35,
             MAT_STEEL_DARK, segments=96, phi=PROFILE_TOP_PHI if False else profile(1.0)[3])
# shallow crown ring / roof lip
_, at, bt, pt = profile(1.0)
crown_splines = [ellipse_points(at + 1.0, bt + 1.0, 450.5, pt, n=96),
                 ellipse_points(at + 1.4, bt + 1.4, 452.0, pt, n=96),
                 ellipse_points(at + 0.4, bt + 0.4, 454.0, pt, n=96)]
make_curve('塔顶_冠部环梁', crown_splines, 0.35, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)
# radial crown beams
crown_radials = []
for i in range(24):
    ang = 2 * math.pi * i / 24 + pt
    p0 = (CORE_A * math.cos(ang), CORE_B * math.sin(ang), 450.2)
    p1 = ((at + 0.6) * math.cos(ang), (bt + 0.6) * math.sin(ang), 450.8)
    crown_radials.append([p0, p1])
make_curve('塔顶_径向梁', crown_radials, 0.11, MAT_STEEL_DARK, bevel_res=1)

# 450 m observation deck railing
rail_450 = []
for i in range(96):
    ang = 2 * math.pi * i / 96 + pt
    rail_450.append(((at + 1.0) * math.cos(ang), (bt + 1.0) * math.sin(ang), 450.8))
make_curve('450m观景台_栏杆', [rail_450], 0.055, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)
rail_posts = []
for i in range(48):
    ang = 2 * math.pi * i / 48 + pt
    x, y = (at + 1.0) * math.cos(ang), (bt + 1.0) * math.sin(ang)
    rail_posts.append([(x, y, 450.35), (x, y, 451.65)])
make_curve('450m观景台_栏杆立柱', rail_posts, 0.035, MAT_STEEL_EDGE, bevel_res=1)

# Ferris wheel: 45 m diameter, 16 capsules
WHEEL_A, WHEEL_B = 28.4, 22.3
WHEEL_Z = 452.2
wheel_tracks = []
for dz in (-0.55, 0.55):
    track = []
    for k in range(128):
        ang = 2 * math.pi * k / 128 + pt
        track.append((WHEEL_A * math.cos(ang), WHEEL_B * math.sin(ang), WHEEL_Z + dz))
    wheel_tracks.append(track)
make_curve('摩天轮_双轨道', wheel_tracks, 0.30, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)
capsule_splines = []
for i in range(16):
    ang = 2 * math.pi * i / 16 + pt
    x, y = WHEEL_A * math.cos(ang), WHEEL_B * math.sin(ang)
    z = WHEEL_Z + 0.5
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.85,
                                        location=(x, y, z))
    cap = bpy.context.object
    cap.name = f'摩天轮_球舱_{i+1:02d}'
    cap.scale = (1.0, 1.0, 1.15)
    cap.data.materials.append(MAT_CAPSULE)
    tower_col.objects.link(cap)
    # white capsule rim
    bpy.ops.mesh.primitive_torus_add(major_radius=1.78, minor_radius=0.075,
                                     major_segments=16, minor_segments=6,
                                     location=(x, y, z + 0.1))
    rim = bpy.context.object
    rim.name = f'摩天轮_舱框_{i+1:02d}'
    rim.data.materials.append(MAT_WHITE)
    tower_col.objects.link(rim)
    # small white underframe
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.45,
                                        location=(x, y, z - 1.75))
    seat = bpy.context.object
    seat.name = f'摩天轮_舱座_{i+1:02d}'
    seat.data.materials.append(MAT_WHITE)
    tower_col.objects.link(seat)
    # support from crown ring to capsule
    capsule_splines.append([(x, y, WHEEL_Z - 1.0), (x, y, 451.2)])
make_curve('摩天轮_轨道支撑', capsule_splines, 0.045, MAT_STEEL_DARK, bevel_res=1)

# Crown cage 450 -> 454 m: the lattice flares into the antenna base
crown_paths = []
for i in range(RING_N):
    ang0 = 2 * math.pi * i / RING_N + profile(1.0)[3]
    ang1 = ang0 + math.radians(2.0)
    p0 = ((A_TOP + 0.35) * math.cos(ang0), (B_TOP + 0.35) * math.sin(ang0), 450.0)
    p1 = ((A_TOP + 1.75) * math.cos(ang1), (B_TOP + 1.55) * math.sin(ang1), 454.0)
    crown_paths.append([p0, p1])
make_tube_mesh('塔冠_24根外柱', crown_paths, [0.42, 0.38], MAT_STEEL, sides=8)
crown_top = []
for k in range(96):
    ang = 2 * math.pi * k / 96 + profile(1.0)[3]
    crown_top.append(((A_TOP + 1.75) * math.cos(ang), (B_TOP + 1.55) * math.sin(ang), 454.0))
make_curve('塔冠_顶环', [crown_top], 0.20, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)
ellipse_disc('塔冠_顶板', A_TOP + 1.6, B_TOP + 1.4, 454.0, 0.25, MAT_STEEL_DARK, segments=96)

# --------------------------------------------------------------------------
# Antenna mast 454 -> 600 m
# --------------------------------------------------------------------------
# lower lattice mast 454-488
lower_mast_paths = []
for i in range(8):
    ang = 2 * math.pi * i / 8
    path = []
    for j in range(9):
        z = 454 + (488 - 454) * j / 8
        r = 5.8 - 1.3 * (j / 8)
        path.append((r * math.cos(ang + pt), r * math.sin(ang + pt), z))
    lower_mast_paths.append(path)
make_tube_mesh('天线_下部格构柱', lower_mast_paths, [0.24] * 9, MAT_STEEL_EDGE, sides=8)
lower_rings = []
for j in range(7):
    z = 454 + (488 - 454) * j / 6
    r = 5.8 - 1.3 * (j / 6)
    lower_rings.append(ellipse_points(r, r, z, 0.0, n=48))
make_curve('天线_下部环梁', lower_rings, 0.15, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)
# lower cross braces
lower_braces = []
for j in range(2, 7):
    z0 = 454 + (488 - 454) * (j - 2) / 6
    z1 = 454 + (488 - 454) * (j - 1) / 6
    r0 = 5.8 - 1.3 * ((j - 2) / 6)
    r1 = 5.8 - 1.3 * ((j - 1) / 6)
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        a1 = 2 * math.pi * (i + 1) / 8
        lower_braces.append([(r0 * math.cos(a0), r0 * math.sin(a0), z0),
                             (r1 * math.cos(a1), r1 * math.sin(a1), z1)])
make_curve('天线_下部斜撑', lower_braces, 0.10, MAT_STEEL_EDGE, bevel_res=1)

# 488 m outdoor deck
ellipse_disc('488m户外观景台', 9.6, 9.6, 488.0, 0.38, MAT_STEEL_EDGE, segments=96)
# warm edge strip on 488 deck
warm_488 = []
for k in range(96):
    ang = 2 * math.pi * k / 96
    warm_488.append((9.45 * math.cos(ang), 9.45 * math.sin(ang), 488.4))
make_curve('488m观景台_暖光灯带', [warm_488], 0.10, MAT_WARM, cyclic=True, bevel_res=1)
deck_rail = []
for k in range(96):
    ang = 2 * math.pi * k / 96
    deck_rail.append((9.5 * math.cos(ang), 9.5 * math.sin(ang), 488.8))
make_curve('488m观景台_栏杆', [deck_rail], 0.05, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)
deck_posts = []
for i in range(32):
    ang = 2 * math.pi * i / 32
    deck_posts.append([(9.5 * math.cos(ang), 9.5 * math.sin(ang), 488.2),
                       (9.5 * math.cos(ang), 9.5 * math.sin(ang), 489.5)])
make_curve('488m观景台_立柱', deck_posts, 0.03, MAT_STEEL_EDGE, bevel_res=1)

# antenna lattice cage 488 -> 520 m around the solid mast
cage_paths = []
for i in range(8):
    ang = 2 * math.pi * i / 8
    path = []
    for j in range(5):
        z = 488.0 + (520.0 - 488.0) * j / 4
        r = 3.9 - 0.9 * (j / 4)
        path.append((r * math.cos(ang), r * math.sin(ang), z))
    cage_paths.append(path)
make_tube_mesh('天线_上段格构柱', cage_paths, [0.16] * 5, MAT_STEEL_EDGE, sides=8)
cage_rings = []
for j in range(5):
    z = 488.0 + (520.0 - 488.0) * j / 4
    r = 3.9 - 0.9 * (j / 4)
    cage_rings.append(ellipse_points(r, r, z, 0.0, n=48))
make_curve('天线_上段环梁', cage_rings, 0.09, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)
cage_braces = []
for j in range(4):
    z0 = 488.0 + (520.0 - 488.0) * j / 4
    z1 = 488.0 + (520.0 - 488.0) * (j + 1) / 4
    r0 = 3.9 - 0.9 * (j / 4)
    r1 = 3.9 - 0.9 * ((j + 1) / 4)
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        a1 = 2 * math.pi * (i + 1) / 8
        cage_braces.append([(r0 * math.cos(a0), r0 * math.sin(a0), z0),
                            (r1 * math.cos(a1), r1 * math.sin(a1), z1)])
make_curve('天线_上段斜撑', cage_braces, 0.055, MAT_STEEL_EDGE, bevel_res=1)

# upper mast 488-600: 12 tapered red/white sections
MAST_TOP = 600.0
mast_bottom, mast_top = 488.0, 600.0
mast_sections = 12
for i in range(mast_sections):
    z0 = mast_bottom + (mast_top - mast_bottom) * i / mast_sections
    z1 = mast_bottom + (mast_top - mast_bottom) * (i + 1) / mast_sections
    r0 = 3.0 + (1.0 - 3.0) * (i / mast_sections)
    r1 = 3.0 + (1.0 - 3.0) * ((i + 1) / mast_sections)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r0, radius2=r1,
                                    depth=(z1 - z0), location=(0, 0, (z0 + z1) / 2))
    sec = bpy.context.object
    sec.name = f'天线_分段_{i+1:02d}'
    sec.data.materials.append(MAT_RED if i % 2 == 0 else MAT_WHITE)
    tower_col.objects.link(sec)
    # collar
    collar = []
    rr = r1 + 0.10
    for k in range(48):
        ang = 2 * math.pi * k / 48
        collar.append((rr * math.cos(ang), rr * math.sin(ang), z1))
    # collect all collars after loop
    if i == 0:
        mast_collars = []
    mast_collars.append(collar)
make_curve('天线_分段环箍', mast_collars, 0.07, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)

# top cap and red aviation obstruction lights
# antenna service platforms and side obstruction lights
for z, rr in ((520.0, 2.55), (556.0, 1.95), (588.0, 1.45)):
    ellipse_disc(f'天线_平台_{int(z)}', rr, rr, z, 0.18, MAT_STEEL_EDGE, segments=48)
    ring = []
    for k in range(48):
        ang = 2 * math.pi * k / 48
        ring.append(((rr + 0.15) * math.cos(ang), (rr + 0.15) * math.sin(ang), z + 0.55))
    make_curve(f'天线_平台栏杆_{int(z)}', [ring], 0.035, MAT_STEEL_EDGE, cyclic=True, bevel_res=1)

bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.9,
                                    location=(0, 0, 599.1))
tip = bpy.context.object
tip.name = '天线_顶端航空灯'
tip.data.materials.append(MAT_LIGHT_RED)
tower_col.objects.link(tip)
for z, rr in ((488.0, 3.95), (520.0, 2.45), (556.0, 1.95), (588.0, 1.28)):
    for k in range(4):
        ang = 2 * math.pi * k / 4
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.26,
                                            location=(rr * math.cos(ang), rr * math.sin(ang), z))
        light = bpy.context.object
        light.name = f'航空障碍灯_{int(z)}m_{k}'
        light.data.materials.append(MAT_LIGHT_RED)
        tower_col.objects.link(light)

# --------------------------------------------------------------------------
# Site / plaza
# --------------------------------------------------------------------------
# ground plane
bpy.ops.mesh.primitive_plane_add(size=1800, location=(0, 0, 0))
ground = bpy.context.object
ground.name = '场地_地面'
ground.data.materials.append(MAT_GROUND)
link(ground, ground_col)

# three concentric plaza steps and deck
ellipse_disc('广场_台阶1', 148, 112, 0.00, 0.18, MAT_CONCRETE, segments=128)
link(bpy.data.objects['广场_台阶1'], ground_col)
ellipse_disc('广场_台阶2', 130, 98, 0.18, 0.16, MAT_CONCRETE_LIGHT, segments=128)
link(bpy.data.objects['广场_台阶2'], ground_col)
ellipse_disc('广场_主台', 112, 84, 0.34, 0.14, MAT_CONCRETE, segments=128)
link(bpy.data.objects['广场_主台'], ground_col)
# base lobby glass drum
shell_mesh('塔基_玻璃裙房', 0.45, 8.0, 44.0, 34.0, 0.0, MAT_GLASS_BAND,
           segments=72, levels=6, inset=1.0)
base_canopy = []
for k in range(128):
    ang = 2 * math.pi * k / 128
    base_canopy.append((44.2 * math.cos(ang), 34.2 * math.sin(ang), 8.2))
make_curve('塔基_裙房檐口', [base_canopy], 0.18, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)
# elliptical rings on plaza
plaza_rings = []
for r in (48, 70, 96, 116):
    plaza_rings.append(ellipse_points(r, r * 0.76, 0.50, 0.0, n=96))
make_curve('广场_铺装环线', plaza_rings, 0.018, MAT_STEEL_DARK, cyclic=True, bevel_res=0)
link(bpy.data.objects['广场_铺装环线'], ground_col)
# radial paving lines
plaza_lines = []
for i in range(24):
    ang = 2 * math.pi * i / 24
    plaza_lines.append([(48 * math.cos(ang), 36 * math.sin(ang), 0.50),
                        (112 * math.cos(ang), 85 * math.sin(ang), 0.50)])
make_curve('广场_放射铺装', plaza_lines, 0.012, MAT_STEEL_DARK, bevel_res=0)
link(bpy.data.objects['广场_放射铺装'], ground_col)

# low base lobby ring: a calm glass plinth just outside the tower base
base_ring = []
for k in range(128):
    ang = 2 * math.pi * k / 128
    base_ring.append((41.5 * math.cos(ang), 31.5 * math.sin(ang), 0.30))
make_curve('塔基_玻璃裙房檐口', [base_ring], 0.22, MAT_STEEL_EDGE, cyclic=True, bevel_res=2)

# --------------------------------------------------------------------------
# Lighting / world
# --------------------------------------------------------------------------
world = bpy.data.worlds.new('Sky')
world.use_nodes = True
scene.world = world
nt = world.node_tree
nodes, links = nt.nodes, nt.links
nodes.clear()
out = nodes.new('ShaderNodeOutputWorld')
bg = nodes.new('ShaderNodeBackground')
sky = nodes.new('ShaderNodeTexSky')
sky.sky_type = 'NISHITA'
sky.sun_disc = False
sky.sun_elevation = math.radians(-3)
sky.sun_rotation = math.radians(135)
sky.altitude = 1000
sky.air_density = 1.0
sky.dust_density = 1.2
links.new(sky.outputs['Color'], bg.inputs['Color'])
links.new(bg.outputs['Background'], out.inputs['Surface'])
bg.inputs['Strength'].default_value = 0.85

# sun
sun_data = bpy.data.lights.new('Sun', 'SUN')
sun_data.energy = 0.7
sun_data.angle = math.radians(3.0)
sun = bpy.data.objects.new('Sun', sun_data)
light_col.objects.link(sun)
sun.rotation_euler = (math.radians(58), 0, math.radians(-35))

# large area key/fill for controlled steel highlights
def area(name, loc, rot, energy, size, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK'
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    light_col.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    return obj

area('Key_soft', (-380, -520, 420), (math.radians(40), 0, math.radians(-35)), 2600000, 330, (1.0, 0.96, 0.88))
area('Fill_soft', (420, -260, 260), (math.radians(65), 0, math.radians(50)), 1400000, 280, (0.62, 0.75, 1.0))
area('Rim_soft', (250, 430, 520), (math.radians(-52), 0, math.radians(150)), 2100000, 260, (0.75, 0.86, 1.0))

# ------------------------------------------------------------------
# Camera
# ------------------------------------------------------------------
cam_data = bpy.data.cameras.new('Camera_hero')
cam_data.lens = 40
cam_data.sensor_fit = 'VERTICAL'
cam_data.clip_start = 0.5
cam_data.clip_end = 3000
cam = bpy.data.objects.new('Camera_hero', cam_data)
cam_col.objects.link(cam)
scene.camera = cam
cam.location = (520, -950, 120)
target = Vector((0, 0, 300))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()

# --------------------------------------------------------------------------
# Save + preview / final render helpers
# ------------------------------------------------------------------
def set_res(w, h, pct=100):
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = pct

def render_to(path, w, h, samples, pct=100):
    set_res(w, h, pct)
    scene.cycles.samples = samples
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# fast preview first
PREVIEW = os.environ.get('CANTON_PREVIEW', '0') == '1'
if PREVIEW:
    render_to(os.path.join(RENDER_DIR, 'preview.png'), 720, 960, 20)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '广州塔_1比1模型.blend'))
    import sys
    sys.exit(0)
else:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '广州塔_1比1模型.blend'))
    render_to(os.path.join(RENDER_DIR, '广州塔_全景.png'), 1800, 2400, 64)

# detail camera: waist / lattice
cam_detail_data = bpy.data.cameras.new('Camera_waist')
cam_detail_data.lens = 70
cam_detail_data.sensor_fit = 'VERTICAL'
cam_detail = bpy.data.objects.new('Camera_waist', cam_detail_data)
cam_col.objects.link(cam_detail)
cam_detail.location = (180, -260, 280)
t2 = Vector((0, 0, 280))
cam_detail.rotation_euler = (t2 - cam_detail.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_detail
render_to(os.path.join(RENDER_DIR, '广州塔_腰身细节.png'), 2400, 1600, 56)

# crown camera
cam_crown_data = bpy.data.cameras.new('Camera_crown')
cam_crown_data.lens = 85
cam_crown_data.sensor_fit = 'VERTICAL'
cam_crown = bpy.data.objects.new('Camera_crown', cam_crown_data)
cam_col.objects.link(cam_crown)
cam_crown.location = (160, -220, 470)
t3 = Vector((0, 0, 485))
cam_crown.rotation_euler = (t3 - cam_crown.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_crown
render_to(os.path.join(RENDER_DIR, '广州塔_塔冠细节.png'), 2400, 1600, 56)

# camera back to hero, save final scene
scene.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '广州塔_1比1模型.blend'))

# write geometry spec
spec = {
    'units': 'metres',
    'total_height': 600.0,
    'main_tower_height': 450.0,
    'antenna_height': 150.0,
    'base_ellipse': {'major': 80.0, 'minor': 60.0, 'elevation': -10.0},
    'waist_ellipse': {'major': 27.5, 'minor': 20.65, 'elevation': 278.8},
    'roof_ellipse': {'major': 54.0, 'minor': 40.5, 'elevation': 450.0},
    'core_ellipse': {'major': 17.0, 'minor': 14.0},
    'steel_columns': 24,
    'ring_beams': 46,
    'diagonal_braces': len(diag_splines),
    'twist_degrees': 135.0,
    'closed_zones': ZONES,
    'ferris_wheel': {'diameter': 45.0, 'capsules': 16, 'elevation': 452.2},
    'outdoor_deck_488': True,
}
with open(os.path.join(ROOT, 'src', 'geometry-spec.json'), 'w', encoding='utf-8') as f:
    json.dump(spec, f, ensure_ascii=False, indent=2)

print('DONE', spec)
