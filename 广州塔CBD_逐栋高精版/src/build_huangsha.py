"""黄沙/白鹅潭沿江：白天鹅宾馆 + 黄沙水产市场 + 码头 + 临江住宅
用法：blender -b -P src/build_huangsha.py
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'


def build_huangsha():
    coll = new_collection('Huangsha'); root = add_root('HS_ROOT', coll)
    white = HM.pbr('HS_White', (0.91, 0.90, 0.86), rough=0.4)
    pale = HM.pbr('HS_Pale', (0.84, 0.84, 0.80), rough=0.5)
    glass = HM.glass('HS_Glass', (0.11, 0.16, 0.20), rough=0.06)
    tile = HM.pbr('HS_Tile', (0.70, 0.68, 0.62), rough=0.6)
    tarp = HM.pbr('HS_Tarp', (0.18, 0.32, 0.52), rough=0.7)
    tarp2 = HM.pbr('HS_Tarp2', (0.72, 0.74, 0.72), rough=0.7)
    foam = HM.pbr('HS_Foam', (0.86, 0.87, 0.82), rough=0.5)
    steel = HM.pbr('HS_Steel', (0.55, 0.56, 0.55), rough=0.35, metal=0.7)
    water = HM.glass('HS_Water', (0.09, 0.20, 0.24), rough=0.04)
    red = HM.pbr('HS_Red', (0.55, 0.16, 0.12), rough=0.6)
    green = HM.pbr('HS_Green', (0.16, 0.30, 0.16), rough=0.7)
    pave = HM.pbr('HS_Pave', (0.62, 0.60, 0.55), rough=0.75)

    # ---- 白天鹅宾馆：30 层横向板带 + 凹进玻璃带 + 弧形裙房 + 江畔泳池
    b = Builder('HS_SwanCore', white); b.box(0, 0, 0, 46, 30, 96); b.build(coll, root)
    # 30 道出挑板带（每层 3.2 m，板厚 1.0、挑出 0.7）
    bd = Builder('HS_SwanBand', white)
    gl = Builder('HS_SwanGlass2', glass)
    for f in range(30):
        z = f * 3.2
        bd.box(0, 0, z, 47.4, 31.4, 1.0)
        bd.box(0, -16.2, z + 0.2, 46, 1.4, 0.9)   # 南向遮阳眉
    gl.box(0, 0, z + 1.0, 46, 30, 2.2)
    bd.build(coll, root); gl.build(coll, root)
    # 角部实墙（白）
    cp = Builder('HS_SwanPier', white)
    for sx in (-23, 23):
        for sy in (-15, 15):
            cp.box(sx, sy, 0, 3.2, 3.2, 96)
    cp.build(coll, root)
    # 顶部设备层 + 屋顶标识板
    tp = Builder('HS_SwanTop', white); tp.box(0, 0, 96, 40, 26, 4.2); tp.build(coll, root)
    sg = Builder('HS_SwanSign', HM.lit('HS_Sign', (0.95, 0.90, 0.80), strength=2.2))
    sg.box(0, -14.6, 96.6, 34, 0.5, 2.4); sg.build(coll, root)
    # 弧形裙房（三段椭圆环）+ 入口雨棚
    pod = Builder('HS_SwanPod2', white)
    C.ring_wall(pod, 46, 30, 34, 22, 0, 12, seg=40)
    pod.build(coll, root)
    pg = Builder('HS_SwanPodG2', glass)
    C.ring_wall(pg, 44, 28, 40, 25, 0.8, 10.5, seg=40)
    pg.build(coll, root)
    cn = Builder('HS_SwanCanopy', white); cn.box(0, -34, 9.4, 40, 16, 0.6); cn.build(coll, root)
    # 门厅柱廊
    cl = Builder('HS_SwanCol', pale)
    for k in range(9):
        cl.cylinder(-18 + k * 4.5, -30, 0, 0.7, 9.4, seg=10)
    cl.build(coll, root)
    # 江畔平台 + 泳池 + 躺椅
    dk = Builder('HS_SwanDeck2', pave); dk.box(0, -46, 0, 120, 40, 1.2); dk.build(coll, root)
    pl = Builder('HS_SwanPool', water); pl.box(0, -50, 1.2, 56, 22, 0.4); pl.build(coll, root)
    pr = Builder('HS_SwanPoolRim', white)
    pr.box(0, -61.6, 1.2, 58, 1.0, 0.9); pr.box(0, -38.4, 1.2, 58, 1.0, 0.9)
    pr.box(-28.6, -50, 1.2, 1.0, 24, 0.9); pr.box(28.6, -50, 1.2, 1.0, 24, 0.9)
    pr.build(coll, root)
    # ---- 黄沙水产市场：6 排档口 + 蓝色篷布 + 泡沫箱
    for r in range(4):
        for k in range(6):
            x = -190 + k * 46; y = -110 - r * 34
            s = Builder('HS_Stall%d%d' % (r, k), tile)
            s.box(x, y, 0, 34, 26, 7.5)
            s.build(coll, root)
            t = Builder('HS_Tarp%d%d' % (r, k), tarp if (r + k) % 3 else tarp2)
            t.box(x, y, 7.5, 35, 27, 0.5)
            t.box(x, y - 14.6, 6.2, 36, 3.2, 1.4)
            t.build(coll, root)
            sg = Builder('HS_ShopG%d%d' % (r, k), glass)
            sg.box(x, y - 13.2, 0, 30, 0.4, 4.6)
            sg.build(coll, root)
            # 挡水墙 / 冰柜
            w = Builder('HS_Ice%d%d' % (r, k), foam)
            for m in range(3):
                w.box(x - 12 + m * 12, y - 18, 0, 8, 4, 1.6)
            w.build(coll, root)
    # 市场道路与雨棚梁
    rd = Builder('HS_Road', pave); rd.box(-130, -186, 0, 320, 18, 0.4); rd.build(coll, root)
    # ---- 黄沙码头：栈桥 + 浮趸 + 渡轮
    q = Builder('HS_Quay', pave); q.box(-150, -250, 0, 340, 26, 1.4); q.build(coll, root)
    br = Builder('HS_Bridge', steel); br.box(-150, -276, 1.2, 30, 22, 0.6); br.build(coll, root)
    fl = Builder('HS_Float', steel); fl.box(-150, -292, 0.2, 26, 8, 1.2); fl.build(coll, root)
    for k in range(4):
        fl.cylinder(-162 + k * 8, -292, -0.6, 0.9, 3.4, seg=10)
    fl.build(coll, root)
    # 渡轮
    fe = Builder('HS_Ferry', white); fe.box(-190, -300, 0.2, 26, 9, 3.4); fe.build(coll, root)
    fc = Builder('HS_FerryCab', pale); fc.box(-190, -300, 3.6, 16, 7, 2.6); fc.build(coll, root)
    fr = Builder('HS_FerryRail', steel); fr.box(-190, -304.6, 6.2, 16, 0.2, 0.4); fr.build(coll, root)

    # ---- 临江住宅 3 栋（28~34 层）
    for i, (x, y, h) in enumerate([(230, -150, 92), (300, -190, 104), (372, -150, 96)]):
        rb = Builder('HS_Res%d' % i, pale); rb.box(x, y, 0, 34, 26, h); rb.build(coll, root)
        rg = Builder('HS_ResG%d' % i, glass)
        for k in range(int(h // 4)):
            rg.box(x, y - 13.4, 2 + k * 4, 30, 0.5, 2.6)
        rg.build(coll, root)
        rc = Builder('HS_ResC%d' % i, white); rc.box(x, y, h, 26, 20, 3.6); rc.build(coll, root)

    # ---- 滨江绿化带 + 灯柱
    gr = Builder('HS_Lawn', green); gr.box(-140, -228, 0, 300, 10, 0.5); gr.build(coll, root)
    lp = Builder('HS_Lamp', HM.lit('HS_L', (1.0, 0.76, 0.46), strength=4.4))
    for k in range(12):
        lp.cylinder(-280 + k * 48, -228, 0.5, 0.13, 4.2, seg=8)
    lp.build(coll, root)
    # 江面驳岸
    bank = Builder('HS_Bank', tile); bank.box(-150, -262, -1.2, 350, 12, 2.4); bank.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_huangsha()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 260), (0, 0, 70), 1200000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(18000, (0.055, 0.075, 0.042))
    K.camera((80, -780, 300), (-20, -60, 40), lens=34)
    K.settings(1600, 900, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + 'huangsha.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
