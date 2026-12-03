"""01 — Guangzhou IFC / West Tower, 440.75 m, 103 floors.
Real-scale standalone model, centred at origin, Z up.
"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detail_lib import *

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'

sc = reset_scene()
coll = new_collection('IFC_West_Tower')
root = add_root('IFC_West_Root', coll)

glass = mat_glass('IFC_Glass', base=(0.015, 0.038, 0.055), rough=0.055, metallic=0.85,
                  tint=(0.012, 0.025, 0.038))
metal = mat_metal('IFC_White_Steel', base=(0.69, 0.72, 0.74), rough=0.24, metallic=0.72)
dark = material('IFC_Dark_Metal', (0.075, 0.082, 0.095), metallic=0.55, rough=0.35)
stone = mat_stone('IFC_Granite', base=(0.24, 0.22, 0.19), rough=0.48)
lit = mat_lit('IFC_Warm_Lit', color=(1.0, 0.62, 0.28), strength=4.2)
lit2 = mat_cool_lit('IFC_Cool_Lit', color=(0.55, 0.70, 1.0), strength=3.6)
red = mat_red('IFC_Red_Beacon')

H = 440.75          # architectural height
PODIUM_H = 18.0
FLOORS = 103
FLOOR_H = (H - PODIUM_H) / FLOORS
BASE_W = 48.0
TOP_W = 34.0
BASE_D = 48.0
TOP_D = 34.0
CH = 5.0

def w_at(z):
    t = max(0.0, min(1.0, (z - PODIUM_H) / (H - PODIUM_H)))
    return BASE_W + (TOP_W - BASE_W) * t, BASE_D + (TOP_D - BASE_D) * t, CH * (1 - 0.3 * t)

def prof(z):
    w, d, ch = w_at(z)
    return chamfer_rect(w, d, ch)

# ---------------------------------------------------------------- podium / retail base
# podium is a 100 m chamfered block, 18 m tall, with a recessed glass retail band
podium_profile = chamfer_rect(100, 100, 9)
pb = Builder('IFC_Podium_Stone', stone)
pb.tapered(podium_profile, chamfer_rect(98, 98, 9), 0.0, 12.0)
pb.build(coll, root)
pg = Builder('IFC_Podium_Glass', glass)
pg.tapered(chamfer_rect(96.5, 96.5, 8.5), chamfer_rect(95.5, 95.5, 8.5), 12.0, 18.0)
pg.build(coll, root)
pm = Builder('IFC_Podium_Bands', metal)
for z in (0.8, 4.2, 8.0, 12.0, 15.0, 17.6):
    pm.profile_band(chamfer_rect(100.2, 100.2, 9), z, thick=0.5, height=0.28)
pm.build(coll, root)
# podium vertical fins, every 5 m
pf = Builder('IFC_Podium_Fins', metal)
n = len(podium_profile)
for i in range(n):
    a, b = podium_profile[i], podium_profile[(i + 1) % n]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    count = max(2, int(L / 5.0))
    for k in range(count + 1):
        t = k / count
        pf.box(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0, 0.45, 0.75, 18.0)
pf.build(coll, root)
# entrances: four dark recesses and canopies
for side in range(4):
    ang = side * math.pi / 2
    x = math.sin(ang) * 49.0; y = math.cos(ang) * 49.0
    add_box_obj(f'IFC_Entrance_{side}', coll, x, y, 0.0, 16, 2.0, 6.0, dark, rot=ang, root=root)
    add_box_obj(f'IFC_Canopy_{side}', coll, x * 1.12, y * 1.12, 5.9, 20, 4.0, 0.35, metal, rot=ang, root=root)

# ---------------------------------------------------------------- main tower glass shell
# the shaft is split into 6 vertical 70 m modules to keep the shell tapered and clean
mods = 6
for i in range(mods):
    z0 = PODIUM_H + (H - 12 - PODIUM_H) * i / mods
    z1 = PODIUM_H + (H - 12 - PODIUM_H) * (i + 1) / mods
    b = Builder(f'IFC_Shell_{i:02d}', glass)
    b.tapered(prof(z0), prof(z1), z0, z1, cap=(i == 0))
    b.build(coll, root, smooth=True)

# ---------------------------------------------------------------- floor bands (103)
fb = Builder('IFC_Floor_Bands', metal)
fb.floor_bands(prof, FLOORS, z0=PODIUM_H, floor_h=FLOOR_H, thick=0.46)
fb.build(coll, root)

# ---------------------------------------------------------------- vertical mullions
vm = Builder('IFC_Vertical_Mullions', metal)
nv = 7
for i in range(len(prof(PODIUM_H))):
    for k in range(nv):
        t = (k + 1) / (nv + 1)
        a = prof(PODIUM_H)[i]; b = prof(PODIUM_H)[(i + 1) % len(prof(PODIUM_H))]
        x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        vm.box(x, y, PODIUM_H, 0.22, 0.22, H - 12 - PODIUM_H)
vm.build(coll, root)

# ---------------------------------------------------------------- diagrid / external structural lattice
# 8 facets, 13 vertical modules, X-shaped diagonals on each facet
dg = Builder('IFC_Diagrid', metal)
z_base = PODIUM_H + 1.5
mod_h = 30.0
for i in range(len(prof(z_base))):
    for m in range(14):
        za = z_base + m * mod_h
        zb = min(za + mod_h, H - 14)
        if zb <= za + 2:
            continue
        p0 = prof(za); p1 = prof(zb)
        a0, b0 = p0[i], p0[(i + 1) % len(p0)]
        a1, b1 = p1[i], p1[(i + 1) % len(p1)]
        # outward normal of this facet
        dx, dy = b0[0] - a0[0], b0[1] - a0[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        off = 0.55
        # X diagonals: from a0->b1 and b0->a1
        dg.beam((a0[0] + nx * off, a0[1] + ny * off, za),
                (b1[0] + nx * off, b1[1] + ny * off, zb), w=0.55, h=0.55)
        dg.beam((b0[0] + nx * off, b0[1] + ny * off, za),
                (a1[0] + nx * off, a1[1] + ny * off, zb), w=0.55, h=0.55)
dg.build(coll, root)

# ---------------------------------------------------------------- corner mega-columns
cc = Builder('IFC_Corner_Megacolumns', metal)
p0 = prof(PODIUM_H)
for i in range(0, len(p0), 2):  # only true corners
    x, y = p0[i]
    cc.box(x, y, PODIUM_H, 1.25, 1.25, H - 12 - PODIUM_H)
cc.build(coll, root)

# ---------------------------------------------------------------- lit window panels
w1 = Builder('IFC_Lit_Warm', lit)
w1.lit_panels(prof, PODIUM_H, FLOORS, FLOOR_H, cols=6, ratio=0.12, seed=1101, warm=True)
w1.build(coll, root)
w2 = Builder('IFC_Lit_Cool', lit2)
w2.lit_panels(prof, PODIUM_H, FLOORS, FLOOR_H, cols=6, ratio=0.035, seed=1102, warm=False)
w2.build(coll, root)

# ---------------------------------------------------------------- crown / roof
z_crown = H - 12
cr = Builder('IFC_Crown', metal)
cr.tapered(prof(z_crown), chamfer_rect(29, 29, 4.5), z_crown, H - 4.0)
cr.build(coll, root, smooth=True)
add_box_obj('IFC_Roof_Parapet', coll, 0, 0, H - 4.2, 30, 30, 0.8, metal, root=root)
# parapet fins
rf = Builder('IFC_Roof_Fins', metal)
for i in range(8):
    x, y = prof(H - 4.0)[i]
    rf.box(x, y, H - 4.0, 0.35, 0.35, 3.8)
rf.build(coll, root)
add_cyl_obj('IFC_Beacon', coll, 0, 0, H, 0.55, 4.2, red, seg=12, root=root)
# mast
add_cyl_obj('IFC_Mast', coll, 0, 0, H - 1.0, 0.28, 5.0, metal, seg=10, root=root)

# ---------------------------------------------------------------- sky lobby / observation deck
# IFC has a high atrium near 70/F: model a recessed dark band and protruding deck
add_cyl_obj('IFC_SkyLobby', coll, 0, 0, 300.0, 30.5, 7.5, dark, seg=8, root=root)
# four corner light blades
bl = Builder('IFC_Crown_Lights', lit)
for i in range(4):
    x, y = prof(425.0)[i * 2]
    bl.box(x, y, 425.0, 0.55, 0.55, 8.0)
bl.build(coll, root)

# ---------------------------------------------------------------- finish
sc.render.resolution_x = 2000
sc.render.resolution_y = 2600
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
path = os.path.join(OUT, 'out/models/01_西塔_IFC_440m.blend')
save_as(path)
print('IFC_SAVED', path)
print('IFC_FLOORS', FLOORS, 'FLOOR_H', FLOOR_H, 'HEIGHT', H)
