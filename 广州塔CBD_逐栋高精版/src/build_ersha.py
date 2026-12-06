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
    if key == 'ersha_east' and not PANO:
        C.context(coll, None, C.M('CTXEE', glass=(0.09, 0.12, 0.14), metal=(0.62, 0.62, 0.60),
                   stone=(0.60, 0.58, 0.52), spandrel=(0.45, 0.46, 0.45)),
                  seed=301, count=26, rmin=520, rmax=1500, hmin=30, hmax=110, skip_front=False)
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
        if (x / 94.0) ** 2 + (y / 60.0) ** 2 < 1.05: continue
        h = 6 + _r.random() * 4
        tr.cylinder(x, y, 1.2, 0.35, h, seg=8)
        C.ellipsoid(lf, x, y, 1.2 + h, 3.4 + _r.random(), 3.4 + _r.random(), 3.2, seg=12, rings=6)
    tr.build(coll, root); lf.build(coll, root)

    # ---- 体育训练基地：椭圆形田径场（看台环 + 跑道 + 草坪）
    tk = Builder('EE_TrackRing', track)
    C.ring_wall(tk, 84, 52, 78, 47, 1.2, 1.9, seg=56)
    tk.build(coll, root)
    fld = Builder('EE_Field', grass); C.ellipsoid(fld, 0, 0, 1.4, 74, 44, 1.0, seg=40, rings=6, zmin=0); fld.build(coll, root)
    # 北侧单面看台（8 级台阶 + 座席 + 悬挑罩棚 + 前沿栏板）
    seatm0 = HM.pbr('EE_StandSeat', (0.22, 0.29, 0.40), rough=0.72)
    gs = Builder('EE_Stand', seatm0)
    for k in range(8):
        gs.box(0, 54 + k * 2.4, 1.2 + k * 1.25, 124 - k * 2, 2.4, 1.25)
    gs.build(coll, root)
    gsw = Builder('EE_StandWall', white); gsw.box(0, 74, 1.2, 126, 2.0, 11.2); gsw.build(coll, root)
    grf = Builder('EE_StandRoof', steel); grf.box(0, 64, 12.4, 130, 26, 0.8); grf.build(coll, root)
    grc = Builder('EE_RoofCol', steel)
    for k in (-2, -1, 0, 1, 2):
        grc.box(k * 30, 74.2, 1.2, 0.5, 0.5, 11.2)
    grc.build(coll, root)
    gfr = Builder('EE_StandFront', white); gfr.box(0, 53.4, 1.9, 124, 0.8, 1.0); gfr.build(coll, root)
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

    # ---- 细部补强（清单 #34）：跑道分道线 / 起终点 / 球场标线 / 看台座席带 / 罩棚封檐 / 训练馆竖梃 / 别墅阳台院墙 / 公园设施
    lane = Builder('EE_Lane', white)
    for k in range(1, 8):
        rx = 84.0 - k * 0.75; ry = 52.0 - k * 0.625
        C.ring_wall(lane, rx, ry, rx - 0.12, ry - 0.12, 1.93, 1.96, seg=64)
    for sgn in (-1, 1):
        lane.box(sgn * 81.0, 0.0, 1.92, 5.6, 0.20, 0.05)
    # 球场标线（中圈 / 中线 / 两端禁区）
    C.ring_wall(lane, 9.0, 9.0, 8.86, 8.86, 2.41, 2.43, seg=48)
    lane.box(0, 0, 2.41, 0.16, 84.0, 0.02)
    for sgn in (-1, 1):
        lane.box(sgn * 56.0, 0, 2.41, 0.16, 34.0, 0.02)
        lane.box(sgn * 63.0, 0, 2.41, 12.0, 0.16, 0.02)
        lane.box(sgn * 56.0, 0, 2.41, 0.16, 18.0, 0.02)
    lane.build(coll, root)
    # 训练馆：幕墙竖梃 + 通长横梁 + 入口雨棚
    hf = Builder('EE_HallFin', steel)
    for k in range(9):
        hf.box(150 - 34 + k * 8.5, -24.9, 1.2, 0.3, 0.3, 15)
    hf.box(150, -25.2, 12.2, 60, 0.6, 0.4)
    hf.build(coll, root)
    hc = Builder('EE_HallCanopy', white); hc.box(150, -28.5, 11.6, 30, 7, 0.4); hc.build(coll, root)
    # 别墅：南向阳台 + 栏杆 + 落地窗 + 绿篱 + 车道
    vbal = Builder('EE_VBalcony', white)
    vrail = Builder('EE_VRailM', steel)
    vwin = Builder('EE_VWinM', glass)
    vhedge = Builder('EE_VHedge', HM.pbr('EE_VHedge', (0.10, 0.24, 0.09), rough=0.9))
    vdrive = Builder('EE_VDrive', pave)
    for i in range(4):
        for j in range(3):
            cx = -30 + i * 46; cy = -130 - j * 46
            vbal.box(cx, cy - 11.3, 6.2, 18, 2.6, 0.30)
            for k in range(7):
                vrail.box(cx - 8.4 + k * 2.8, cy - 12.6, 6.5, 0.10, 0.10, 1.05)
            vrail.beam((cx - 8.6, cy - 12.6, 7.55), (cx + 8.6, cy - 12.6, 7.55), 0.12, 0.10)
            for k in range(4):
                vwin.box(cx - 9.0 + k * 6.0, cy - 10.35, 1.4, 3.6, 0.35, 5.6)
            vhedge.box(cx, cy - 16.0, 1.25, 26, 2.4, 0.95)
            vdrive.box(cx, cy - 18.6, 1.25, 6.5, 6.0, 0.12)
    vbal.build(coll, root); vrail.build(coll, root); vwin.build(coll, root)
    vhedge.build(coll, root); vdrive.build(coll, root)
    # 公园路灯 + 长椅
    plm = Builder('EE_ParkLamp', steel)
    pbl = Builder('EE_ParkBulb', HM.lit('EE_ParkBulb', (1.0, 0.80, 0.52), 3.0))
    for k in range(9):
        x = -230 + k * 30
        plm.box(x, -43.5, 1.4, 0.22, 0.22, 4.0)
        pbl.box(x, -43.5, 5.3, 0.55, 0.55, 0.40)
    pbench = Builder('EE_Bench', HM.pbr('EE_Bench', (0.34, 0.24, 0.14), rough=0.65))
    for k in range(6):
        x = -160 + k * 44
        pbench.box(x, -37.0, 1.6, 2.4, 0.6, 0.18)
        pbench.box(x, -36.6, 1.9, 2.4, 0.14, 0.6)
    plm.build(coll, root); pbl.build(coll, root); pbench.build(coll, root)
    return coll, root


CFG['ersha_east'] = dict(coll='Ersha_East', seed=99, size=(1500, 1000),
                         cam=((300, -450, 175), (-20, -60, 6), 44))
BUILDERS['ersha_east'] = build_ersha_east



def build_haixinsha():
    coll = new_collection('Haixinsha'); root = add_root('HX_ROOT', coll)
    grass = HM.pbr('HX_Grass', (0.17, 0.31, 0.13), rough=0.85)
    deck = HM.pbr('HX_Deck', (0.60, 0.58, 0.52), rough=0.72)
    white = HM.pbr('HX_White', (0.90, 0.89, 0.85), rough=0.4)
    steel = HM.pbr('HX_Steel', (0.60, 0.62, 0.62), rough=0.3, metal=0.8)
    glass = HM.glass('HX_Glass', (0.10, 0.16, 0.20), rough=0.05)
    water = HM.glass('HX_Water', (0.09, 0.20, 0.25), rough=0.02)
    seat = HM.pbr('HX_Seat', (0.30, 0.34, 0.40), rough=0.7)

    # 岛体平台
    b = Builder('HX_Island', deck); b.box(0, 0, 0, 320, 210, 4.0); b.build(coll, root)
    gr = Builder('HX_Lawn', grass); gr.box(-100, 70, 4.0, 200, 60, 0.4); gr.build(coll, root)
    # 岛体公园化：东侧草坪 / 两侧滨江绿带 / 南岸草坪 / 步道 / 栏杆 / 树阵
    gr2 = Builder('HX_Lawn2', grass)
    gr2.box(100, 70, 4.0, 200, 60, 0.4)
    gr2.box(-130, -30, 4.0, 60, 140, 0.4)
    gr2.box(130, -30, 4.0, 60, 140, 0.4)
    gr2.box(0, -95, 4.0, 300, 12, 0.4)
    gr2.build(coll, root)
    prom = Builder('HX_Prom', HM.pbr('HX_Prom', (0.56, 0.54, 0.49), rough=0.8))
    prom.box(0, -101, 4.0, 320, 5, 0.25)
    prom.build(coll, root)
    rail = Builder('HX_Rail', steel)
    for k in range(33):
        rail.box(-160 + k * 10, -102.5, 4.2, 0.16, 0.16, 1.2)
    rail.beam((-160, -102.5, 5.35), (160, -102.5, 5.35), 0.10, 0.08)
    rail.beam((-160, -102.5, 4.95), (160, -102.5, 4.95), 0.07, 0.06)
    rail.build(coll, root)
    trk = Builder('HX_TreeT', HM.pbr('HX_TreeT', (0.22, 0.17, 0.11), rough=0.9))
    lef = Builder('HX_TreeL', HM.pbr('HX_TreeL', (0.12, 0.26, 0.09), rough=0.9))
    for i in range(8):
        for j in range(2):
            x = -140 + i * 40; y = 78 + j * 22
            if abs(x) < 104 and y < 100:
                trk.cylinder(x, y, 4.4, 0.5, 6.0, seg=8)
                C.ellipsoid(lef, x, y, 10.4, 4.2, 4.2, 3.6, seg=10, rings=5)
    for i in range(5):
        x = -150 + i * 75
        trk.cylinder(x, -95, 4.4, 0.45, 5.0, seg=8)
        C.ellipsoid(lef, x, -95, 9.4, 3.4, 3.4, 3.0, seg=10, rings=5)
    trk.build(coll, root); lef.build(coll, root)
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
            y0c = y0 - 2.0 * math.sin(math.pi * t0); y1c = y1 - 2.0 * math.sin(math.pi * t1)
            w0 = 4.4 + 1.6 * math.sin(math.pi * t0); w1 = 4.4 + 1.6 * math.sin(math.pi * t1)
            sail.quad((x - w0, y0c, z0), (x + w0, y0c, z0),
                      (x + w1, y1c, z1), (x - w1, y1c, z1))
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
    sg = Builder('HX_Stage', HM.pbr('HX_StageM', (0.24, 0.24, 0.26), rough=0.6)); sg.box(0, -46, 4.0, 90, 16, 3.2); sg.build(coll, root)
    # 舞台背面钢架与设备门（南立面）
    stt = Builder('HX_StageTruss', steel)
    for k in range(7):
        stt.box(-42 + k * 14, -54.4, 4.6, 0.5, 0.5, 3.4)
    stt.box(0, -54.4, 8.0, 90, 0.5, 0.4)
    for k in range(4):
        stt.box(-36 + k * 24, -54.2, 4.2, 4.0, 0.3, 3.0)
    stt.build(coll, root)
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

    # ---- 细部补强（清单 #35）：屋架下弦 / 封檐板 / 后台配套房 / 看台走道 / 舞台 LED 背景屏
    trm = HM.pbr('HX_TrussM', (0.52, 0.54, 0.54), rough=0.32, metal=0.8)
    tr = Builder('HX_Truss', trm)
    for k in range(16):
        x = -90 + k * 12
        tr.beam((x, 10.6, 25.5), (x, -36.8, 25.5), 0.32, 0.55)
    tr.box(0, -37.6, 24.9, 190, 0.8, 1.1)
    tr.box(0, 11.4, 24.9, 186, 0.8, 1.1)
    tr.build(coll, root)
    # 后台配套房 + 幕墙
    boh = Builder('HX_BOH', white); boh.box(0, 20.0, 4.0, 150, 18, 11); boh.build(coll, root)
    bglass = Builder('HX_BOHGlass', glass)
    for k in range(25):
        bglass.box(-72 + k * 6.0, 10.95, 5.0, 4.0, 0.3, 8.0)
    bglass.build(coll, root)
    # 看台三条纵向走道（覆盖座席，读出交通道）
    aisle = Builder('HX_Aisle', white)
    for ax in (-60, 0, 60):
        for k in range(8):
            aisle.box(ax, -19.0 + k * 3.4, 4.4 + k * 1.1, 2.4, 3.4, 0.95)
    aisle.build(coll, root)
    # 舞台 LED 背景屏
    led = Builder('HX_LED', HM.pbr('HX_LEDM', (0.10, 0.12, 0.16), rough=0.32, metal=0.15, emission=(0.26, 0.36, 0.52), strength=0.55))
    led.box(0, -53.6, 7.2, 64, 0.4, 12)
    led.build(coll, root)
    return coll, root


CFG['haixinsha'] = dict(coll='Haixinsha', seed=100, size=(1600, 900),
                       cam=((300, -520, 200), (0, -30, 30), 44))
BUILDERS['haixinsha'] = build_haixinsha

main()
