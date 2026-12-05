import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import detail_pass as DP
from detail_lib import reset_scene, new_collection, add_root, Builder
import hero_mat as HM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'


def T(k, **kw):
    return C.M(k, **kw)


def build_ifc():
    reset_scene()
    coll = new_collection('IFC_West_Tower')
    root = add_root('IFC_ROOT', coll)
    m = T('IFC', glass=(0.085, 0.135, 0.135), metal=(0.58, 0.60, 0.58), stone=(0.44, 0.42, 0.38), spandrel=(0.38, 0.42, 0.42))
    C.tower(coll, root, 'IFC', m, plaza=not PANO,
            tiers=[dict(z0=22, z1=300, w0=60, d0=60, w1=54, d1=54, ch=10),
                   dict(z0=300, z1=410, w0=54, d0=54, w1=46, d1=46, ch=9),
                   dict(z0=410, z1=441, w0=46, d0=46, w1=42, d1=42, ch=8)],
            floor_h=4.2, band_th=0.34, mull_sp=3.4, diagrid=True, seed=11,
            podium=dict(w=92, d=82, h=24),
            crown=dict(type='flat'), plaza_pad=30)
    # ---- 西塔细部：塔冠栏杆 / 屋面设备 / 桅杆 / 四角包边 / 入口雨棚
    rail = Builder('IFC_CrownRail', m['metal'])
    for i in range(56):
        a = 2 * math.pi * i / 56
        rail.box(23.0 * math.cos(a), 23.0 * math.sin(a), 441.2, 0.14, 0.14, 1.35)
    for i in range(56):
        a0 = 2 * math.pi * i / 56; a1 = 2 * math.pi * (i + 1) / 56
        rail.beam((23.0 * math.cos(a0), 23.0 * math.sin(a0), 442.55),
                  (23.0 * math.cos(a1), 23.0 * math.sin(a1), 442.55), 0.10, 0.10)
    rail.build(coll, root)
    eq = Builder('IFC_RoofEq', m['stone'])
    eq.box(-9, 8, 441.3, 12, 8, 3.2); eq.box(6, -10, 441.3, 9, 7, 2.4)
    eq.box(2, 12, 441.3, 6, 5, 1.8)
    eq.build(coll, root)
    mast = Builder('IFC_Mast', m['metal'])
    mast.box(0, 0, 441.3, 2.2, 2.2, 14.0)
    mast.box(0, 0, 452.0, 1.2, 1.2, 8.0)
    for z in (448, 456, 462):
        mast.box(0, 0, z, 4.2, 0.5, 0.5); mast.box(0, 0, z, 0.5, 4.2, 0.5)
    mast.build(coll, root)
    fin = Builder('IFC_CornerFin', m['metal'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            fin.beam((sx * 29.4, sy * 29.4, 22), (sx * 20.6, sy * 20.6, 441), 2.0, 2.0)
    fin.build(coll, root)
    can = Builder('IFC_Canopy', m['metal'])
    can.box(0, -46, 9.6, 34, 12, 0.55)
    for sx in (-12, -4, 4, 12):
        can.box(sx, -50, 0, 0.8, 0.8, 9.6)
    can.build(coll, root)


def build_ctf():
    reset_scene()
    coll = new_collection('CTF_East_Tower')
    root = add_root('CTF_ROOT', coll)
    m = T('CTF', glass=(0.05, 0.10, 0.16), metal=(0.68, 0.70, 0.72), stone=(0.30, 0.29, 0.27), spandrel=(0.26, 0.30, 0.36))
    C.tower(coll, root, 'CTF', m, plaza=not PANO,
            tiers=[dict(z0=20, z1=300, w0=62, d0=62, w1=57, d1=57, ch=6),
                   dict(z0=300, z1=430, w0=57, d0=57, w1=51, d1=51, ch=6),
                   dict(z0=430, z1=496, w0=51, d0=51, w1=45, d1=45, ch=5),
                   dict(z0=496, z1=530, w0=45, d0=45, w1=39, d1=39, ch=4)],
            floor_h=4.3, band_th=0.30, mull_sp=3.2, fins=False, seed=12,
            podium=dict(w=104, d=92, h=22),
            crown=dict(type='fins', h=2.0, z_from=470), plaza_pad=30)
    # ---- 东塔细部：冠部三级退台 / 屋顶设备 / 入口雨棚 / 塔冠环梁
    st = Builder('CTF_CrownSteps', m['stone'])
    for k, hw in enumerate((19.5, 17.0, 14.5, 12.0)):
        st.box(0, 0, 530 + k * 1.6, hw * 2, hw * 2, 1.6)
    st.build(coll, root)
    ring = Builder('CTF_CrownRing', m['metal'])
    for i in range(60):
        a = 2 * math.pi * i / 60
        ring.box(18.6 * math.cos(a), 18.6 * math.sin(a), 536.2, 0.16, 0.16, 1.1)
    ring.build(coll, root)
    eq2 = Builder('CTF_RoofEq', m['stone'])
    eq2.box(-8, 7, 538.0, 10, 7, 2.6); eq2.box(7, -8, 538.0, 8, 6, 2.0)
    eq2.build(coll, root)
    can2 = Builder('CTF_Canopy', m['metal'])
    can2.box(0, -52, 9.0, 38, 14, 0.60)
    for sx in (-14, -5, 5, 14):
        can2.box(sx, -56, 0, 0.9, 0.9, 9.0)
    can2.build(coll, root)


def build_citic():
    reset_scene()
    coll = new_collection('CITIC_Plaza')
    root = add_root('CITIC_ROOT', coll)
    m = T('CITIC', glass=(0.10, 0.085, 0.060), metal=(0.72, 0.62, 0.44), stone=(0.62, 0.55, 0.44), band=(0.70, 0.64, 0.52), spandrel=(0.52, 0.45, 0.35))
    C.tower(coll, root, 'CITIC', m, plaza=not PANO,
            tiers=[dict(z0=18, z1=150, w0=48, d0=48, w1=46, d1=46, ch=4),
                   dict(z0=150, z1=250, w0=46, d0=46, w1=44, d1=44, ch=4),
                   dict(z0=250, z1=322, w0=44, d0=44, w1=41, d1=41, ch=3)],
            floor_h=4.6, band_th=0.28, mull_sp=3.0, seed=13,
            podium=dict(w=82, d=78, h=26),
            crown=dict(type='spire', h=2.0, spires=(-9.0, 9.0), sh=66.0), plaza_pad=28)


def build_prt():
    reset_scene()
    coll = new_collection('PRT_Tower')
    root = add_root('PRT_ROOT', coll)
    m = T('PRT', glass=(0.09, 0.14, 0.12), metal=(0.70, 0.72, 0.70), stone=(0.36, 0.35, 0.32), band=(0.70, 0.72, 0.70), spandrel=(0.44, 0.47, 0.45))
    C.tower(coll, root, 'PRT', m, plaza=not PANO,
            tiers=[dict(z0=20, z1=180, w0=58, d0=40, w1=54, d1=38, ch=14),
                   dict(z0=180, z1=290, w0=54, d0=38, w1=48, d1=34, ch=13),
                   dict(z0=290, z1=309, w0=48, d0=34, w1=44, d1=30, ch=11)],
            floor_h=4.3, band_th=0.26, mull_sp=3.0, fins=True, seed=14,
            podium=dict(w=92, d=64, h=20),
            crown=dict(type='flat'), plaza_pad=26)


def build_gs():
    reset_scene()
    coll = new_collection('Guangsheng_Tower')
    root = add_root('GS_ROOT', coll)
    m = T('GS', glass=(0.12, 0.11, 0.075), metal=(0.74, 0.64, 0.46), stone=(0.50, 0.45, 0.36), band=(0.72, 0.65, 0.50), spandrel=(0.58, 0.50, 0.38))
    C.tower(coll, root, 'GS', m, plaza=not PANO,
            tiers=[dict(z0=20, z1=200, w0=62, d0=52, w1=58, d1=48, ch=6),
                   dict(z0=200, z1=320, w0=58, d0=48, w1=52, d1=44, ch=6),
                   dict(z0=320, z1=360, w0=52, d0=44, w1=48, d1=40, ch=5)],
            floor_h=4.2, band_th=0.32, mull_sp=3.2, seed=15,
            podium=dict(w=96, d=82, h=21),
            crown=dict(type='parapet', h=5.0), plaza_pad=28)


def build_lt():
    reset_scene()
    coll = new_collection('Leatop_Tower')
    root = add_root('LT_ROOT', coll)
    m = T('LT', glass=(0.06, 0.11, 0.15), metal=(0.78, 0.79, 0.78), stone=(0.40, 0.39, 0.36), band=(0.74, 0.74, 0.72), spandrel=(0.50, 0.52, 0.52))
    C.tower(coll, root, 'LT', m, plaza=not PANO,
            tiers=[dict(z0=20, z1=170, w0=58, d0=58, w1=55, d1=55, ch=9),
                   dict(z0=170, z1=280, w0=55, d0=55, w1=50, d1=50, ch=8),
                   dict(z0=280, z1=303, w0=50, d0=50, w1=46, d1=46, ch=7)],
            floor_h=4.2, band_th=0.30, mull_sp=3.2, diagrid=True, seed=16,
            podium=dict(w=86, d=80, h=22),
            crown=dict(type='fins', h=3.0, z_from=278), plaza_pad=26)


BUILD = {
    'ifc': build_ifc,
    'ctf': build_ctf,
    'citic': build_citic,
    'prt': build_prt,
    'gs': build_gs,
    'lt': build_lt,
    'library': lambda: (reset_scene(), C.library(*_coll('GZ_Library'))),
    'museum': lambda: (reset_scene(), C.museum_crystal(*_coll('GZ_Museum'))),
    'opera': lambda: (reset_scene(), C.opera(*_coll('GZ_Opera'))),
    'stadium': lambda: (reset_scene(), C.stadium(*_coll('GZ_Stadium'))),
}

CAM = {
    'ifc':    ((360, -780, 170), (0, 0, 205), 48, (1200, 1600), (0, 3600, 120)),
    'ctf':    ((420, -840, 180), (0, 0, 250), 55, (1200, 1600), (0, 4200, 130)),
    'citic':  ((310, -650, 150), (0, 0, 195), 55, (1200, 1600), (0, 3600, 110)),
    'prt':    ((250, -520, 110), (0, 0, 152), 55, (1200, 1600), (0, 3200, 100)),
    'gs':     ((290, -600, 130), (0, 0, 176), 55, (1200, 1600), (0, 3600, 110)),
    'lt':     ((240, -500, 110), (0, 0, 148), 55, (1200, 1600), (0, 3200, 100)),
    'library':((180, -260, 60), (0, -10, 26), 52, (1600, 1067), (0, 2600, 90)),
    'museum': ((170, -235, 52), (0, 0, 22), 55, (1600, 1067), (0, 2600, 90)),
    'opera':  ((190, -260, 50), (14, -6, 16), 50, (1600, 1067), (0, 2600, 90)),
    'stadium':((360, -470, 100), (0, 0, 30), 42, (1600, 1067), (0, 3400, 110)),
    'ifc_p':  None,
}


def _coll(name):
    coll = new_collection(name)
    root = add_root(name + '_ROOT', coll)
    return coll, root


def main():
    fn = BUILD[name]
    fn()
    if not PANO and name in ('citic','prt','gs','lt'):
        DP.add_from_scene()
    if not PANO and name in ('library','museum','stadium'):
        import civic_pass
        civic_pass.add(name)
    cam, city = CAM[name], CAM[name][4]
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-260, -330, 190), (0, 0, 60), 1200000, (1.0, 0.78, 0.56), (160, 110))
    K.area('Fill', (320, -180, 110), (0, 10, 70), 600000, (0.45, 0.60, 0.95), (150, 120))
    K.area('Rim', (90, 300, 150), (0, 20, 90), 1500000, (1.0, 0.55, 0.35), (120, 90))
    K.ground(12000, (0.055, 0.075, 0.042))
    if not PANO:
        ctx_m = T(name.upper()[:6] + '_CTX')
        C.context(bpy.context.scene.collection.children[0], None, ctx_m, seed=31, count=20,
                  rmin=300, rmax=1100, hmin=30, hmax=130)
    K.backdrop(cx=city[0], cy=city[1] * 2.6, span=8000, seed=23, height=city[2] * 0.8)
    loc, tgt, lens, size, _ = CAM[name]
    K.camera(loc, tgt, lens=lens)
    K.settings(size[0], size[1], samples=96, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + name + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
