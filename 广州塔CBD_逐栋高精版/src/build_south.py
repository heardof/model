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


def build_mediaport():
    coll = new_collection('Media_Port'); root = add_root('Media_Port_ROOT', coll)
    m = C.M('GMP', glass=(0.070, 0.095, 0.115), metal=(0.82, 0.84, 0.85),
            stone=(0.50, 0.50, 0.48), spandrel=(0.40, 0.43, 0.46))
    for i, dx in enumerate((-62, 62)):
        def _mk(i=i):
            C.tower(coll, root, 'GMP%d' % i, m,
                tiers=[dict(z0=14, z1=55, w0=30, d0=26, w1=28, d1=24, ch=3),
                       dict(z0=55, z1=92, w0=28, d0=24, w1=26, d1=22, ch=3),
                       dict(z0=92, z1=108, w0=26, d0=22, w1=24, d1=20, ch=2)],
                floor_h=4.0, podium=None, crown=dict(type='fins', h=2.0, z_from=96), plaza=False)
        shifted(_mk, dx, 0)
    # 连接体：门式桁架 + 裙房
    b = Builder('GMP_Podium', C.M('GMPP', stone=(0.52, 0.52, 0.50), glass=(0.08, 0.10, 0.12))['stone'])
    b.box(0, 0, 0, 168, 56, 24)
    b.build(coll, root)
    b = Builder('GMP_Canopy', HM.pbr('GMP_Can', (0.72, 0.74, 0.74), rough=0.4, metal=0.3))
    b.box(0, -30, 24.6, 172, 10, 1.0)
    b.build(coll, root)
    return coll, root


def build_polysky():
    coll = new_collection('Poly_Skyline'); root = add_root('Poly_Skyline_ROOT', coll)
    m = C.M('PS', glass=(0.085, 0.125, 0.135), metal=(0.78, 0.76, 0.70),
            stone=(0.46, 0.44, 0.40), spandrel=(0.44, 0.46, 0.46))
    for i, dx in enumerate((-78, 78)):
        def _mk(i=i):
            C.tower(coll, root, 'PS%d' % i, m,
                tiers=[dict(z0=16, z1=95, w0=38, d0=32, w1=34, d1=29, ch=3),
                       dict(z0=95, z1=135, w0=34, d0=29, w1=31, d1=27, ch=3),
                       dict(z0=135, z1=152, w0=31, d0=27, w1=29, d1=25, ch=2)],
                floor_h=4.1, podium=None, crown=dict(type='spire', h=1.2, spires=(0.0,), sh=6.0), plaza=False)
        shifted(_mk, dx, 0)
    b = Builder('PS_Podium', C.M('PSP', stone=(0.56, 0.54, 0.49), glass=(0.08, 0.11, 0.12))['stone'])
    b.box(0, 8, 0, 200, 66, 26)
    b.build(coll, root)
    return coll, root


def build_dijing():
    coll = new_collection('Dijing'); root = add_root('Dijing_ROOT', coll)
    m = dict(wall=HM.pbr('DJ_W', (0.56, 0.50, 0.41), rough=0.7, bump=0.12, bevel=0.02),
             balc=HM.pbr('DJ_B', (0.70, 0.64, 0.54), rough=0.6, bevel=0.02),
             glass=HM.glass('DJ_G', (0.10, 0.17, 0.20), rough=0.08))
    for i in range(6):
        x = -520 + i * 190
        y = -40 + (i % 2) * 70
        def _mk(i=i):
            slab_bands(coll, root, 'DJ%d' % i, m, 96, 20, 108 + (i % 3) * 8)
        shifted(_mk, x, y)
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
