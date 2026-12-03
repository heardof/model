"""星海音乐厅 · 高精单体模型。origin = 音乐厅中心。"""
import bpy, math, sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import Builder, reset_scene, new_collection, add_root
import hero_mat as HM

R = random.Random(7)

FRESH = True  # False 时并入合成场景，不重置场景


def shell_surface(b, cx, cy, L, W, H, seg_x=48, seg_y=28, thick=1.2, rot=0.0):
    """双曲壳体：沿 u 起拱、沿 v 收边，带厚度与边缘翻边。"""
    def P(u, v, dz=0.0):
        x = (u - 0.5) * L; y = (v - 0.5) * W
        hu = math.sin(math.pi * (0.05 + 0.90 * u)) ** 0.55
        hv = math.cos((v - 0.5) * math.pi * 0.99) ** 0.55
        lift = 7.0 * max(0.0, min(1.0, (u - 0.78) / 0.22)) ** 1.4
        z = dz + 24.0 + H * hu * (0.10 + 0.90 * hv) + lift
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
    return P

def build():
    sc = reset_scene() if FRESH else bpy.context.scene
    coll = new_collection('STAR_HALL')
    root = add_root('STAR_HALL_ROOT', coll)

    WHITE = HM.pbr('SH_WhiteStone', (0.74, 0.735, 0.70), rough=0.42, bevel=0.04, bump=0.06, bump_scale=60)
    SHELL = HM.pbr('SH_Shell', (0.80, 0.795, 0.765), rough=0.30, bevel=0.05, bump=0.05, bump_scale=90, coat=0.25)
    STONE = HM.pbr('SH_Granite', (0.34, 0.335, 0.315), rough=0.52, bevel=0.03, bump=0.10, bump_scale=28)
    PAVE  = HM.pbr('SH_Paving', (0.46, 0.445, 0.415), rough=0.60, bevel=0.02, bump=0.22, bump_scale=12)
    JOINT = HM.pbr('SH_Joint', (0.18, 0.175, 0.16), rough=0.7, bevel=0.0)
    GLASS = HM.glass('SH_Glass', base=(0.012, 0.028, 0.038), rough=0.03, glow=0.5)
    MULL  = HM.pbr('SH_Mullion', (0.055, 0.058, 0.062), rough=0.30, metal=0.65, bevel=0.01)
    WARM  = HM.lit('SH_Warm', (1.0, 0.74, 0.44), 8.0)
    DECK  = HM.pbr('SH_Deck', (0.30, 0.22, 0.14), rough=0.55, bevel=0.02, bump=0.1)
    WATER = HM.pbr('SH_Water', (0.008, 0.020, 0.026), rough=0.03, metal=0.1)
    GREEN = HM.pbr('SH_Green', (0.055, 0.105, 0.045), rough=0.75, bump=0.3, bump_scale=40)

    # ---- plaza
    b = Builder('SH_PlazaBase', STONE); b.box(0, -6, -0.6, 260, 190, 0.6); b.build(coll, root)
    b = Builder('SH_Plaza', PAVE); b.box(0, -6, 0.0, 250, 180, 0.12); b.build(coll, root)
    # paving grid joints
    b = Builder('SH_PaveJoint', JOINT)
    for i in range(-12, 13):
        b.box(i * 10, -6, 0.13, 0.10, 178, 0.015)
    for j in range(-8, 9):
        b.box(0, -6 + j * 10, 0.13, 248, 0.10, 0.015)
    b.build(coll, root)
    # south steps
    b = Builder('SH_Steps', STONE)
    for k in range(5):
        b.box(0, -96 - k * 2.2, 0.02, 150, 2.2, 0.12 * (5 - k) + 0.08)
    b.build(coll, root)
    # planters
    b = Builder('SH_Planter', STONE)
    for sx in (-1, 1):
        for py in (-78, -40, 40, 78):
            b.box(sx * 118, py, 0.1, 12, 12, 0.9)
    b.build(coll, root)
    b = Builder('SH_PlanterGreen', GREEN)
    for sx in (-1, 1):
        for py in (-78, -40, 40, 78):
            b.box(sx * 118, py, 1.0, 10.5, 10.5, 0.5)
    b.build(coll, root)

    # ---- lobby (glass volume with mullion grid)
    LX, LY, LZ = 104, 56, 15
    b = Builder('SH_LobbyGlass', GLASS); b.box(0, 8, 0.1, LX, LY, LZ); b.build(coll, root)
    b = Builder('SH_LobbyMull', MULL)
    for i in range(22):
        x = -LX / 2 + i * (LX / 21)
        b.box(x, 8 - LY / 2 - 0.05, 0.1, 0.22, 0.18, LZ)
        b.box(x, 8 + LY / 2 + 0.05, 0.1, 0.22, 0.18, LZ)
    for j in range(11):
        z = 0.2 + j * 1.45
        b.box(0, 8 + LY / 2 + 0.05, z, LX, 0.16, 0.12)
        b.box(0, 8 - LY / 2 - 0.05, z, LX, 0.16, 0.12)
    for i in range(11):
        x = -LX / 2 + i * (LX / 10)
        b.box(x, 8, 0.1, 0.18, LY, 0.14)
    b.build(coll, root)
    # lobby interior
    b = Builder('SH_LobbyFloor', HM.pbr('SH_LobbyStone', (0.50, 0.475, 0.44), rough=0.22, bevel=0.01))
    b.box(0, 8, 0.15, LX - 4, LY - 4, 0.12); b.build(coll, root)
    b = Builder('SH_LobbyCeil', HM.pbr('SH_Ceil', (0.62, 0.60, 0.56), rough=0.6))
    b.box(0, 8, LZ - 0.4, LX - 4, LY - 4, 0.3); b.build(coll, root)
    b = Builder('SH_Cove', WARM)
    for k in range(3):
        b.box(0, -2 + k * 10, LZ - 0.9, LX - 12, 1.2, 0.25)
    b.build(coll, root)
    # ticket counter / cloakroom
    b = Builder('SH_Ticket', DECK); b.box(-34, 2, 0.4, 18, 1.6, 1.15); b.build(coll, root)
    b = Builder('SH_TicketTop', STONE); b.box(-34, 2, 1.55, 19, 2.0, 0.12); b.build(coll, root)
    # grand stair inside lobby (to foyer level)
    b = Builder('SH_Stair', STONE)
    for k in range(14):
        b.box(36, 22 - k * 0.62, 0.25 + k * 0.55, 20, 0.66, 0.55)
    b.build(coll, root)
    b = Builder('SH_StairRail', MULL)
    for sx in (-1, 1):
        b.box(36 + sx * 10, 18, 4.6, 0.2, 24, 0.12)
    b.build(coll, root)

    # ---- main hall body
    b = Builder('SH_MainBody', WHITE); b.box(-4, 26, 0.1, 88, 68, 26.0); b.build(coll, root)
    b = Builder('SH_MainClere', GLASS); b.box(-4, 26, 18.0, 89, 69, 6.0); b.build(coll, root)
    b = Builder('SH_MainClereMull', MULL)
    for i in range(30):
        b.box(-4 - 44.5 + i * 3.0, 26 - 34.5, 18.0, 0.16, 0.2, 6.0)
    b.build(coll, root)
    # ---- main shell
    P = shell_surface(Builder, 0, 0, 1, 1, 1) if False else None
    bs = Builder('SH_MainShell', SHELL)
    shell_surface(bs, -4, 26, 112, 84, 34, seg_x=56, seg_y=32, thick=1.2)
    bs.build(coll, root, smooth=True)
    # shell ribs (proud beams following v)
    br = Builder('SH_ShellRib', HM.pbr('SH_Rib', (0.72, 0.715, 0.69), rough=0.35, bevel=0.02))
    L, W, H, cx, cy = 112, 84, 34, -4, 26
    def Pt(u, v, dz=0.0):
        x = (u - 0.5) * L; y = (v - 0.5) * W
        hu = math.sin(math.pi * (0.05 + 0.90 * u)) ** 0.55
        hv = math.cos((v - 0.5) * math.pi * 0.99) ** 0.55
        lift = 7.0 * max(0.0, min(1.0, (u - 0.78) / 0.22)) ** 1.4
        return (cx + x, cy + y, dz + 24.0 + H * hu * (0.10 + 0.90 * hv) + lift)
    for k in range(1, 20):
        u = k / 20
        for j in range(16):
            v0, v1 = j / 16, (j + 1) / 16
            br.beam(Pt(u, v0, 0.25), Pt(u, v1, 0.25), w=0.16, h=0.16)
    br.build(coll, root)

    # ---- chamber hall
    b = Builder('SH_ChamberBody', WHITE); b.box(72, -20, 0.1, 58, 52, 16.0); b.build(coll, root)
    b = Builder('SH_ChamberGlass', GLASS); b.box(72, -46.2, 0.4, 52, 0.4, 13.0); b.build(coll, root)
    b = Builder('SH_ChamberMull', MULL)
    for i in range(14):
        b.box(72 - 26 + i * 4.0, -46.4, 0.4, 0.18, 0.25, 13.0)
    b.build(coll, root)
    bs2 = Builder('SH_ChamberShell', SHELL)
    shell_surface(bs2, 72, -20, 62, 56, 18, seg_x=36, seg_y=22, thick=1.0)
    bs2.build(coll, root, smooth=True)

    # ---- backstage / service
    b = Builder('SH_Back', HM.pbr('SH_BackStone', (0.52, 0.51, 0.48), rough=0.6, bump=0.12, bump_scale=25))
    b.box(-4, 68, 0.1, 96, 26, 13.0); b.build(coll, root)
    b = Builder('SH_BackDoor', MULL)
    b.box(-4, 54.6, 0.1, 12, 0.4, 4.2); b.build(coll, root)

    # ---- entrance canopy
    b = Builder('SH_Canopy', HM.pbr('SH_Canopy', (0.76, 0.755, 0.72), rough=0.28, bevel=0.03))
    b.box(0, -40, 9.6, 112, 30, 0.45); b.build(coll, root)
    b = Builder('SH_CanopyCol', MULL)
    for i in range(7):
        b.cylinder(-45 + i * 15, -52, 0.15, 0.22, 9.5, seg=12)
    b.build(coll, root)
    # canopy underside glow
    b = Builder('SH_CanopyGlow', WARM)
    for i in range(6):
        b.box(-40 + i * 16, -40, 9.35, 9.0, 1.0, 0.12)
    b.build(coll, root)

    # ---- water feature
    b = Builder('SH_PoolRim', STONE); b.box(-56, -74, 0.12, 44, 14, 0.35); b.build(coll, root)
    b = Builder('SH_Pool', WATER); b.box(-56, -74, 0.30, 40, 10, 0.25); b.build(coll, root)

    # ---- flag poles
    b = Builder('SH_FlagPole', MULL)
    for i in range(4):
        b.cylinder(-24 + i * 16, -86, 0.12, 0.10, 18, seg=10)
    b.build(coll, root)

    # ---- site trees (blob)
    import tree_kit
    tb = Builder('SH_TreeTrunks', HM.pbr('SH_Trunk', (0.09, 0.065, 0.04), rough=0.88, bump=0.35))
    lb = Builder('SH_TreeLeaves', HM.pbr('SH_Leaf', (0.035, 0.085, 0.030), rough=0.78, bump=0.5, bump_scale=5))
    for gx in range(-120, 121, 24):
        for gy in (-112, -88, -64):
            if abs(gx) < 40 and gy > -104: continue
            tree_kit.tree(tb, lb, gx + R.uniform(-4, 4), gy + R.uniform(-3, 3), R.uniform(11, 17), R)
    for gx in (-136, -112, 112, 136):
        for gy in (-20, 22, 64, 104):
            tree_kit.tree(tb, lb, gx, gy, R.uniform(12, 18), R)
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)
    return coll, root

if __name__ == '__main__':
    build()
