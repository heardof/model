"""花城广场：中轴水景 + 林荫大道 + 木栈道 + 下沉庭院 + 旗阵
用法：blender -b -P src/build_plaza.py
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'


def build_plaza():
    coll = new_collection('Huacheng_Plaza'); root = add_root('HP_ROOT', coll)
    pave = HM.pbr('HP_Pave', (0.66, 0.64, 0.58), rough=0.72)
    pave2 = HM.pbr('HP_Pave2', (0.58, 0.56, 0.51), rough=0.7)
    grass = HM.pbr('HP_Grass', (0.16, 0.30, 0.12), rough=0.88)
    stone = HM.pbr('HP_Stone', (0.78, 0.76, 0.70), rough=0.55)
    wood = HM.pbr('HP_Wood', (0.46, 0.32, 0.20), rough=0.7)
    water = HM.glass('HP_Water', (0.07, 0.16, 0.21), rough=0.02)
    steel = HM.pbr('HP_Steel', (0.60, 0.61, 0.60), rough=0.35, metal=0.7)
    glass = HM.glass('HP_Glass', (0.10, 0.16, 0.20), rough=0.06)
    trunk = HM.pbr('HP_Trunk', (0.24, 0.19, 0.13), rough=0.9)
    leaf = HM.pbr('HP_Leaf', (0.12, 0.27, 0.09), rough=0.9)
    lampm = HM.lit('HP_Lamp', (1.0, 0.76, 0.46), strength=4.6)
    flower = HM.pbr('HP_Flower', (0.62, 0.20, 0.26), rough=0.7)

    # 广场基面（南北 900 m、东西 380 m）
    b = Builder('HP_Base', pave); b.box(0, 0, 0, 380, 900, 0.4); b.build(coll, root)
    # 中央水轴：三段水池 + 石沿 + 池底
    n = 3
    for k in range(n):
        y = -270 + k * 270
        w = Builder('HP_Pool%d' % k, water); w.box(0, y, 0.45, 130, 150, 0.5); w.build(coll, root)
        r = Builder('HP_Rim%d' % k, stone)
        r.box(0, y - 76, 0.4, 136, 2.4, 1.1); r.box(0, y + 76, 0.4, 136, 2.4, 1.1)
        r.box(-66, y, 0.4, 2.4, 152, 1.1); r.box(66, y, 0.4, 2.4, 152, 1.1)
        r.build(coll, root)
        # 喷泉：中央主喷 + 两侧斜喷
        j = Builder('HP_Jet%d' % k, HM.glass('HP_Jet%d' % k, (0.72, 0.82, 0.86), rough=0.05))
        j.cylinder(0, y, 0.6, 0.5, 9.0, seg=8, taper=0.55)
        for sx in (-1, 1):
            for t in range(3):
                j.cylinder(sx * (10 + t * 7), y, 0.6, 0.3, 5.0 + t * 1.5, seg=6, taper=0.4)
        j.build(coll, root)
    # 木栈道（水池间穿插）
    d = Builder('HP_Deck', wood)
    for k in range(4):
        d.box(0, -405 + k * 270 * 1.0 if False else -405 + k * 270, 0.5, 40, 60, 0.35)
    d.build(coll, root)
    # 两翼林荫带 + 乔木
    gr = Builder('HP_Lawn', grass)
    for sx in (-1, 1):
        gr.box(sx * 130, 0, 0.4, 110, 880, 0.5)
    gr.build(coll, root)
    tr = Builder('HP_Trunk', trunk); lf = Builder('HP_Canopy', leaf)
    random.seed(71)
    for sx in (-1, 1):
        for i in range(22):
            y = -420 + i * 40
            for j in range(3):
                x = sx * (95 + j * 26)
                hh = 11 + random.uniform(0, 4)
                tr.cylinder(x, y + random.uniform(-6, 6), 0.9, 0.42, hh, seg=8)
                C.ellipsoid(lf, x, y, 0.9 + hh, 4.4, 4.4, 3.6, seg=12, rings=6)
    tr.build(coll, root); lf.build(coll, root)
    # 林荫带边缘石沿 + 花坛
    kk = Builder('HP_Kerb', stone)
    for sx in (-1, 1):
        kk.box(sx * 76, 0, 0.85, 2.6, 880, 0.5)
        kk.box(sx * 185, 0, 0.85, 2.6, 880, 0.5)
    kk.build(coll, root)
    fl = Builder('HP_Flower', flower)
    for i in range(14):
        fl.box(-60 + i * 9, -420, 1.0, 7, 6, 1.2)
        fl.box(-60 + i * 9, 420, 1.0, 7, 6, 1.2)
    fl.build(coll, root)
    # 灯柱（中央轴两侧各 12）
    lp = Builder('HP_LampPost', lampm)
    pl = Builder('HP_LampPole', steel)
    for i in range(12):
        y = -430 + i * 78
        for sx in (-1, 1):
            pl.cylinder(sx * 72, y, 0.9, 0.16, 6.4, seg=8)
            lp.box(sx * 72, y, 7.0, 1.4, 1.4, 0.5)
    pl.build(coll, root); lp.build(coll, root)
    # 旗阵（南段 12 根）
    fg = Builder('HP_Flag', HM.pbr('HP_FlagM', (0.62, 0.14, 0.12), rough=0.8))
    fp = Builder('HP_FlagPole', steel)
    for i in range(12):
        x = -66 + i * 12
        fp.cylinder(x, -430, 0.9, 0.13, 12.0, seg=8)
        fg.box(x + 1.6, -430, 10.6, 3.0, 0.2, 1.8)
    fp.build(coll, root); fg.build(coll, root)
    # 下沉庭院（东西各一，阶梯 + 玻璃栏板）
    for sx in (-1, 1):
        cx = sx * 60
        cut = Builder('HP_Court%d' % (sx + 1), pave2)
        for k in range(6):
            cut.box(cx, 120, -0.4 - k * 0.9, 46 - k * 3, 60 - k * 3, 0.9)
        cut.build(coll, root)
        gl = Builder('HP_CourtG%d' % (sx + 1), glass)
        gl.box(cx, 90, 0.6, 46, 0.3, 1.0); gl.box(cx, 150, 0.6, 46, 0.3, 1.0)
        gl.box(cx - 23, 120, 0.6, 0.3, 60, 1.0); gl.box(cx + 23, 120, 0.6, 0.3, 60, 1.0)
        gl.build(coll, root)
    # 长椅
    bn = Builder('HP_Bench', wood)
    for i in range(16):
        bn.box(-40 if i % 2 else 40, -420 + i * 55, 0.9, 6, 1.2, 0.5)
    bn.build(coll, root)
    # 南北端景观石墙
    wl = Builder('HP_Wall', stone)
    wl.box(0, -445, 0.4, 300, 3.0, 2.4); wl.box(0, 445, 0.4, 300, 3.0, 2.4)
    wl.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_plaza()
    root.scale = (0.62, 1.0, 1.0)   # 收窄到真实花城广场宽度（约 235 m）
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -520, 300), (0, 0, 70), 1400000, (1.0, 0.78, 0.56), (180, 120))
    K.area('Fill', (300, -270, 120), (0, 10, 70), 600000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 480, 200), (0, 20, 90), 1600000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(16000, (0.055, 0.075, 0.042))
    K.camera((0, -1150, 420), (0, 120, 40), lens=38)
    K.settings(1800, 1000, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + 'plaza.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
