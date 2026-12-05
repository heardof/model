"""广州大剧院：扎哈双砾石曲面壳体（参数化 loft）+ 玻璃基座 + 天窗
用法：blender -b -P src/build_opera.py
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'


def pebble(b, cx, cy, rx, ry, rz, seg=48, rings=18, skew=0.0, tilt=0.0):
    """不对称砾石壳体：环向截面随高度收缩，中心向 skew 方向漂移"""
    for j in range(rings):
        t0 = j / rings; t1 = (j + 1) / rings
        for i in range(seg):
            a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
            def pt(a, t):
                # 竖向剖面：底部宽、顶部收，略带 S 形
                s = math.sin(math.pi * t * 0.92)
                r = (1 - 0.55 * t ** 1.35)
                z = rz * s
                # 椭圆 + 顶部削平
                x = rx * r * math.cos(a)
                y = ry * r * math.sin(a) * (0.72 + 0.28 * math.cos(math.pi * t))
                # 漂移与倾斜
                x += skew * (t ** 1.6) * rx
                z += tilt * rx * (t ** 1.8)
                # 脊线隆起（沿长轴一道脊，两端下探）
                z += 9.0 * math.exp(-((x / (0.30 * rx)) ** 2)) * (t ** 0.65)
                return (cx + x, cy + y, z)
            p0 = pt(a0, t0); p1 = pt(a1, t0); p2 = pt(a1, t1); p3 = pt(a0, t1)
            b.quad(p0, p1, p2, p3)


def build_opera():
    coll = new_collection('GZ_Opera'); root = add_root('OP_ROOT', coll)
    white = HM.pbr('OP_White', (0.90, 0.89, 0.85), rough=0.32)
    glass = HM.glass('OP_Glass', (0.07, 0.10, 0.11), rough=0.05)
    stone = HM.pbr('OP_Stone', (0.58, 0.55, 0.49), rough=0.6)
    deck = HM.pbr('OP_Deck', (0.66, 0.64, 0.58), rough=0.7)
    dark = HM.pbr('OP_Dark', (0.08, 0.09, 0.10), rough=0.5)
    green = HM.pbr('OP_Green', (0.16, 0.30, 0.12), rough=0.85)
    lamp = HM.lit('OP_Lamp', (1.0, 0.76, 0.46), strength=4.0)

    # 大剧场砾石（62×44×28）
    sh = Builder('OP_Big_Shell', white)
    pebble(sh, -10, 6, 62, 42, 30, seg=52, rings=20, skew=0.18, tilt=0.10)
    sh.build(coll, root)
    # 多功能剧场（34×26×18）
    sm = Builder('OP_Small_Shell', white)
    pebble(sm, 78, -8, 34, 25, 20, seg=44, rings=16, skew=-0.12, tilt=0.06)
    sm.build(coll, root)
    # 玻璃基座（两枚各一圈，随形收进 1.2 m）
    for nm, cx, cy, rx, ry in (('Big', -10, 6, 60.8, 42.8), ('Small', 78, -8, 32.8, 24.8)):
        g = Builder('OP_%s_Base' % nm, glass)
        seg = 52
        for i in range(seg):
            a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
            x0, y0 = cx + rx * math.cos(a0), cy + ry * math.sin(a0)
            x1, y1 = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
            g.quad((x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, 5.4), (x0, y0, 5.4))
        g.build(coll, root)
    # 壳顶天窗带（沿长轴一条）
    sk = Builder('OP_Sky', glass)
    for nm, cx, cy, rx, rz in (('B', -10, 6, 62, 28), ('S', 78, -8, 34, 18)):
        for i in range(10):
            t0 = 0.42 + (i / 10) * 0.34; t1 = 0.42 + ((i + 1) / 10) * 0.34
            z0 = rz * math.sin(math.pi * t0 * 0.92); z1 = rz * math.sin(math.pi * t1 * 0.92)
            r0 = 1 - 0.55 * t0 ** 1.35; r1 = 1 - 0.55 * t1 ** 1.35
            y = 0.16 * rx
            sk.quad((cx - rx * r0 * 0.35, cy + y, z0), (cx + rx * r0 * 0.35, cy + y, z0),
                    (cx + rx * r1 * 0.35, cy + y, z1), (cx - rx * r1 * 0.35, cy + y, z1))
    sk.build(coll, root)
    # 前广场 + 大台阶 + 水池
    pl = Builder('OP_Plaza', deck); pl.box(20, -10, 0, 220, 170, 0.4); pl.build(coll, root)
    st = Builder('OP_Step', stone)
    for k in range(6):
        st.box(30, -86 - k * 2.6, 0, 130 - k * 6, 2.6, 0.9 - k * 0.12)
    st.build(coll, root)
    wt = Builder('OP_Pool', HM.glass('OP_Water', (0.08, 0.18, 0.22), rough=0.03))
    wt.box(30, -112, 0.4, 120, 26, 0.3); wt.build(coll, root)
    # 草坡与树
    gr = Builder('OP_Lawn', green); gr.box(-95, -60, 0.4, 90, 90, 0.35); gr.build(coll, root)
    # 落客雨棚
    cn = Builder('OP_Canopy', white); cn.box(20, -78, 6.2, 60, 12, 0.4); cn.build(coll, root)
    cs = Builder('OP_CanopySteel', HM.pbr('OP_Steel', (0.6, 0.61, 0.6), rough=0.3, metal=0.8))
    for k in range(5):
        cs.cylinder(0 + k * 10, -78, 0, 0.16, 6.2, seg=8)
    cs.build(coll, root)
    # 灯柱
    lp = Builder('OP_LampPost', lamp); pole = Builder('OP_Pole', cs_mat := HM.pbr('OP_PoleM', (0.5, 0.5, 0.5), rough=0.4, metal=0.6))
    for i in range(10):
        pole.cylinder(-70 + i * 22, -100, 0.4, 0.12, 4.6, seg=8)
        lp.box(-70 + i * 22, -100, 5.0, 0.9, 0.9, 0.4)
    pole.build(coll, root); lp.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_opera()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -330, 190), (0, 0, 60), 1200000, (1.0, 0.78, 0.56), (160, 110))
    K.area('Fill', (320, -180, 110), (0, 10, 70), 600000, (0.45, 0.60, 0.95), (150, 120))
    K.area('Rim', (90, 300, 150), (0, 20, 90), 1500000, (1.0, 0.55, 0.35), (120, 90))
    K.ground(14000, (0.055, 0.075, 0.042))
    K.camera((20, -520, 120), (20, -10, 18), lens=44)
    K.settings(1600, 1000, samples=88, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + 'opera.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
