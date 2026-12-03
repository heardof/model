"""二沙岛其余单体：美术馆、体育公园、别墅 A/B、公寓。"""
import bpy, math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import Builder, reset_scene, new_collection, add_root
import hero_mat as HM
import tree_kit

FRESH = True  # False 时并入合成场景，不重置场景


def mats():
    return dict(
        white=HM.pbr('W_Stone', (0.735, 0.725, 0.695), rough=0.42, bevel=0.04, bump=0.06, bump_scale=55),
        white2=HM.pbr('W_Stone2', (0.66, 0.655, 0.625), rough=0.48, bevel=0.035, bump=0.08, bump_scale=40),
        stone=HM.pbr('W_Granite', (0.33, 0.325, 0.305), rough=0.5, bevel=0.03, bump=0.12, bump_scale=24),
        pave=HM.pbr('W_Pave', (0.355, 0.345, 0.320), rough=0.66, bevel=0.02, bump=0.28, bump_scale=10),
        joint=HM.pbr('W_Joint', (0.16, 0.155, 0.145), rough=0.7, bevel=0.0),
        glass=HM.glass('W_Glass', base=(0.012, 0.028, 0.038), rough=0.03, glow=0.45),
        mull=HM.pbr('W_Mull', (0.05, 0.052, 0.056), rough=0.3, metal=0.7, bevel=0.008),
        warm=HM.lit('W_Warm', (1.0, 0.74, 0.44), 8.0),
        deck=HM.pbr('W_Deck', (0.30, 0.21, 0.13), rough=0.55, bevel=0.02, bump=0.12),
        water=HM.pbr('W_Water', (0.008, 0.020, 0.026), rough=0.03, metal=0.1),
        green=HM.pbr('W_Green', (0.052, 0.100, 0.042), rough=0.78, bump=0.3, bump_scale=35),
        red=HM.pbr('W_Red', (0.30, 0.075, 0.045), rough=0.6, bevel=0.01, bump=0.15),
        track=HM.pbr('W_Track', (0.36, 0.095, 0.065), rough=0.7, bump=0.25, bump_scale=30),
        seat=HM.pbr('W_Seat', (0.06, 0.16, 0.34), rough=0.55, bevel=0.02),
        wood=HM.pbr('W_Wood', (0.115, 0.062, 0.030), rough=0.62, bevel=0.02, bump=0.18, bump_scale=16),
        metal=HM.pbr('W_Metal', (0.55, 0.57, 0.58), rough=0.3, metal=0.75, bevel=0.012),
        dark=HM.pbr('W_Dark', (0.05, 0.052, 0.055), rough=0.4, metal=0.5, bevel=0.01),
        leaf=HM.pbr('W_Leaf', (0.035, 0.085, 0.030), rough=0.78, bump=0.5, bump_scale=5),
        trunk=HM.pbr('W_Trunk', (0.09, 0.065, 0.04), rough=0.88, bump=0.35),
        tile=HM.pbr('W_Tile', (0.16, 0.065, 0.040), rough=0.65, bump=0.3, bump_scale=20),
    )

def site(coll, root, M, size=(300, 240), pave=True):
    b = Builder('S_Ground', M['stone']); b.box(0, 0, -0.6, size[0] * 1.6, size[1] * 1.6, 0.6); b.build(coll, root)
    if pave:
        b = Builder('S_Pave', M['pave']); b.box(0, 0, 0.0, size[0], size[1], 0.12); b.build(coll, root)
        b = Builder('S_Joint', M['joint'])
        for i in range(-int(size[0] // 10), int(size[0] // 10) + 1):
            b.box(i * 10, 0, 0.13, 0.10, size[1], 0.012)
        for j in range(-int(size[1] // 10), int(size[1] // 10) + 1):
            b.box(0, j * 10, 0.13, size[0], 0.10, 0.012)
        b.build(coll, root)

def trees(coll, root, M, pts, seed=1):
    rnd = random.Random(seed)
    tb = Builder('S_Trunks', M['trunk']); lb = Builder('S_Leaves', M['leaf'])
    for x, y, h in pts:
        tree_kit.tree(tb, lb, x, y, h, rnd)
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)

# ------------------------------------------------------------------ museum
def museum():
    sc = reset_scene() if FRESH else bpy.context.scene; coll = new_collection('MUSEUM'); root = add_root('MUSEUM_ROOT', coll)
    M = mats(); site(coll, root, M, (260, 200))
    W, D, H = 96, 66, 26
    # glass base
    b = Builder('M_Base', M['glass']); b.box(0, 6, 0.1, W - 8, D - 8, 6.2); b.build(coll, root)
    b = Builder('M_BaseMull', M['mull'])
    for i in range(40):
        b.box(-(W - 8) / 2 + i * (W - 8) / 39, 6 - (D - 8) / 2, 0.1, 0.14, 0.2, 6.2)
    b.build(coll, root)
    # main body
    b = Builder('M_Body', M['white']); b.box(0, 6, 6.3, W, D, 20.0); b.build(coll, root)
    # recessed glass bands (5)
    b = Builder('M_Bands', M['glass'])
    for k in range(5):
        b.box(0, 6, 9.0 + k * 3.6, W + 0.3, D + 0.3, 1.7)
    b.build(coll, root)
    # horizontal white fins between bands
    b = Builder('M_Fins', M['white2'])
    for k in range(6):
        b.box(0, 6, 8.0 + k * 3.6, W + 0.7, D + 0.7, 0.32)
    b.build(coll, root)
    # vertical louver screen on south
    b = Builder('M_Louvers', M['metal'])
    for i in range(30):
        b.box(-(W - 6) / 2 + i * (W - 6) / 29, -D / 2 - 0.5, 6.4, 0.18, 0.5, 19.8)
    b.build(coll, root)
    b = Builder('M_InnerGlow', M['warm'])
    for k in range(5):
        b.box(0, 6, 9.4 + k * 3.6, W - 6, D - 8, 0.9)
    b.build(coll, root)
    # roof slab + cantilever
    b = Builder('M_Roof', M['white']); b.box(0, 6, 26.3, W + 8, D + 8, 1.4); b.build(coll, root)
    b = Builder('M_Cant', M['white']); b.box(6, -12, 27.7, 64, 30, 7.0); b.build(coll, root)
    b = Builder('M_CantGlass', M['glass']); b.box(6, -27.2, 28.0, 62, 0.4, 6.2); b.build(coll, root)
    b = Builder('M_Lantern', HM.glass('M_Lantern', base=(0.6, 0.68, 0.72), rough=0.06, glow=0.2))
    b.box(-20, 10, 34.7, 26, 18, 4.3); b.build(coll, root)
    b = Builder('M_LanternCap', M['white']); b.box(-20, 10, 39.0, 28, 20, 0.6); b.build(coll, root)
    # atrium
    b = Builder('M_Atrium', M['glass']); b.box(30, -34, 0.1, 26, 12, 21.0); b.build(coll, root)
    b = Builder('M_AtriumMull', M['mull'])
    for i in range(9):
        b.box(18 + i * 3.0, -40.2, 0.1, 0.16, 0.22, 21.0)
    for j in range(9):
        b.box(30, -40.2, 2.0 + j * 2.3, 26, 0.18, 0.14)
    b.build(coll, root)
    # entrance canopy + doors
    b = Builder('M_Canopy', M['white']); b.box(30, -44, 8.4, 32, 12, 0.4); b.build(coll, root)
    b = Builder('M_Doors', M['mull']); b.box(30, -40.4, 0.2, 12, 0.3, 3.4); b.build(coll, root)
    # red sandstone wall + banner
    b = Builder('M_RedWall', M['red']); b.box(-40, -34.5, 0.2, 16, 1.4, 12.0); b.build(coll, root)
    # forecourt steps + sculpture
    b = Builder('M_Steps', M['stone'])
    for k in range(4):
        b.box(0, -74 - k * 2.0, 0.02, 120, 2.0, 0.14 * (4 - k) + 0.08)
    b.build(coll, root)
    b = Builder('M_Sculpt', HM.pbr('M_Bronze', (0.16, 0.10, 0.05), rough=0.35, metal=0.75, bevel=0.02))
    for k in range(3):
        b.cylinder(-70 + k * 18, -58, 0.2, 1.1, 3.4, seg=8, taper=0.55)
    b.build(coll, root)
    # interior lights
    b = Builder('M_Lobby', M['warm'])
    for k in range(5):
        b.box(-30 + k * 14, 2, 11.8, 8, 1.0, 0.2)
    b.build(coll, root)
    trees(coll, root, M, [(-120, -80, 15), (-120, -40, 16), (-120, 20, 14), (120, -60, 15),
                          (120, 0, 16), (120, 60, 14), (-60, -92, 13), (60, -92, 13)], seed=5)
    return coll, root

# ------------------------------------------------------------------ sports park
def sport():
    sc = reset_scene() if FRESH else bpy.context.scene; coll = new_collection('SPORT'); root = add_root('SPORT_ROOT', coll)
    M = mats(); site(coll, root, M, (300, 220))
    # track: stadium shape (two straights + two semicircles)
    RX, RY = 88.0, 50.0
    b = Builder('SP_TrackBase', M['track'])
    seg = 72
    for i in range(seg):
        a0 = math.pi * i / seg; a1 = math.pi * (i + 1) / seg
        for side in (-1, 1):
            p0 = (math.cos(a0) * RX, side * RY + math.sin(a0) * RY)
            p1 = (math.cos(a1) * RX, side * RY + math.sin(a1) * RY)
            b.beam((p0[0], p0[1], 0.30), (p1[0], p1[1], 0.30), w=9.8, h=0.10)
    for sx in (-1, 1):
        b.box(sx * RX, 0, 0.30, 9.8, RY * 2, 0.10)
    b.build(coll, root)
    # lane lines
    b = Builder('SP_Lanes', HM.pbr('SP_Line', (0.82, 0.82, 0.78), rough=0.6))
    for k in range(1, 8):
        off = -4.9 + k * 1.225
        for sx in (-1, 1):
            b.box(sx * (RX + off), 0, 0.41, 0.10, RY * 2, 0.012)
        for i in range(seg):
            a0 = math.pi * i / seg; a1 = math.pi * (i + 1) / seg
            for side in (-1, 1):
                p0 = (math.cos(a0) * (RX + off), side * RY + math.sin(a0) * (RY + off))
                p1 = (math.cos(a1) * (RX + off), side * RY + math.sin(a1) * (RY + off))
                b.beam((p0[0], p0[1], 0.41), (p1[0], p1[1], 0.41), w=0.10, h=0.012)
    b.build(coll, root)
    # pitch
    b = Builder('SP_Pitch', M['green']); b.box(0, 0, 0.30, 132, 76, 0.10); b.build(coll, root)
    b = Builder('SP_PitchLine', HM.pbr('SP_PLine', (0.85, 0.85, 0.80), rough=0.6))
    b.box(0, 0, 0.42, 100, 0.12, 0.012); b.box(0, 32, 0.42, 100, 0.12, 0.012); b.box(0, -32, 0.42, 100, 0.12, 0.012)
    b.box(-50, 0, 0.42, 0.12, 64, 0.012); b.box(50, 0, 0.42, 0.12, 64, 0.012); b.box(0, 0, 0.42, 0.12, 64, 0.012)
    b.box(-50, 0, 0.42, 16, 40, 0.012); b.box(50, 0, 0.42, 16, 40, 0.012)
    b.build(coll, root)
    # goals
    b = Builder('SP_Goal', M['metal'])
    for sx in (-50, 50):
        b.box(sx, 3.66, 2.44, 0.16, 0.16, 2.44); b.box(sx, -3.66, 2.44, 0.16, 0.16, 2.44)
        b.box(sx, 0, 2.44, 0.16, 7.32, 0.16)
    b.build(coll, root)
    # grandstand west
    b = Builder('SP_Stand', M['stone'])
    for k in range(12):
        b.box(-150, 0, 0.2 + k * 0.55, 12 + k * 1.6, 120, 0.55)
    b.build(coll, root)
    b = Builder('SP_Seats', M['seat'])
    for k in range(12):
        b.box(-150 - k * 0.7, 0, 0.85 + k * 0.55, 0.6, 118, 0.42)
    b.build(coll, root)
    b = Builder('SP_Roof', M['white']); b.box(-166, 0, 14.0, 42, 132, 0.6); b.build(coll, root)
    b = Builder('SP_RoofTruss', M['metal'])
    for i in range(11):
        b.beam((-186, -60 + i * 12, 14.0), (-146, -60 + i * 12, 8.2), w=0.4, h=0.4)
    b.build(coll, root)
    b = Builder('SP_RoofCol', M['metal'])
    for i in range(7):
        b.cylinder(-186, -60 + i * 20, 0.2, 0.5, 14.0, seg=10)
    b.build(coll, root)
    # floodlights
    b = Builder('SP_Mast', M['metal']); g = Builder('SP_Light', HM.lit('SP_Lamp', (0.85, 0.92, 1.0), 25.0))
    for sx, sy in [(-120, 78), (-120, -78), (100, 78), (100, -78)]:
        b.cylinder(sx, sy, 0.2, 0.35, 32, seg=8)
        for k in range(3):
            g.box(sx, sy, 32.4 + k * 1.1, 5.2, 0.6, 0.5)
    b.build(coll, root); g.build(coll, root)
    # clubhouse
    b = Builder('SP_Club', M['white2']); b.box(150, 92, 0.2, 46, 26, 7.0); b.build(coll, root)
    b = Builder('SP_ClubGlass', M['glass']); b.box(150, 78.8, 0.4, 40, 0.5, 4.4); b.build(coll, root)
    b = Builder('SP_ClubCanopy', M['white']); b.box(150, 74, 5.2, 44, 8, 0.35); b.build(coll, root)
    # ticket booths
    b = Builder('SP_Booth', M['white']); b.box(-120, -70, 0.2, 8, 6, 3.2); b.build(coll, root)
    b = Builder('SP_BoothGlass', M['glass']); b.box(-120, -73.2, 0.6, 6, 0.4, 2.0); b.build(coll, root)
    trees(coll, root, M, [(-210, -100, 14), (-210, 100, 15), (200, -100, 14), (200, 100, 15),
                          (-60, -110, 13), (60, -110, 13), (-60, 110, 13), (60, 110, 13)], seed=8)
    return coll, root

# ------------------------------------------------------------------ villa
def villa(kind='A'):
    sc = reset_scene() if FRESH else bpy.context.scene; coll = new_collection('VILLA'); root = add_root('VILLA_ROOT', coll)
    M = mats()
    # site: lawn + drive + walls
    b = Builder('V_Site', M['stone']); b.box(0, 0, -0.5, 150, 130, 0.5); b.build(coll, root)
    b = Builder('V_Lawn', M['green']); b.box(0, 0, 0.05, 130, 110, 0.10); b.build(coll, root)
    b = Builder('V_Drive', M['pave']); b.box(0, -34, 0.12, 22, 34, 0.14); b.build(coll, root)
    # hedges along boundary
    b = Builder('V_Hedge', HM.pbr('V_Hedge', (0.028, 0.065, 0.022), rough=0.85, bump=0.5, bump_scale=8))
    b.box(0, 54, 0.9, 130, 3.2, 1.7); b.box(-64, 0, 0.9, 3.2, 108, 1.7); b.box(64, 0, 0.9, 3.2, 108, 1.7)
    b.build(coll, root)
    # paving terrace
    b = Builder('V_Terrace', M['pave']); b.box(4, 14, 0.16, 54, 26, 0.10); b.build(coll, root)
    b = Builder('V_TJoint', M['joint'])
    for i in range(6):
        b.box(-20 + i * 9.6, 14, 0.27, 0.08, 26, 0.010)
    for j in range(3):
        b.box(4, 4 + j * 9, 0.27, 54, 0.08, 0.010)
    b.build(coll, root)

    if kind == 'A':
        W, D, FH = 20, 15, 3.4
        # stone plinth
        b = Builder('V_Plinth', HM.pbr('V_Plinth', (0.29, 0.275, 0.25), rough=0.55, bump=0.22, bump_scale=16))
        b.box(0, 6, 0.15, W + 1.2, D + 1.2, 1.0); b.build(coll, root)
        # ground floor glass box
        b = Builder('V_GF', M['glass']); b.box(0, 6, 1.15, W - 2, D - 2, 2.9); b.build(coll, root)
        b = Builder('V_GFMull', M['mull'])
        for i in range(9):
            b.box(-(W - 2) / 2 + i * (W - 2) / 8, 6 - (D - 2) / 2, 1.15, 0.12, 0.16, 2.9)
        b.build(coll, root)
        b = Builder('V_GFGlow', M['warm']); b.box(0, 6, 1.6, W - 6, D - 6, 1.4); b.build(coll, root)
        # upper cantilevered volume
        b = Builder('V_Upper', M['white']); b.box(3, 6, 4.05, W + 6, D, 6.4); b.build(coll, root)
        b = Builder('V_UGlass', M['glass'])
        b.box(3, 6 - D / 2 - 0.05, 4.7, W + 4, 0.16, 2.6)
        b.box(3, 6 - D / 2 - 0.05, 8.2, W + 4, 0.16, 1.4)
        b.build(coll, root)
        b = Builder('V_UMull', M['mull'])
        for i in range(13):
            b.box(3 - (W + 4) / 2 + i * (W + 4) / 12, 6 - D / 2 - 0.12, 4.7, 0.10, 0.1, 2.6)
        b.build(coll, root)
        # roof slab + parapet + roof garden
        b = Builder('V_Roof', M['white']); b.box(3, 6, 10.45, W + 7, D + 1.2, 0.45); b.build(coll, root)
        b = Builder('V_Para', M['white2']); b.box(3, 6 - D / 2 - 0.4, 11.0, W + 6, 0.3, 0.9); b.build(coll, root)
        b = Builder('V_RoofGarden', M['green']); b.box(3, 6, 10.95, W + 4, D - 1, 0.35); b.build(coll, root)
        # wood soffit under cantilever
        b = Builder('V_Soffit', M['wood']); b.box(3, 6, 3.95, W + 6.2, D + 0.2, 0.18); b.build(coll, root)
        # entry door + steps
        b = Builder('V_Door', M['wood']); b.box(-2, 6 - D / 2, 1.15, 3.0, 0.18, 2.4); b.build(coll, root)
        b = Builder('V_Steps', M['stone'])
        for k in range(3):
            b.box(0, 6 - D / 2 - 3.0 - k * 1.2, 0.15, 12, 1.2, 0.20 * (3 - k) + 0.1)
        b.build(coll, root)
        # pool + deck
        b = Builder('V_Pool', M['water']); b.box(-30, -18, 0.22, 24, 11, 0.22); b.build(coll, root)
        b = Builder('V_PoolRim', M['stone']); b.box(-30, -18, 0.16, 26, 13, 0.20); b.build(coll, root)
        b = Builder('V_Deck', M['deck']); b.box(-30, -30, 0.20, 30, 10, 0.14); b.build(coll, root)
        # car
        b = Builder('V_Car', HM.pbr('V_CarPaint', (0.42, 0.44, 0.45), rough=0.15, metal=0.7, bevel=0.10, coat=1.0))
        b.box(-2, -30, 0.55, 4.7, 2.0, 1.05); b.box(-2, -30, 1.55, 2.6, 1.8, 0.62)
        b.build(coll, root)
        b = Builder('V_CarGlass', M['glass']); b.box(-2, -30, 1.55, 2.62, 1.82, 0.5); b.build(coll, root)
    else:
        W, D = 17, 14
        # stone base 2 floors
        b = Builder('V_Base', HM.pbr('V_StoneBase', (0.27, 0.255, 0.23), rough=0.62, bump=0.3, bump_scale=12))
        b.box(0, 4, 0.15, W, D, 6.2); b.build(coll, root)
        b = Builder('V_BaseGlass', M['glass'])
        b.box(0, 4 - D / 2 - 0.05, 0.9, W - 6, 0.14, 3.2)
        b.build(coll, root)
        b = Builder('V_BaseGlow', M['warm']); b.box(0, 4, 1.4, W - 8, D - 8, 1.6); b.build(coll, root)
        # upper white volume
        b = Builder('V_Upper', M['white2']); b.box(0, 4, 6.35, W - 1.2, D - 1.2, 6.6); b.build(coll, root)
        # timber screen
        b = Builder('V_Wood', M['wood'])
        for i in range(22):
            b.box(-(W - 3) / 2 + i * (W - 3) / 21, 4 - D / 2 + 0.35, 6.5, 0.13, 0.22, 6.2)
        b.build(coll, root)
        b = Builder('V_Win', M['glass']); b.box(W / 2 - 4.2, 4 - D / 2 + 0.02, 6.9, 6.0, 0.16, 4.4); b.build(coll, root)
        # roof slab + pergola
        b = Builder('V_Roof', M['white']); b.box(0, 4, 13.0, W + 3, D + 3, 0.5); b.build(coll, root)
        b = Builder('V_Pergola', M['wood'])
        for i in range(8):
            b.box(-W / 2 + 1.5 + i * (W - 3) / 7, 10, 13.5, 0.18, 9, 0.18)
        b.build(coll, root)
        b = Builder('V_RoofGarden', M['green']); b.box(0, 0, 13.3, W, 4, 0.3); b.build(coll, root)
        # door + steps
        b = Builder('V_Door', M['wood']); b.box(0, 4 - D / 2 - 0.02, 0.15, 3.0, 0.2, 2.6); b.build(coll, root)
        b = Builder('V_Steps', M['stone'])
        for k in range(3):
            b.box(0, 4 - D / 2 - 2.6 - k * 1.1, 0.12, 10, 1.1, 0.20 * (3 - k) + 0.08)
        b.build(coll, root)
        b = Builder('V_Pool', M['water']); b.box(-28, -18, 0.22, 22, 10, 0.22); b.build(coll, root)
        b = Builder('V_PoolRim', M['stone']); b.box(-28, -18, 0.16, 24, 12, 0.20); b.build(coll, root)
    # garden walls + gate piers + letterbox
    b = Builder('V_Wall', M['stone'])
    b.box(0, 54, 0.9, 130, 0.6, 1.8); b.box(-64, 0, 0.9, 0.6, 108, 1.8); b.box(64, 0, 0.9, 0.6, 108, 1.8)
    b.build(coll, root)
    b = Builder('V_Gate', M['stone'])
    b.box(-9.5, -52, 1.2, 3.0, 3.6, 2.4); b.box(9.5, -52, 1.2, 3.0, 3.6, 2.4)
    b.build(coll, root)
    b = Builder('V_GateBar', M['metal'])
    for i in range(11):
        b.box(-7 + i * 1.4, -52, 0.9, 0.08, 0.08, 1.8)
    b.build(coll, root)
    # garden furniture
    b = Builder('V_Lounger', M['white2'])
    for i in range(3):
        b.box(-40 + i * 3.2, -22, 0.45, 1.9, 0.7, 0.35)
    b.build(coll, root)
    b = Builder('V_Table', M['wood']); b.box(6, 16, 0.55, 2.2, 1.0, 0.10); b.box(6, 16, 0.75, 0.16, 0.16, 0.4); b.build(coll, root)
    trees(coll, root, M, [(-46, 32, 13), (44, 34, 14), (-50, -30, 12), (46, -34, 13), (24, 20, 9)], seed=3 if kind == 'A' else 4)
    return coll, root

# ------------------------------------------------------------------ apartment
def apartment():
    sc = reset_scene() if FRESH else bpy.context.scene; coll = new_collection('APARTMENT'); root = add_root('APT_ROOT', coll)
    M = mats(); site(coll, root, M, (140, 110))
    W, D, FL = 32, 22, 15
    b = Builder('A_Body', HM.pbr('A_Wall', (0.58, 0.565, 0.53), rough=0.55, bevel=0.03, bump=0.1, bump_scale=20))
    b.box(0, 0, 0.2, W, D, FL * 3.1); b.build(coll, root)
    b = Builder('A_Glass', M['glass'])
    for k in range(FL):
        z = 0.2 + k * 3.1 + 0.8
        b.box(0, -D / 2 - 0.04, z, W - 3, 0.12, 1.7)
        b.box(0, D / 2 + 0.04, z, W - 3, 0.12, 1.7)
        b.box(-W / 2 - 0.04, 0, z, 0.12, D - 3, 1.7)
        b.box(W / 2 + 0.04, 0, z, 0.12, D - 3, 1.7)
    b.build(coll, root)
    b = Builder('A_Balcony', M['white2'])
    for k in range(1, FL):
        b.box(0, -D / 2 - 1.2, 0.2 + k * 3.1, W - 2, 2.4, 0.18)
        b.box(0, -D / 2 - 2.3, 0.2 + k * 3.1 + 0.55, W - 2, 0.12, 0.95)
    b.build(coll, root)
    b = Builder('A_Inner', M['warm'])
    for k in range(FL):
        b.box(0, 0, 1.5 + k * 3.1, W - 8, D - 8, 1.2)
    b.build(coll, root)
    b = Builder('A_Roof', M['white2']); b.box(0, 0, 0.2 + FL * 3.1, W + 1.2, D + 1.2, 0.5); b.build(coll, root)
    b = Builder('A_RoofPlant', M['metal']); b.box(8, 4, 0.8 + FL * 3.1, 8, 6, 3.2); b.build(coll, root)
    b = Builder('A_Entry', M['glass']); b.box(0, -D / 2 - 0.2, 0.2, 10, 1.2, 4.2); b.build(coll, root)
    b = Builder('A_EntryCanopy', M['white']); b.box(0, -D / 2 - 3.0, 4.4, 16, 6, 0.35); b.build(coll, root)
    # 石材裙房（两层高，包住底部玻璃带）
    b = Builder('A_Podium', HM.pbr('A_Podium', (0.315, 0.300, 0.278), rough=0.55, bump=0.22, bump_scale=14, bevel=0.03,
                                  color2=(0.255, 0.243, 0.226), color_scale=1.1))
    b.box(0, 0, 0.1, W + 9, D + 9, 6.0); b.build(coll, root)
    b = Builder('A_PodiumBand', M['stone'])
    b.box(0, 0, 6.0, W + 10, D + 10, 0.4); b.build(coll, root)
    b.box(0, 0, 0.1, W + 9.6, D + 9.6, 0.5); b.build(coll, root)
    # 转角竖向翼板 + 顶部檐口
    b = Builder('A_Fins', M['white2'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(sx * (W / 2 + 0.55), sy * (D / 2 + 0.55), 6.4, 1.3, 1.3, FL * 3.1 - 6.2)
    for i in range(7):
        b.box(-W / 2 + 2 + i * (W - 4) / 6, -D / 2 - 0.5, 6.4, 0.35, 0.9, FL * 3.1 - 6.2)
    b.build(coll, root)
    b = Builder('A_Parapet', M['white'])
    b.box(0, -D / 2 - 0.3, 0.2 + FL * 3.1 + 0.5, W + 1.6, 0.4, 1.3); b.build(coll, root)
    b.box(0, D / 2 + 0.3, 0.2 + FL * 3.1 + 0.5, W + 1.6, 0.4, 1.3); b.build(coll, root)
    b = Builder('A_Mast', M['metal'])
    b.cylinder(W / 2 - 2, D / 2 - 2, 0.9 + FL * 3.1, 0.12, 14, seg=8, taper=0.35); b.build(coll, root)
    # 随机亮窗
    b = Builder('A_Lit', M['warm'])
    rnd = random.Random(33)
    for k in range(2, FL):
        for c in range(9):
            if rnd.random() < 0.30:
                b.box(-W / 2 + 2.4 + c * (W - 5) / 8, -D / 2 - 0.12, 0.2 + k * 3.1 + 0.9, 1.9, 0.25, 1.3)
    b.build(coll, root)
    trees(coll, root, M, [(-48, -40, 14), (48, -40, 13), (-48, 40, 15), (48, 40, 14), (-70, 0, 12), (70, 0, 13)], seed=9)
    return coll, root
