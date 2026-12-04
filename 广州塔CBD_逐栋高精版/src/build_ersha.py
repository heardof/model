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
                 cam=((300, -520, 120), (0, 0, 30), 45)),
 'gdmoa': dict(coll='GD_Museum', seed=98, size=(1400, 933),
               cam=((260, -460, 100), (0, 0, 24), 48)),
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
    # 竖向玻璃鳍
    f = Builder('XH_Fin', steel)
    for i in range(14):
        f.box(-62 + i * 7, -15.2, 1.2, 0.35, 0.35, 15)
    f.build(coll, root)
    # 白色壳体屋面（半椭球，向江面倾斜）
    sh = Builder('XH_Shell', white)
    C.ellipsoid(sh, -20, 8, 17.5, 58, 30, 20, seg=48, rings=16, zmin=1.0)
    sh.build(coll, root)
    # 壳体檐口
    rr = Builder('XH_Rim', white)
    C.ring_wall(rr, 56, 29, 50, 25, 15.5, 17.2, seg=48)
    rr.build(coll, root)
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
    # 广场与台阶
    p = Builder('GM_Plaza', stone); p.box(0, -60, 0, 220, 60, 0.3); p.build(coll, root)
    st = Builder('GM_Step', stone)
    for k in range(5):
        st.box(0, -44 - k * 2.4, 0, 70 - k * 5, 2.4, 1.4 - k * 0.2)
    st.build(coll, root)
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


main()
