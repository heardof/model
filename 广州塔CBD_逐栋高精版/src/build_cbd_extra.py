import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import detail_pass as DP
from detail_lib import reset_scene, new_collection, add_root

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'

SPECS = {
 'rf': dict(
    coll='RF_Center', seed=41,
    colors=dict(glass=(0.085, 0.115, 0.115), metal=(0.74, 0.74, 0.71),
                stone=(0.44, 0.43, 0.39), spandrel=(0.44, 0.46, 0.45)),
    tiers=[dict(z0=18, z1=150, w0=46, d0=40, w1=41, d1=36, ch=5),
           dict(z0=150, z1=225, w0=41, d0=36, w1=36, d1=32, ch=4),
           dict(z0=225, z1=243, w0=36, d0=32, w1=32, d1=29, ch=3)],
    podium=dict(w=78, d=66, h=20), crown=dict(type='parapet', h=4.0),
    cam=((240, -520, 125), (0, 0, 122), 55), size=(1000, 1400), city=(0, 3200, 100)),
 'bank': dict(
    coll='GZ_Bank_Tower', seed=42,
    colors=dict(glass=(0.075, 0.105, 0.135), metal=(0.66, 0.67, 0.66),
                stone=(0.50, 0.46, 0.40), spandrel=(0.42, 0.44, 0.46)),
    tiers=[dict(z0=18, z1=140, w0=52, d0=44, w1=46, d1=39, ch=6),
           dict(z0=140, z1=240, w0=46, d0=39, w1=40, d1=34, ch=5),
           dict(z0=240, z1=268, w0=40, d0=34, w1=36, d1=31, ch=4)],
    podium=dict(w=88, d=72, h=21), crown=dict(type='fins', h=3.0, z_from=246),
    cam=((270, -580, 135), (0, 0, 136), 55), size=(1000, 1400), city=(0, 3200, 105)),
 'yuexiu': dict(
    coll='Yuexiu_Fin', seed=43,
    colors=dict(glass=(0.070, 0.110, 0.150), metal=(0.68, 0.70, 0.71),
                stone=(0.40, 0.40, 0.38), spandrel=(0.38, 0.41, 0.44)),
    tiers=[dict(z0=20, z1=180, w0=50, d0=50, w1=46, d1=46, ch=9),
           dict(z0=180, z1=280, w0=46, d0=46, w1=42, d1=42, ch=8),
           dict(z0=280, z1=309, w0=42, d0=42, w1=38, d1=38, ch=6)],
    podium=dict(w=84, d=78, h=22), crown=dict(type='spire', h=1.5, spires=(0.0,), sh=9.0),
    cam=((300, -640, 150), (0, 0, 158), 55), size=(1000, 1400), city=(0, 3400, 110)),
 'gf': dict(
    coll='GF_Securities', seed=44,
    colors=dict(glass=(0.080, 0.105, 0.110), metal=(0.70, 0.70, 0.67),
                stone=(0.46, 0.44, 0.40), spandrel=(0.42, 0.44, 0.43)),
    tiers=[dict(z0=20, z1=160, w0=54, d0=46, w1=48, d1=42, ch=6),
           dict(z0=160, z1=270, w0=48, d0=42, w1=42, d1=38, ch=5),
           dict(z0=270, z1=308, w0=42, d0=38, w1=38, d1=34, ch=4)],
    podium=dict(w=88, d=74, h=22), crown=dict(type='parapet', h=5.0),
    cam=((300, -640, 152), (0, 0, 158), 55), size=(1000, 1400), city=(0, 3400, 108)),
 'rfy': dict(
    coll='RF_Yingkai', seed=45,
    colors=dict(glass=(0.075, 0.100, 0.140), metal=(0.72, 0.73, 0.72),
                stone=(0.42, 0.41, 0.38), spandrel=(0.40, 0.42, 0.45)),
    tiers=[dict(z0=20, z1=170, w0=52, d0=48, w1=46, d1=42, ch=6),
           dict(z0=170, z1=260, w0=46, d0=42, w1=40, d1=37, ch=5),
           dict(z0=260, z1=296, w0=40, d0=37, w1=35, d1=33, ch=4)],
    podium=dict(w=84, d=76, h=21), crown=dict(type='fins', h=3.0, z_from=272),
    cam=((290, -610, 145), (0, 0, 152), 55), size=(1000, 1400), city=(0, 3300, 105)),
 'gt': dict(
    coll='GTD_Winter', seed=46,
    colors=dict(glass=(0.095, 0.100, 0.090), metal=(0.70, 0.62, 0.46),
                stone=(0.58, 0.52, 0.42), spandrel=(0.52, 0.46, 0.36)),
    tiers=[dict(z0=20, z1=170, w0=58, d0=50, w1=52, d1=46, ch=6),
           dict(z0=170, z1=250, w0=52, d0=46, w1=46, d1=42, ch=5),
           dict(z0=250, z1=283, w0=46, d0=42, w1=42, d1=38, ch=4)],
    podium=dict(w=96, d=80, h=23), crown=dict(type='parapet', h=4.0),
    cam=((280, -590, 140), (0, 0, 145), 55), size=(1000, 1400), city=(0, 3300, 102)),
 'ty': dict(
    coll='Tianying_East', seed=47,
    colors=dict(glass=(0.080, 0.110, 0.125), metal=(0.70, 0.71, 0.70),
                stone=(0.44, 0.43, 0.40), spandrel=(0.42, 0.44, 0.46)),
    tiers=[dict(z0=18, z1=160, w0=48, d0=44, w1=44, d1=40, ch=6),
           dict(z0=160, z1=250, w0=44, d0=40, w1=40, d1=36, ch=5),
           dict(z0=250, z1=270, w0=40, d0=36, w1=37, d1=33, ch=4)],
    podium=dict(w=80, d=70, h=20), crown=dict(type='flat', h=1.2),
    cam=((270, -560, 132), (0, 0, 138), 55), size=(1000, 1400), city=(0, 3200, 100)),
 'kh': dict(
    coll='Kaihua_Intl', seed=48,
    colors=dict(glass=(0.070, 0.100, 0.130), metal=(0.66, 0.67, 0.66),
                stone=(0.40, 0.39, 0.37), spandrel=(0.38, 0.40, 0.43)),
    tiers=[dict(z0=18, z1=150, w0=50, d0=48, w1=45, d1=43, ch=8),
           dict(z0=150, z1=230, w0=45, d0=43, w1=40, d1=38, ch=7),
           dict(z0=230, z1=253, w0=40, d0=38, w1=36, d1=34, ch=5)],
    podium=dict(w=82, d=76, h=21), crown=dict(type='parapet', h=3.5),
    cam=((250, -540, 128), (0, 0, 130), 55), size=(1000, 1400), city=(0, 3200, 100)),
}


def main():
    sp = SPECS[key]
    reset_scene()
    coll = new_collection(sp['coll'])
    root = add_root(sp['coll'] + '_ROOT', coll)
    m = C.M(key.upper(), **sp['colors'])
    C.tower(coll, root, key.upper(), m, tiers=sp['tiers'], floor_h=4.2,
            band_th=0.30, mull_sp=3.2, diagrid=(key == 'yuexiu'), fins=(key in ('rfy', 'bank')),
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
        C.context(coll, None, C.M(key.upper() + 'CTX'), seed=sp['seed'] + 9, count=18,
                  rmin=320, rmax=1100, hmin=30, hmax=120)
    K.backdrop(cx=sp['city'][0], cy=sp['city'][1] * 2.4, span=8000, seed=33, height=sp['city'][2] * 0.8)
    K.camera(*sp['cam'])
    K.settings(sp['size'][0], sp['size'][1], samples=96, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
