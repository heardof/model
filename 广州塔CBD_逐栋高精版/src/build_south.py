"""广州塔南岸（海珠侧）逐栋建模：媒体港双塔 / 保利天幕双塔 / 珠江帝景苑住宅群 / 广州塔南广场 / 琶醍仓库群。
用法：blender -b -P src/build_south.py -- <key>
     CBD_PANO=1 输出无广场、无街区的 pano_<key>.blend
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
 'mediaport': dict(coll='Media_Port', seed=71, size=(1000, 1400),
                   cam=((300, -620, 150), (0, 0, 105), 55)),
 'polysky': dict(coll='Poly_Skyline', seed=72, size=(1000, 1400),
                 cam=((330, -680, 175), (0, 0, 128), 55)),
 'dijing': dict(coll='Zhujiang_Dijing', seed=73, size=(1400, 933),
                cam=((420, -820, 130), (0, 0, 95), 55)),
 'towerplaza': dict(coll='Tower_Plaza', seed=74, size=(1400, 933),
                    cam=((300, -560, 90), (0, 0, 30), 48)),
 'partypier': dict(coll='Party_Pier', seed=75, size=(1400, 933),
                   cam=((330, -620, 90), (0, 0, 26), 45)),
}



def shifted(build_fn, dx, dy):
    before = set(bpy.data.objects)
    build_fn()
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.location.x += dx
        o.location.y += dy

def slab_bands(coll, root, name, m, w, d, h, fh=3.15, band=1.1, z0=0.0):
    """住宅板楼：主体 + 每层阳台横带 + 顶部女儿墙。"""
    b = Builder(name, m['wall'])
    b.box(0, 0, z0, w, d, h)
    b.build(coll, root)
    bb = Builder(name + '_B', m['balc'])
    n = int(h / fh)
    for i in range(1, n):
        z = z0 + i * fh
        bb.box(0, -d / 2 - 0.55, z, w - 1.0, 1.5, band)
        bb.box(0, d / 2 + 0.55, z, w - 1.0, 1.5, band)
    bb.build(coll, root)
    g = Builder(name + '_G', m['glass'])
    for i in range(1, n):
        g.box(0, -d / 2 - 0.02, z0 + i * fh + 1.35, w - 4.0, 0.08, 1.3)
        g.box(0, d / 2 + 0.02, z0 + i * fh + 1.35, w - 4.0, 0.08, 1.3)
    g.build(coll, root)
    r = Builder(name + '_R', m['wall'])
    r.box(0, 0, z0 + h + 0.6, w, d, 1.2)
    r.box(w / 5, 0, z0 + h + 3.2, w / 4, d / 3, 5.0)
    r.build(coll, root)


def ell(w, d, n=28):
    return [(w / 2 * math.cos(2 * math.pi * i / n), d / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]


def glass_rib_block(coll, root, name, cx, cy, w, d, h, rib_mat, glass_mat, corner=1):
    """白肋幕墙 + 一角整块绿玻璃体（媒体港的典型立面）。"""
    base = Builder(name + '_Base', rib_mat)
    base.box(cx, cy, 0, w, d, h)
    base.build(coll, root)
    gb = Builder(name + '_Glass', glass_mat)
    gw = min(w, d) * 0.52
    gx = cx + corner * (w / 2 - gw / 2 + 0.4)
    gy = cy - d / 2 - 0.3
    gb.box(gx, gy, 0.6, gw, 2.2, h - 1.2)
    gb.build(coll, root)
    # 竖肋
    rb = Builder(name + '_Rib', rib_mat)
    for i in range(int(w / 2.6)):
        rb.box(cx - w / 2 + 1.3 + i * 2.6, cy - d / 2 - 0.35, 0, 0.55, 1.1, h)
    for i in range(int(d / 2.6)):
        rb.box(cx - w / 2 - 0.35, cy - d / 2 + 1.3 + i * 2.6, 0, 1.1, 0.55, h)
    rb.build(coll, root)
    # 顶部檐口与设备
    cp = Builder(name + '_Cap', rib_mat)
    cp.box(cx, cy, h, w + 1.2, d + 1.2, 1.6)
    cp.build(coll, root)


def build_mediaport():
    coll = new_collection('Media_Port'); root = add_root('Media_Port_ROOT', coll)
    rib = HM.pbr('GMP_Rib', (0.80, 0.81, 0.79), rough=0.45, bump=0.10)
    gl = HM.glass('GMP_Glass', (0.18, 0.34, 0.24), rough=0.04)
    stone = HM.pbr('GMP_Stone', (0.60, 0.60, 0.57), rough=0.5)
    # 东西两栋（约 60 m，横向板式，中间低连接体）
    glass_rib_block(coll, root, 'GMP_E', -58, 0, 78, 40, 58, rib, gl, corner=-1)
    glass_rib_block(coll, root, 'GMP_W', 58, 0, 78, 40, 58, rib, gl, corner=1)
    b = Builder('GMP_Link', stone); b.box(0, 6, 0, 44, 30, 34); b.build(coll, root)
    b = Builder('GMP_Canopy', rib); b.box(0, -24, 7, 214, 10, 1.0); b.build(coll, root)
    b = Builder('GMP_Plaza', stone); b.box(0, -30, 0, 230, 26, 1.0); b.build(coll, root)
    return coll, root


def build_polysky():
    coll = new_collection('Poly_Skyline'); root = add_root('Poly_Skyline_ROOT', coll)
    glass = HM.glass('PS_Glass', (0.10, 0.20, 0.24), rough=0.05)
    band = HM.pbr('PS_Band', (0.72, 0.75, 0.74), rough=0.35, metal=0.35)
    stone = HM.pbr('PS_Stone', (0.60, 0.60, 0.56), rough=0.5)
    for i, (dx, H) in enumerate(((-95, 311), (95, 246))):
        def _mk(i=i, H=H):
            W, D, W1, D1 = 46, 60, 33, 43
            z1 = H - 36
            gb = Builder('PS%d_G' % i, glass)
            gb.tapered(ell(W, D), ell(W1, D1), 0, z1, cap=False)
            gb.build(coll, root)
            bb = Builder('PS%d_B' % i, band)
            n = int(z1 / 4.2)
            for k in range(n + 1):
                t = k / n
                bb.profile_band(ell(W + (W1 - W) * t, D + (D1 - D) * t), z1 * t, thick=0.30, height=0.50)
            bb.build(coll, root)
            cb = Builder('PS%d_Crown' % i, band)
            cb.tapered(ell(W1, D1), ell(W1 * 0.90, D1 * 0.90), z1, H, cap=True)
            cb.build(coll, root)
            ey = Builder('PS%d_Eye' % i, glass)
            ey.box(0, -D1 * 0.44, z1 + 8, W1 * 0.46, 0.4, 20)
            ey.box(0, D1 * 0.44, z1 + 8, W1 * 0.46, 0.4, 20)
            ey.build(coll, root)
            bs = Builder('PS%d_Base' % i, stone)
            bs.box(0, 0, 0, W + 14, D + 14, 8)
            bs.build(coll, root)
        shifted(_mk, dx, 0)
    b = Builder('PS_Podium', stone); b.box(0, 20, 0, 250, 70, 16); b.build(coll, root)
    b = Builder('PS_Canopy', band); b.box(0, -16, 16, 258, 8, 1.0); b.build(coll, root)
    return coll, root


def build_dijing():
    coll = new_collection('Dijing'); root = add_root('Dijing_ROOT', coll)
    wall = HM.pbr('DJ_W', (0.62, 0.56, 0.46), rough=0.65, bump=0.12)
    white = HM.pbr('DJ_P', (0.82, 0.79, 0.71), rough=0.5)
    glass = HM.glass('DJ_G', (0.09, 0.22, 0.20), rough=0.06)
    roofm = HM.pbr('DJ_R', (0.45, 0.40, 0.33), rough=0.6)
    # 6 栋：三排两列，art-deco 塔身 + 阶梯冠 + 小穹顶
    pos = [(-150, 40), (0, 40), (150, 40), (-150, -70), (0, -70), (150, -70)]
    for i, (x, y) in enumerate(pos):
        h = 104 + (i % 2) * 12
        b = Builder('DJ%d_W' % i, wall); b.box(x, y, 0, 30, 26, h); b.build(coll, root)
        p = Builder('DJ%d_P' % i, white)
        for k in range(-3, 4):
            p.box(x + k * 4.6, y - 13.4, 0, 1.5, 1.6, h)
            p.box(x + k * 4.6, y + 13.4, 0, 1.5, 1.6, h)
        p.box(x - 15.4, y, 0, 1.6, 26, h)
        p.box(x + 15.4, y, 0, 1.6, 26, h)
        p.build(coll, root)
        g = Builder('DJ%d_G' % i, glass)
        for k in range(3):
            g.box(x - 10 + k * 10, y - 12.2, 1, 6.4, 0.5, h - 8)
        g.build(coll, root)
        # 阶梯冠
        cr = Builder('DJ%d_C' % i, white)
        cr.box(x, y, h, 26, 22, 5)
        cr.box(x, y, h + 5, 20, 17, 4)
        cr.box(x, y, h + 9, 13, 11, 3)
        cr.build(coll, root)
        # 小穹顶
        dm = Builder('DJ%d_D' % i, roofm)
        dm.cylinder(x, y, h + 12, 3.6, 4.2, seg=16, taper=0.55)
        dm.cylinder(x, y, h + 16.2, 2.0, 2.0, seg=12, taper=0.2)
        dm.cylinder(x, y, h + 18.2, 0.35, 3.2, seg=8, taper=1.0)
        dm.build(coll, root)
    # 入口拱廊 + 中央穹顶
    arc = Builder('DJ_Arcade', wall)
    arc.box(0, -150, 0, 210, 30, 26)
    arc.build(coll, root)
    aw = Builder('DJ_ArcadeW', white)
    ar = Builder('DJ_ArcadeDark', glass)
    for k in range(8):
        ar.box(-84 + k * 24, -166, 4, 14, 0.6, 18)
    ar.build(coll, root)
    for k in range(9):
        aw.box(-96 + k * 24, -166, 0, 3.0, 3.0, 26)
    aw.box(0, -166, 24, 210, 6, 2)
    aw.build(coll, root)
    dome = Builder('DJ_Dome', roofm)
    for k, (r, zz) in enumerate(((20, 26), (19.4, 30), (17.4, 34.5), (14.2, 38.5), (9.6, 42), (4.6, 44.6))):
        dome.cylinder(0, -150, zz, r, 4.6 if k < 3 else 3.2, seg=24, taper=0.88)
    dome.cylinder(0, -150, 45, 1.2, 4.0, seg=8, taper=1.0)
    dome.build(coll, root)
    # 前广场水池与台阶
    w = Builder('DJ_Water', HM.pbr('DJ_Wt', (0.10, 0.18, 0.20), rough=0.08))
    w.cylinder(0, -260, 0.06, 46, 0.2, seg=36, taper=1.0)
    w.build(coll, root)
    st = Builder('DJ_Step', white); st.box(0, -215, 0, 120, 14, 1.6); st.build(coll, root)
    return coll, root


def build_towerplaza():
    coll = new_collection('Tower_Plaza'); root = add_root('TP_ROOT', coll)
    stone = HM.pbr('TP_Stone', (0.62, 0.58, 0.50), rough=0.55, bump=0.1)
    glass = HM.glass('TP_G', (0.10, 0.14, 0.16), rough=0.06)
    white = HM.pbr('TP_W', (0.86, 0.86, 0.83), rough=0.35)
    # 三层退台商业体
    for i, (w, d, z0, z1) in enumerate(((190, 120, 0, 9), (164, 100, 9, 16), (132, 82, 16, 24))):
        b = Builder('TP_B%d' % i, stone); b.box(0, -10, z0, w, d, z1 - z0); b.build(coll, root)
        b = Builder('TP_G%d' % i, glass); b.box(0, -10 - d / 2 - 0.1, z0 + 0.8, w - 8, 0.12, z1 - z0 - 2.4); b.build(coll, root)
        b = Builder('TP_C%d' % i, white); b.box(0, -10, z1, w - 2, d - 2, 0.6); b.build(coll, root)
    # 天窗 + 屋顶设备
    b = Builder('TP_Sky', HM.glass('TP_SkyG', (0.20, 0.28, 0.30), rough=0.05))
    b.box(0, -30, 24.8, 70, 40, 1.2); b.build(coll, root)
    for i in range(6):
        b = Builder('TP_EQ%d' % i, HM.pbr('TP_EQ', (0.55, 0.55, 0.53), rough=0.6))
        b.box(-50 + i * 20, -20, 26.5, 8, 6, 3.0); b.build(coll, root)
    # 面向广州塔的入口台阶
    b = Builder('TP_Step', stone); b.box(0, 52, 0.9, 60, 10, 1.8); b.build(coll, root)
    return coll, root


def build_partypier():
    coll = new_collection('Party_Pier'); root = add_root('PP_ROOT', coll)
    brick = HM.pbr('PP_B', (0.42, 0.20, 0.14), rough=0.8, bump=0.25, bump_scale=10)
    metal = HM.pbr('PP_M', (0.50, 0.51, 0.50), rough=0.5, metal=0.4)
    for i in range(7):
        w = 44 + (i % 3) * 10; d = 26 + (i % 2) * 8; h = 12 + (i % 4) * 3
        b = Builder('PP_S%d' % i, brick)
        b.box(-360 + i * 110, (i % 2) * 34, h / 2, w, d, h, rot=(i % 2) * 0.06)
        b.build(coll, root)
        b = Builder('PP_R%d' % i, metal)
        b.box(-360 + i * 110, (i % 2) * 34, h + 0.8, w + 2, d + 2, 1.4, rot=(i % 2) * 0.06)
        b.build(coll, root)
    return coll, root


BUILDERS = dict(mediaport=build_mediaport, polysky=build_polysky, dijing=build_dijing,
                towerplaza=build_towerplaza, partypier=build_partypier)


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
