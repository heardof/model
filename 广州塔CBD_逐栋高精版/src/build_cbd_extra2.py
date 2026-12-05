"""第三批：对岸剩余 13 栋（14~22 / 26 / 29~31），逐栋独立建模 + 独立配色。
用法：blender -b -P src/build_cbd_extra2.py -- <key>
     CBD_PANO=1 输出无广场、无街区的 pano_<key>.blend
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
import detail_pass as DP
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'

SPECS = {
 'kwg': dict(
    coll='KWG_Intl', seed=51, height=200,
    colors=dict(glass=(0.085, 0.125, 0.120), metal=(0.72, 0.74, 0.72),
                stone=(0.44, 0.44, 0.40), spandrel=(0.44, 0.46, 0.44)),
    tiers=[dict(z0=16, z1=120, w0=42, d0=40, w1=36, d1=34, ch=4),
           dict(z0=120, z1=175, w0=36, d0=34, w1=32, d1=30, ch=3),
           dict(z0=175, z1=200, w0=32, d0=30, w1=29, d1=27, ch=3)],
    podium=dict(w=64, d=56, h=18), crown=dict(type='parapet', h=4.0),
    cam=((230, -480, 112), (0, 0, 108), 55), size=(1000, 1400), city=(0, 3000, 95)),
 'cki': dict(
    coll='CKI_Fin', seed=52, height=200,
    colors=dict(glass=(0.105, 0.115, 0.105), metal=(0.80, 0.70, 0.50),
                stone=(0.56, 0.50, 0.42), spandrel=(0.52, 0.47, 0.39)),
    tiers=[dict(z0=16, z1=130, w0=40, d0=38, w1=36, d1=34, ch=9),
           dict(z0=130, z1=185, w0=36, d0=34, w1=33, d1=31, ch=8),
           dict(z0=185, z1=200, w0=33, d0=31, w1=30, d1=28, ch=6)],
    podium=dict(w=62, d=54, h=17), crown=dict(type='fins', h=2.5, z_from=186),
    cam=((240, -500, 116), (0, 0, 110), 55), size=(1000, 1400), city=(0, 3000, 96)),
 'ritz': dict(
    coll='Ritz_Carlton', seed=53, height=180, resi=True,
    colors=dict(glass=(0.115, 0.095, 0.070), metal=(0.72, 0.62, 0.46),
                stone=(0.60, 0.51, 0.39), spandrel=(0.55, 0.47, 0.36)),
    tiers=[dict(z0=12, z1=110, w0=40, d0=26, w1=38, d1=24, ch=3),
           dict(z0=110, z1=165, w0=38, d0=24, w1=36, d1=23, ch=3),
           dict(z0=165, z1=180, w0=36, d0=23, w1=34, d1=22, ch=2)],
    podium=dict(w=70, d=40, h=14), crown=dict(type='parapet', h=3.0),
    cam=((210, -430, 100), (0, 0, 96), 55), size=(1000, 1400), city=(0, 2900, 88)),
 'westin': dict(
    coll='Westin', seed=54, height=175, resi=True,
    colors=dict(glass=(0.090, 0.115, 0.115), metal=(0.74, 0.74, 0.70),
                stone=(0.66, 0.62, 0.52), spandrel=(0.60, 0.57, 0.48)),
    tiers=[dict(z0=12, z1=120, w0=38, d0=26, w1=36, d1=25, ch=3),
           dict(z0=120, z1=160, w0=36, d0=25, w1=34, d1=24, ch=3),
           dict(z0=160, z1=175, w0=34, d0=24, w1=32, d1=22, ch=2)],
    podium=dict(w=68, d=42, h=13), crown=dict(type='flat', h=1.0),
    cam=((210, -420, 98), (0, 0, 94), 55), size=(1000, 1400), city=(0, 2900, 86)),
 'wht': dict(
    coll='W_Hotel', seed=55, height=170, resi=True,
    colors=dict(glass=(0.070, 0.075, 0.095), metal=(0.60, 0.60, 0.66),
                stone=(0.26, 0.26, 0.30), spandrel=(0.24, 0.25, 0.30)),
    tiers=[dict(z0=12, z1=120, w0=38, d0=34, w1=35, d1=31, ch=5),
           dict(z0=120, z1=158, w0=35, d0=31, w1=32, d1=29, ch=4),
           dict(z0=158, z1=170, w0=32, d0=29, w1=30, d1=27, ch=3)],
    podium=dict(w=66, d=58, h=14), crown=dict(type='fins', h=2.0, z_from=160),
    cam=((220, -440, 96), (0, 0, 92), 55), size=(1000, 1400), city=(0, 2900, 86)),
 'ksc': dict(
    coll='KSC_Plaza', seed=56, height=168,
    colors=dict(glass=(0.080, 0.115, 0.135), metal=(0.70, 0.72, 0.73),
                stone=(0.44, 0.45, 0.43), spandrel=(0.40, 0.43, 0.47)),
    tiers=[dict(z0=14, z1=110, w0=40, d0=34, w1=36, d1=31, ch=4),
           dict(z0=110, z1=155, w0=36, d0=31, w1=33, d1=28, ch=3),
           dict(z0=155, z1=168, w0=33, d0=28, w1=31, d1=26, ch=2)],
    podium=dict(w=62, d=52, h=15), crown=dict(type='flat', h=1.0),
    cam=((200, -420, 95), (0, 0, 90), 55), size=(1000, 1400), city=(0, 2900, 84)),
 'pli': dict(
    coll='Poly_Intl', seed=57, height=160,
    colors=dict(glass=(0.090, 0.115, 0.125), metal=(0.86, 0.87, 0.86),
                stone=(0.62, 0.62, 0.60), spandrel=(0.58, 0.60, 0.60)),
    tiers=[dict(z0=14, z1=100, w0=42, d0=36, w1=38, d1=32, ch=4),
           dict(z0=100, z1=145, w0=38, d0=32, w1=35, d1=30, ch=3),
           dict(z0=145, z1=160, w0=35, d0=30, w1=33, d1=28, ch=2)],
    podium=dict(w=64, d=54, h=15), crown=dict(type='parapet', h=4.0),
    cam=((195, -400, 92), (0, 0, 87), 55), size=(1000, 1400), city=(0, 2900, 82)),
 'met': dict(
    coll='Metro_Plaza', seed=58, height=182,
    colors=dict(glass=(0.100, 0.108, 0.115), metal=(0.74, 0.70, 0.62),
                stone=(0.58, 0.55, 0.47), spandrel=(0.52, 0.50, 0.44)),
    tiers=[dict(z0=16, z1=120, w0=46, d0=34, w1=41, d1=31, ch=4),
           dict(z0=120, z1=165, w0=41, d0=31, w1=37, d1=28, ch=3),
           dict(z0=165, z1=182, w0=37, d0=28, w1=34, d1=26, ch=3)],
    podium=dict(w=72, d=52, h=16), crown=dict(type='fins', h=2.5, z_from=168),
    cam=((215, -450, 104), (0, 0, 98), 55), size=(1000, 1400), city=(0, 2900, 90)),
 'sin': dict(
    coll='Sinopec', seed=59, height=180,
    colors=dict(glass=(0.070, 0.095, 0.115), metal=(0.66, 0.68, 0.70),
                stone=(0.42, 0.42, 0.41), spandrel=(0.38, 0.41, 0.45)),
    tiers=[dict(z0=14, z1=115, w0=44, d0=36, w1=39, d1=32, ch=4),
           dict(z0=115, z1=162, w0=39, d0=32, w1=35, d1=29, ch=3),
           dict(z0=162, z1=180, w0=35, d0=29, w1=32, d1=27, ch=3)],
    podium=dict(w=66, d=54, h=16), crown=dict(type='parapet', h=3.0),
    cam=((215, -450, 104), (0, 0, 98), 55), size=(1000, 1400), city=(0, 2900, 90)),
 'tkw': dict(
    coll='TKW_West', seed=60, height=180, resi=True,
    colors=dict(glass=(0.095, 0.110, 0.105), metal=(0.70, 0.66, 0.56),
                stone=(0.62, 0.56, 0.46), spandrel=(0.56, 0.51, 0.42)),
    tiers=[dict(z0=12, z1=118, w0=38, d0=27, w1=36, d1=26, ch=3),
           dict(z0=118, z1=162, w0=36, d0=26, w1=34, d1=24, ch=3),
           dict(z0=162, z1=180, w0=34, d0=24, w1=32, d1=23, ch=2)],
    podium=dict(w=66, d=44, h=13), crown=dict(type='flat', h=1.2),
    cam=((205, -420, 100), (0, 0, 96), 55), size=(1000, 1400), city=(0, 2900, 88)),
 'gts': dict(
    coll='GTD_Spring', seed=61, height=160,
    colors=dict(glass=(0.100, 0.108, 0.098), metal=(0.76, 0.70, 0.55),
                stone=(0.64, 0.58, 0.47), spandrel=(0.58, 0.53, 0.43)),
    tiers=[dict(z0=18, z1=105, w0=44, d0=38, w1=40, d1=34, ch=4),
           dict(z0=105, z1=145, w0=40, d0=34, w1=37, d1=31, ch=3),
           dict(z0=145, z1=160, w0=37, d0=31, w1=35, d1=29, ch=2)],
    podium=dict(w=70, d=58, h=18), crown=dict(type='parapet', h=4.0),
    cam=((195, -400, 92), (0, 0, 87), 55), size=(1000, 1400), city=(0, 2900, 82)),
 'zji': dict(
    coll='ZJI_Tower', seed=62, height=150,
    colors=dict(glass=(0.080, 0.105, 0.120), metal=(0.68, 0.69, 0.68),
                stone=(0.44, 0.44, 0.42), spandrel=(0.40, 0.42, 0.45)),
    tiers=[dict(z0=12, z1=95, w0=38, d0=32, w1=34, d1=29, ch=4),
           dict(z0=95, z1=135, w0=34, d0=29, w1=31, d1=27, ch=3),
           dict(z0=135, z1=150, w0=31, d0=27, w1=29, d1=25, ch=2)],
    podium=dict(w=58, d=48, h=13), crown=dict(type='fins', h=2.0, z_from=138),
    cam=((185, -380, 88), (0, 0, 84), 55), size=(1000, 1400), city=(0, 2800, 78)),
 'yth': dict(
    coll='Youth_Palace', seed=63, height=46, youth=True,
    cam=((150, -300, 62), (0, 0, 30), 55), size=(1400, 933), city=(0, 2600, 60)),
}


def build_youth(coll, root, name, seed):
    rnd = random.Random(seed)
    glass = HM.pbr(name + '_G', (0.10, 0.16, 0.22), rough=0.12, metal=0.5)
    white = HM.pbr(name + '_W', (0.78, 0.78, 0.76), rough=0.55, bump=0.10)
    fins = [HM.pbr(name + '_F%d' % i, c, rough=0.5) for i, c in
            enumerate([(0.62, 0.10, 0.10), (0.85, 0.45, 0.08), (0.10, 0.28, 0.52),
                       (0.16, 0.42, 0.22), (0.72, 0.66, 0.20)])]
    # 三段叠块
    blocks = [(0, 0, 66, 44, 0, 18), (4, 0, 56, 38, 18, 32), (-2, 0, 46, 32, 32, 46)]
    for bi, (cx, cy, w, d, z0, z1) in enumerate(blocks):
        b = Builder('%s_B%d' % (name, bi), white)
        b.box(cx, cy, (z0 + z1) / 2, w, d, z1 - z0)
        b.build(coll, root)
        b = Builder('%s_GB%d' % (name, bi), glass)
        b.box(cx, cy, (z0 + z1) / 2, w - 2.2, d + 0.06, z1 - z0 - 1.6)
        b.build(coll, root)
    # 彩色竖向遮阳片：贴在顶层体量四边、向外挑出
    zb0, zb1 = 33.0, 46.0
    zm = (zb0 + zb1) / 2
    k = 0
    for side_y in (-1, 1):
        for i in range(18):
            x = -2 + (i - 8.5) * 2.45
            b = Builder('%s_FINa%d' % (name, k), fins[k % len(fins)]); k += 1
            b.box(x, side_y * (16.0 + 0.9), zm, 0.62, 1.8, zb1 - zb0)
            b.build(coll, root)
    for side_x in (-1, 1):
        for j in range(12):
            y = (j - 5.5) * 2.45
            b = Builder('%s_FINb%d' % (name, k), fins[k % len(fins)]); k += 1
            b.box(-2 + side_x * (23.0 + 0.9), y, zm, 1.8, 0.62, zb1 - zb0)
            b.build(coll, root)
    # 裙房柱廊 + 台阶
    b = Builder(name + '_POD', white)
    b.box(8, 0, 5.0, 84, 56, 10)
    b.build(coll, root)
    b = Builder(name + '_STEP', white)
    b.box(8, -30, 0.6, 90, 8, 1.2)
    b.build(coll, root)


def main():
    sp = SPECS[key]
    reset_scene()
    coll = new_collection(sp['coll'])
    root = add_root(sp['coll'] + '_ROOT', coll)
    if sp.get('youth'):
        build_youth(coll, root, key.upper(), sp['seed'])
    else:
        m = C.M(key.upper(), **sp['colors'])
        C.tower(coll, root, key.upper(), m, tiers=sp['tiers'], floor_h=4.2,
                band_th=0.30, mull_sp=3.2, diagrid=False, fins=False,
                seed=sp['seed'], plaza=(not PANO), podium=sp['podium'], crown=sp['crown'])
    if not PANO:
        DP.add_from_scene()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 180), (0, 0, 70), 1100000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(12000, (0.055, 0.075, 0.042))
    if not PANO:
        C.context(coll, None, C.M(key.upper() + 'CTX'), seed=sp['seed'] + 9, count=16,
                  rmin=320, rmax=1100, hmin=28, hmax=110)
    K.backdrop(cx=sp['city'][0], cy=sp['city'][1] * 2.4, span=8000, seed=33, height=sp['city'][2] * 0.8)
    K.camera(*sp['cam'])
    K.settings(sp['size'][0], sp['size'][1], samples=96, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
