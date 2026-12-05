"""猎德大桥：双贝壳形主塔 + 扇形斜拉索 + 钢箱梁桥面
用法：blender -b -P src/build_bridge.py
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'


def build_bridge():
    coll = new_collection('Liede_Bridge'); root = add_root('LB_ROOT', coll)
    white = HM.pbr('LB_White', (0.92, 0.91, 0.87), rough=0.35)
    steel = HM.pbr('LB_Steel', (0.62, 0.64, 0.64), rough=0.3, metal=0.8)
    deck = HM.pbr('LB_Deck', (0.48, 0.48, 0.46), rough=0.7)
    pave = HM.pbr('LB_Pave', (0.58, 0.57, 0.53), rough=0.8)
    cable = HM.pbr('LB_Cable', (0.80, 0.80, 0.78), rough=0.4, metal=0.5)
    water = HM.pbr('LB_Water', (0.06, 0.14, 0.18), rough=0.1)

    L = 1200.0     # 桥全长（y）
    W = 32.0       # 桥面宽
    # 江面与两岸
    if not PANO:
        wb = Builder('LB_River', HM.pbr('LB_Water2', (0.035, 0.09, 0.12), rough=0.36, metal=0.0))
        wb.box(0, 0, -0.2, 760, 1500, 0.2)
        wb.build(coll, root)
    # 桥面：主梁 + 人行道 + 栏杆 + 中央分隔
    dk = Builder('LB_Deck', deck)
    dk.box(0, 0, 12.0, W, L, 1.8)
    dk.build(coll, root)
    pv = Builder('LB_Pave', pave)
    pv.box(0, 0, 13.8, W - 6, L, 0.3)
    pv.box(-13.4, 0, 13.8, 5.0, L, 0.35)
    pv.box(13.4, 0, 13.8, 5.0, L, 0.35)
    pv.build(coll, root)
    rl = Builder('LB_Rail', steel)
    for y in range(-600, 601, 20):
        rl.box(-15.6, y, 14.1, 0.16, 0.16, 1.2)
        rl.box(15.6, y, 14.1, 0.16, 0.16, 1.2)
    for x in (-15.6, 15.6):
        rl.box(x, 0, 15.2, 0.2, L, 0.2)
    rl.build(coll, root)
    # 桥面边梁与照明灯柱
    eg = Builder('LB_Edge', steel)
    for sx in (-15.8, 15.8):
        eg.box(sx, 0, 11.6, 0.7, L, 2.2)
    eg.build(coll, root)
    lm = Builder('LB_LampPost', steel)
    lp = Builder('LB_LampHead', HM.lit('LB_LHead', (1.0, 0.82, 0.55), strength=1.1))
    for y in range(-500, 581, 40):
        for sx in (-15.0, 15.0):
            lm.cylinder(sx, y, 14.1, 0.14, 5.4, seg=8)
            lp.box(sx, y, 19.4, 0.5, 0.26, 0.12)
    lm.build(coll, root); lp.build(coll, root)
    # 中央分隔带与车道线
    md = Builder('LB_Median', pave)
    md.box(0, 0, 14.1, 1.6, L, 0.25)
    md.build(coll, root)
    ln = Builder('LB_Lane', HM.pbr('LB_White', (0.90, 0.90, 0.86), rough=0.6))
    for y in range(-590, 591, 18):
        ln.box(-9.0, y, 14.14, 0.18, 8.0, 0.02)
        ln.box(9.0, y, 14.14, 0.18, 8.0, 0.02)
    ln.build(coll, root)
    # 桥墩（4 组，水中 2 组）
    pr = Builder('LB_Pier', white)
    for y in (-330, -110, 110, 330):
        pr.box(0, y, 0, 44, 16, 12.6)
        pr.tapered([(-22, -8), (22, -8), (22, 8), (-22, 8)],
                   [(-18, -6.4), (18, -6.4), (18, 6.4), (-18, 6.4)], 0.0, 12.6, cap=False)
    pr.build(coll, root)
    # 双贝壳主塔（分段 loft，向内倾 + 上端收尖）
    for sgn in (-1, 1):
        y0 = sgn * 110
        m = Builder('LB_Mast%d' % (sgn + 1), white)
        seg = 18
        Hm = 128.0
        for i in range(seg):
            t0 = i / seg; t1 = (i + 1) / seg
            h0 = Hm * t0; h1 = Hm * t1
            w0 = 16 * (1 - 0.72 * t0) ; w1 = 16 * (1 - 0.72 * t1)
            d0 = 9 * (1 - 0.55 * t0); d1 = 9 * (1 - 0.55 * t1)
            off0 = -sgn * 10 * t0 * t0      # 向内弯
            off1 = -sgn * 10 * t1 * t1
            m.tapered([(off0 - w0, y0 - d0), (off0 + w0, y0 - d0), (off0 + w0, y0 + d0), (off0 - w0, y0 + d0)],
                      [(off1 - w1, y0 - d1), (off1 + w1, y0 - d1), (off1 + w1, y0 + d1), (off1 - w1, y0 + d1)],
                      12.0 + h0, 12.0 + h1, cap=False)
        m.build(coll, root)
    # 斜拉索（两端各 9 对扇面）
    cb = Builder('LB_Cable', cable)
    for sgn in (-1, 1):
        y0 = sgn * 110
        for k in range(9):
            zt = 12.0 + 34 + k * 12.0
            yd = sgn * (150 + k * 46)
            if abs(yd) > 560: continue
            for sx in (-1, 1):
                cb.beam((sx * 13.0, yd, 14.0), (sx * 2.0, y0 - sgn * (6 - k * 0.4), zt), 0.22, 0.22)
    cb.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_bridge()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -520, 300), (0, 0, 70), 1400000, (1.0, 0.78, 0.56), (180, 120))
    K.area('Fill', (300, -270, 100), (0, 10, 70), 600000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 480, 200), (0, 20, 90), 1600000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(16000, (0.055, 0.075, 0.042))
    K.camera((430, -620, 180), (0, 20, 58), lens=44)
    K.settings(1400, 1200, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + 'liede.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
