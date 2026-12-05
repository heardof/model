"""二沙岛文化建筑：星海音乐厅 / 广东美术馆
用法：blender -b -P src/build_ersha.py -- <key>
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'
CFG = {
 'xinghai': dict(coll='Xinghai_Hall', seed=97, size=(1600, 900),
                 cam=((165, -300, 74), (0, -8, 25), 58)),
 'gdmoa': dict(coll='GD_Museum', seed=98, size=(1400, 933),
               cam=((175, -320, 72), (0, 0, 26), 54)),
}


def build_xinghai():
    coll = new_collection('Xinghai_Hall'); root = add_root('XH_ROOT', coll)
    white = HM.pbr('XH_White', (0.90, 0.89, 0.86), rough=0.35)
    glass = HM.glass('XH_Glass', (0.10, 0.16, 0.19), rough=0.06)
    stone = HM.pbr('XH_Stone', (0.70, 0.67, 0.60), rough=0.55)
    steel = HM.pbr('XH_Steel', (0.48, 0.50, 0.50), rough=0.4, metal=0.6)
    litm = HM.lit('XH_Lamp', (1.0, 0.76, 0.46), strength=4.5)
    # 基座平台
    b = Builder('XH_Base', stone); b.box(0, 0, 0, 150, 110, 1.2); b.build(coll, root)
    # 玻璃门厅
    g = Builder('XH_Foyer', glass); g.box(-20, 8, 1.2, 96, 46, 15); g.build(coll, root)
    # 幕墙竖梃 + 横梁 + 入口雨棚
    f = Builder('XH_Fin', steel)
    for i in range(21):
        f.box(-66 + i * 4.7, -15.2, 1.2, 0.28, 0.32, 15)
        f.box(-66 + i * 4.7, 31.2, 1.2, 0.28, 0.32, 15)
    for k in range(4):
        f.box(-20, -15.25, 1.2 + 3.6 * k, 96, 0.3, 0.28)
    f.build(coll, root)
    cn = Builder('XH_Canopy', white); cn.box(-20, -18.5, 8.6, 60, 8, 0.5); cn.build(coll, root)
    # 白色双曲壳屋面：横向波形（中段最高、两端下探），纵向向江面倾斜
    sh = Builder('XH_Shell', white)
    LX, LY = 58.0, 30.0     # 半长 / 半宽
    H0, AMP = 17.4, 9.6     # 檐口基准高 / 波峰附加高
    NX, NY = 32, 14
    def zf(x, y):
        u = x / LX
        v = y / LY
        base = H0 * (1 - 0.34 * v)          # 向 -y（江面）倾斜
        w = math.cos(math.pi * 0.5 * u) ** 2  # 中段隆起
        return base + AMP * w * (1 - v * v * 0.72)
    for i in range(NX):
        for j in range(NY):
            x0 = -LX + 2 * LX * i / NX; x1 = -LX + 2 * LX * (i + 1) / NX
            y0 = -LY + 2 * LY * j / NY; y1 = -LY + 2 * LY * (j + 1) / NY
            sh.quad((-20 + x0, 8 + y0, zf(x0, y0)), (-20 + x1, 8 + y0, zf(x1, y0)),
                    (-20 + x1, 8 + y1, zf(x1, y1)), (-20 + x0, 8 + y1, zf(x0, y1)))
    sh.build(coll, root)
    # 壳体径向肋（顺坡向的钢肋，强化双曲面读感）
    rb = Builder('XH_Rib', steel)
    for i in range(0, NX + 1, 2):
        x = -LX + 2 * LX * i / NX
        ys = [(-LY + 2 * LY * j / NY) for j in range(NY + 1)]
        for j in range(NY):
            y0, y1 = ys[j], ys[j + 1]
            rb.beam((-20 + x, 8 + y0, zf(x, y0) + 0.10), (-20 + x, 8 + y1, zf(x, y1) + 0.10),
                    w=0.22, h=0.30)
    rb.build(coll, root)
    # 壳体下缘封边（檐口带）
    rr = Builder('XH_Rim', white)
    for i in range(NX):
        x0 = -LX + 2 * LX * i / NX; x1 = -LX + 2 * LX * (i + 1) / NX
        for yy, sgn in ((-LY, -1), (LY, 1)):
            rr.quad((-20 + x0, 8 + yy, H0 - 2.2), (-20 + x1, 8 + yy, H0 - 2.2),
                    (-20 + x1, 8 + yy, zf(x1, yy)), (-20 + x0, 8 + yy, zf(x0, yy)))
    rr.build(coll, root)
    # 壳体天窗带（脊线玻璃条）
    sk = Builder('XH_Skylight', glass)
    for i in range(NX):
        x0 = -LX + 2 * LX * i / NX; x1 = -LX + 2 * LX * (i + 1) / NX
        y0, y1 = -6, 4
        sk.quad((-20 + x0, 8 + y0, zf(x0, y0) + 0.06), (-20 + x1, 8 + y0, zf(x1, y0) + 0.06),
                (-20 + x1, 8 + y1, zf(x1, y1) + 0.06), (-20 + x0, 8 + y1, zf(x0, y1) + 0.06))
    sk.build(coll, root)
    # 侧翼排练厅
    w = Builder('XH_Wing', white); w.box(78, 6, 1.2, 34, 40, 12); w.build(coll, root)
    wg = Builder('XH_WingG', glass); wg.box(96, 6, 8.2, 0.4, 32, 4.2); wg.build(coll, root)
    # 台阶、广场铺装、灯柱
    st = Builder('XH_Step', stone)
    for k in range(6):
        st.box(0, -55 - k * 2.4, 0, 110 - k * 4, 2.4, 1.2 - k * 0.15)
    st.build(coll, root)
    p = Builder('XH_Plaza', stone); p.box(0, -70, 0, 240, 60, 0.3); p.build(coll, root)
    lp = Builder('XH_Lamp', litm)
    for i in range(8):
        lp.cylinder(-100 + i * 28, -90, 0.3, 0.14, 4.0, seg=8)
    lp.build(coll, root)
    return coll, root


def build_gdmoa():
    coll = new_collection('GD_Museum'); root = add_root('GM_ROOT', coll)
    white = HM.pbr('GM_White', (0.88, 0.87, 0.83), rough=0.4)
    glass = HM.glass('GM_Glass', (0.10, 0.14, 0.18), rough=0.07)
    stone = HM.pbr('GM_Stone', (0.66, 0.63, 0.57), rough=0.6)
    red = HM.pbr('GM_Red', (0.55, 0.16, 0.12), rough=0.5)
    # 主馆体量
    b = Builder('GM_Body', white); b.box(0, 0, 0, 90, 60, 24); b.build(coll, root)
    # 竖向石材百叶（南北立面）
    f = Builder('GM_Fin', stone)
    for i in range(18):
        x = -42 + i * 4.9
        f.box(x, -30.6, 0, 0.55, 0.6, 24)
        f.box(x, 30.6, 0, 0.55, 0.6, 24)
    f.build(coll, root)
    # 中央玻璃中庭（通高）
    g = Builder('GM_Atrium', glass); g.box(0, -30.4, 0, 26, 0.5, 24); g.build(coll, root)
    # 入口雨棚与红色标志带
    c = Builder('GM_Canopy', white); c.box(0, -37, 9, 40, 14, 0.6); c.build(coll, root)
    c2 = Builder('GM_Canopy2', white); c2.box(0, -37, 3.2, 44, 18, 0.3); c2.build(coll, root)
    r = Builder('GM_Red', red); r.box(0, -31.0, 21.5, 18, 0.4, 1.2); r.build(coll, root)
    # 屋顶采光亭
    l = Builder('GM_Lantern', glass); l.box(0, 0, 24, 40, 24, 4.2); l.build(coll, root)
    lr = Builder('GM_LanternR', white); lr.box(0, 0, 28.2, 44, 28, 0.6); lr.build(coll, root)
    # 侧翼展厅
    w = Builder('GM_Wing', white); w.box(66, -6, 0, 42, 44, 16); w.build(coll, root)
    # 檐口分层：三道通长白色檐带 + 竖向百叶收头
    bd = Builder('GM_Band', white)
    for zz in (8.0, 16.0, 24.0):
        bd.box(0, 0, zz, 92, 62, 0.7)
    bd.build(coll, root)
    # 屋顶百叶（采光亭上方，避开直射）
    lv = Builder('GM_Louver', stone)
    for k in range(12):
        lv.box(-18 + k * 3.2, 0, 28.25, 0.5, 24, 0.9, rot=0.3)
    lv.build(coll, root)
    # 东侧展厅：横向窗带 + 入口门斗
    wg = Builder('GM_WingGlass', glass)
    for k in range(3):
        wg.box(66, -28.4, 3.4 + k * 4.6, 40, 0.4, 3.0)
    wg.build(coll, root)
    wp = Builder('GM_WingPorch', white); wp.box(66, -33, 0, 20, 10, 6.2); wp.build(coll, root)
    # 入口坡道（无障碍）+ 两侧挡墙
    rm = Builder('GM_Ramp', stone)
    for k in range(12):
        rm.box(-26, -40 - k * 2.2, 0, 12, 2.2, 0.12 + (11 - k) * 0.1)
    rm.build(coll, root)
    rw = Builder('GM_RampWall', white)
    rw.box(-32.4, -53, 0, 0.5, 26, 1.4); rw.box(-19.6, -53, 0, 0.5, 26, 1.4)
    rw.build(coll, root)
    # 雕塑庭院：矮墙 + 3 座雕塑
    cw = Builder('GM_CourtWall', stone); cw.box(-70, -60, 0, 60, 0.6, 1.2); cw.build(coll, root)
    sc = Builder('GM_Sculpt', HM.pbr('GM_Sc', (0.30, 0.32, 0.34), rough=0.4, metal=0.5))
    sc.cylinder(-86, -72, 0, 1.1, 5.2, seg=12, taper=0.4)
    sc.cylinder(-70, -78, 0, 2.4, 0.6, seg=16)
    sc.box(-54, -74, 0, 1.2, 1.2, 4.4, rot=0.4)
    sc.build(coll, root)
    # 广场与台阶
    p = Builder('GM_Plaza', stone); p.box(0, -60, 0, 260, 90, 0.3); p.build(coll, root)
    st = Builder('GM_Step', stone)
    for k in range(5):
        st.box(0, -44 - k * 2.4, 0, 70 - k * 5, 2.4, 1.4 - k * 0.2)
    st.build(coll, root)
    # 标识墙
    sg = Builder('GM_Sign', red); sg.box(-104, -96, 0, 26, 1.2, 3.2); sg.build(coll, root)
    return coll, root


BUILDERS = dict(xinghai=build_xinghai, gdmoa=build_gdmoa)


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
    K.backdrop(cx=0, cy=-3800, span=8000, seed=37, height=90)
    K.camera(*sp['cam'])
    K.settings(sp['size'][0], sp['size'][1], samples=88, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))



def build_ersha_east():
    coll = new_collection('Ersha_East'); root = add_root('EE_ROOT', coll)
    grass = HM.pbr('EE_Grass', (0.16, 0.30, 0.12), rough=0.85)
    pave = HM.pbr('EE_Pave', (0.62, 0.60, 0.55), rough=0.7)
    white = HM.pbr('EE_White', (0.86, 0.85, 0.81), rough=0.45)
    beige = HM.pbr('EE_Beige', (0.78, 0.71, 0.58), rough=0.6)
    roofm = HM.pbr('EE_Roof', (0.42, 0.26, 0.22), rough=0.5)
    glass = HM.glass('EE_Glass', (0.12, 0.18, 0.22), rough=0.06)
    steel = HM.pbr('EE_Steel', (0.55, 0.56, 0.55), rough=0.35, metal=0.7)
    water = HM.glass('EE_Water', (0.10, 0.22, 0.26), rough=0.03)
    trunk = HM.pbr('EE_Trunk', (0.24, 0.18, 0.12), rough=0.9)
    leaf = HM.pbr('EE_Leaf', (0.13, 0.28, 0.10), rough=0.9)
    track = HM.pbr('EE_Track', (0.55, 0.20, 0.14), rough=0.8)

    # ---- 宏城公园：草坪台 + 缓丘 + 步道 + 湖 + 树阵
    g = Builder('EE_Lawn', grass); g.box(-90, 40, 0.6, 300, 210, 0.6); g.build(coll, root)
    pv = Builder('EE_Path', pave)
    pv.box(-90, -40, 1.2, 300, 7, 0.25)
    pv.box(-200, 60, 1.2, 7, 180, 0.25)
    pv.box(20, 60, 1.2, 7, 180, 0.25)
    pv.build(coll, root)
    mound = Builder('EE_Mound', grass)
    mound.cylinder(-140, 110, 1.2, 46, 5.5, seg=32, taper=0.34)
    mound.cylinder(-140, 110, 6.7, 15.6, 1.2, seg=24, taper=0.75)
    mound.build(coll, root)
    lake = Builder('EE_Lake', water)
    C.ellipsoid(lake, 30, 90, 1.0, 34, 22, 1.0, seg=28, rings=6, zmin=0.0)
    lake.build(coll, root)
    lrk = Builder('EE_Lakeside', pave)
    C.ring_wall(lrk, 36, 24, 33, 21, 1.0, 1.5, seg=28)
    lrk.build(coll, root)
    tr = Builder('EE_Trunks', trunk); lf = Builder('EE_Canopy', leaf)
    import random as _r
    _r.seed(11)
    for i in range(34):
        x = -220 + _r.random() * 280; y = -30 + _r.random() * 150
        if (x - 30) ** 2 / 1200 + (y - 90) ** 2 / 700 < 1.6: continue
        h = 6 + _r.random() * 4
        tr.cylinder(x, y, 1.2, 0.35, h, seg=8)
        C.ellipsoid(lf, x, y, 1.2 + h, 3.4 + _r.random(), 3.4 + _r.random(), 3.2, seg=12, rings=6)
    tr.build(coll, root); lf.build(coll, root)

    # ---- 体育训练基地：椭圆形田径场（看台环 + 跑道 + 草坪）
    sb = Builder('EE_Seat', white)
    C.ring_wall(sb, 96, 62, 84, 52, 1.2, 9.0, seg=56)
    sb.build(coll, root)
    roofr = Builder('EE_StandRoof', steel)
    C.ring_wall(roofr, 101, 67, 92, 60, 9.0, 10.2, seg=56)
    roofr.build(coll, root)
    tk = Builder('EE_TrackRing', track)
    C.ring_wall(tk, 84, 52, 78, 47, 1.2, 1.9, seg=56)
    tk.build(coll, root)
    fld = Builder('EE_Field', grass); C.ellipsoid(fld, 0, 0, 1.4, 74, 44, 1.0, seg=40, rings=6, zmin=0); fld.build(coll, root)
    # 训练馆：拱形屋面
    hall = Builder('EE_Hall', white); hall.box(150, 0, 1.2, 74, 48, 15); hall.build(coll, root)
    arc = Builder('EE_HallRoof', steel)
    for k in range(9):
        arc.box(150, -20 + k * 5, 16.2, 76, 3.2, 0.6)
    arc.build(coll, root)
    hg = Builder('EE_HallGlass', glass); hg.box(150, -24.6, 1.2, 60, 0.5, 15); hg.build(coll, root)

    # ---- 东端别墅群 4×3
    for i in range(4):
        for j in range(3):
            cx = -30 + i * 46; cy = -130 - j * 46
            b = Builder(f'EE_V{i}{j}', beige); b.box(cx, cy, 1.2, 26, 20, 9); b.build(coll, root)
            b2 = Builder(f'EE_V{i}{j}b', white); b2.box(cx, cy - 10.6, 3.4, 18, 1.2, 3.4); b2.build(coll, root)
            rf = Builder(f'EE_V{i}{j}r', roofm)
            hw, hd, rh = 13.0, 10.0, 3.6
            rf.quad((cx-hw, cy-hd, 10.2), (cx+hw, cy-hd, 10.2),
                    (cx+hw, cy, 10.2+rh), (cx-hw, cy, 10.2+rh))
            rf.quad((cx+hw, cy+hd, 10.2), (cx-hw, cy+hd, 10.2),
                    (cx-hw, cy, 10.2+rh), (cx+hw, cy, 10.2+rh))
            rf.tri((cx-hw, cy-hd, 10.2), (cx-hw, cy+hd, 10.2), (cx-hw, cy, 10.2+rh))
            rf.tri((cx+hw, cy+hd, 10.2), (cx+hw, cy-hd, 10.2), (cx+hw, cy, 10.2+rh))
            rf.build(coll, root)
            gl = Builder(f'EE_V{i}{j}g', glass)
            gl.box(cx, cy - 10.4, 1.2, 14, 0.4, 8)
            gl.build(coll, root)
            gr = Builder(f'EE_V{i}{j}gr', grass); gr.box(cx, cy - 18, 0.8, 32, 10, 0.4); gr.build(coll, root)
    return coll, root


CFG['ersha_east'] = dict(coll='Ersha_East', seed=99, size=(1600, 900),
                         cam=((360, -640, 190), (0, 0, 20), 42))
BUILDERS['ersha_east'] = build_ersha_east



def build_haixinsha():
    coll = new_collection('Haixinsha'); root = add_root('HX_ROOT', coll)
    grass = HM.pbr('HX_Grass', (0.17, 0.31, 0.13), rough=0.85)
    deck = HM.pbr('HX_Deck', (0.72, 0.70, 0.64), rough=0.7)
    white = HM.pbr('HX_White', (0.90, 0.89, 0.85), rough=0.4)
    steel = HM.pbr('HX_Steel', (0.60, 0.62, 0.62), rough=0.3, metal=0.8)
    glass = HM.glass('HX_Glass', (0.10, 0.16, 0.20), rough=0.05)
    water = HM.glass('HX_Water', (0.09, 0.20, 0.25), rough=0.02)
    seat = HM.pbr('HX_Seat', (0.30, 0.34, 0.40), rough=0.7)

    # 岛体平台
    b = Builder('HX_Island', deck); b.box(0, 0, 0, 320, 210, 4.0); b.build(coll, root)
    gr = Builder('HX_Lawn', grass); gr.box(-100, 70, 4.0, 200, 60, 0.4); gr.build(coll, root)
    # 看台：8 级台阶，朝南（-y）
    st = Builder('HX_Stand', seat)
    for k in range(8):
        st.box(0, -20 + k * 3.4, 4.0 + k * 1.1, 180 - k * 2, 3.4, 1.1)
    st.build(coll, root)
    # 看台后墙与顶棚
    w = Builder('HX_BackWall', white); w.box(0, 10, 4.0, 180, 2.0, 22); w.build(coll, root)
    rf = Builder('HX_Roof', white); rf.box(0, -24, 26.0, 190, 26, 1.2); rf.build(coll, root)
    # 观众座席（逐级排布）
    seats = Builder('HX_Seats', seat)
    for k in range(8):
        for m in range(44):
            seats.box(-84 + m * 3.9, -19.0 + k * 3.4, 4.4 + k * 1.1, 1.2, 0.7, 0.9)
    seats.build(coll, root)
    # LED 帆屏（四片，桅顶到顶棚前缘的张拉曲面）
    sail = Builder('HX_Sail', HM.lit('HX_SailM', (0.86, 0.90, 0.94), strength=1.6))
    for x in (-66, -22, 22, 66):
        n = 8
        for k in range(n):
            t0 = k / n; t1 = (k + 1) / n
            z0 = 60.5 + (27.2 - 60.5) * t0; z1 = 60.5 + (27.2 - 60.5) * t1
            y0 = 2 - 24 * t0; y1 = 2 - 24 * t1
            bulge0 = 2.4 * math.sin(math.pi * t0); bulge1 = 2.4 * math.sin(math.pi * t1)
            sail.quad((x - 5.2, y0, z0), (x + 5.2, y0, z0),
                      (x + 5.2, y1 - bulge1 * 0.0, z1), (x - 5.2, y1, z1))
    sail.build(coll, root)
    # 四根帆桅 + 拉索
    m = Builder('HX_Mast', steel)
    c = Builder('HX_Cable', steel)
    for i, x in enumerate((-66, -22, 22, 66)):
        m.cylinder(x, 2, 27.2, 1.6, 34, seg=12, taper=0.35)
        for j in range(6):
            ang = -0.9 + j * 0.36
            c.beam((x, 2, 60.5), (x + 22 * math.sin(ang), 2 - 20 * math.cos(ang), 27.2), 0.16, 0.16)
    m.build(coll, root); c.build(coll, root)
    # 前舞台与水池
    sg = Builder('HX_Stage', white); sg.box(0, -46, 4.0, 90, 16, 3.2); sg.build(coll, root)
    pl = Builder('HX_Pool', water); pl.box(0, -70, 4.0, 120, 30, 0.3); pl.build(coll, root)
    pr = Builder('HX_PoolRim', deck)
    pr.box(0, -85.6, 4.0, 124, 1.2, 1.2); pr.box(0, -54.4, 4.0, 124, 1.2, 1.2)
    pr.box(-60.6, -70, 4.0, 1.2, 32, 1.2); pr.box(60.6, -70, 4.0, 1.2, 32, 1.2)
    pr.build(coll, root)
    # 观众席前沿栏板 + 灯带
    f = Builder('HX_Front', white); f.box(0, -46.0, 4.0, 182, 1.0, 1.6); f.build(coll, root)
    lp = Builder('HX_Lamp', HM.lit('HX_LampM', (1.0, 0.78, 0.5), strength=4.0))
    for i in range(10):
        lp.cylinder(-90 + i * 20, 12, 27.2, 0.2, 1.0, seg=6)
    lp.build(coll, root)
    return coll, root


CFG['haixinsha'] = dict(coll='Haixinsha', seed=100, size=(1600, 900),
                       cam=((300, -520, 200), (0, -30, 30), 44))
BUILDERS['haixinsha'] = build_haixinsha

main()
