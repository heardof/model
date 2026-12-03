"""02 — Guangzhou CTF Finance Centre / East Tower, 530 m, 111 floors.
Real-scale standalone model, centred at origin, Z up.
"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detail_lib import *

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'
sc = reset_scene()
coll = new_collection('CTF_East_Tower')
root = add_root('CTF_East_Root', coll)

glass = mat_glass('CTF_Glass', base=(0.010, 0.026, 0.040), rough=0.05, metallic=0.88,
                  tint=(0.010, 0.020, 0.034))
glass2 = mat_glass('CTF_Glass_Upper', base=(0.012, 0.030, 0.045), rough=0.05, metallic=0.86)
metal = mat_metal('CTF_Aluminium', base=(0.66, 0.70, 0.72), rough=0.26, metallic=0.75)
dark = material('CTF_Dark', (0.030, 0.036, 0.045), metallic=0.5, rough=0.35)
stone = mat_stone('CTF_Granite', base=(0.20, 0.18, 0.16), rough=0.5)
lit = mat_lit('CTF_Warm_Lit', color=(1.0, 0.66, 0.30), strength=4.5)
lit2 = mat_cool_lit('CTF_Cool_Lit', color=(0.50, 0.72, 1.0), strength=3.2)
red = mat_red('CTF_Red_Beacon')

H = 530.0
PODIUM_H = 22.0
FLOORS = 111
FLOOR_H = (H - PODIUM_H) / FLOORS
BASE_W = 60.0
TOP_W = 44.0
CH = 5.0

# three tower tiers
tiers = [(22.0, 180.0, 58.0, 56.0, 4.0),
         (180.0, 360.0, 56.0, 52.0, 3.6),
         (360.0, 500.0, 52.0, 46.0, 3.0),
         (500.0, 530.0, 46.0, 30.0, 2.5)]

def tier_prof(z):
    for i, (z0, z1, w0, w1, n0) in enumerate(tiers):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0) if z1 > z0 else 0
            w = w0 + (w1 - w0) * t
            return notch_rect(w, w, n0)
    w = TOP_W if z > 530 else BASE_W
    return notch_rect(w, w, CH)

# ---------------------------------------------------------------- podium
pod = notch_rect(120, 110, 10)
pb = Builder('CTF_Podium_Stone', stone)
pb.tapered(pod, notch_rect(118, 108, 10), 0.0, 15.0)
pb.build(coll, root)
pg = Builder('CTF_Podium_Glass', glass)
pg.tapered(notch_rect(116, 106, 9), notch_rect(115, 105, 9), 15.0, 22.0)
pg.build(coll, root)
pm = Builder('CTF_Podium_Bands', metal)
for z in (0.8, 5.0, 10.0, 15.0, 19.0, 21.5):
    pm.profile_band(notch_rect(120.2, 110.2, 10), z, thick=0.6, height=0.32)
pm.build(coll, root)
# podium vertical piers
pf = Builder('CTF_Podium_Fins', metal)
for i in range(len(pod)):
    a, b = pod[i], pod[(i + 1) % len(pod)]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    count = max(2, int(L / 5.0))
    for k in range(count + 1):
        t = k / count
        pf.box(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0, 0.5, 0.9, 22.0)
pf.build(coll, root)
# entrances
for side in range(4):
    ang = side * math.pi / 2
    x = math.sin(ang) * 60.0; y = math.cos(ang) * 55.0
    add_box_obj(f'CTF_Entrance_{side}', coll, x, y, 0.0, 18, 2.2, 7.0, dark, rot=ang, root=root)
    add_box_obj(f'CTF_Canopy_{side}', coll, x * 1.10, y * 1.10, 6.7, 22, 5.0, 0.4, metal, rot=ang, root=root)

# ---------------------------------------------------------------- tier shells and ledges
for i, (z0, z1, w0, w1, n0) in enumerate(tiers):
    p0 = notch_rect(w0, w0, n0)
    p1 = notch_rect(w1, w1, n0 * 0.85)
    b = Builder(f'CTF_Shell_Tier{i + 1}', glass if i < 3 else glass2)
    b.tapered(p0, p1, z0, z1, cap=False)
    b.build(coll, root, smooth=True)
    # setback ledge at top of tier
    if i < len(tiers) - 1:
        lm = Builder(f'CTF_Setback_{i}', metal)
        lm.profile_band(notch_rect(w1 + 0.8, w1 + 0.8, n0 * 0.85), z1, thick=1.8, height=1.1)
        lm.build(coll, root)
    # tier roof slab / parapet
    pr = Builder(f'CTF_Tier_Parapet_{i}', metal)
    pr.profile_band(notch_rect(w1 + 0.5, w1 + 0.5, n0 * 0.85), z1 - 1.4, thick=0.8, height=3.0)
    pr.build(coll, root)

# ---------------------------------------------------------------- floor bands
for i, (z0, z1, w0, w1, n0) in enumerate(tiers):
    f0 = int((z0 - PODIUM_H) / FLOOR_H)
    f1 = int((z1 - PODIUM_H) / FLOOR_H) + 1
    fb = Builder(f'CTF_Floor_Bands_T{i + 1}', metal)
    for f in range(f0, min(f1, FLOORS) + 1):
        z = PODIUM_H + f * FLOOR_H
        if z > z1 + 0.1:
            continue
        t = (z - z0) / (z1 - z0) if z1 > z0 else 0
        w = w0 + (w1 - w0) * t
        fb.profile_band(notch_rect(w, w, n0), z, thick=0.42, height=0.22)
    fb.build(coll, root)

# ---------------------------------------------------------------- perimeter vertical fins
for i, (z0, z1, w0, w1, n0) in enumerate(tiers):
    vf = Builder(f'CTF_Tier_Fins_{i}', metal)
    p0 = notch_rect(w0 + 0.35, w0 + 0.35, n0)
    n = len(p0)
    for j in range(n):
        a, b = p0[j], p0[(j + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = uy, -ux
        count = max(2, int(L / 4.2))
        for k in range(count + 1):
            t = k / count
            vf.box(a[0] + dx * t + nx * 0.45, a[1] + dy * t + ny * 0.45, z0,
                   0.28, 0.95, z1 - z0)
    vf.build(coll, root)

# ---------------------------------------------------------------- lit windows
for i, (z0, z1, w0, w1, n0) in enumerate(tiers[:3]):
    f0 = int((z0 - PODIUM_H) / FLOOR_H)
    f1 = int((z1 - PODIUM_H) / FLOOR_H)
    def pf(z, z0=z0, z1=z1, w0=w0, w1=w1, n0=n0):
        t = max(0, min(1, (z - z0) / max(1e-6, z1 - z0)))
        w = w0 + (w1 - w0) * t
        return notch_rect(w, w, n0)
    wm = Builder(f'CTF_Lit_Warm_T{i}', lit)
    wm.lit_panels(pf, z0, max(1, f1 - f0), FLOOR_H, cols=7, ratio=0.10, seed=210 + i)
    wm.build(coll, root)
    wc = Builder(f'CTF_Lit_Cool_T{i}', lit2)
    wc.lit_panels(pf, z0, max(1, f1 - f0), FLOOR_H, cols=7, ratio=0.040, seed=310 + i, warm=False)
    wc.build(coll, root)

# ---------------------------------------------------------------- crown / lantern
# CTF crown: four corner fins rise beyond roof and taper inward
cr = Builder('CTF_Crown', glass2)
cr.tapered(notch_rect(46, 46, 2.5), notch_rect(28, 28, 1.5), 500.0, 529.0, cap=False)
cr.build(coll, root, smooth=True)
crm = Builder('CTF_Crown_Fins', metal)
p = notch_rect(46.5, 46.5, 2.5)
for i in range(len(p)):
    a, b = p[i], p[(i + 1) % len(p)]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    count = max(2, int(L / 3.0))
    for k in range(count + 1):
        t = k / count
        crm.box(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 500.0, 0.35, 1.1, 29.0)
crm.build(coll, root)
# crown observation deck / lantern
add_cyl_obj('CTF_Crown_Deck', coll, 0, 0, 516.0, 24, 2.6, dark, seg=16, root=root)
add_cyl_obj('CTF_Crown_Light', coll, 0, 0, 518.5, 23.6, 1.6, lit, seg=16, root=root)
add_roof = None
add_box_obj('CTF_Roof_Cap', coll, 0, 0, 529.0, 30, 30, 1.0, metal, root=root)
# beacon
add_cyl_obj('CTF_Beacon', coll, 0, 0, 530.0, 0.7, 5.0, red, seg=12, root=root)
add_cyl_obj('CTF_Mast', coll, 0, 0, 529.2, 0.30, 4.0, metal, seg=10, root=root)

# ---------------------------------------------------------------- sky lobby / mechanical bands
add_box_obj('CTF_SkyLobby_Dark', coll, 0, 0, 356.0, 54.5, 54.5, 5.0, dark, root=root)
add_box_obj('CTF_SkyLobby_Light', coll, 0, 0, 354.4, 55, 55, 0.7, lit, root=root)
# mechanical louvers near 500
lv = Builder('CTF_Mechanical_Louvers', dark)
for k in range(8):
    lv.box(0, 0, 495 + k * 0.7, 48, 48, 0.25)
lv.build(coll, root)

# ---------------------------------------------------------------- finish
sc.render.resolution_x = 2000
sc.render.resolution_y = 2600
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
path = os.path.join(OUT, 'out/models/02_东塔_CTF_530m.blend')
save_as(path)
print('CTF_SAVED', path, 'FLOORS', FLOORS, 'FLOOR_H', FLOOR_H)
