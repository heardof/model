"""琶洲会展一期：三座无柱大展厅 + 弧形钢桁架屋面
用法：blender -b -P src/build_pazhou.py [-- key]
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'pazhou'
PANO = os.environ.get('CBD_PANO') == '1'


def octp(r, seg=8, rot=math.pi / 8):
    return [(r * math.cos(2 * math.pi * i / seg + rot), r * math.sin(2 * math.pi * i / seg + rot)) for i in range(seg)]


def build_pazhoupark():
    coll = new_collection('Pazhou_Park'); root = add_root('PPK_ROOT', coll)
    white = HM.pbr('PPK_White', (0.84, 0.82, 0.76), rough=0.55, bump=0.15)
    eave = HM.pbr('PPK_Eave', (0.30, 0.15, 0.10), rough=0.6)
    col = HM.pbr('PPK_Col', (0.47, 0.12, 0.09), rough=0.5)
    stone = HM.pbr('PPK_Stone', (0.44, 0.42, 0.37), rough=0.7)
    dark = HM.pbr('PPK_Dark', (0.10, 0.09, 0.08), rough=0.85)
    gold = HM.pbr('PPK_Gold', (0.62, 0.46, 0.16), rough=0.35, metal=0.7)
    grass = HM.pbr('PPK_Grass', (0.10, 0.23, 0.09), rough=0.8)
    water = HM.pbr('PPK_Water', (0.045, 0.10, 0.135), rough=0.06, metal=0.3)
    # 琶洲塔：八角七级，高 48 m
    b = Builder('PPK_Base', stone)
    b.tapered(octp(6.8), octp(6.8), 0, 0.5, cap=True)
    b.tapered(octp(6.8), octp(6.2), 0.5, 1.0, cap=True)
    b.build(coll, root)
    z, n = 1.0, 7
    r0, r1 = 5.4, 3.6
    for i in range(n):
        t = i / (n - 1)
        r = r0 + (r1 - r0) * t
        h = 4.4
        tb = Builder('PPK_B%d' % i, white)
        tb.tapered(octp(r), octp(r * 0.95), z, z + h, cap=True); tb.build(coll, root)
        cb = Builder('PPK_C%d' % i, col)
        for (px, py) in octp(r * 0.96, 8):
            cb.box(px, py, z, 0.45, 0.45, h)
        cb.build(coll, root)
        nb = Builder('PPK_N%d' % i, dark)
        for j in range(8):
            a = 2 * math.pi * j / 8 + math.pi / 8
            px, py = r * 0.97 * math.cos(a), r * 0.97 * math.sin(a)
            nb.box(px, py, z + 1.0, 1.1 if j % 2 == 0 else 0.8, 0.28, h * 0.45, rot=a + math.pi / 2)
        nb.build(coll, root)
        eb = Builder('PPK_E%d' % i, eave)
        eb.tapered(octp(r + 2.1), octp(r + 0.2), z + h, z + h + 0.5, cap=True)
        eb.tapered(octp(r + 1.5), octp(r + 0.2), z + h + 0.5, z + h + 0.95, cap=True)
        eb.build(coll, root)
        pb = Builder('PPK_P%d' % i, stone)
        C.ring_wall(pb, r + 0.1, r + 0.1, r + 0.1, r + 0.1, z + h + 0.95, z + h + 1.3, seg=8)
        pb.build(coll, root)
        z += h + 0.95
    sp = Builder('PPK_Spire', eave)
    sp.tapered(octp(3.4), octp(0.12), z, z + 6.0, cap=True); sp.build(coll, root)
    sb = Builder('PPK_Sha', gold)
    for k in range(4):
        sb.cylinder(0, 0, z + 6.0 + k * 0.5, 0.9 - k * 0.15, 0.12, seg=16)
    sb.cylinder(0, 0, z + 6.0 + 2.4, 0.26, 1.4, seg=16, taper=0.4)
    sb.build(coll, root)
    # 会展公园：草坪 + 湖 + 步道 + 树阵 + 坐凳
    gb = Builder('PPK_Lawn', grass)
    gb.box(0, -80, 0.02, 900, 520, 0.12)
    gb.build(coll, root)
    w = Builder('PPK_Lake', water)
    w.tapered(C.ellipse_prof(120, 60, 48, 260, -80), C.ellipse_prof(120, 60, 48, 260, -80), 0, 0.3, cap=True)
    w.build(coll, root)
    pv = Builder('PPK_Path', stone)
    pv.box(0, -300, 0.05, 900, 10, 0.10)
    pv.box(-260, -80, 0.05, 10, 380, 0.10)
    pv.build(coll, root)
    tr = Builder('PPK_Tree', grass)
    for i in range(30):
        tr.cylinder(-420 + i * 28, -300, 0, 1.4, 9 + (i % 3) * 2, seg=7, taper=0.3)
    for i in range(16):
        tr.cylinder(-300, -240 + i * 30, 0, 1.2, 8 + (i % 2) * 2, seg=7, taper=0.3)
    tr.build(coll, root)
    # 塔周树阵（两圈，带树干与双层树冠）
    ringT = Builder('PPK_RingTrunk', dark)
    ringL = Builder('PPK_RingLeaf', grass)
    spots = []
    for k in range(18):
        a = 2 * math.pi * k / 18
        spots.append((22 * math.cos(a), 22 * math.sin(a), 1.0))
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.22
        spots.append((34 * math.cos(a), 34 * math.sin(a), 1.1))
    for (px, py, sc) in spots:
        ringT.cylinder(px, py, 0, 0.42 * sc, 3.6 * sc, seg=6, taper=0.7)
        ringL.cylinder(px, py, 2.6 * sc, 2.7 * sc, 5.8 * sc, seg=8, taper=0.12)
        ringL.cylinder(px, py, 5.6 * sc, 1.8 * sc, 3.6 * sc, seg=8, taper=0.1)
    ringT.build(coll, root)
    ringL.build(coll, root)
    # 环形步道
    pth = Builder('PPK_RingPath', HM.pbr('PPK_Path2', (0.64, 0.60, 0.52), rough=0.75))
    seg = 48
    for k in range(seg):
        a = 2 * math.pi * k / seg
        pth.box(28.0 * math.cos(a), 28.0 * math.sin(a), 0.16, 3.9, 2.2, 0.06, rot=a + math.pi / 2)
    pth.build(coll, root)
    # 塔基四周石凳
    bn = Builder('PPK_Bench', stone)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        bn.box(12.5 * math.cos(a), 12.5 * math.sin(a), 0.15, 3.2, 0.9, 0.45, rot=a)
    bn.build(coll, root)
    return coll, root


def build_pazhou():
    coll = new_collection('Pazhou_Expo'); root = add_root('PZ_ROOT', coll)
    white = HM.pbr('PZ_White', (0.86, 0.86, 0.84), rough=0.42, metal=0.25)
    steel = HM.pbr('PZ_Steel', (0.46, 0.48, 0.50), rough=0.38, metal=0.7)
    glass = HM.glass('PZ_Glass', (0.10, 0.15, 0.19), rough=0.08)
    pave = HM.pbr('PZ_Pave', (0.70, 0.68, 0.62), rough=0.6)
    green = HM.pbr('PZ_Green', (0.10, 0.22, 0.09), rough=0.8)
    accent = HM.pbr('PZ_Accent', (0.72, 0.16, 0.12), rough=0.5)

    HW, HD = 210.0, 140.0     # 单馆宽（沿 x）/ 进深（沿 y）
    HH = 26.0                  # 檐口高
    NR = 3
    for h in range(NR):
        cx = (h - 1) * (HW + 26)
        # 主体玻璃幕墙
        g = Builder('PZ_G%d' % h, glass)
        g.box(cx, 0, 0, HW, HD, HH)
        g.build(coll, root)
        # 竖向幕墙鳍片
        f = Builder('PZ_F%d' % h, white)
        nx = 26
        for i in range(nx):
            x = cx - HW / 2 + (i + 0.5) * HW / nx
            f.box(x, HD / 2 + 0.15, 0, 0.45, 0.45, HH)
            f.box(x, -HD / 2 - 0.15, 0, 0.45, 0.45, HH)
        f.build(coll, root)
        # 南立面红色腰线与馆名横带
        rb = Builder('PZ_B%d' % h, accent)
        rb.box(cx, -HD / 2 - 0.2, 7.2, HW, 0.45, 1.0)
        rb.box(cx, -HD / 2 - 0.25, 21.6, HW, 0.5, 0.8)
        rb.build(coll, root)
        # 弧形屋面（沿进深方向起拱，屋脊沿 x）
        roof = Builder('PZ_R%d' % h, white)
        nseg = 16
        for i in range(nseg):
            t0 = i / nseg; t1 = (i + 1) / nseg
            y0 = -HD / 2 + HD * t0; y1 = -HD / 2 + HD * t1
            z0 = HH + 15 * math.sin(math.pi * t0)
            z1 = HH + 15 * math.sin(math.pi * t1)
            roof.quad((cx - HW / 2 - 2, y0, z0), (cx - HW / 2 - 2, y1, z1),
                      (cx + HW / 2 + 2, y1, z1), (cx + HW / 2 + 2, y0, z0))
            # 屋面下弦杆
        roof.build(coll, root)
        # 屋面外露钢肋 + 脊部采光带
        rb2 = Builder('PZ_RB%d' % h, steel)
        for k in range(15):
            x = cx - HW / 2 + (k + 0.5) * HW / 15
            for i in range(10):
                t0 = i / 10; t1 = (i + 1) / 10
                y0 = -HD / 2 + HD * t0; y1 = -HD / 2 + HD * t1
                z0 = HH + 15.3 * math.sin(math.pi * t0)
                z1 = HH + 15.3 * math.sin(math.pi * t1)
                rb2.beam((x, y0, z0), (x, y1, z1), w=0.26, h=0.30)
        rb2.build(coll, root)
        sk = Builder('PZ_SK%d' % h, glass)
        sk.box(cx, 0, HH + 15.15, HW - 6, 9, 0.10)
        sk.build(coll, root)
        # 钢桁架（横向，每 10m 一榀）
        tr = Builder('PZ_T%d' % h, steel)
        for k in range(15):
            x = cx - HW / 2 + (k + 0.5) * HW / 15
            for i in range(8):
                t0 = i / 8; t1 = (i + 1) / 8
                y0 = -HD / 2 + HD * t0; y1 = -HD / 2 + HD * t1
                z0 = HH + 14.4 * math.sin(math.pi * t0)
                z1 = HH + 14.4 * math.sin(math.pi * t1)
                tr.beam((x, y0, z0), (x, y1, z1), w=0.32, h=0.32)
                tr.beam((x, y0, z0), (x, y0 + 0.01, HH - 1.2), w=0.18, h=0.18)
            # 桁架下弦
            for i in range(8):
                t0 = i / 8; t1 = (i + 1) / 8
                y0 = -HD / 2 + HD * t0; y1 = -HD / 2 + HD * t1
                tr.beam((x, y0, HH - 1.2), (x, y1, HH - 1.2), w=0.25, h=0.25)
        tr.build(coll, root)
        # 入口门厅（南侧，红色雨棚）
        p = Builder('PZ_P%d' % h, white)
        p.box(cx, -HD / 2 - 14, 0, 64, 28, 16)
        p.build(coll, root)
        pg = Builder('PZ_PG%d' % h, glass)
        pg.box(cx, -HD / 2 - 28.1, 0, 54, 0.4, 14)
        pg.build(coll, root)
        ac = Builder('PZ_A%d' % h, accent)
        ac.box(cx, -HD / 2 - 29, 16.2, 72, 14, 0.5)
        ac.build(coll, root)
    # 中央连廊
    lk = Builder('PZ_Link', steel)
    lk.box(0, -HD / 2 - 8, 8, HW + 52, 16, 0.4)
    lk.build(coll, root)
    # 广场铺装、旗杆、树阵
    fl = Builder('PZ_Floor', pave)
    fl.box(0, 0, 0.02, 1200, 380, 0.12)
    fl.build(coll, root)
    pole = Builder('PZ_Flag', white)
    for i in range(16):
        pole.cylinder(-300 + i * 40, 220, 0, 0.20, 18, seg=8)
    pole.build(coll, root)
    tr2 = Builder('PZ_Tree', green)
    for i in range(20):
        tr2.cylinder(-380 + i * 40, 260, 0, 1.2, 9 + (i % 3) * 2, seg=7, taper=0.3)
    tr2.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_pazhoupark() if key == 'pazhoupark' else build_pazhou()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 180), (0, 0, 70), 1100000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(12000, (0.055, 0.075, 0.042))
    K.backdrop(cx=0, cy=-3800, span=9000, seed=37, height=90)
    if key == 'pazhoupark':
        K.camera((78, -138, 34), (0, 0, 18), 72)
        K.settings(1000, 1400, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    else:
        K.camera((520, -900, 190), (0, 0, 32), 44)
        K.settings(2000, 900, samples=72, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
