"""二沙岛精细建模：地形、环岛路、星海音乐厅、广东美术馆、体育公园、别墅、树木、广州大桥。"""
import bpy, math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import (reset_scene, new_collection, add_root, material,
                        mat_glass, mat_metal, mat_concrete, mat_stone,
                        mat_lit, mat_red, Builder)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
R = random.Random(20261204)
M = {}

def mat(name, base, rough=0.7, metal=0.0, emis=None, strength=0.0, alpha=1.0):
    key = name
    if key in M: return M[key]
    m = material(name, base, metallic=metal, rough=rough, emission=emis, strength=strength, alpha=alpha)
    M[key] = m
    return m

WHITE   = lambda: mat('ER_White', (0.72, 0.72, 0.68), 0.55)
CREAM   = lambda: mat('ER_Cream', (0.58, 0.55, 0.48), 0.6)
CONC    = lambda: mat('ER_Concrete', (0.30, 0.29, 0.26), 0.75)
DARK    = lambda: mat('ER_DarkMetal', (0.055, 0.060, 0.065), 0.35, 0.55)
GLASS   = lambda: mat_glass('ER_Glass', (0.020, 0.045, 0.060), rough=0.05, metallic=0.85)
CLEAR   = lambda: mat('ER_ClearGlass', (0.80, 0.88, 0.90), 0.05, 0.0, alpha=0.25)
PAVE    = lambda: mat('ER_Pave', (0.40, 0.385, 0.35), 0.72)
GRASS   = lambda: mat('ER_Grass', (0.045, 0.095, 0.040), 0.9)
DECK    = lambda: mat('ER_Deck', (0.36, 0.28, 0.19), 0.8)
WARM    = lambda: mat_lit('ER_WarmLight', (1.0, 0.62, 0.28), 3.0)
COOL    = lambda: mat_lit('ER_CoolLight', (0.55, 0.72, 1.0), 3.0)
RED     = lambda: mat('ER_Track', (0.36, 0.10, 0.07), 0.85)
WATER   = lambda: mat('ER_Water', (0.006, 0.016, 0.022), 0.06, 0.0)
STONE   = lambda: mat('ER_Granite', (0.34, 0.32, 0.28), 0.55)
TRUNK   = lambda: mat('ER_Trunk', (0.10, 0.070, 0.042), 0.9)
LEAF1   = lambda: mat('ER_Leaf1', (0.030, 0.078, 0.026), 0.85)
LEAF2   = lambda: mat('ER_Leaf2', (0.048, 0.100, 0.034), 0.85)
LEAF3   = lambda: mat('ER_Leaf3', (0.020, 0.058, 0.022), 0.85)
ASPH    = lambda: mat('ER_Asphalt', (0.035, 0.037, 0.040), 0.8)
LINE    = lambda: mat('ER_Line', (0.80, 0.80, 0.74), 0.55)

# ---------------------------------------------------------------- island shape
ISLAND = [(-2250, 470), (-2180, 602), (-2000, 680), (-1700, 710), (-1400, 716), (-1100, 705), (-800, 688), (-520, 655), (-320, 602), (-250, 511), (-310, 395), (-500, 335), (-800, 299), (-1100, 277), (-1400, 271), (-1700, 277), (-1980, 304), (-2160, 354), (-2250, 418)]

def terrain():
    coll = new_collection('ER_Terrain'); root = add_root('ER_Terrain_Root', coll)
    # city ground plates (north / south banks)
    b = Builder('ER_GroundN', mat('ER_Ground', (0.060, 0.062, 0.058), 0.9))
    b.box(-1250, 2750, -0.6, 14000, 3900, 1.2); b.build(coll, root)
    b = Builder('ER_GroundS', mat('ER_Ground', (0.060, 0.062, 0.058), 0.9))
    b.box(-1250, -1900, -0.6, 14000, 3200, 1.2); b.build(coll, root)
    # river band
    b = Builder('ER_River', WATER()); b.box(-1250, 250, -3.2, 14000, 1100, 2.8); b.build(coll, root)
    # island slab
    b = Builder('ER_Island', CONC())
    n = len(ISLAND)
    for i in range(n):
        x0, y0 = ISLAND[i]; x1, y1 = ISLAND[(i + 1) % n]
        b.quad((x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, -7.0), (x0, y0, -7.0))
    # top cap via fan from centroid
    cx = sum(p[0] for p in ISLAND) / n; cy = sum(p[1] for p in ISLAND) / n
    for i in range(n):
        x0, y0 = ISLAND[i]; x1, y1 = ISLAND[(i + 1) % n]
        b.tri((cx, cy, 0.02), (x0, y0, 0.02), (x1, y1, 0.02))
    b.build(coll, root)
    # top surface grass/paving plates
    b = Builder('ER_IslandTop', GRASS()); b.box(-1250, 480, 0.02, 1900, 236, 0.10); b.build(coll, root)
    # embankment coping + railing
    b = Builder('ER_Coping', STONE())
    r = Builder('ER_Railing', mat_metal('ER_Rail', (0.45, 0.46, 0.44)))
    for i in range(n):
        x0, y0 = ISLAND[i]; x1, y1 = ISLAND[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        b.box(mx, my, 0.05, L, 3.0, 0.5, rot=ang)
        r.box(mx, my, 0.95, L, 0.10, 0.08, rot=ang)
        r.box(mx, my, 0.55, L, 0.06, 0.06, rot=ang)
        cnt = max(2, int(L / 6))
        for k in range(cnt):
            t = (k + 0.5) / cnt
            px, py = x0 + dx * t, y0 + dy * t
            r.box(px, py, 0.55, 0.08, 0.08, 1.05)
    b.build(coll, root); r.build(coll, root)
    # lawns inside island
    b = Builder('ER_Lawns', GRASS())
    for cx, cy, sx, sy in [(-1700, 470, 260, 90), (-1150, 470, 220, 90), (-780, 500, 200, 80),
                           (-1950, 480, 180, 70), (-1350, 545, 300, 50)]:
        b.box(cx, cy, 0.14, sx, sy, 0.10)
    b.build(coll, root)
    # waterfront promenade band (inside shoreline)
    b = Builder('ER_Promenade', PAVE())
    n = len(ISLAND)
    cx0 = sum(p[0] for p in ISLAND) / n; cy0 = sum(p[1] for p in ISLAND) / n
    for i in range(n):
        x0, y0 = ISLAND[i]; x1, y1 = ISLAND[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if (x0 - cx0) * nx + (y0 - cy0) * ny < 0: nx, ny = -nx, -ny
        b.quad((x0 + nx * 2, y0 + ny * 2, 0.19), (x1 + nx * 2, y1 + ny * 2, 0.19),
               (x1 + nx * 15, y1 + ny * 15, 0.19), (x0 + nx * 15, y0 + ny * 15, 0.19))
    b.build(coll, root)
    # benches + bollards along promenade
    b = Builder('ER_Bench', DECK()); m = Builder('ER_Bollard', STONE())
    for i in range(n):
        x0, y0 = ISLAND[i]; x1, y1 = ISLAND[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if (x0 - cx0) * nx + (y0 - cy0) * ny < 0: nx, ny = -nx, -ny
        ang = math.atan2(dy, dx)
        cnt = max(1, int(L / 26))
        for k in range(cnt):
            t = (k + 0.5) / cnt
            px, py = x0 + dx * t + nx * 9, y0 + dy * t + ny * 9
            b.box(px, py, 0.19, 2.4, 0.55, 0.45, rot=ang)
            m.box(px, py - 1.4, 0.19, 0.25, 0.25, 0.9)
    b.build(coll, root); m.build(coll, root)
    # distant city massing on both banks (context only)
    b = Builder('ER_CityBlocks', mat('ER_CityBlock', (0.135, 0.140, 0.155), 0.55, 0.20))
    gw = Builder('ER_CityGlow', mat('ER_CityGlow', (0.95, 0.72, 0.42), 0.5, 0.0, (1.0, 0.68, 0.38), 2.2))
    rr = random.Random(77)
    for i in range(260):
        side = 1 if i % 2 == 0 else -1
        x = rr.uniform(-4200, 2600)
        if side > 0:
            y = rr.uniform(1500, 3000)
            if abs(x - 180) < 300 and y < 1700: continue
            if abs(x + 92) < 260 and y < 1650: continue
        else:
            y = rr.uniform(-2400, -450)
            if abs(x) < 460 and y > -1400: continue
            if abs(x - 650) < 400: continue
        w = rr.uniform(24, 62); d = rr.uniform(24, 62)
        r0 = rr.random()
        h = rr.uniform(28, 90) if r0 < 0.72 else (rr.uniform(90, 160) if r0 < 0.94 else rr.uniform(160, 260))
        b.box(x, y, -0.2, w, d, h)
        for k in range(2, max(3, int(h // 5))):
            if rr.random() < 0.62:
                gw.box(x, y - d / 2 - 0.15, k * 4.0, w * 0.72, 0.2, 1.6)
            if rr.random() < 0.30:
                gw.box(x + w / 2 + 0.15, y, k * 4.0, 0.2, d * 0.6, 1.6)
    b.build(coll, root); gw.build(coll, root)
    return coll, root

# ---------------------------------------------------------------- roads
def road_seg(coll, root, name, x0, y0, x1, y1, w=14, sw=4, lamps=True, trees=True):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    b = Builder(name + '_Pave', ASPH()); b.box(mx, my, 0.22, L, w, 0.16, rot=ang); b.build(coll, root)
    b = Builder(name + '_Walk', PAVE())
    for s in (-1, 1):
        b.box(mx + math.sin(ang) * s * (w / 2 + sw / 2), my - math.cos(ang) * s * (w / 2 + sw / 2),
              0.24, L, sw, 0.18, rot=ang)
    b.build(coll, root)
    b = Builder(name + '_Curb', STONE())
    for s in (-1, 1):
        b.box(mx + math.sin(ang) * s * (w / 2 + 0.15), my - math.cos(ang) * s * (w / 2 + 0.15),
              0.24, L, 0.3, 0.22, rot=ang)
    b.build(coll, root)
    b = Builder(name + '_Marks', LINE())
    nd = max(1, int(L / 10))
    for k in range(nd):
        t = (k + 0.5) / nd
        b.box(x0 + dx * t, y0 + dy * t, 0.30, 5.0, 0.14, 0.02, rot=ang)
    b.build(coll, root)
    if lamps:
        b = Builder(name + '_Lamps', DARK()); g = Builder(name + '_LampGlow', WARM())
        nl = max(2, int(L / 32))
        for k in range(nl):
            t = (k + 0.5) / nl
            for s in (-1, 1):
                px = x0 + dx * t + math.sin(ang) * s * (w / 2 + 2.0)
                py = y0 + dy * t - math.cos(ang) * s * (w / 2 + 2.0)
                b.box(px, py, 0.3, 0.16, 0.16, 8.0)
                g.box(px, py, 8.1, 0.55, 0.45, 0.18)
        b.build(coll, root); g.build(coll, root)
    if trees:
        b = Builder(name + '_Trunks', TRUNK()); leaves = Builder(name + '_Leaves', LEAF1())
        nt = max(2, int(L / 22))
        for k in range(nt):
            t = (k + 0.5) / nt
            for s in (-1, 1):
                px = x0 + dx * t + math.sin(ang) * s * (w / 2 + sw + 2.5)
                py = y0 + dy * t - math.cos(ang) * s * (w / 2 + sw + 2.5)
                h = R.uniform(9, 14)
                b.cylinder(px, py, 0.2, 0.22, h * 0.6, seg=8)
                blob(leaves, px, py, h * 0.70, h * 0.28, h * 0.28, h * 0.22)
                blob(leaves, px + h * 0.14, py - h * 0.09, h * 0.62, h * 0.17, h * 0.16, h * 0.14)
        b.build(coll, root); leaves.build(coll, root)

def roads():
    coll = new_collection('ER_Roads'); root = add_root('ER_Roads_Root', coll)
    # 晴波路 ring
    road_seg(coll, root, 'ER_Qingbo_N', -2150, 588, -350, 588, w=15, sw=4.5)
    road_seg(coll, root, 'ER_Qingbo_S', -2140, 386, -390, 392, w=15, sw=4.5)
    road_seg(coll, root, 'ER_Qingbo_W', -2140, 386, -2150, 588, w=15, sw=4.5)
    road_seg(coll, root, 'ER_Qingbo_E', -390, 392, -350, 588, w=15, sw=4.5)
    # inner streets
    road_seg(coll, root, 'ER_Yuchang', -1620, 392, -1620, 584, w=11, sw=3)
    road_seg(coll, root, 'ER_Xiaowu', -1120, 392, -1120, 584, w=11, sw=3)
    road_seg(coll, root, 'ER_Hongcheng', -1900, 392, -1900, 584, w=11, sw=3)
    road_seg(coll, root, 'ER_Yuetai', -2140, 490, -980, 490, w=13, sw=3.5)
    road_seg(coll, root, 'ER_Datong', -2140, 540, -1620, 540, w=10, sw=3)
    road_seg(coll, root, 'ER_Qinglan', -1120, 540, -390, 540, w=10, sw=3)
    return coll, root

# ---------------------------------------------------------------- star hall
def shell(b, cx, cy, L, W, H, rot=0.0, seg_x=26, seg_y=14, thick=1.2):
    """White sail-like shell roof: grid surface with thickness."""
    def P(u, v, dz=0.0):
        x = (u - 0.5) * L
        y = (v - 0.5) * W
        # height profile: high at u~0.62, tapering to edges; slight camber across v
        hu = math.sin(math.pi * min(1.0, max(0.0, u)) ** 0.85) ** 0.75
        hv = math.cos((v - 0.5) * math.pi * 0.92)
        z = dz + H * hu * (0.35 + 0.65 * hv)
        c, s = math.cos(rot), math.sin(rot)
        return (cx + x * c - y * s, cy + x * s + y * c, z)
    top = [[P(i / seg_x, j / seg_y) for j in range(seg_y + 1)] for i in range(seg_x + 1)]
    bot = [[P(i / seg_x, j / seg_y, -thick) for j in range(seg_y + 1)] for i in range(seg_x + 1)]
    for i in range(seg_x):
        for j in range(seg_y):
            b.quad(top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])
            b.quad(bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j])
    for i in range(seg_x):
        b.quad(top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0])
        b.quad(bot[i][seg_y], bot[i + 1][seg_y], top[i + 1][seg_y], top[i][seg_y])
    for j in range(seg_y):
        b.quad(bot[0][j], bot[0][j + 1], top[0][j + 1], top[0][j])
        b.quad(top[seg_x][j], top[seg_x][j + 1], bot[seg_x][j + 1], bot[seg_x][j])

def star_hall():
    coll = new_collection('ER_Xinghai'); root = add_root('ER_Xinghai_Root', coll, (-1750, 505, 0))
    # podium plaza
    b = Builder('XH_Podium', PAVE()); b.box(0, 0, 0.3, 210, 150, 0.6); b.build(coll, root)
    b = Builder('XH_Steps', STONE())
    for k in range(4):
        b.box(0, -76 - k * 2.0, 0.3, 120, 2.0, 0.16 * (4 - k) + 0.1)
    b.build(coll, root)
    # glass lobby
    b = Builder('XH_LobbyGlass', CLEAR()); b.box(0, 10, 0.9, 96, 52, 13.0); b.build(coll, root)
    b = Builder('XH_LobbyFrame', DARK())
    for k in range(9):
        b.box(-48 + k * 12, -16.2, 1.0, 0.3, 0.3, 12.8)
    b.box(0, -16.2, 13.6, 96, 0.4, 0.4)
    b.box(0, -16.2, 0.9, 96, 0.4, 0.3)
    b.build(coll, root)
    # lobby interior: floor, ceiling light coves, ticket desk, stair
    b = Builder('XH_LobbyFloor', mat('ER_LobbyStone', (0.46, 0.43, 0.38), 0.35)); b.box(0, 10, 0.9, 94, 50, 0.2); b.build(coll, root)
    b = Builder('XH_LobbyGlow', mat('ER_LobbyGlow', (1.0, 0.80, 0.52), 0.5, 0.0, (1.0, 0.78, 0.50), 4.0))
    for k in range(3):
        b.box(0, 4 + k * 6, 11.4, 88, 3.0, 0.5)
    b.build(coll, root)
    b = Builder('XH_LobbyCeil', mat('ER_Ceiling', (0.55, 0.53, 0.48), 0.6)); b.box(0, 10, 12.6, 94, 50, 0.3); b.build(coll, root)
    b = Builder('XH_Ticket', DECK()); b.box(-24, 4, 1.1, 12, 1.4, 1.1); b.build(coll, root)
    b = Builder('XH_Stair', STONE())
    for k in range(16):
        b.box(30, 22 - k * 0.55, 1.1 + k * 0.62, 14, 0.6, 0.6)
    b.build(coll, root)
    # main symphony hall volume
    b = Builder('XH_MainBody', WHITE()); b.box(-8, 30, 0.9, 84, 64, 24.0); b.build(coll, root)
    b = Builder('XH_MainGlass', GLASS())
    for k in range(6):
        b.box(-50 + k * 17, 30, 6.0, 12, 66, 14.0)
    b.build(coll, root)
    # main sail shell
    b = Builder('XH_MainShell', WHITE()); shell(b, -8, 30, 108, 88, 58, rot=0.0, thick=1.6); b.build(coll, root)
    # shell ribs
    b = Builder('XH_MainRibs', mat_metal('ER_Rib', (0.62, 0.62, 0.58)))
    for k in range(9):
        u = 0.08 + k * 0.105
        for j in range(14):
            v0 = j / 14; v1 = (j + 1) / 14
            p0 = ((u - 0.5) * 108, (v0 - 0.5) * 88, 58 * (math.sin(math.pi * u ** 0.85) ** 0.75) * (0.35 + 0.65 * math.cos((v0 - 0.5) * math.pi * 0.92)) + 0.4)
            p1 = ((u - 0.5) * 108, (v1 - 0.5) * 88, 58 * (math.sin(math.pi * u ** 0.85) ** 0.75) * (0.35 + 0.65 * math.cos((v1 - 0.5) * math.pi * 0.92)) + 0.4)
            b.beam((-8 + p0[0], 30 + p0[1], p0[2]), (-8 + p1[0], 30 + p1[1], p1[2]), w=0.22, h=0.22)
    b.build(coll, root)
    # chamber hall
    b = Builder('XH_Chamber', WHITE()); b.box(66, -18, 0.9, 46, 42, 15.0); b.build(coll, root)
    b = Builder('XH_ChamberGlass', GLASS()); b.box(66, -39.2, 2.0, 40, 0.6, 12.0); b.build(coll, root)
    b = Builder('XH_ChamberShell', WHITE()); shell(b, 66, -18, 58, 52, 27, thick=1.1); b.build(coll, root)
    # backstage / service wing
    b = Builder('XH_Back', CREAM()); b.box(-8, 66, 0.9, 90, 22, 14.0); b.build(coll, root)
    # canopy over entrance
    b = Builder('XH_Canopy', mat_metal('ER_Canopy', (0.70, 0.70, 0.66)))
    b.box(0, -30, 9.2, 104, 30, 0.5); b.build(coll, root)
    for k in range(7):
        b.box(-45 + k * 15, -43, 0.4, 0.35, 0.35, 8.8)
    b.build(coll, root)
    # plaza lights + flag poles
    b = Builder('XH_Poles', mat_metal('ER_Pole', (0.55, 0.56, 0.54)))
    g = Builder('XH_PoleGlow', WARM())
    for k in range(8):
        px = -90 + k * 26; py = -62
        b.box(px, py, 0.6, 0.2, 0.2, 7.0); g.box(px, py, 7.6, 0.5, 0.5, 0.3)
    for k in range(3):
        b.box(-16 + k * 16, -70, 0.6, 0.16, 0.16, 18.0)
    b.build(coll, root); g.build(coll, root)
    # water feature
    b = Builder('XH_Pool', WATER()); b.box(0, -58, 0.35, 40, 12, 0.25); b.build(coll, root)
    b = Builder('XH_PoolRim', STONE()); b.box(0, -58, 0.32, 42, 14, 0.2); b.build(coll, root)
    print('STAR_HALL built')
    return coll

# ---------------------------------------------------------------- art museum
def art_museum():
    coll = new_collection('ER_Museum'); root = add_root('ER_Museum_Root', coll, (-1180, 528, 0))
    b = Builder('AM_Podium', PAVE()); b.box(0, 0, 0.25, 150, 110, 0.5); b.build(coll, root)
    # recessed glass ground floor
    b = Builder('AM_Base', GLASS()); b.box(0, 8, 0.5, 88, 58, 6.2); b.build(coll, root)
    # main white box, 4 levels with recessed glass bands
    b = Builder('AM_Body', WHITE()); b.box(0, 8, 6.6, 96, 66, 20.0); b.build(coll, root)
    b = Builder('AM_Bands', GLASS())
    for k in range(3):
        b.box(0, 8, 11.5 + k * 5.2, 97, 67, 1.8)
    b.build(coll, root)
    b = Builder('AM_Slats', mat_metal('ER_AluSlat', (0.60, 0.60, 0.56)))
    for k in range(24):
        b.box(-47 + k * 4.1, -25.3, 6.6, 0.22, 0.5, 20.0)
    b.build(coll, root)
    # red sandstone accent wall + banner
    b = Builder('AM_Stone', mat('ER_RedStone', (0.22, 0.055, 0.030), 0.62))
    b.box(-40, -34.5, 0.5, 16, 1.2, 12.0); b.build(coll, root)
    b = Builder('AM_Banner', mat('ER_Banner', (0.62, 0.10, 0.06), 0.6))
    b.box(6, -34.6, 2.0, 18, 0.4, 3.2); b.build(coll, root)
    # glazed atrium + entrance
    b = Builder('AM_Atrium', CLEAR()); b.box(28, -34, 0.6, 26, 12, 20.0); b.build(coll, root)
    b = Builder('AM_AtriumFrame', DARK())
    for k in range(5):
        b.box(16 + k * 6, -40.2, 0.8, 0.22, 0.25, 19.8)
    b.build(coll, root)
    # cantilevered roof
    b = Builder('AM_Roof', WHITE()); b.box(2, 6, 26.6, 104, 74, 1.6); b.build(coll, root)
    b = Builder('AM_RoofEdge', DARK()); b.box(2, 6, 27.0, 105, 75, 0.35); b.build(coll, root)
    # ramp
    b = Builder('AM_Ramp', STONE())
    for k in range(20):
        b.box(-46 + k * 1.2, -40, 0.4 + k * 0.35, 1.3, 9, 0.36)
    b.build(coll, root)
    b = Builder('AM_RampRail', mat_metal('ER_Rail2', (0.5, 0.5, 0.48)))
    for k in range(20):
        b.box(-46 + k * 1.2, -35.2, 1.4 + k * 0.35, 1.3, 0.1, 0.9)
    b.build(coll, root)
    # interior lobby visible
    b = Builder('AM_LobbyFloor', mat('ER_MuseumFloor', (0.50, 0.48, 0.44), 0.3)); b.box(28, -28, 0.7, 24, 18, 0.15); b.build(coll, root)
    b = Builder('AM_LobbyLight', WARM())
    for k in range(4):
        b.box(18 + k * 6.5, -28, 12.0, 5.0, 0.4, 0.2)
    b.build(coll, root)
    # cantilevered upper gallery + roof lantern
    b = Builder('AM_Cant', WHITE()); b.box(4, -14, 27.2, 72, 34, 8.0); b.build(coll, root)
    b = Builder('AM_CantGlass', GLASS()); b.box(4, -30.9, 27.6, 70, 0.4, 6.8); b.build(coll, root)
    b = Builder('AM_Lantern', mat_glass('ER_Lantern', (0.75, 0.82, 0.85), rough=0.08))
    b.box(-18, 12, 35.2, 26, 18, 5.0); b.build(coll, root)
    b = Builder('AM_LanternCap', WHITE()); b.box(-18, 12, 40.1, 28, 20, 0.8); b.build(coll, root)
    # forecourt steps, flags, signage
    b = Builder('AM_Forecourt', STONE())
    for k in range(5):
        b.box(0, -66 - k * 2.4, 0.3, 96, 2.4, 0.18 * (5 - k) + 0.1)
    b.build(coll, root)
    b = Builder('AM_Flags', mat_metal('ER_FlagPole', (0.62, 0.63, 0.60)))
    for k in range(4):
        b.box(-30 + k * 20, -80, 0.4, 0.14, 0.14, 14.0)
    b.build(coll, root)
    # outdoor sculpture dots
    b = Builder('AM_Sculpt', mat('ER_Bronze', (0.18, 0.11, 0.05), 0.35, 0.7))
    for k in range(5):
        b.box(-60 + k * 22, -52, 0.8, 2.2, 2.2, 4.0)
    b.build(coll, root)
    print('MUSEUM built')
    return coll

# ---------------------------------------------------------------- sports park
def sports_park():
    coll = new_collection('ER_Sport'); root = add_root('ER_Sport_Root', coll, (-760, 470, 0))
    b = Builder('SP_Apron', PAVE()); b.box(0, 0, 0.22, 230, 150, 0.10); b.build(coll, root)
    # running track ring (8 lanes)
    b = Builder('SP_Track', RED())
    seg = 48
    for i in range(seg):
        a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
        for rad, wid in ((62, 9.0),):
            for k in range(6):
                rr = rad + k * 1.5
                p0 = (math.cos(a0) * rr * 1.52, math.sin(a0) * rr)
                p1 = (math.cos(a1) * rr * 1.52, math.sin(a1) * rr)
                b.beam((p0[0], p0[1], 0.34), (p1[0], p1[1], 0.34), w=1.55, h=0.08)
    b.build(coll, root)
    # infield pitch
    b = Builder('SP_Pitch', mat('ER_Pitch', (0.055, 0.135, 0.048), 0.9)); b.box(0, 0, 0.30, 132, 58, 0.16); b.build(coll, root)
    b = Builder('SP_PitchLine', LINE())
    b.box(0, 0, 0.48, 132, 0.16, 0.02); b.box(0, 29, 0.48, 132, 0.16, 0.02); b.box(0, -29, 0.48, 132, 0.16, 0.02)
    b.box(-66, 0, 0.48, 0.16, 58, 0.02); b.box(66, 0, 0.48, 0.16, 58, 0.02)
    b.box(0, 0, 0.48, 0.16, 58, 0.02)
    b.build(coll, root)
    # goals
    b = Builder('SP_Goals', WHITE())
    for sx in (-63, 63):
        b.box(sx, 0, 2.0, 0.2, 7.4, 0.2); b.box(sx, 3.7, 1.1, 0.2, 0.2, 2.4); b.box(sx, -3.7, 1.1, 0.2, 0.2, 2.4)
    b.build(coll, root)
    # small grandstand on north side
    b = Builder('SP_Stand', CONC())
    for k in range(8):
        b.box(0, 56 + k * 2.2, 0.3 + k * 0.55, 120, 2.2, 0.55)
    b.build(coll, root)
    b = Builder('SP_StandSeat', mat('ER_Seat', (0.10, 0.22, 0.40), 0.7))
    for k in range(8):
        b.box(0, 55 + k * 2.2, 0.95 + k * 0.55, 118, 0.45, 0.45)
    b.build(coll, root)
    b = Builder('SP_StandRoof', WHITE()); b.box(0, 64, 12.0, 124, 20, 0.8); b.build(coll, root)
    b = Builder('SP_StandCol', mat_metal('ER_Col', (0.5, 0.5, 0.48)))
    for k in range(7):
        b.box(-54 + k * 18, 72, 0.4, 0.5, 0.5, 11.6)
    b.build(coll, root)
    # flood light masts
    b = Builder('SP_Masts', mat_metal('ER_Mast', (0.45, 0.47, 0.46)))
    g = Builder('SP_MastGlow', COOL())
    for sx, sy in [(-105, 62), (105, 62), (-105, -60), (105, -60)]:
        b.box(sx, sy, 0.4, 0.7, 0.7, 26.0)
        for k in range(4):
            g.box(sx, sy, 26.6 + k * 0.6, 4.6, 0.5, 0.4)
    b.build(coll, root); g.build(coll, root)
    # fence
    b = Builder('SP_Fence', mat_metal('ER_Fence', (0.30, 0.32, 0.31)))
    for i in range(60):
        a = 2 * math.pi * i / 60
        b.box(math.cos(a) * 118 * 1.45, math.sin(a) * 92, 1.4, 0.12, 0.12, 2.4)
    b.build(coll, root)
    print('SPORT built')
    return coll

# ---------------------------------------------------------------- villas
def villa(coll, root, idx, x, y, rot, w, d, floors, wall_col, roof_terrace=True):
    pre = 'V%03d' % idx
    wall = mat('ER_VillaWall%d' % (idx % 5), wall_col, 0.7)
    trim = mat('ER_VillaTrim', (0.52, 0.50, 0.45), 0.5)
    glass = mat_glass('ER_VillaGlass', (0.02, 0.035, 0.045), rough=0.06, metallic=0.8)
    # garden plot
    b = Builder(pre + '_Plot', GRASS()); b.box(0, 0, 0.16, w + 22, d + 22, 0.12); b.build(coll, root)
    b = Builder(pre + '_Wall', trim)
    hw = (w + 22) / 2; hd = (d + 22) / 2
    b.box(0, hd, 1.0, w + 22, 0.4, 1.8); b.box(0, -hd, 1.0, w + 22, 0.4, 1.8)
    b.box(hw, 0, 1.0, 0.4, d + 22, 1.8); b.box(-hw, 0, 1.0, 0.4, d + 22, 1.8)
    b.build(coll, root)
    # house
    fh = 3.3
    b = Builder(pre + '_Body', wall); b.box(0, 0, 0.3, w, d, fh * floors); b.build(coll, root)
    # floor slabs / eaves
    b = Builder(pre + '_Slabs', trim)
    for k in range(1, floors + 1):
        b.box(0, 0, 0.3 + k * fh - 0.22, w + 1.4, d + 1.4, 0.3)
    b.build(coll, root)
    # glazing bands
    b = Builder(pre + '_Glass', glass)
    for k in range(floors):
        z = 0.3 + k * fh + 0.7
        for sy in (-1, 1):
            b.box(0, sy * (d / 2 + 0.03), z, w - 3.2, 0.12, fh * 0.55)
        for sx in (-1, 1):
            b.box(sx * (w / 2 + 0.03), 0, z, 0.12, d - 3.2, fh * 0.55)
    b.build(coll, root)
    # balcony rails
    b = Builder(pre + '_Rail', trim)
    for k in range(1, floors):
        b.box(0, -d / 2 - 0.75, 0.3 + k * fh + 0.35, w * 0.7, 0.1, 0.85)
        b.box(0, -d / 2 - 0.75, 0.3 + k * fh - 0.12, w * 0.72, 1.6, 0.16)
    b.build(coll, root)
    # warm interior glow at dusk
    glow = Builder(pre + '_Glow', mat('ER_VillaGlow', (1.0, 0.70, 0.36), 0.4, 0.0, (1.0, 0.66, 0.34), 2.4))
    for k in range(floors):
        z = 0.3 + k * fh + 1.1
        for sx in (-1, 1):
            if (idx + k) % 3 == 0: continue
            glow.box(sx * (w / 2 + 0.06), 0, z, 0.10, d * 0.5, 1.1)
    glow.build(coll, root)
    # roof terrace parapet + pergola
    b = Builder(pre + '_Roof', trim)
    b.box(0, 0, 0.3 + floors * fh, w + 0.8, 0.3, 1.0)
    b.box(0, 0, 0.3 + floors * fh, w + 0.8, d + 0.8, 0.2)
    b.box(0, d / 2, 1.0 + floors * fh, w, 0.3, 1.0)
    b.box(0, -d / 2, 1.0 + floors * fh, w, 0.3, 1.0)
    b.box(w / 2, 0, 1.0 + floors * fh, 0.3, d, 1.0)
    b.box(-w / 2, 0, 1.0 + floors * fh, 0.3, d, 1.0)
    b.build(coll, root)
    # garage canopy + car
    b = Builder(pre + '_Carport', trim); b.box(-w / 2 - 3.0, -d / 2 + 3, 3.0, 7, 6, 0.25); b.build(coll, root)
    b = Builder(pre + '_Car', mat('ER_Car%d' % (idx % 6), [(0.62, 0.62, 0.60), (0.06, 0.07, 0.09), (0.30, 0.05, 0.04), (0.10, 0.18, 0.30), (0.55, 0.55, 0.52), (0.20, 0.20, 0.22)][idx % 6], 0.35, 0.4))
    b.box(-w / 2 - 3.0, -d / 2 + 3, 0.55, 4.4, 1.9, 1.0); b.box(-w / 2 - 3.0, -d / 2 + 3, 1.5, 2.4, 1.7, 0.6)
    b.build(coll, root)
    # pool in garden
    b = Builder(pre + '_Pool', WATER()); b.box(w / 2 - 6, -d / 2 - 4, 0.28, 12, 6, 0.2); b.build(coll, root)
    # path
    b = Builder(pre + '_Path', PAVE()); b.box(0, -hd - 2, 0.20, 4, 8, 0.14); b.build(coll, root)
    # garden trees
    tb = Builder(pre + '_GTrunk', TRUNK()); lb = Builder(pre + '_GLeaf', LEAF1())
    for k, (gx, gy) in enumerate([(-hw + 4, -hd + 4), (hw - 4, hd - 4)]):
        h = 7.5 + idx % 4
        tb.box(gx, gy, 0.2, 0.36, 0.36, h * 0.55)
        lb.box(gx, gy, h * 0.42, h * 0.6, h * 0.55, h * 0.45)
    tb.build(coll, root); lb.build(coll, root)

def villas():
    coll = new_collection('ER_Villas'); root = add_root('ER_Villas_Root', coll)
    cols = [(0.62, 0.60, 0.55), (0.50, 0.48, 0.43), (0.66, 0.62, 0.54), (0.45, 0.44, 0.40), (0.58, 0.54, 0.46)]
    idx = 0
    # south belt villas
    for gx in range(-2100, -450, 62):
        for gy in (352, 396, 440):
            if R.random() < 0.25: continue
            idx += 1
            villa(coll, root, idx, gx, gy, R.choice([0, 90, 180, 270]), R.uniform(13, 17), R.uniform(11, 14),
                  R.choice([2, 3, 3]), R.choice(cols))
    # north belt villas (between landmarks)
    for gx in range(-2150, -430, 62):
        if -1900 < gx < -1560 or -1290 < gx < -1050 or -960 < gx < -560:
            continue
        for gy in (560, 600, 640):
            if R.random() < 0.22: continue
            idx += 1
            villa(coll, root, idx, gx, gy, R.choice([0, 90, 180]), R.uniform(12, 16), R.uniform(10, 13),
                  R.choice([2, 3]), R.choice(cols))
    # west cluster
    for gx in range(-2110, -1880, 56):
        for gy in (500, 534):
            idx += 1
            villa(coll, root, idx, gx, gy, R.choice([0, 90]), R.uniform(12, 15), R.uniform(10, 13), 2, R.choice(cols))
    print('VILLAS', idx)
    return coll

# ---------------------------------------------------------------- apartments west
def apartments():
    coll = new_collection('ER_Apartments'); root = add_root('ER_Apartments_Root', coll)
    specs = [(-2010, 470, 26, 20, 13), (-1950, 540, 22, 18, 11), (-2060, 540, 20, 17, 10)]
    for i, (x, y, w, d, fl) in enumerate(specs):
        pre = 'AP%d' % i
        b = Builder(pre + '_Body', mat('ER_AptWall%d' % i, [(0.60, 0.58, 0.52), (0.52, 0.50, 0.45), (0.64, 0.60, 0.53)][i], 0.7))
        b.box(x, y, 0.3, w, d, fl * 3.1); b.build(coll, root)
        b = Builder(pre + '_Glass', mat_glass('ER_AptGlass', (0.02, 0.035, 0.05), rough=0.06, metallic=0.82))
        for k in range(fl):
            z = 0.3 + k * 3.1 + 0.7
            for sy in (-1, 1):
                b.box(x, y + sy * (d / 2 + 0.03), z, w - 2.5, 0.12, 1.7)
            for sx in (-1, 1):
                b.box(x + sx * (w / 2 + 0.03), y, z, 0.12, d - 2.2, 1.7)
        b.build(coll, root)
        b = Builder(pre + '_Balc', mat('ER_AptBalc', (0.55, 0.53, 0.47), 0.6))
        for k in range(1, fl):
            b.box(x, y - d / 2 - 0.7, 0.3 + k * 3.1, w * 0.9, 1.4, 0.16)
            b.box(x, y - d / 2 - 1.35, 0.3 + k * 3.1 + 0.5, w * 0.9, 0.1, 0.9)
        b.build(coll, root)
        b = Builder(pre + '_Roof', mat('ER_AptRoof', (0.42, 0.41, 0.37), 0.7))
        b.box(x, y, 0.3 + fl * 3.1, w + 1.0, d + 1.0, 0.5)
        b.box(x + w * 0.2, y, 0.8 + fl * 3.1, 6, 5, 3.0)  # roof plant
        b.build(coll, root)
    print('APARTMENTS', len(specs))
    return coll

# ---------------------------------------------------------------- trees (island wide)
def blob(b, cx, cy, cz, rx, ry, rz, seg=9, rings=6):
    """UV-sphere-ish foliage blob; deterministic, merges into one Builder."""
    for i in range(rings):
        t0 = math.pi * i / rings; t1 = math.pi * (i + 1) / rings
        for j in range(seg):
            p0 = 2 * math.pi * j / seg; p1 = 2 * math.pi * (j + 1) / seg
            def P(t, p):
                return (cx + rx * math.sin(t) * math.cos(p),
                        cy + ry * math.sin(t) * math.sin(p),
                        cz + rz * math.cos(t))
            b.quad(P(t0, p0), P(t0, p1), P(t1, p1), P(t1, p0), flip=True)

def tree(coll, root, name, x, y, h, kind):
    leaf = {'banyan': LEAF1(), 'kapok': LEAF2(), 'sweet': LEAF2(), 'palm': LEAF3()}[kind]
    tb = Builder(name + '_T', TRUNK()); lb = Builder(name + '_L', leaf)
    tb.cylinder(x, y, 0.15, 0.26 if kind != 'banyan' else 0.34, h * 0.62, seg=8)
    if kind == 'palm':
        for k in range(9):
            a = 2 * math.pi * k / 9
            lb.beam((x, y, h * 0.88), (x + math.cos(a) * h * 0.30, y + math.sin(a) * h * 0.30, h * 0.74), w=0.9, h=0.10)
        blob(lb, x, y, h * 0.90, h * 0.14, h * 0.14, h * 0.10)
    elif kind == 'banyan':
        blob(lb, x, y, h * 0.70, h * 0.34, h * 0.32, h * 0.24)
        blob(lb, x + h * 0.20, y + h * 0.10, h * 0.62, h * 0.22, h * 0.20, h * 0.16)
        blob(lb, x - h * 0.18, y - h * 0.12, h * 0.64, h * 0.21, h * 0.22, h * 0.15)
        blob(lb, x + h * 0.05, y - h * 0.20, h * 0.58, h * 0.18, h * 0.17, h * 0.13)
    else:
        blob(lb, x, y, h * 0.72, h * 0.26, h * 0.26, h * 0.22)
        blob(lb, x + h * 0.16, y - h * 0.10, h * 0.63, h * 0.17, h * 0.16, h * 0.15)
        blob(lb, x - h * 0.14, y + h * 0.11, h * 0.66, h * 0.16, h * 0.17, h * 0.13)
    tb.build(coll, root); lb.build(coll, root)

def trees():
    coll = new_collection('ER_Trees'); root = add_root('ER_Trees_Root', coll)
    n = 0
    # waterfront ring
    for i in range(150):
        t = i / 150
        # walk the island polygon
        seg = t * len(ISLAND)
        k = int(seg) % len(ISLAND); f = seg - int(seg)
        x0, y0 = ISLAND[k]; x1, y1 = ISLAND[(k + 1) % len(ISLAND)]
        x = x0 + (x1 - x0) * f; y = y0 + (y1 - y0) * f
        cx, cy = -1250, 470
        dx, dy = x - cx, y - cy; L = math.hypot(dx, dy)
        x -= dx / L * 10; y -= dy / L * 10
        n += 1
        tree(coll, root, 'ERT%03d' % n, x + R.uniform(-4, 4), y + R.uniform(-4, 4), R.uniform(11, 17), R.choice(['banyan', 'sweet', 'palm']))
    # park clusters
    for cx, cy, sx, sy, cnt in [(-1700, 470, 240, 80, 40), (-1150, 470, 200, 80, 34), (-780, 505, 180, 70, 26),
                                (-1980, 480, 160, 60, 20), (-1350, 548, 280, 40, 24)]:
        for i in range(cnt):
            tx = cx + R.uniform(-sx / 2, sx / 2); ty = cy + R.uniform(-sy / 2, sy / 2)
            if -930 < tx < -560 and 360 < ty < 585:
                continue
            n += 1
            tree(coll, root, 'ERT%03d' % n, tx, ty, R.uniform(10, 18), R.choice(['banyan', 'kapok', 'sweet', 'palm']))
    # street trees between villas
    for gx in range(-2060, -520, 66):
        for gy in (426, 462):
            n += 1
            tree(coll, root, 'ERT%03d' % n, gx + 37, gy, R.uniform(10, 15), 'sweet')
    print('TREES', n)
    return coll

# ---------------------------------------------------------------- tennis + pier
def tennis_pier():
    coll = new_collection('ER_Recreation'); root = add_root('ER_Recreation_Root', coll)
    b = Builder('ER_Tennis', mat('ER_Court', (0.10, 0.20, 0.14), 0.85))
    for i in range(4):
        cx = -520; cy = 660 + (i % 2) * 0 - (i // 2) * 34
        cx = -520 - (i % 2) * 40
        b.box(cx, cy, 0.3, 34, 17, 0.12)
    b.build(coll, root)
    b = Builder('ER_TennisLine', LINE())
    for i in range(4):
        cy = 660 - (i // 2) * 34; cx = -520 - (i % 2) * 40
        b.box(cx, cy, 0.43, 34, 0.14, 0.02); b.box(cx, cy - 8, 0.43, 34, 0.14, 0.02)
        b.box(cx, cy + 8, 0.43, 34, 0.14, 0.02); b.box(cx, cy, 0.43, 0.14, 17, 0.02)
        b.box(cx, cy, 0.43, 23, 0.14, 0.02)
    b.build(coll, root)
    b = Builder('ER_TennisFence', mat_metal('ER_Fence2', (0.26, 0.30, 0.26)))
    for i in range(4):
        cy = 660 - (i // 2) * 34; cx = -520 - (i % 2) * 40
        for sx in (-17, 17):
            b.box(cx + sx, cy, 2.0, 0.1, 17, 3.6)
        for sy in (-8.5, 8.5):
            b.box(cx, cy + sy, 2.0, 34, 0.1, 3.6)
    b.build(coll, root)
    # pier on south shore
    b = Builder('ER_Pier', DECK()); b.box(-1300, 285, 0.35, 26, 40, 0.5); b.build(coll, root)
    b = Builder('ER_PierPosts', TRUNK())
    for sx in (-11, 11):
        for k in range(5):
            b.box(-1300 + sx, 268 + k * 8, -4, 0.6, 0.6, 4.6)
    b.build(coll, root)
    b = Builder('ER_PierRail', mat_metal('ER_Rail3', (0.5, 0.5, 0.48)))
    for sx in (-12.6, 12.6):
        b.box(-1300 + sx, 285, 1.2, 0.12, 40, 0.1)
        for k in range(10):
            b.box(-1300 + sx, 266 + k * 4, 0.8, 0.1, 0.1, 0.9)
    b.build(coll, root)
    # ferry kiosk
    b = Builder('ER_Kiosk', WHITE()); b.box(-1310, 300, 0.6, 10, 7, 4.0); b.build(coll, root)
    b = Builder('ER_KioskGlass', GLASS()); b.box(-1310, 296.4, 1.2, 8.6, 0.2, 2.6); b.build(coll, root)
    print('RECREATION built')
    return coll

# ---------------------------------------------------------------- island park
def island_park():
    coll = new_collection('ER_Park'); root = add_root('ER_Park_Root', coll, (-470, 655, 0))
    b = Builder('PK_Lawn', GRASS()); b.box(0, 0, 0.14, 210, 120, 0.10); b.build(coll, root)
    b = Builder('PK_Lake', WATER()); b.box(-20, 0, 0.22, 110, 62, 0.18); b.build(coll, root)
    b = Builder('PK_LakeRim', STONE()); b.box(-20, 0, 0.20, 114, 66, 0.14); b.build(coll, root)
    # boardwalk + pavilion on lake
    b = Builder('PK_Boardwalk', DECK()); b.box(-20, -34, 0.30, 96, 4.0, 0.16); b.build(coll, root)
    b = Builder('PK_Pavilion', mat('ER_Timber', (0.24, 0.14, 0.075), 0.6))
    b.box(38, -6, 0.3, 12, 12, 0.4)
    for sx in (-5, 5):
        for sy in (-5, 5):
            b.box(38 + sx, -6 + sy, 0.7, 0.35, 0.35, 4.2)
    b.build(coll, root)
    b = Builder('PK_Roof', mat('ER_Tile', (0.19, 0.075, 0.045), 0.7))
    b.box(38, -6, 5.0, 15, 15, 0.5); b.box(38, -6, 5.5, 9, 9, 1.6); b.build(coll, root)
    # stone bridge over lake
    b = Builder('PK_Bridge', STONE()); b.box(-20, 32, 0.4, 10, 26, 0.5)
    b.box(-20, 32, 0.9, 4, 26, 0.4); b.build(coll, root)
    # paths
    b = Builder('PK_Path', PAVE()); b.box(-20, 44, 0.22, 190, 4, 0.10); b.build(coll, root)
    b = Builder('PK_Path2', PAVE()); b.box(30, 10, 0.22, 4, 90, 0.10); b.build(coll, root)
    print('PARK built')
    return coll

# ---------------------------------------------------------------- bridges
def bridge(coll, root, name, x, y0, y1, w=30, deck=9.0, tower=True):
    b = Builder(name + '_Deck', CONC()); L = abs(y1 - y0); my = (y0 + y1) / 2
    b.box(x, my, deck - 1.2, w, L, 1.2); b.build(coll, root)
    b = Builder(name + '_Road', ASPH()); b.box(x, my, deck, w - 8, L, 0.1); b.build(coll, root)
    b = Builder(name + '_Walk', PAVE())
    for s in (-1, 1):
        b.box(x + s * (w / 2 - 2.8), my, deck + 0.1, 4.6, L, 0.14)
    b.build(coll, root)
    b = Builder(name + '_Rail', mat_metal('ER_BridgeRail', (0.55, 0.56, 0.54)))
    for s in (-1, 1):
        b.box(x + s * (w / 2 - 0.6), my, deck + 1.0, 0.18, L, 0.12)
        for k in range(int(L // 8)):
            b.box(x + s * (w / 2 - 0.6), y0 + k * 8, deck + 0.6, 0.16, 0.16, 1.2)
    b.build(coll, root)
    b = Builder(name + '_Piers', CONC())
    for k in range(4):
        py = y0 + L * (k + 0.5) / 4
        for s in (-1, 1):
            b.box(x + s * w * 0.26, py, -5, 3.4, 3.4, deck + 4.0)
    b.build(coll, root)
    b = Builder(name + '_Lamps', DARK()); g = Builder(name + '_Glow', WARM())
    for k in range(int(L // 30)):
        py = y0 + 12 + k * 30
        for s in (-1, 1):
            b.box(x + s * (w / 2 - 1.6), py, deck + 0.2, 0.18, 0.18, 7.5)
            g.box(x + s * (w / 2 - 1.6), py, deck + 7.7, 0.5, 0.45, 0.2)
    b.build(coll, root); g.build(coll, root)

def bridges():
    coll = new_collection('ER_Bridges'); root = add_root('ER_Bridges_Root', coll)
    # 广州大桥：岛东端南北向跨江（简化两跨）
    bridge(coll, root, 'ER_GZBridge', -330, -340, 900, w=32, deck=10.0)
    # 海印大桥：岛西侧
    bridge(coll, root, 'ER_HaiyinBridge', -2230, -340, 900, w=28, deck=9.0)
    print('BRIDGES built')
    return coll
