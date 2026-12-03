"""04 — Pearl River: water, embankments, promenade, Haixinsha, bridges and boats.
Built in the same world coordinates as the towers so it drops into the final scene.
"""
import bpy, os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detail_lib import *

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
sc = reset_scene()
coll = new_collection('Pearl_River_Embankment')
root = add_root('Pearl_River_Root', coll)

stone = mat_stone('River_Granite', base=(0.33, 0.31, 0.27), rough=0.52)
stone2 = mat_stone('River_Granite_Dark', base=(0.18, 0.17, 0.15), rough=0.58)
pave = material('River_Paving', (0.22, 0.21, 0.19), rough=0.62)
asphalt = material('River_Asphalt', (0.045, 0.05, 0.055), rough=0.55)
grass = material('River_Grass', (0.035, 0.085, 0.045), rough=0.82)
metal = mat_metal('River_Railing', base=(0.20, 0.22, 0.24), rough=0.3)
warm = mat_lit('River_Lamp', color=(1.0, 0.55, 0.22), strength=8.0)
cool = mat_lit('River_Cool_Lamp', color=(0.35, 0.55, 0.9), strength=5.0)
red = mat_red('River_Red', strength=6.0)
water = material('Pearl_Water', (0.006, 0.022, 0.035), metallic=0.0, rough=0.045, ior=1.333,
                 emission=(0.006, 0.018, 0.035), strength=0.35)
# water surface micro-normal
wn = water.node_tree.nodes; wl = water.node_tree.links
tex = wn.new('ShaderNodeTexNoise'); tex.location = (-500, -160)
tex.inputs['Scale'].default_value = 0.55; tex.inputs['Detail'].default_value = 8; tex.inputs['Roughness'].default_value = 0.62
tc = wn.new('ShaderNodeTexCoord'); tc.location = (-700, -160)
mp = wn.new('ShaderNodeMapping'); mp.location = (-620, -160); mp.inputs['Scale'].default_value = (0.012, 0.022, 0.012)
wl.new(tc.outputs['Object'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], tex.inputs['Vector'])
bump = wn.new('ShaderNodeBump'); bump.location = (-220, -140); bump.inputs['Strength'].default_value = 0.35; bump.inputs['Distance'].default_value = 0.5
wl.new(tex.outputs['Fac'], bump.inputs['Height']); wl.new(bump.outputs['Normal'], wn.get('Principled BSDF').inputs['Normal'])

# ---------------------------------------------------------------- geometry
def river_center(x):
    return 400.0 + 78.0 * math.sin(x / 1800.0) + 32.0 * math.sin(x / 700.0 + 0.35)
def river_south(x): return river_center(x) - 210.0
def river_north(x): return river_center(x) + 210.0

X0, X1 = -5200.0, 5200.0
XS = [X0 + (X1 - X0) * i / 240 for i in range(241)]

# water mesh: 240 x 48 quads with a low ripple so the surface catches the sky
bm = bpy.data.meshes.new('Pearl_River_Surface')
verts = []; faces = []
for x in XS:
    s = river_south(x); n = river_north(x)
    for k in range(49):
        t = k / 48.0
        y = s + (n - s) * t
        z = 0.55 + 0.10 * math.sin(x / 37.0 + t * 6.0) + 0.06 * math.sin(x / 15.0 - t * 11.0)
        verts.append((x, y, z))
for i in range(len(XS) - 1):
    for k in range(48):
        a = i * 49 + k; b = a + 49; c = b + 1; d = a + 1
        faces.append((a, b, c, d))
bm.from_pydata(verts, [], faces); bm.update()
o = bpy.data.objects.new('Pearl_River_Surface', bm); coll.objects.link(o); o.parent = root
bm.materials.append(water)
for p in bm.polygons: p.use_smooth = True

# ---------------------------------------------------------------- embankment walls / promenade
# continuous stone wall, coping, 20 m promenade and railing
for side in ('S', 'N'):
    yv = river_south if side == 'S' else river_north
    # wall mesh with slight batter
    wall = Builder(f'River_Wall_{side}', stone)
    for i in range(len(XS) - 1):
        x0, x1 = XS[i], XS[i + 1]
        y0, y1 = yv(x0), yv(x1)
        wall.quad((x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, 2.8), (x0, y0, 2.8))
        wall.quad((x0, y0 + (-0.3 if side == 'S' else 0.3), 0.0), (x1, y1 + (-0.3 if side == 'S' else 0.3), 0.0),
                  (x1, y1, 2.8), (x0, y0, 2.8), flip=(side == 'S'))
    wall.build(coll, root)
    # coping
    cop = Builder(f'River_Coping_{side}', stone2)
    for i in range(len(XS) - 1):
        x0, x1 = XS[i], XS[i + 1]
        y0, y1 = yv(x0), yv(x1)
        yy0 = y0 + (-0.7 if side == 'S' else 0.7); yy1 = y1 + (-0.7 if side == 'S' else 0.7)
        cop.quad((x0, y0, 2.8), (x1, y1, 2.8), (x1, yy1, 2.85), (x0, yy0, 2.85))
        cop.quad((x0, yy0, 2.85), (x1, yy1, 2.85), (x1, yy1, 3.15), (x0, yy0, 3.15))
    cop.build(coll, root)
    # 20 m promenade strip
    prom = Builder(f'River_Promenade_{side}', pave)
    off0 = 0.7; off1 = 21.0
    for i in range(len(XS) - 1):
        x0, x1 = XS[i], XS[i + 1]
        y0, y1 = yv(x0), yv(x1)
        if side == 'S':
            a0 = (x0, y0 - off0, 3.15); a1 = (x1, y1 - off0, 3.15); b0 = (x0, y0 - off1, 3.15); b1 = (x1, y1 - off1, 3.15)
        else:
            a0 = (x0, y0 + off0, 3.15); a1 = (x1, y1 + off0, 3.15); b0 = (x0, y0 + off1, 3.15); b1 = (x1, y1 + off1, 3.15)
        prom.quad(a0, a1, b1, b0)
    prom.build(coll, root)
    # railing: posts + two rails
    posts = Builder(f'River_Railing_{side}', metal)
    step = 7.0
    x = X0
    while x <= X1:
        y = yv(x)
        yy = y + (0.9 if side == 'S' else 0.9)
        posts.box(x, yy, 3.15, 0.12, 0.12, 1.25)
        x += step
    for off in (3.95, 4.35):
        for i in range(len(XS) - 1):
            x0, x1 = XS[i], XS[i + 1]
            y0, y1 = yv(x0) + (0.9 if side == 'S' else 0.9), yv(x1) + (0.9 if side == 'S' else 0.9)
            posts.beam((x0, y0, off), (x1, y1, off), w=0.10, h=0.10)
    posts.build(coll, root)
    # lamps every 44 m
    lamp = Builder(f'River_Lamps_{side}', warm)
    x = X0 + 20
    while x <= X1:
        y = yv(x) + (3.0 if side == 'S' else 3.0)
        lamp.box(x, y, 3.15, 0.16, 0.16, 3.1)
        lamp.box(x, y, 6.15, 0.7, 0.7, 0.18)
        x += 44
    lamp.build(coll, root)
    # lawn belt between promenade and road
    lawn = Builder(f'River_Lawn_{side}', grass)
    for i in range(len(XS) - 1):
        x0, x1 = XS[i], XS[i + 1]
        y0, y1 = yv(x0), yv(x1)
        if side == 'S':
            a = (x0, y0 - 21.0, 2.9); b = (x1, y1 - 21.0, 2.9); c = (x1, y1 - 36.0, 2.9); d = (x0, y0 - 36.0, 2.9)
        else:
            a = (x0, y0 + 21.0, 2.9); b = (x1, y1 + 21.0, 2.9); c = (x1, y1 + 36.0, 2.9); d = (x0, y0 + 36.0, 2.9)
        lawn.quad(a, b, c, d)
    lawn.build(coll, root)

# ---------------------------------------------------------------- trees along both banks
def add_tree_builder(b, x, y, s=1.0):
    b.box(x, y, 3.15, 0.28 * s, 0.28 * s, 2.6 * s)
    # low poly canopy as tapered octagon
    b.tapered(chamfer_rect(3.2 * s, 3.2 * s, 1.2 * s), chamfer_rect(0.9 * s, 0.9 * s, 0.3 * s), 5.0 * s, 7.8 * s)

tr = Builder('River_Trees', grass)
tr2 = Builder('Island_Trees', grass)
for side in ('S', 'N'):
    yv = river_south if side == 'S' else river_north
    x = X0 + 40
    while x < X1:
        y = yv(x) + (-27.0 if side == 'S' else 27.0)
        add_tree_builder(tr, x, y, 0.75 + 0.35 * abs(math.sin(x * 0.17)))
        x += 32.0
tr.build(coll, root)

# ---------------------------------------------------------------- Haixinsha island
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=2.8, location=(-520, 430, 1.4))
island = bpy.context.object; island.name = 'Haixinsha_Island'; island.scale = (330, 105, 1)
island.data.materials.append(grass); island.parent = root
# stadium / arena
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1, depth=1.2, location=(-520, 430, 3.4))
stad = bpy.context.object; stad.name = 'Haixinsha_Stadium'; stad.scale = (82, 52, 1)
stad.data.materials.append(stone2); stad.parent = root
# bowl rim
rim = Builder('Haixinsha_Rim', metal)
for i in range(64):
    a = 2 * math.pi * i / 64
    rim.box(-520 + 82 * math.cos(a), 430 + 52 * math.sin(a), 4.0, 1.0, 1.0, 1.2)
rim.build(coll, root)
# island promenade ring / trees
for i in range(24):
    a = 2 * math.pi * i / 24
    add_tree_builder(tr2, -520 + 305 * math.cos(a), 430 + 90 * math.sin(a), 0.85)
# island lights
lights = Builder('Haixinsha_Lights', warm)
for i in range(36):
    a = 2 * math.pi * i / 36
    lights.box(-520 + 330 * math.cos(a), 430 + 105 * math.sin(a), 3.35, 0.3, 0.3, 0.35)
lights.build(coll, root)
tr2.build(coll, root)

# ---------------------------------------------------------------- bridges
def bridge(x, name, arch_h, deck_w, walkway=False):
    ys = river_south(x) - 40.0; yn = river_north(x) + 40.0
    # deck: flat slab, headroom 9 m
    deck = Builder(name + '_Deck', stone)
    deck.box(x, (ys + yn) / 2, 8.5, deck_w, yn - ys, 1.2)
    deck.build(coll, root)
    # approaches
    for yy, tag in [(ys - 55, 'S'), (yn + 55, 'N')]:
        b = Builder(name + '_Ramp' + tag, asphalt)
        b.box(x, yy, 3.2, deck_w + 4, 110, 5.3)
        b.build(coll, root)
    # arch
    pts = []
    for i in range(41):
        t = i / 40
        y = ys + (yn - ys) * t
        z = 9.0 + arch_h * math.sin(math.pi * t) ** 0.85
        pts.append((x, y, z))
    arch = Builder(name + '_Arch', metal)
    for i in range(len(pts) - 1):
        arch.beam(pts[i], pts[i + 1], w=1.0, h=1.8)
    arch.build(coll, root)
    # arch ribs on both sides
    for dx in (-deck_w / 2 - 1.2, deck_w / 2 + 1.2):
        rib = Builder(name + '_Rib_{}'.format(int(dx)), metal)
        for i in range(len(pts) - 1):
            p0 = (pts[i][0] + dx, pts[i][1], pts[i][2] - 1.0)
            p1 = (pts[i + 1][0] + dx, pts[i + 1][1], pts[i + 1][2] - 1.0)
            rib.beam(p0, p1, w=0.55, h=0.55)
        rib.build(coll, root)
    # hangers from arch to deck
    hg = Builder(name + '_Hangers', metal)
    for i in range(1, 20):
        t = i / 20
        y = ys + (yn - ys) * t
        z = 9.0 + arch_h * math.sin(math.pi * t) ** 0.85
        hg.beam((x, y, z), (x, y, 8.8), w=0.14, h=0.14)
    hg.build(coll, root)
    # piers
    piers = Builder(name + '_Piers', stone2)
    for t in (0.23, 0.5, 0.77):
        y = ys + (yn - ys) * t
        piers.box(x - deck_w / 2 + 2, y, 0.0, 3.2, 3.2, 8.5)
        piers.box(x + deck_w / 2 - 2, y, 0.0, 3.2, 3.2, 8.5)
    piers.build(coll, root)
    # railings and lamps
    rail = Builder(name + '_Rail', metal)
    for i in range(41):
        t = i / 40; y = ys + (yn - ys) * t
        for sx in (-1, 1):
            rail.box(x + sx * (deck_w / 2 - 0.3), y, 8.8, 0.1, 0.1, 1.2)
    rail.build(coll, root)
    lp = Builder(name + '_Lamps', warm)
    for i in range(17):
        t = i / 16; y = ys + (yn - ys) * t
        for sx in (-1, 1):
            lp.box(x + sx * (deck_w / 2 - 1.2), y, 10.0, 0.28, 0.28, 0.2)
    lp.build(coll, root)
    # walkway over deck (pedestrian bridge)
    if walkway:
        wk = Builder(name + '_Walkway', metal)
        for i in range(1, 32):
            t = i / 32; y = ys + (yn - ys) * t
            wk.beam((x - deck_w / 2, y, 8.6), (x + deck_w / 2, y, 8.6), w=0.25, h=0.12)
        wk.build(coll, root)

bridge(820, 'Liede_Bridge', 96.0, 34.0)
bridge(-140, 'Haixin_Bridge', 64.0, 16.0, walkway=True)

# ---------------------------------------------------------------- boats
def boat(name, x, y, L, W, z=0.75):
    hull = Builder(name + '_Hull', stone2)
    # simple wedge hull from 3 cross sections
    for i in range(3):
        pass
    hull.box(x, y, z, L, W, 2.0)
    hull.tapered(chamfer_rect(L, W, W * 0.45), chamfer_rect(L * 0.35, W * 0.35, W * 0.15), z + 2.0, z + 4.2)
    hull.build(coll, root)
    cab = Builder(name + '_Cabin', stone)
    cab.box(x, y, z + 3.8, L * 0.5, W * 0.65, 2.4)
    cab.build(coll, root)
    lights = Builder(name + '_Lights', warm)
    lights.box(x - L * 0.25, y, z + 2.1, 1.2, 0.8, 0.4)
    lights.box(x + L * 0.25, y, z + 2.1, 1.2, 0.8, 0.4)
    lights.build(coll, root)

boat('Ferry_1', 120, river_center(120) + 40, 32, 9)
boat('Ferry_2', -980, river_center(-980) + 15, 42, 11)
boat('Cruise_1', -1250, river_center(-1250) - 70, 50, 13)

# ---------------------------------------------------------------- finish
sc.render.resolution_x = 2400
sc.render.resolution_y = 1400
sc.render.resolution_percentage = 100
path = os.path.join(OUT, 'out/models/04_珠江岸线与桥梁.blend')
save_as(path)
print('RIVER_SAVED', path)
