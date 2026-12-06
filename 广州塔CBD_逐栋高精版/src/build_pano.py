"""广州塔 · 珠江 · 二沙岛 总景：把已建成的二沙岛整体嵌入广州塔珠江景观。
   底景复用旧工程逐栋模型（广州塔 / 西塔 / 东塔 / 中信 / 珠江新城各楼 / 海心沙），
   二沙岛与六栋单体用本工程最高规格材质重新建。"""
import bpy, sys, os, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, lib_set, lib_star, island_kit as IK
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD-逐栋精细版/out/models'
NEW = os.path.join(ROOT, 'out', 'models')
ZT = 3.2
Y_S = 60          # 海珠岸线
Y_I0, Y_I1 = 380, 980   # 二沙岛
Y_N = 1180        # 天河岸线

def append_coll(path, name, loc, scale=1.0, rot=0.0):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        if name not in src.collections:
            print('NOCOLL', name, path); return None
        dst.collections = [name]
    c = dst.collections[0]
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    root = None
    for o in c.objects:
        if o.type == 'EMPTY' and o.parent is None:
            root = o; break
    if root is None:
        root = bpy.data.objects.new(name + '_root', None)
        c.objects.link(root)
        for o in list(c.objects):
            if o is not root and o.parent is None:
                o.parent = root
    root.location = (loc[0], loc[1], loc[2] if len(loc) > 2 else 0.0)
    root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (scale, scale, scale)
    return c

def road(coll, root, m, x, y, sx, sy, name='RD', line=True, rot=0.0):
    b = Builder(name, m['road'])
    b.box(x, y, ZT + 0.02, sx, sy, 0.12, rot=rot)
    b.build(coll, root)
    if line:
        b = Builder(name + '_L', m['line'])
        b.box(x, y, ZT + 0.10, sx if sx > sy else 0.24, 0.24 if sx > sy else sy, 0.012, rot=rot)
        b.build(coll, root)

def main():
    reset_scene()
    lib_set.FRESH = False
    lib_star.FRESH = False
    m = IK.M()

    coll = new_collection('GZ_LAND')
    root = add_root('GZ_ROOT', coll)

    # ---------- 江与岸
    IK.water(coll, root, 22000, 0.0)
    IK.bank(coll, root, 'HK_SouthBank', -5200, Y_S, ZT, -9000, 9000, m, edge_y=Y_S)
    IK.bank_detail(coll, root, m, Y_S, -1, ZT, -8000, 8000, prom=26, roadw=26)
    IK.bank_trees(coll, root, m, 6, -7800, 7800, step=54, ztop=ZT)
    IK.bank(coll, root, 'HK_NorthBank', Y_N, 9200, ZT, -9000, 9000, m, edge_y=Y_N)
    IK.bank_detail(coll, root, m, Y_N, +1, ZT, -8000, 8000, prom=26, roadw=28)
    IK.bank_trees(coll, root, m, Y_N + 60, -7800, 7800, step=56, ztop=ZT)

    # ---------- 二沙岛
    o = IK.Outline(-120, 1780, (Y_I0 + Y_I1) / 2, (Y_I1 - Y_I0) / 2, cap=0.09)
    IK.island_body(coll, root, o, m, ztop=ZT, n=96)
    IK.ring_road(coll, root, o, m, ztop=ZT, width=12, inset=26)
    IK.walkway(coll, root, o, m, ztop=ZT, width=4.0, inset=13)
    IK.riverside_trees(coll, root, o, m, ztop=ZT, inset=8, step=34, h=(9, 15))
    # 二沙岛西段岛体（星海音乐厅 / 广东美术馆 / 东段别墅区所在地，补齐西延岸线）
    oW = IK.Outline(-1520, -40, 700, 285, cap=0.12)
    mW = dict(m)
    mW['grass'] = HM.pbr('IS_GrassW', (0.072, 0.140, 0.058), rough=0.86, bump=0.30, bump_scale=8,
                        color2=(0.088, 0.165, 0.066), color_scale=1.10, color_detail=5)
    IK.island_body(coll, root, oW, mW, ztop=ZT - 0.05, n=64)
    IK.walkway(coll, root, oW, mW, ztop=ZT - 0.05, width=3.0, inset=10)
    IK.riverside_trees(coll, root, oW, mW, ztop=ZT - 0.05, inset=6, step=36, h=(8, 13))
    IK.grove(coll, root, mW, oW, [(-1540, -1090, 535, 955), (-895, -630, 705, 890), (-575, -285, 780, 945)],
            count=230, seed=77)
    IK.grove(coll, root, m, o, [
        (160, 500, 610, 800), (650, 1010, 590, 780), (1100, 1440, 600, 790),
        (1480, 1690, 760, 920), (1480, 1690, 430, 620), (1600, 1780, 620, 760),
    ], count=210, seed=41)

    # ---------- 珠江新城路网与中轴
    road(coll, root, m, 0, 3000, 60, 4200, 'RD_Axis', True)
    for side in (-1, 1):
        b = Builder('RD_Side', m['pave']); b.box(side * 34, 3000, ZT + 0.12, 8, 4200, 0.2); b.build(coll, root)
    for yy in (1450, 2100, 2800, 3600):
        road(coll, root, m, 0, yy, 2100, 42, 'RD_X%d' % yy)
    # 中轴绿化 + 行道树
    b = Builder('RD_Median', m['grass']); b.box(0, 3000, ZT + 0.16, 10, 4200, 0.3); b.build(coll, root)
    IK.bank_trees(coll, root, m, Y_N + 120, -1200, 1200, step=60, h=(9, 13), ztop=ZT)
    # 花城广场
    b = Builder('PL_Ground', m['pave']); b.box(0, 2450, ZT + 0.06, 260, 900, 0.12); b.build(coll, root)
    b = Builder('PL_Green', m['grass']); b.box(0, 2450, ZT + 0.12, 200, 820, 0.2); b.build(coll, root)

    # ---------- 广州塔（旧工程） 
    append_coll(os.path.join(OLD, '00_广州塔_600m.blend'), 'CantonTower', (0, 0, ZT))
    # ---------- 六栋主力塔楼（本轮新建最高规格）
    NEW_TOWERS = [('pano_ifc.blend', 'IFC_West_Tower', (-92, 1916, ZT)),
                  ('pano_ctf.blend', 'CTF_East_Tower', (167, 1909, ZT)),
                  ('pano_citic.blend', 'CITIC_Plaza', (29, 4604, ZT)),
                  ('pano_prt.blend', 'PRT_Tower', (-350, 2161, ZT)),
                  ('pano_gs.blend', 'Guangsheng_Tower', (-650, 2921, ZT)),
                  ('pano_lt.blend', 'Leatop_Tower', (500, 2111, ZT))]
    for fn, cid, loc in NEW_TOWERS:
        append_coll(os.path.join(NEW, fn), cid, loc)
    NEW8 = [('pano_rf.blend', 'RF_Center', (-600, 1961, ZT)),
            ('pano_bank.blend', 'GZ_Bank_Tower', (650, 2411, ZT)),
            ('pano_yuexiu.blend', 'Yuexiu_Fin', (-300, 2461, ZT)),
            ('pano_gf.blend', 'GF_Securities', (300, 2761, ZT)),
            ('pano_rfy.blend', 'RF_Yingkai', (-500, 2261, ZT)),
            ('pano_gt.blend', 'GTD_Winter', (-250, 2561, ZT)),
            ('pano_ty.blend', 'Tianying_East', (800, 2761, ZT)),
            ('pano_kh.blend', 'Kaihua_Intl', (-800, 2961, ZT))]
    for fn, cid, loc in NEW8:
        append_coll(os.path.join(NEW, fn), cid, loc)
    NEW13 = [('pano_kwg.blend', 'KWG_Intl', (-250, 2711, ZT)),
             ('pano_cki.blend', 'CKI_Fin', (250, 3061, ZT)),
             ('pano_ritz.blend', 'Ritz_Carlton', (-700, 2761, ZT)),
             ('pano_westin.blend', 'Westin', (400, 3461, ZT)),
             ('pano_wht.blend', 'W_Hotel', (650, 3161, ZT)),
             ('pano_ksc.blend', 'KSC_Plaza', (-550, 3461, ZT)),
             ('pano_pli.blend', 'Poly_Intl', (900, 3661, ZT)),
             ('pano_met.blend', 'Metro_Plaza', (-800, 3661, ZT)),
             ('pano_sin.blend', 'Sinopec', (-950, 2861, ZT)),
             ('pano_yth.blend', 'Youth_Palace', (-500, 2911, ZT)),
             ('pano_tkw.blend', 'TKW_West', (850, 2361, ZT)),
             ('pano_gts.blend', 'GTD_Spring', (-350, 3061, ZT)),
             ('pano_zji.blend', 'ZJI_Tower', (-900, 2161, ZT))]
    for fn, cid, loc in NEW13:
        append_coll(os.path.join(NEW, fn), cid, loc)
    # ---------- 次级塔楼（沿用旧工程逐栋模型）
    towers = []
    CIVIC = [('pano_library.blend', 'GZ_Library', (-350, 2510, ZT - 0.8)),
             ('pano_museum.blend', 'GZ_Museum', (620, 2620, ZT - 0.8)),
             ('pano_opera.blend', 'GZ_Opera', (300, 2510, ZT - 0.8)),
             ('pano_stadium.blend', 'GZ_Stadium', (0, 4161, ZT - 0.8)),
             ('pano_xinghai.blend', 'Xinghai_Hall', (-760, 820, ZT - 0.8)),
             ('pano_gdmoa.blend', 'GD_Museum', (-430, 900, ZT - 0.8)),
             ('pano_ersha_east.blend', 'Ersha_East', (-1290, 790, ZT - 0.8)),
             ('pano_liede.blend', 'Liede_Bridge', (1450, 620, 0.0)),
             ('pano_plaza.blend', 'Huacheng_Plaza', (37, 1640, ZT - 0.6))]
    for fn, cid, loc in CIVIC:
        append_coll(os.path.join(NEW, fn), cid, loc)
    for fn, cid, loc in towers:
        append_coll(os.path.join(OLD, fn), cid, (loc[0], loc[1], ZT))

    # 海心沙看台改为本工程精细版（帆桅+拉索+8 级看台+水池）
    for _fn, _cn, _loc in (('pano_library.blend','LIB_DET',(-350,2510,ZT-0.8)),
                          ('pano_museum.blend','MUS_DET',(620,2620,ZT-0.8)),
                          ('pano_stadium.blend','ST_DET',(0,4161,ZT-0.8))):
        append_coll(os.path.join(NEW, _fn), _cn, _loc)
    append_coll(os.path.join(NEW, 'pano_haixinsha.blend'), 'Haixinsha', (-380, 1080, ZT), scale=1.02)
    append_coll(os.path.join(NEW, 'pano_shamian.blend'), 'Shamian', (-2260, 560, 2.4), scale=1.0)
    append_coll(os.path.join(NEW, 'pano_haixin.blend'), 'Haixin_Bridge', (-72, 222, ZT), scale=1.0)
    append_coll(os.path.join(OLD, '04c_广州塔有轨电车站.blend'), 'Canton_Tram_Station', (0, 130, ZT), scale=1.0)

    # ---------- 六栋单体（最高规格材质）
    def place(fn, x, y, rot=0.0):
        c, r = fn()
        r.location = (x, y, ZT); r.rotation_euler = (0, 0, math.radians(rot))
        return c

    place(lib_star.build, 330, 700)
    place(lib_set.sport, 830, 680)
    place(lib_set.museum, 1270, 690)
    place(lambda: lib_set.villa('A'), 1560, 830)
    place(lambda: lib_set.villa('B'), 1560, 550)
    place(lib_set.apartment, 1700, 680)

    # ---------- 海珠侧（广州塔这边）新建街区
    SOUTH = [('pano_mediaport.blend', 'Media_Port', (-1180, -280, ZT)),
             ('pano_polysky.blend', 'Poly_Skyline', (1560, -760, ZT)),
             ('pano_dijing.blend', 'Dijing', (900, -780, ZT)),
             ('pano_towerplaza.blend', 'Tower_Plaza', (0, -200, ZT)),
             ('pano_partypier.blend', 'Party_Pier', (-900, -560, ZT)),
             ('pano_chigang.blend', 'Chigang_Pagoda', (520, -300, ZT)),
             ('pano_chigangres.blend', 'Chigang_Res', (1180, -430, ZT)),
             ('pano_lingnan.blend', 'Lingnan_Plaza', (-430, -720, ZT)),
             ('pano_southinfra.blend', 'South_Infra', (760, 40, ZT)),
             ('pano_pazhou.blend', 'Pazhou_Expo', (2600, -900, ZT)),
             ('pano_southroad.blend', 'South_Roads', (0, 0, ZT)),
             ('pano_pazhoupark.blend', 'Pazhou_Park', (2080, -320, ZT)),
             ('pano_riverpark.blend', 'River_Park', (0, 0, ZT)),
             ('pano_village.blend', 'Chigang_Village', (1600, -850, ZT))]
    for fn, cid, loc in SOUTH:
        append_coll(os.path.join(NEW, fn), cid, loc)
    # ---------- 南岸街区肌理（广州塔这一侧）
    SSY = (-420, -700, -980, -1260)
    SSX = (-1200, -900, -600, -300, 0, 300, 600, 900, 1200)
    for sx in SSX:
        b = Builder('SS_AsphaltA', m['road']); b.box(sx, -900, ZT + 0.03, 22, 1700, 0.10); b.build(coll, root)
    for sy in SSY:
        b = Builder('SS_AsphaltB', m['road']); b.box(0, sy, ZT + 0.03, 2700, 22, 0.10); b.build(coll, root)
    sav = [(-1240, -340), (1600, -820), (900, -840), (-900, -620), (0, -260), (520, -300), (1180, -430), (-430, -720), (760, -450), (2600, -900), (2080, -320), (1600, -850)] + [(x, -150) for x in range(-2000, 2001, 250)]
    savoid = [(x - 140, x + 140, y - 140, y + 140) for x, y in sav]
    IK.urban_fabric(coll, root, m, -2200, 2200, -1600, -140, avoid=savoid, seed=81, cell=84,
                    hmin=9, hmax=40, streets_x=SSX, streets_y=SSY)
    # ---------- 海珠滨江：公园 + 道路 + 行道树
    road(coll, root, m, 0, -420, 9000, 26, 'RD_S1')
    road(coll, root, m, 0, -980, 9000, 22, 'RD_S2')
    for yy in (-420, -980):
        IK.bank_trees(coll, root, m, yy + 26, -4200, 4200, step=44, h=(9, 15), ztop=ZT)
    b = Builder('PK_Tower', m['grass']); b.box(0, 0, ZT + 0.04, 520, 520, 0.10); b.build(coll, root)
    b = Builder('PK_Plaza', m['pave']); b.box(0, 0, ZT + 0.10, 170, 170, 0.08); b.build(coll, root)
    b = Builder('PK_TowerG', m['grass']); b.box(0, 0, ZT + 0.09, 300, 300, 0.12); b.build(coll, root)
    # ---------- 城市基底（灰褐硬地，让街区之间读成街道）
    b = Builder('CBD_Ground', HM.pbr('CBD_Ground', (0.145, 0.138, 0.126), rough=0.72, bump=0.18, bump_scale=4,
                                     color2=(0.105, 0.102, 0.098), color_scale=2.2, bevel=0.0))
    b.box(0, 3050, ZT + 0.02, 8600, 3800, 0.10); b.build(coll, root)

    # ---------- 珠江新城街道网格（画在街区肌理之前，肌理避开街道）
    SX = (-1200, -900, -600, -300, 0, 300, 600, 900, 1200)
    SY = (1450, 1750, 2050, 2350, 2650, 2950, 3250, 3550, 3850, 4150, 4450, 4750)
    def street(x, y, sx, sy):
        b = Builder('ST_Asphalt', m['road'])
        b.box(x, y, ZT + 0.03, sx, sy, 0.10)
        b.build(coll, root)
        b = Builder('ST_Line', m['line'])
        b.box(x, y, ZT + 0.09, sx if sx > sy else 0.22, 0.22 if sx > sy else sy, 0.012)
        b.build(coll, root)
        for sgn in (-1, 1):
            b = Builder('ST_Kerb', m['pave'])
            if sx > sy:
                b.box(x, y + sgn * 11.5, ZT + 0.07, sx, 3.0, 0.10)
            else:
                b.box(x + sgn * 11.5, y, ZT + 0.07, 3.0, sy, 0.10)
            b.build(coll, root)
    for sx in SX:
        street(sx, 3050, 26, 3600)
    for sy in SY:
        street(0, sy, 2700, 26)

    # ---------- 珠江新城街区肌理（填补塔楼之间的空地）
    tw = [(-92,1916),(167,1909),(-350,2161),(500,2111),(-600,1961),(650,2411),
          (-650,2921),(-300,2461),(300,2761),(-500,2261),(-250,2561),(800,2761),
          (-800,2961),(-350,2510),(620,2620),(300,2510),(0,4161),(29,4604),
          (-250,2711),(250,3061),(-700,2761),(400,3461),(650,3161),(-550,3461),
          (900,3661),(-800,3661),(-950,2861),(-500,2911),(850,2361),(-350,3061),(-900,2161)]
    avoid = [(x - 75, x + 75, y - 75, y + 75) for x, y in tw]
    IK.urban_fabric(coll, root, m, -1250, 1250, 1330, 3400, avoid=avoid, seed=71, cell=76, hmin=9, hmax=34,
                    streets_x=SX, streets_y=SY)
    IK.urban_fabric(coll, root, m, -1250, 1250, 3400, 5000, avoid=avoid, seed=72, cell=90, hmin=8, hmax=30,
                    streets_x=SX, streets_y=SY)
    IK.urban_fabric(coll, root, m, 1250, 4200, 1330, 4200, avoid=avoid, seed=73, cell=110, hmin=7, hmax=26,
                    streets_x=(1500, 1900, 2300, 2700, 3100, 3500, 3900), streets_y=SY)
    IK.urban_fabric(coll, root, m, -4200, -1250, 1330, 4200, avoid=avoid, seed=74, cell=110, hmin=7, hmax=26,
                    streets_x=(-1500, -1900, -2300, -2700, -3100, -3500, -3900), streets_y=SY)
    # ---------- 远景城市
    K.backdrop(cx=0, cy=5200, span=9000, seed=19, height=220)

    # ---------- 光照
    NIGHT = os.environ.get('CBD_NIGHT') == '1'
    if NIGHT:
        K.world_gradient(0.60, horizon=(0.070, 0.048, 0.030), mid=(0.020, 0.028, 0.050),
                         zenith=(0.002, 0.004, 0.012), zmax=1.0, mid_pos=0.16)
        K.sun(energy=0.20, elev=40, az=-70, color=(0.50, 0.62, 0.95), angle=1.4)
        K.area('Key', (-2400, -2500, 1500), (400, 1200, 60), 1150000, (0.50, 0.62, 1.0), (2400, 1200))
        K.area('Fill', (3000, -1200, 900), (400, 1200, 40), 640000, (0.30, 0.45, 0.95), (1800, 1200))
        K.area('Rim', (200, 3400, 1200), (500, 1200, 80), 700000, (1.0, 0.60, 0.38), (1800, 1000))
        K.camera((470, -2580, 560), (470, 1120, 196), lens=40)
        K.settings(2400, 1020, samples=96, exposure=1.45, look='AgX - High Contrast')
        for mat in bpy.data.materials:
            if not mat.use_nodes:
                continue
            for n in mat.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs:
                    v = n.inputs['Emission Strength'].default_value
                    if v and v > 0.2:
                        n.inputs['Emission Strength'].default_value = v * 3.2
        # ---------- 广州塔夜景灯：46 道环梁灯带 + 24 根钢柱描边 + 摩天轮舱灯 + 天线航空灯
        def twr_r(z):
            t = max(0.0, min(1.0, z / 454.0))
            tw = 0.62
            if t < tw:
                k = (t - tw) / tw
                rx = 14.0 + 26.3 * k * k
            else:
                k = (t - tw) / (1.0 - tw)
                rx = 14.0 + 14.5 * k * k
            return rx, rx * 0.75

        # 6 段高度色带：青(底部) → 蓝 → 紫 → 品红 → 金 → 暖白(顶部)
        ANCH = [((0.30, 0.98, 0.90), (0.06, 0.55, 0.60)),
                ((0.22, 0.70, 1.00), (0.05, 0.30, 0.85)),
                ((0.55, 0.38, 1.00), (0.28, 0.10, 0.82)),
                ((0.95, 0.32, 0.82), (0.62, 0.08, 0.46)),
                ((1.00, 0.55, 0.22), (0.72, 0.26, 0.04)),
                ((1.00, 0.86, 0.66), (0.82, 0.56, 0.24)),
                ((1.00, 0.94, 0.84), (0.92, 0.72, 0.42))]
        NB = 14
        BANDS = []
        for i in range(NB):
            t = i / (NB - 1) * (len(ANCH) - 1)
            j = min(len(ANCH) - 2, int(t)); f = t - j
            a, b = ANCH[j], ANCH[j + 1]
            def lerp(u, v): return tuple(u[k] * (1 - f) + v[k] * f for k in range(3))
            BANDS.append((lerp(a[0], b[0]), lerp(a[1], b[1])))
        rings6 = [Builder('TWR_RingB%d' % i, HM.lit('TWR_RingB%d' % i, BANDS[i][0], 5.0)) for i in range(NB)]
        cols6 = [Builder('TWR_ColB%d' % i, HM.lit('TWR_ColB%d' % i, BANDS[i][1], 3.6)) for i in range(NB)]
        NR, NC = 46, 24
        for i in range(NR):
            z = 8.0 + i * (444.0 / (NR - 1))
            b = min(NB - 1, int(z / 454.0 * NB))
            rx, ry = twr_r(z)
            for k in range(NC):
                a0 = 2 * math.pi * k / NC; a1 = 2 * math.pi * (k + 1) / NC
                p0 = (rx * math.cos(a0), ry * math.sin(a0), ZT + z)
                p1 = (rx * math.cos(a1), ry * math.sin(a1), ZT + z)
                rings6[b].beam(p0, p1, 0.16, 0.16)
        for k in range(NC):
            a = 2 * math.pi * k / NC + math.pi / NC
            for i in range(NR - 1):
                z0 = 8.0 + i * (444.0 / (NR - 1)); z1 = 8.0 + (i + 1) * (444.0 / (NR - 1))
                b = min(NB - 1, int(z0 / 454.0 * NB))
                rx0, ry0 = twr_r(z0); rx1, ry1 = twr_r(z1)
                cols6[b].beam((rx0 * math.cos(a), ry0 * math.sin(a), ZT + z0),
                              (rx1 * math.cos(a), ry1 * math.sin(a), ZT + z1), 0.11, 0.11)
        for g in rings6 + cols6:
            g.build(coll, root)
        # 夜间江面船只：与日景同位置，窗灯+航行灯
        hN = HM.pbr('BT_NightHull', (0.030, 0.038, 0.048), rough=0.48)
        cN = HM.pbr('BT_NightCab', (0.085, 0.095, 0.110), rough=0.42)
        wN = HM.lit('BT_NightWin', (1.0, 0.84, 0.55), 1.5)
        navR = HM.lit('BT_NavR', (1.0, 0.10, 0.05), 8.0)
        navG = HM.lit('BT_NavG', (0.10, 1.0, 0.35), 6.0)
        # 渡轮
        hb = Builder('BT_FerryHullN', hN)
        hb.box(-430, 320, 1.7, 44, 9, 3.2); hb.box(-430, 320, 3.5, 38, 7.6, 0.7)
        hb.build(coll, root)
        cb = Builder('BT_FerryCabN', cN)
        cb.box(-430, 320, 5.2, 32, 7.2, 2.6); cb.box(-430, 320, 7.6, 24, 6.2, 1.8)
        cb.build(coll, root)
        wb = Builder('BT_FerryWinN', wN)
        wb.box(-430, 320, 5.45, 32.4, 7.35, 0.85); wb.box(-430, 320, 7.9, 24.4, 6.35, 0.7)
        wb.build(coll, root)
        nb = Builder('BT_FerryNav', navR); nb.box(-451, 315.5, 4.0, 0.7, 0.7, 0.7); nb.build(coll, root)
        nb = Builder('BT_FerryNavG', navG); nb.box(-451, 324.5, 4.0, 0.7, 0.7, 0.7); nb.build(coll, root)
        # 游船
        hb = Builder('BT_TourHullN', hN)
        hb.box(690, 330, 1.5, 30, 7.0, 2.8); hb.box(690, 330, 3.1, 26, 6.0, 0.6)
        hb.build(coll, root)
        cb = Builder('BT_TourCabN', cN); cb.box(690, 330, 4.6, 18, 5.6, 2.8); cb.build(coll, root)
        wb = Builder('BT_TourWinN', wN); wb.box(690, 330, 4.9, 18.4, 5.75, 0.8); wb.build(coll, root)
        nb = Builder('BT_TourNav', navR); nb.box(675, 326.6, 3.2, 0.6, 0.6, 0.6); nb.build(coll, root)
        nb = Builder('BT_TourNavG', navG); nb.box(675, 333.4, 3.2, 0.6, 0.6, 0.6); nb.build(coll, root)
        # 珠江夜游船队：彩色窗灯游船，补夜江节奏
        cruise_cols = [((1.0, 0.72, 0.30), 2.2), ((0.30, 0.80, 1.0), 2.0),
                       ((1.0, 0.35, 0.65), 2.2), ((0.55, 1.0, 0.55), 1.8)]
        cruise_pos = [(-1500, 300), (-860, 340), (1150, 300), (1600, 320), (600, 1060)]
        for i, (cx, cy) in enumerate(cruise_pos):
            col, st = cruise_cols[i % len(cruise_cols)]
            hb = Builder('CR%d_Hull' % i, hN)
            hb.box(cx, cy, 1.5, 36, 7.6, 3.0); hb.box(cx, cy, 3.1, 32, 6.6, 0.6)
            hb.build(coll, root)
            cb = Builder('CR%d_Cab' % i, cN)
            cb.box(cx, cy, 4.7, 24, 6.0, 2.4); cb.box(cx, cy, 6.9, 16, 5.0, 1.8)
            cb.build(coll, root)
            wm = HM.lit('CR%d_Win' % i, col, st)
            wb = Builder('CR%d_WinB' % i, wm)
            wb.box(cx, cy, 4.95, 24.4, 6.15, 0.8); wb.box(cx, cy, 7.15, 16.4, 5.15, 0.7)
            wb.box(cx, cy, 8.9, 6, 4.0, 0.5)
            wb.build(coll, root)
            nb = Builder('CR%d_NavR' % i, navR); nb.box(cx - 17.5, cy - 3.4, 3.4, 0.6, 0.6, 0.6); nb.build(coll, root)
            nb = Builder('CR%d_NavG' % i, navG); nb.box(cx - 17.5, cy + 3.4, 3.4, 0.6, 0.6, 0.6); nb.build(coll, root)
        # 沿江路灯串（南岸 / 二沙南岸 / 天河岸）
        lamp = Builder('RIV_Lamp', HM.lit('RIV_Lamp', (1.0, 0.78, 0.46), 3.6))
        for yy in (66, 374, 1174):
            for x in range(-2200, 2201, 44):
                lamp.box(x, yy, ZT + 6.2, 0.55, 0.55, 0.55)
        lamp.build(coll, root)
        # 二沙岛岸灯与岛内步道灯（补夜景岛体照度）
        IP = Builder('ISL_Pole', HM.pbr('ISL_PoleM', (0.09, 0.09, 0.10), rough=0.55, metal=0.6))
        IL = Builder('ISL_Lamp', HM.lit('ISL_LampM', (1.0, 0.80, 0.50), 3.4))
        def shore_lamps(oo, zt, inset, step_m=34.0):
            cnt = max(8, int((oo.x1 - oo.x0) / step_m))
            for side in (-1, 1):
                for i in range(cnt + 1):
                    x, y = oo.edge(i / cnt, side, inset)
                    IP.box(x, y, zt + 2.9, 0.13, 0.13, 5.8)
                    IL.box(x, y, zt + 5.85, 0.46, 0.46, 0.32)
        shore_lamps(oW, ZT - 0.05, 11)
        shore_lamps(o, ZT, 14, step_m=38.0)
        # 岛内步道/草坪地灯：避开星海、美术馆、别墅区
        EX = [(-1540, -1090, 535, 955), (-895, -630, 705, 890), (-575, -285, 780, 945)]
        for yy in (560, 640, 720, 810, 900):
            for x in range(-1480, -60, 44):
                if any(a - 6 < x < b + 6 and c - 6 < yy < d + 6 for a, b, c, d in EX):
                    continue
                IL.box(x, yy, ZT + 1.15, 0.24, 0.24, 0.20)
        # 花城广场中轴灯列
        for xx in (-118, 118):
            for y in range(2010, 2960, 42):
                IP.box(xx, y, ZT + 3.4, 0.13, 0.13, 6.8)
                IL.box(xx, y, ZT + 6.9, 0.5, 0.5, 0.32)
        # 珠江新城与南岸主干道路灯阵列（补夜景路面网格层次）
        STL = Builder('ST_StreetLED', HM.lit('ST_StreetLED', (1.0, 0.78, 0.44), 3.0))
        for xx in (-36, 36):
            for y in range(940, 5061, 44):
                if 1985 < y < 2915:
                    continue
                STL.box(xx, y, ZT + 6.0, 1.1, 1.1, 0.55)
        for yy in (1450, 2100, 2800, 3600):
            for x in range(-1050, 1051, 44):
                if 1985 < yy < 2915 and abs(x) < 155:
                    continue
                STL.box(x, yy - 21, ZT + 6.0, 1.1, 1.1, 0.55)
                STL.box(x, yy + 21, ZT + 6.0, 1.1, 1.1, 0.55)
        for yy in (-420, -980):
            for x in range(-2400, 2401, 52):
                STL.box(x, yy - 21, ZT + 6.0, 1.1, 1.1, 0.55)
                STL.box(x, yy + 21, ZT + 6.0, 1.1, 1.1, 0.55)
        STL.build(coll, root)
        for g in (IP, IL):
            g.build(coll, root)
        # 猎德桥桥面灯线（两条沿桥长的连续灯带）
        brid = Builder('LD_DeckLight', HM.lit('LD_DeckLight', (1.0, 0.80, 0.50), 3.4))
        for sx in (-15.6, 15.6):
            brid.box(1450 + sx, 620, ZT + 14.4, 0.22, 1200, 0.22)
        brid.build(coll, root)
        # 摩天轮舱灯（按旧模型球舱位置布点）
        pod = Builder('TWR_PodLight', HM.lit('TWR_Pod', (1.0, 0.86, 0.55), 4.5))
        for o in bpy.data.objects:
            if o.name.startswith('摩天轮_球舱'):
                w = o.matrix_world.translation
                pod.box(w.x, w.y, w.z, 2.0, 2.0, 2.0)
        pod.build(coll, root)
        # 天线航空障碍灯（红闪点）
        beacon = Builder('TWR_Beacon', HM.lit('TWR_Beacon', (1.0, 0.12, 0.06), 6.0))
        for z in (566.0, 590.0, 598.0):
            beacon.box(0, 0, ZT + z, 2.2, 2.2, 2.2)
        beacon.build(coll, root)
        # ---------- 珠江新城塔群夜景：冠部灯带 + 四角竖线 + 屋顶航空灯
        CROWN = Builder('TWR_CrownLED', HM.lit('TWR_CrownLED', (1.0, 0.76, 0.46), 2.6))
        EDGE = Builder('TWR_EdgeLED', HM.lit('TWREdge_LED', (0.55, 0.76, 1.0), 4.8))
        BCN2 = Builder('TWR_Beacon2', HM.lit('TWR_Beacon2', (1.0, 0.10, 0.05), 7.0))
        TWR_NAMES = ('IFC_West_Tower', 'CTF_East_Tower', 'CITIC_Plaza', 'PRT_Tower',
                     'Guangsheng_Tower', 'Leatop_Tower', 'RF_Center', 'GZ_Bank_Tower',
                     'Yuexiu_Fin', 'GF_Securities', 'RF_Yingkai', 'GTD_Winter',
                     'Tianying_East', 'Kaihua_Intl', 'KWG_Intl', 'CKI_Fin',
                     'Ritz_Carlton', 'Westin', 'W_Hotel', 'KSC_Plaza', 'Poly_Intl',
                     'Metro_Plaza', 'Sinopec', 'Youth_Palace', 'TKW_West',
                     'GTD_Spring', 'ZJI_Tower')
        lit_towers = 0
        for cname in TWR_NAMES:
            c = bpy.data.collections.get(cname)
            if c is None:
                continue
            xs = []; ys = []; zs = []
            for o in c.objects:
                if o.type != 'MESH':
                    continue
                mw = o.matrix_world
                for v in o.data.vertices:
                    w = mw @ v.co
                    xs.append(w.x); ys.append(w.y); zs.append(w.z)
            if not zs:
                continue
            z0 = min(zs); z1 = max(zs)
            if z1 - z0 < 70:
                continue
            zt = z0 + (z1 - z0) * 0.80
            ux = [x for x, z in zip(xs, zs) if z > zt]
            uy = [y for y, z in zip(ys, zs) if z > zt]
            if not ux:
                continue
            x0 = min(ux); x1 = max(ux); y0 = min(uy); y1 = max(uy)
            if x1 - x0 < 4 or y1 - y0 < 4:
                continue
            # 跳过顶部为细桅杆/双塔尖的体量，避免冠部灯带浮空或跨塔
            mz = z0 + (z1 - z0) * 0.62
            mxs = [x for x, z in zip(xs, zs) if abs(z - mz) < (z1 - z0) * 0.06]
            mys = [y for y, z in zip(ys, zs) if abs(z - mz) < (z1 - z0) * 0.06]
            if mxs and ((x1 - x0) < 0.35 * (max(mxs) - min(mxs)) or (y1 - y0) < 0.35 * (max(mys) - min(mys))):
                continue
            if cname == 'CITIC_Plaza':
                continue
            cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
            CROWN.box(cx, cy, z1 - 2.4, x1 - x0 + 2.4, y1 - y0 + 2.4, 4.8)
            BCN2.box(cx, cy, z1 + 1.8, 2.6, 2.6, 2.6)
            lit_towers += 1
        # 塔楼裙房/基座灯带：取 24 m 高度截面外框，给每栋加一圈暖色基座光带（补夜景街道层次）
        PODIUM = Builder('TWR_PodiumLED', HM.lit('TWR_PodiumLED', (1.0, 0.80, 0.52), 1.8))
        for cname in TWR_NAMES:
            c = bpy.data.collections.get(cname)
            if c is None:
                continue
            xs = []; ys = []; zs = []
            for o in c.objects:
                if o.type != 'MESH':
                    continue
                mw = o.matrix_world
                for v in o.data.vertices:
                    w = mw @ v.co
                    xs.append(w.x); ys.append(w.y); zs.append(w.z)
            if not zs:
                continue
            z0 = min(zs); z1 = max(zs)
            if z1 - z0 < 70:
                continue
            pz = z0 + 24.0
            pxs = [x for x, z in zip(xs, zs) if abs(z - pz) < 4.0]
            pys = [y for y, z in zip(ys, zs) if abs(z - pz) < 4.0]
            if not pxs or not pys:
                continue
            bx0 = min(pxs); bx1 = max(pxs); by0 = min(pys); by1 = max(pys)
            bw = bx1 - bx0; bd = by1 - by0
            if not (20 < bw < 240 and 20 < bd < 240):
                continue
            PODIUM.box((bx0 + bx1) / 2, (by0 + by1) / 2, pz - 0.6, bw + 1.2, bd + 1.2, 1.4)
        # CITIC 双塔尖单独处理：屋顶冠带 + 两道竖向灯线 + 尖顶红灯（不跨塔连桥）
        CROWN.box(29.0, 4604.0, ZT + 321.5, 46.0, 46.0, 6.0)
        for sx in (-9.0, 9.0):
            CROWN.box(29.0 + sx, 4604.0, ZT + 357.0, 4.2, 4.2, 56.0)
            BCN2.box(29.0 + sx, 4604.0, ZT + 388.6, 2.6, 2.6, 2.6)
        CROWN.box(29.0, 4604.0, ZT + 389.5, 12.0, 12.0, 10.0)
        lit_towers += 1
        for g in (CROWN, BCN2, PODIUM):
            g.build(coll, root)
        print('LIT_TOWERS', lit_towers)
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.visible_camera = False
                o.visible_glossy = False
        out = os.path.join(ROOT, 'out', 'models', 'guangzhou_night.blend')
    else:
        # 江面船只：渡轮 / 游船 / 货驳，补江面尺度参照与生活感
        hullW = HM.pbr('BT_HullW', (0.70, 0.71, 0.68), rough=0.42, bevel=0.03)
        hullD = HM.pbr('BT_HullD', (0.055, 0.075, 0.090), rough=0.45, bevel=0.03)
        hullB = HM.pbr('BT_HullB', (0.055, 0.16, 0.26), rough=0.40, bevel=0.03)
        cabinW = HM.pbr('BT_Cabin', (0.78, 0.78, 0.74), rough=0.45, bevel=0.02)
        winD = HM.pbr('BT_Win', (0.015, 0.025, 0.040), rough=0.12, metal=0.35, bevel=0.01)
        contR = HM.pbr('BT_ContR', (0.34, 0.10, 0.07), rough=0.55, bevel=0.02)
        contB = HM.pbr('BT_ContB', (0.06, 0.16, 0.30), rough=0.55, bevel=0.02)
        contG = HM.pbr('BT_ContG', (0.08, 0.20, 0.12), rough=0.55, bevel=0.02)
        # 渡轮（广州塔西侧）
        hb = Builder('BT_FerryHull', hullW)
        hb.box(-430, 320, 1.7, 44, 9, 3.2); hb.box(-430, 320, 3.5, 38, 7.6, 0.7)
        hb.build(coll, root)
        cb = Builder('BT_FerryCab', cabinW)
        cb.box(-430, 320, 5.2, 32, 7.2, 2.6); cb.box(-430, 320, 7.6, 24, 6.2, 1.8)
        cb.build(coll, root)
        wb = Builder('BT_FerryWin', winD)
        wb.box(-430, 320, 5.45, 32.4, 7.35, 0.85); wb.box(-430, 320, 7.9, 24.4, 6.35, 0.7)
        wb.build(coll, root)
        # 珠江游船（塔东侧）
        hb = Builder('BT_TourHull', hullB)
        hb.box(690, 330, 1.5, 30, 7.0, 2.8); hb.box(690, 330, 3.1, 26, 6.0, 0.6)
        hb.build(coll, root)
        cb = Builder('BT_TourCab', cabinW)
        cb.box(690, 330, 4.6, 18, 5.6, 2.8)
        cb.build(coll, root)
        wb = Builder('BT_TourWin', winD)
        wb.box(690, 330, 4.9, 18.4, 5.75, 0.8)
        wb.build(coll, root)
        # 货驳（二沙岛北侧水道）
        hb = Builder('BT_BargeHull', hullD)
        hb.box(980, 1055, 1.4, 52, 12, 2.8); hb.box(980, 1055, 3.1, 48, 11, 0.6)
        hb.build(coll, root)
        for i, cm in enumerate((contR, contB, contG)):
            for j in (0, 1):
                cb = Builder('BT_Cont%d_%d' % (i, j), cm)
                cb.box(980 - 15 + i * 14, 1055 + (j - 0.5) * 4.2, 5.4, 11, 3.6, 3.0)
                cb.build(coll, root)
        K.world_gradient(0.72, horizon=(0.86, 0.50, 0.26), mid=(0.26, 0.36, 0.50), zenith=(0.05, 0.14, 0.38), zmax=0.30, horizon_pos=0.0, mid_pos=0.30)
        K.sun(energy=9.0, elev=24, az=-62, color=(1.0, 0.72, 0.47), angle=0.8)
        K.area('Key', (-2400, -2500, 1500), (400, 1200, 60), 18000000, (1.0, 0.80, 0.60), (2400, 1200))
        K.area('Fill', (3000, -1200, 900), (400, 1200, 40), 9000000, (0.45, 0.60, 0.95), (1800, 1200))
        K.area('Rim', (200, 3400, 1200), (500, 1200, 80), 10000000, (1.0, 0.55, 0.35), (1800, 1000))
        K.camera((470, -2580, 560), (470, 1120, 196), lens=40)
        K.settings(2560, 1100, samples=72, exposure=-0.16, look='AgX - High Contrast', mist=(3600, 9000, (0.62, 0.50, 0.45), 1.0))
        out = os.path.join(ROOT, 'out', 'models', 'guangzhou_ersha.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))

main()
