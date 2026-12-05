"""赤岗住宅组团 / 岭南广场配套：细部建模
用法：blender -b -P src/build_south2.py -- <key>
     CBD_PANO=1 输出 pano_<key>.blend
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'

CFG = {
 'chigangres': dict(coll='Chigang_Res', seed=91, size=(1400, 933),
                    cam=((560, -640, 170), (0, 0, 34), 48)),
 'lingnan': dict(coll='Lingnan_Plaza', seed=92, size=(1400, 933),
                 cam=((300, -430, 95), (0, 0, 18), 50)),
 'southinfra': dict(coll='South_Infra', seed=93, size=(1000, 1400),
                    cam=((560, -1040, 230), (40, -380, 10), 45)),
 'southroad': dict(coll='South_Roads', seed=94, size=(2000, 900),
                   cam=((650, -1250, 330), (0, -300, 8), 38)),
 'riverpark': dict(coll='River_Park', seed=95, size=(2200, 800),
                   cam=((760, -1600, 300), (0, -120, 6), 38)),
 'village': dict(coll='Chigang_Village', seed=96, size=(1400, 933),
                 cam=((420, -520, 120), (0, 0, 20), 50)),
}


def build_chigangres():
    coll = new_collection('Chigang_Res'); root = add_root('CR_ROOT', coll)
    wall = HM.pbr('CR_Wall', (0.80, 0.77, 0.70), rough=0.65, bump=0.12, bump_scale=14)
    wall2 = HM.pbr('CR_Wall2', (0.72, 0.68, 0.62), rough=0.7)
    slab = HM.pbr('CR_Slab', (0.86, 0.84, 0.79), rough=0.55)
    glass = HM.glass('CR_Glass', (0.14, 0.20, 0.24), rough=0.10)
    ac = HM.pbr('CR_AC', (0.62, 0.63, 0.61), rough=0.6, metal=0.2)
    rail = HM.pbr('CR_Rail', (0.36, 0.38, 0.40), rough=0.45, metal=0.5)
    tile = HM.pbr('CR_Tile', (0.55, 0.52, 0.47), rough=0.6)
    green = HM.pbr('CR_Green', (0.10, 0.22, 0.09), rough=0.8)

    W, D, FH, FL = 78.0, 14.0, 3.0, 9
    H = FH * FL
    # 3×3 行列式住宅
    for ix in range(3):
        for iy in range(3):
            cx, cy = -130 + ix * 130, -10 + iy * 46
            rot = 0.0
            # 主体
            b = Builder('CR_B%d_%d' % (ix, iy), wall)
            b.box(cx, cy, 0, W, D, H, rot=rot)
            b.build(coll, root)
            # 底层商铺（玻璃 + 雨棚）
            g = Builder('CR_S%d_%d' % (ix, iy), glass)
            g.box(cx, cy + D / 2 + 0.1, 0.4, W - 4, 0.4, 4.2)
            g.build(coll, root)
            a = Builder('CR_A%d_%d' % (ix, iy), tile)
            a.box(cx, cy + D / 2 + 1.1, 4.6, W - 2, 2.2, 0.35)
            a.build(coll, root)
            # 南立面阳台（8 层，4 个开间）
            bays = 5
            bw = W / bays
            for f in range(1, FL):
                z = f * FH
                for k in range(bays):
                    bx = cx - W / 2 + bw * (k + 0.5)
                    bl = Builder('CR_BL%d_%d_%d' % (ix, iy, f * 10 + k), slab)
                    bl.box(bx, cy + D / 2 + 0.85, z + 0.15, bw - 1.1, 1.7, 0.22)
                    bl.build(coll, root)
                    rl = Builder('CR_RL%d_%d_%d' % (ix, iy, f * 10 + k), rail)
                    rl.box(bx, cy + D / 2 + 1.65, z + 0.35, bw - 1.1, 0.10, 1.05)
                    rl.box(bx - (bw - 1.1) / 2, cy + D / 2 + 0.9, z + 0.35, 0.10, 1.5, 1.05)
                    rl.box(bx + (bw - 1.1) / 2, cy + D / 2 + 0.9, z + 0.35, 0.10, 1.5, 1.05)
                    rl.build(coll, root)
                    wg = Builder('CR_WG%d_%d_%d' % (ix, iy, f * 10 + k), glass)
                    wg.box(bx, cy + D / 2 + 0.05, z + 0.4, bw - 2.0, 0.25, 2.2)
                    wg.build(coll, root)
                    # 空调机位
                    acb = Builder('CR_AC%d_%d_%d' % (ix, iy, f * 10 + k), ac)
                    acb.box(bx + (bw - 1.1) / 2 - 0.55, cy + D / 2 + 0.85, z + 0.25, 0.95, 0.55, 0.85)
                    acb.build(coll, root)
            # 北立面窗带
            for f in range(1, FL):
                z = f * FH
                for k in range(bays):
                    bx = cx - W / 2 + bw * (k + 0.5)
                    wg = Builder('CR_NW%d_%d_%d' % (ix, iy, f * 10 + k), glass)
                    wg.box(bx, cy - D / 2 - 0.05, z + 0.4, bw - 2.0, 0.22, 2.0)
                    wg.build(coll, root)
            # 女儿墙 + 屋顶
            pr = Builder('CR_P%d_%d' % (ix, iy), wall2)
            pr.box(cx, cy + D / 2 - 0.2, H, W, 0.4, 1.3)
            pr.box(cx, cy - D / 2 + 0.2, H, W, 0.4, 1.3)
            pr.box(cx - W / 2 + 0.2, cy, H, 0.4, D, 1.3)
            pr.box(cx + W / 2 - 0.2, cy, H, 0.4, D, 1.3)
            pr.build(coll, root)
            rf = Builder('CR_R%d_%d' % (ix, iy), tile)
            rf.box(cx, cy, H + 0.9, W - 1, D - 1, 0.25)
            rf.build(coll, root)
            # 楼梯间 + 水箱
            sc = Builder('CR_SC%d_%d' % (ix, iy), wall2)
            sc.box(cx + W / 2 - 10, cy, H + 1.1, 7, 6, 4.6)
            sc.build(coll, root)
            wt = Builder('CR_WT%d_%d' % (ix, iy), ac)
            wt.cylinder(cx - W / 2 + 8, cy + 2, H + 1.2, 2.2, 2.6, seg=14)
            wt.build(coll, root)
    # 小区道路、绿地、树
    b = Builder('CR_Road', tile)
    b.box(0, -60, 0.02, 560, 26, 0.10)
    b.box(0, 150, 0.02, 560, 24, 0.10)
    b.build(coll, root)
    gb = Builder('CR_Grass', green)
    gb.box(0, 220, 0.03, 560, 90, 0.12)
    gb.build(coll, root)
    tr = Builder('CR_Tree', green)
    for i in range(26):
        x = -260 + i * 21
        tr.cylinder(x, 210, 0, 1.2, 8 + (i % 3) * 2, seg=7, taper=0.3)
    for i in range(12):
        tr.cylinder(-270, -40 + i * 22, 0, 1.0, 7 + (i % 2) * 2, seg=7, taper=0.3)
    tr.build(coll, root)
    # 地下车库出入口
    b = Builder('CR_Garage', wall2)
    b.box(180, -60, 0, 12, 9, 4.5)
    b.build(coll, root)
    return coll, root


def build_lingnan():
    coll = new_collection('Lingnan_Plaza'); root = add_root('LN_ROOT', coll)
    white = HM.pbr('LN_White', (0.88, 0.87, 0.83), rough=0.4)
    glass = HM.glass('LN_Glass', (0.10, 0.14, 0.17), rough=0.07)
    stone = HM.pbr('LN_Stone', (0.66, 0.62, 0.55), rough=0.6)
    steel = HM.pbr('LN_Steel', (0.55, 0.56, 0.55), rough=0.4, metal=0.6)
    green = HM.pbr('LN_Green', (0.10, 0.22, 0.09), rough=0.8)
    litm = HM.lit('LN_Lamp', (1.0, 0.78, 0.5), strength=4.0)

    # 四个地下空间出入口（石材体 + 玻璃带 + 白色悬挑屋面）
    for (x, y, w, h) in [(-110, -70, 22, 5.2), (110, -70, 22, 5.2),
                         (-110, 70, 18, 4.6), (110, 70, 18, 4.6)]:
        base = Builder('LN_B', stone)
        base.box(x, y, 0, w, 12, 3.2)
        base.build(coll, root)
        g = Builder('LN_G', glass)
        g.box(x, y, 3.2, w - 1, 12.2, h - 3.2)
        g.build(coll, root)
        r = Builder('LN_R', white)
        r.box(x, y, h, w + 7, 17, 1.1)
        r.box(x, y, h - 0.35, w + 7, 17, 0.35)
        r.build(coll, root)
        # 檐下暗藏灯带
        lm = Builder('LN_L', litm)
        lm.box(x, y, h - 0.35, w - 2, 12.6, 0.12)
        lm.build(coll, root)
        s2 = Builder('LN_S', steel)
        for sx in (-1, 1):
            for sy in (-1, 1):
                s2.box(x + sx * (w / 2 - 0.8), y + sy * 5.4, 0, 0.35, 0.35, 3.2)
        s2.build(coll, root)
    # 指示牌与坐凳
    k = Builder('LN_K', steel)
    for i in range(4):
        k.box(-150 + i * 100, -150, 0, 0.25, 0.25, 3.2)
        k.box(-150 + i * 100, -150, 3.2, 3.2, 0.18, 1.2)
    k.build(coll, root)
    # 公交站：钢柱 + 长悬挑雨棚 + 玻璃挡风 + 候车凳
    b = Builder('LN_Bus', steel)
    for i in range(4):
        b.cylinder(-60 + i * 40, 140, 0, 0.32, 5.6, seg=10)
    b.build(coll, root)
    c = Builder('LN_Canopy', white)
    c.box(0, 150, 5.6, 180, 15, 0.5)
    c.box(0, 157.2, 5.2, 180, 0.25, 0.6)
    c.build(coll, root)
    gw = Builder('LN_BusG', glass)
    gw.box(0, 143.2, 0.4, 168, 0.15, 3.2)
    gw.build(coll, root)
    bench = Builder('LN_Bench', stone)
    for i in range(4):
        bench.box(-60 + i * 40, 146.5, 0.4, 16, 1.0, 0.45)
    bench.build(coll, root)
    # 广场铺装 + 树阵 + 灯柱
    fl = Builder('LN_Floor', stone)
    fl.box(0, 0, 0.02, 380, 300, 0.12)
    fl.build(coll, root)
    tr = Builder('LN_Tree', green)
    for i in range(9):
        for j in range(4):
            tr.cylinder(-160 + i * 40, -120 + j * 80, 0, 1.4, 9 + (i % 3), seg=7, taper=0.3)
    tr.build(coll, root)
    # 北侧柱廊（12 柱 + 通长檐口）
    co = Builder('LN_Colonnade', white)
    for i in range(12):
        co.box(-165 + i * 30, -152, 0, 1.1, 1.1, 7.2)
    co.box(0, -152, 7.2, 350, 3.2, 1.4)
    co.box(0, -152, 8.6, 352, 4.0, 0.4)
    co.build(coll, root)
    # 中央草坪与石缘
    gr = Builder('LN_Lawn', green)
    gr.box(0, -30, 0.16, 150, 90, 0.3)
    gr.build(coll, root)
    ed = Builder('LN_Edge', stone)
    ed.box(0, -76, 0.1, 154, 2.0, 0.5)
    ed.box(0, 16, 0.1, 154, 2.0, 0.5)
    ed.build(coll, root)
    lp = Builder('LN_Lamp', litm)
    for i in range(10):
        lp.cylinder(-170 + i * 38, 0, 0, 0.16, 5.0, seg=8)
        lp.cylinder(-170 + i * 38, 0, 5.0, 0.4, 0.4, seg=8)
    lp.build(coll, root)
    return coll, root


def build_southinfra():
    coll = new_collection('South_Infra'); root = add_root('SI_ROOT', coll)
    water = HM.pbr('SI_Water', (0.045, 0.10, 0.135), rough=0.06, metal=0.35)
    stone = HM.pbr('SI_Stone', (0.58, 0.55, 0.48), rough=0.68)
    pave = HM.pbr('SI_Pave', (0.72, 0.69, 0.62), rough=0.6)
    steel = HM.pbr('SI_Steel', (0.38, 0.40, 0.40), rough=0.4, metal=0.6)
    green = HM.pbr('SI_Green', (0.10, 0.22, 0.09), rough=0.8)
    white = HM.pbr('SI_White', (0.88, 0.87, 0.83), rough=0.4)
    litm = HM.lit('SI_Lamp', (1.0, 0.76, 0.46), strength=4.2)

    # 赤岗涌：S 形水道（南北向），两岸驳岸 + 步道 + 栏杆
    N = 34
    y0, y1 = -980.0, -40.0
    step = (y1 - y0) / N
    half = 15.0
    for i in range(N):
        ya, yb = y0 + i * step, y0 + (i + 1) * step
        xa = 34 * math.sin((i / N) * math.pi * 1.5)
        xb = 34 * math.sin(((i + 1) / N) * math.pi * 1.5)
        w = Builder('SI_W%d' % i, water)
        w.quad((xa - half, ya, 0.12), (xb - half, yb, 0.12), (xb + half, yb, 0.12), (xa + half, ya, 0.12))
        w.build(coll, root)
        # 两岸驳岸墙
        for sgn in (-1, 1):
            bb = Builder('SI_E%d_%d' % (i, sgn), stone)
            bb.box(xa + sgn * (half + 1.2), (ya + yb) / 2, 0.0, 2.4, abs(step) + 0.2, 2.2,
                   rot=math.atan2(xb - xa, yb - ya))
            bb.build(coll, root)
            # 步道
            pv = Builder('SI_P%d_%d' % (i, sgn), pave)
            pv.box(xa + sgn * (half + 6.5), (ya + yb) / 2, 0.0, 8.0, abs(step) + 0.2, 0.25,
                   rot=math.atan2(xb - xa, yb - ya))
            pv.build(coll, root)
            # 栏杆立柱
            rp = Builder('SI_R%d_%d' % (i, sgn), steel)
            rp.box(xa + sgn * (half + 2.0), ya, 0.25, 0.18, 0.18, 1.15)
            # 连续扶手（沿切线）
            for hz in (0.55, 1.05):
                rp.box((xa + xb) / 2 + sgn * (half + 2.0), (ya + yb) / 2, hz, 0.09,
                       math.hypot(step, xb - xa) + 0.15, 0.09,
                       rot=math.atan2(xb - xa, yb - ya))
            rp.build(coll, root)
    # 两岸行道树
    tr = Builder('SI_Tree', green)
    for i in range(24):
        yy = -940 + i * 38
        xx = 34 * math.sin(((yy - y0) / (y1 - y0)) * math.pi * 1.5)
        tr.cylinder(xx - half - 9.5, yy, 0, 1.1, 8 + (i % 3) * 2, seg=7, taper=0.3)
        tr.cylinder(xx + half + 9.5, yy, 0, 1.1, 8 + (i % 3) * 2, seg=7, taper=0.3)
    tr.build(coll, root)
    # 两座拱桥（横跨水道）
    for bi, by in enumerate((-700.0, -300.0)):
        bx = 34 * math.sin(((by - y0) / (y1 - y0)) * math.pi * 1.5)
        d = Builder('SI_BD%d' % bi, pave)
        d.box(bx, by, 1.6, 46, 9, 0.7)
        d.build(coll, root)
        # 拱腹（分段折线）
        for k in range(9):
            t = k / 8
            ax = bx - 20 + 40 * t
            az = 1.6 - 1.2 * math.sin(math.pi * t)
            ab = Builder('SI_BA%d_%d' % (bi, k), stone)
            ab.box(ax, by, az - 0.35, 5.2, 9, 0.7)
            ab.build(coll, root)
        # 栏板
        for sgn in (-1, 1):
            rl = Builder('SI_BR%d_%d' % (bi, sgn), steel)
            rl.box(bx, by + sgn * 4.2, 2.3, 46, 0.16, 1.05)
            rl.build(coll, root)
    # 广州塔码头（河南岸，正对广州塔）
    dk = Builder('SI_PierDeck', pave)
    dk.box(0, -30, 1.1, 96, 20, 0.6)
    dk.build(coll, root)
    pl = Builder('SI_PierPile', stone)
    for i in range(7):
        pl.cylinder(-42 + i * 14, -30, -2.0, 1.1, 3.4, seg=10)
    pl.build(coll, root)
    cn = Builder('SI_PierCanopy', white)
    cn.box(0, -24, 7.4, 62, 14, 0.5)
    cn.box(0, -24, 6.9, 62, 0.3, 0.5)
    cn.build(coll, root)
    pc = Builder('SI_PierCol', steel)
    for i in range(5):
        for sy in (-1, 1):
            pc.cylinder(-24 + i * 12, -24 + sy * 6, 1.7, 0.30, 5.7, seg=10)
    pc.build(coll, root)
    # 码头灯柱与旗杆
    lp = Builder('SI_PierLamp', litm)
    for i in range(6):
        lp.cylinder(-45 + i * 18, -20, 1.7, 0.14, 3.6, seg=8)
        lp.cylinder(-45 + i * 18, -20, 5.3, 0.3, 0.3, seg=8)
    lp.build(coll, root)
    # 连接塔南广场的步行坡道
    rm = Builder('SI_Ramp', pave)
    rm.box(0, 42, 0.4, 26, 120, 0.3)
    rm.build(coll, root)
    return coll, root


def build_southroad():
    coll = new_collection('South_Roads'); root = add_root('SR_ROOT', coll)
    asphalt = HM.pbr('SR_Asphalt', (0.13, 0.13, 0.13), rough=0.6, bump=0.2, bump_scale=8)
    line = HM.pbr('SR_Line', (0.82, 0.82, 0.78), rough=0.5)
    kerb = HM.pbr('SR_Kerb', (0.66, 0.64, 0.58), rough=0.6)
    grass = HM.pbr('SR_Grass', (0.10, 0.22, 0.09), rough=0.8)
    steel = HM.pbr('SR_Steel', (0.42, 0.44, 0.44), rough=0.4, metal=0.6)
    litm = HM.lit('SR_Lamp', (1.0, 0.74, 0.42), strength=5.0)

    # 阅江路：东西向主干道（双向 8 车道 + 6m 中央绿化带）
    X0, X1, Y = -2200, 2200, -150
    b = Builder('SR_Main', asphalt); b.box((X0 + X1) / 2, Y, 0.02, X1 - X0, 34, 0.12); b.build(coll, root)
    md = Builder('SR_Median', grass); md.box(0, Y, 0.10, X1 - X0, 6, 0.35); md.build(coll, root)
    kb = Builder('SR_Kerb', kerb)
    for sgn in (-1, 1):
        kb.box(0, Y + sgn * 19, 0.10, X1 - X0, 2.6, 0.30)
    kb.build(coll, root)
    # 车道分隔线
    ln = Builder('SR_L', line)
    for sgn in (-1, 1):
        for k in (7, 14):
            ln.box(0, Y + sgn * k, 0.14, X1 - X0, 0.16, 0.02)
    ln.build(coll, root)
    # 中央绿化带乔木 + 路灯
    tr = Builder('SR_Tree', grass)
    lp = Builder('SR_Lamp', litm)
    st = Builder('SR_Pole', steel)
    n = 170
    for i in range(n):
        x = X0 + 40 + i * ((X1 - X0 - 80) / (n - 1))
        tr.cylinder(x, Y, 0.35, 1.9, 10.5 + (i % 3) * 1.8, seg=8, taper=0.35)
        if i % 4 == 0:
            for sgn in (-1, 1):
                st.cylinder(x, Y + sgn * 20.5, 0, 0.16, 8.2, seg=8)
                st.box(x, Y + sgn * 21.2, 8.2, 0.45, 1.6, 0.20)
            lp.cylinder(x, Y - 20.5, 8.4, 0.32, 0.24, seg=8)
            lp.cylinder(x, Y + 20.5, 8.4, 0.32, 0.24, seg=8)
    tr.build(coll, root); lp.build(coll, root); st.build(coll, root)
    # 两侧人行道
    sw = Builder('SR_Walk', kerb)
    for sgn in (-1, 1):
        sw.box(0, Y + sgn * 24.0, 0.02, X1 - X0, 6.0, 0.20)
    sw.build(coll, root)
    # 艺苑路（南北向，接赤岗塔与塔南广场）
    ns = Builder('SR_NS', asphalt); ns.box(430, -700, 0.03, 28, 1200, 0.12); ns.build(coll, root)
    ns2 = Builder('SR_NS2', asphalt); ns2.box(-520, -700, 0.03, 24, 1200, 0.12); ns2.build(coll, root)
    # 公交站（阅江路南侧两处）
    for bx in (-700, 900):
        sh = Builder('SR_Stop', steel)
        sh.box(bx, Y - 26, 0, 26, 4, 4.2)
        sh.build(coll, root)
        rp = Builder('SR_StopRoof', kerb)
        rp.box(bx, Y - 26, 4.2, 30, 8, 0.3)
        rp.build(coll, root)
    return coll, root


def build_riverpark():
    coll = new_collection('River_Park'); root = add_root('RP_ROOT', coll)
    pave = HM.pbr('RP_Pave', (0.70, 0.67, 0.60), rough=0.6)
    grass = HM.pbr('RP_Grass', (0.10, 0.22, 0.09), rough=0.8)
    asphalt = HM.pbr('RP_Asphalt', (0.16, 0.16, 0.16), rough=0.65)
    steel = HM.pbr('RP_Steel', (0.40, 0.42, 0.42), rough=0.4, metal=0.6)
    wood = HM.pbr('RP_Wood', (0.42, 0.28, 0.16), rough=0.65)
    litm = HM.lit('RP_Lamp', (1.0, 0.76, 0.46), strength=4.5)
    color = HM.pbr('RP_Play', (0.16, 0.25, 0.32), rough=0.6)
    # 滨江步道（阅江路以北 10 m 宽）与草坪带
    b = Builder('RP_Walk', pave); b.box(0, -25, 0.03, 4400, 14, 0.12); b.build(coll, root)
    g = Builder('RP_Lawn', grass); g.box(0, -86, 0.02, 4400, 100, 0.12); g.build(coll, root)
    # 步道分格线
    ln = Builder('RP_Line', asphalt)
    for i in range(120):
        ln.box(-2200 + i * 37, -25, 0.14, 0.4, 14, 0.02)
    ln.build(coll, root)
    # 两排行道树（避开塔基 ±320）
    tr = Builder('RP_Tree', grass)
    for i in range(150):
        x = -2200 + i * 29
        if abs(x) < 320:
            continue
        tr.cylinder(x, -52, 0, 2.0, 11 + (i % 3) * 2, seg=8, taper=0.35)
        tr.cylinder(x, -118, 0, 1.8, 10 + (i % 4) * 2, seg=8, taper=0.35)
    tr.build(coll, root)
    # 坐凳 + 路灯
    bn = Builder('RP_Bench', wood)
    lp = Builder('RP_Lamp', litm)
    st = Builder('RP_Pole', steel)
    for i in range(36):
        x = -2100 + i * 120
        if abs(x) < 320:
            continue
        bn.box(x, -46, 0.2, 6.0, 1.2, 0.45)
        st.cylinder(x, -34, 0, 0.14, 6.0, seg=8)
        lp.cylinder(x, -34, 6.0, 0.3, 0.3, seg=8)
    bn.build(coll, root); lp.build(coll, root); st.build(coll, root)
    # 三座小码头/观景平台伸入江面
    for px in (-1350, 380, 1550):
        d = Builder('RP_Pier', wood); d.box(px, 8, 0.6, 34, 16, 0.5); d.build(coll, root)
        pl = Builder('RP_Pile', steel)
        for i in range(4):
            pl.cylinder(px - 12 + i * 8, 8, -2.0, 0.7, 2.8, seg=10)
        pl.build(coll, root)
        rl = Builder('RP_Rail', steel); rl.box(px, 15.8, 1.1, 34, 0.12, 0.9); rl.build(coll, root)
    # 儿童活动场 + 篮球场
    pg = Builder('RP_PlayG', color); pg.box(-620, -95, 0.05, 90, 55, 0.10); pg.build(coll, root)
    eq = Builder('RP_Eq', steel)
    for i in range(6):
        eq.box(-650 + i * 12, -95, 0.15, 2.2, 2.2, 3.4)
    eq.build(coll, root)
    bb = Builder('RP_Court', color); bb.box(700, -95, 0.05, 70, 45, 0.10); bb.build(coll, root)
    hoop = Builder('RP_Hoop', steel)
    for sx in (-1, 1):
        hoop.cylinder(700 + sx * 30, -95, 0.1, 0.25, 3.2, seg=8)
    hoop.build(coll, root)
    return coll, root


def build_village():
    coll = new_collection('Chigang_Village'); root = add_root('CV_ROOT', coll)
    walls = [HM.pbr('CV_W%d' % i, c, rough=0.7) for i, c in enumerate(
        [(0.80, 0.78, 0.72), (0.55, 0.26, 0.18), (0.62, 0.64, 0.66), (0.78, 0.72, 0.62), (0.42, 0.44, 0.46), (0.72, 0.55, 0.36)])]
    glass = HM.glass('CV_Glass', (0.12, 0.18, 0.21), rough=0.12)
    tile = HM.pbr('CV_Tile', (0.50, 0.50, 0.48), rough=0.65)
    ac = HM.pbr('CV_AC', (0.60, 0.61, 0.58), rough=0.6)
    dark = HM.pbr('CV_Dark', (0.18, 0.17, 0.16), rough=0.8)
    # 5 排 × 12 列 自建房，巷道 4 m
    for r in range(5):
        for c in range(12):
            x = -264 + c * 48
            y = -180 + r * 88
            w = 26 + (c % 3) * 4
            d = 30 + (r % 2) * 4
            fl = 3 + ((c + r) % 3)
            h = fl * 3.0
            b = Builder('CV_%d_%d' % (r, c), walls[(c + r) % len(walls)])
            b.box(x, y, 0, w, d, h)
            b.build(coll, root)
            # 屋顶女儿墙 + 水箱
            p = Builder('CV_P%d_%d' % (r, c), tile)
            p.box(x, y, h, w, d, 0.5)
            p.build(coll, root)
            t = Builder('CV_T%d_%d' % (r, c), ac)
            t.cylinder(x + w / 2 - 5, y, h + 0.6, 1.4, 2.0, seg=10)
            t.build(coll, root)
            # 正面阳台与窗
            for f in range(1, fl):
                z = f * 3.0
                bl = Builder('CV_BL%d_%d_%d' % (r, c, f), tile)
                bl.box(x, y - d / 2 - 0.7, z, w - 4, 1.3, 0.2)
                bl.build(coll, root)
                wg = Builder('CV_WG%d_%d_%d' % (r, c, f), glass)
                wg.box(x, y - d / 2 - 0.05, z + 0.3, w - 7, 0.2, 1.8)
                wg.build(coll, root)
                rl = Builder('CV_RL%d_%d_%d' % (r, c, f), dark)
                rl.box(x, y - d / 2 - 1.35, z + 0.2, w - 4, 0.08, 0.95)
                rl.build(coll, root)
            # 空调
            acb = Builder('CV_AC%d_%d' % (r, c), ac)
            acb.box(x - w / 2 + 2, y - d / 2 - 0.55, 1.2, 0.9, 0.5, 0.7)
            acb.build(coll, root)
    # 村口牌坊 + 巷道铺装
    g = Builder('CV_Gate', dark)
    g.box(0, -245, 0, 6, 3, 8); g.box(-14, -245, 0, 2.4, 3, 7); g.box(14, -245, 0, 2.4, 3, 7)
    g.build(coll, root)
    fl = Builder('CV_Floor', tile)
    fl.box(0, 0, 0.02, 620, 500, 0.10)
    fl.build(coll, root)
    return coll, root


BUILDERS = dict(chigangres=build_chigangres, lingnan=build_lingnan, southinfra=build_southinfra, southroad=build_southroad, riverpark=build_riverpark, village=build_village)


def main():
    sp = CFG[key]
    reset_scene()
    coll, root = BUILDERS[key]()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 180), (0, 0, 70), 1100000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(12000, (0.055, 0.075, 0.042))
    if not PANO:
        C.context(coll, None, C.M(key.upper() + 'CTX'), seed=sp['seed'] + 9, count=14,
                  rmin=420, rmax=1200, hmin=24, hmax=90)
    K.backdrop(cx=0, cy=-3800, span=8000, seed=37, height=90)
    K.camera(*sp['cam'])
    K.settings(sp['size'][0], sp['size'][1], samples=96, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
