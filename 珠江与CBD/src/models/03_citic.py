"""03 — CITIC Plaza, 322 m roof / 390.2 m with twin antennas, 80 floors.
Real-scale standalone model, centred at origin, Z up.
"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detail_lib import *

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
sc = reset_scene()
coll = new_collection('CITIC_Plaza')
root = add_root('CITIC_Root', coll)

glass = mat_glass('CITIC_Glass', base=(0.020, 0.036, 0.050), rough=0.08, metallic=0.78,
                  tint=(0.014, 0.024, 0.036))
metal = mat_metal('CITIC_Steel', base=(0.60, 0.64, 0.66), rough=0.28, metallic=0.72)
stone = mat_stone('CITIC_Stone', base=(0.28, 0.25, 0.21), rough=0.5)
dark = material('CITIC_Dark', (0.035, 0.042, 0.05), metallic=0.5, rough=0.4)
lit = mat_lit('CITIC_Warm_Lit', color=(1.0, 0.63, 0.28), strength=4.0)
lit2 = mat_cool_lit('CITIC_Cool_Lit', color=(0.55, 0.72, 1.0), strength=3.0)
red = mat_red('CITIC_Red')

ROOF = 322.0
TOTAL = 390.2
FLOORS = 80
FLOOR_H = (ROOF - 12.0) / FLOORS
BASE_W = 46.0
TOP_W = 40.0

def prof(z):
    t = max(0.0, min(1.0, z / ROOF))
    w = BASE_W + (TOP_W - BASE_W) * t
    return chamfer_rect(w, w, 3.2)

# ---------------------------------------------------------------- podium
pod = chamfer_rect(90, 80, 8)
pb = Builder('CITIC_Podium_Stone', stone)
pb.tapered(pod, chamfer_rect(88, 78, 8), 0.0, 10.0)
pb.build(coll, root)
pg = Builder('CITIC_Podium_Glass', glass)
pg.tapered(chamfer_rect(86, 76, 7), chamfer_rect(85, 75, 7), 10.0, 12.0)
pg.build(coll, root)
pm = Builder('CITIC_Podium_Bands', metal)
for z in (0.8, 3.0, 6.0, 9.0, 11.8):
    pm.profile_band(chamfer_rect(90.2, 80.2, 8), z, thick=0.5, height=0.3)
pm.build(coll, root)

# ---------------------------------------------------------------- main tower glass
b = Builder('CITIC_Main_Glass', glass)
b.tapered(prof(12.0), prof(ROOF), 12.0, ROOF, cap=False)
b.build(coll, root, smooth=True)

# ---------------------------------------------------------------- floor bands / mullions
fb = Builder('CITIC_Floor_Bands', metal)
for f in range(FLOORS + 1):
    z = 12.0 + f * FLOOR_H
    if z > ROOF:
        break
    fb.profile_band(prof(z), z, thick=0.40, height=0.22)
fb.build(coll, root)

vm = Builder('CITIC_Vertical_Mullions', metal)
nv = 8
p0 = prof(12.0)
for i in range(len(p0)):
    a, c = p0[i], p0[(i + 1) % len(p0)]
    for k in range(1, nv + 1):
        t = k / (nv + 1)
        x = a[0] + (c[0] - a[0]) * t; y = a[1] + (c[1] - a[1]) * t
        vm.box(x, y, 12.0, 0.22, 0.22, ROOF - 12.0)
vm.build(coll, root)

# ---------------------------------------------------------------- lit windows
w1 = Builder('CITIC_Lit_Warm', lit)
w1.lit_panels(prof, 12.0, FLOORS, FLOOR_H, cols=7, ratio=0.11, seed=4101)
w1.build(coll, root)
w2 = Builder('CITIC_Lit_Cool', lit2)
w2.lit_panels(prof, 12.0, FLOORS, FLOOR_H, cols=7, ratio=0.035, seed=4102, warm=False)
w2.build(coll, root)

# ---------------------------------------------------------------- crown / twin antennas
# CITIC roof is flat with a slab and a low parapet; two masts rise 68 m
cr = Builder('CITIC_Crown', metal)
cr.tapered(prof(ROOF), chamfer_rect(34, 34, 2.2), ROOF, ROOF + 4.0)
cr.build(coll, root)
add_box_obj('CITIC_Roof_Slab', coll, 0, 0, ROOF + 4.0, 34, 34, 1.0, metal, root=root)
# antennas at ±9 m on the centre line
for x in (-9.0, 9.0):
    # tapered mast
    add_cyl_obj(f'CITIC_Mast_{x}', coll, x, 0, ROOF + 4.2, 0.85, 48.0, metal, seg=12, taper=0.55, root=root)
    add_cyl_obj(f'CITIC_MastTop_{x}', coll, x, 0, ROOF + 52.0, 0.45, 14.0, metal, seg=10, taper=0.6, root=root)
    add_cyl_obj(f'CITIC_Beacon_{x}', coll, x, 0, TOTAL - 2.0, 0.32, 2.2, red, seg=8, root=root)
    # mast base housing
    add_box_obj(f'CITIC_MastBase_{x}', coll, x, 0, ROOF + 3.8, 4.0, 4.0, 2.0, dark, root=root)

# ---------------------------------------------------------------- setbacks / side wings
# two lower wings flanking the main shaft
for xs, w, h, tag in [(-38.0, 28.0, 120.0, 'W'), (38.0, 28.0, 120.0, 'E')]:
    add_box_obj(f'CITIC_Wing_{tag}_Stone', coll, xs, 0, 0, w, 52, 6, stone, root=root)
    b2 = Builder(f'CITIC_Wing_{tag}_Glass', glass)
    b2.tapered(chamfer_rect(w, 50, 3), chamfer_rect(w - 2, 48, 3), 6, h)
    b2.build(coll, root, smooth=True)
    wf = Builder(f'CITIC_Wing_{tag}_Bands', metal)
    for f in range(0, int(h / 4.0) + 1):
        z = 6 + f * 4.0
        wf.profile_band(chamfer_rect(w, 50, 3), z, thick=0.35, height=0.2)
    wf.build(coll, root)
    # wing roof
    add_box_obj(f'CITIC_Wing_{tag}_Roof', coll, xs, 0, h, w - 1, 48, 0.8, metal, root=root)

# ---------------------------------------------------------------- entrance canopies
for side in range(4):
    ang = side * math.pi / 2
    x = math.sin(ang) * 44.0; y = math.cos(ang) * 40.0
    add_box_obj(f'CITIC_Entrance_{side}', coll, x, y, 0.0, 14, 2.0, 5.5, dark, rot=ang, root=root)
    add_box_obj(f'CITIC_Canopy_{side}', coll, x * 1.12, y * 1.12, 5.4, 19, 4.0, 0.35, metal, rot=ang, root=root)

# ---------------------------------------------------------------- crown light band
add_box_obj('CITIC_Crown_Band', coll, 0, 0, 323.0, 41, 41, 0.6, lit, root=root)

# ---------------------------------------------------------------- finish
sc.render.resolution_x = 2000
sc.render.resolution_y = 2600
sc.render.image_settings.file_format = 'PNG'
path = os.path.join(OUT, 'out/models/03_中信广场_390m.blend')
save_as(path)
print('CITIC_SAVED', path, 'ROOF', ROOF, 'TOTAL', TOTAL, 'FLOORS', FLOORS, 'FLOOR_H', FLOOR_H)
