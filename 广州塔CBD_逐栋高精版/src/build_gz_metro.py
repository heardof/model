"""广州主城区三维地图（第一版）
范围约 28×26 km：西至芳村、东至琶洲、北至白云山、南至海珠南部。
珠江为东西向水面带（y 0..1180），其上叠加二沙岛/沙面等岛体；
中心 CBD 复用本工程已建成的广州塔与 6 栋主力塔楼，外围用程序化街区填充。
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, hero_mat as HM, island_kit as IK
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD-逐栋精细版/out/models'
NEW = os.path.join(ROOT, 'out', 'models')
ZT = 3.2

def river_y(x):
    return 650.0 - 0.02 * x + 180.0 * math.sin(x / 4000.0)

def river_w(x):
    return 520.0 + 90.0 * math.sin(x / 6000.0 + 1.0)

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

def land(coll, root, m, x0, x1, y0, y1, z=0.0, h=ZT, name='LAND'):
    b = Builder(name, m)
    b.box((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, h)
    b.build(coll, root)

def heightfield(coll, root, m, cx, cy, sx, sy, amp, seed=0.0, name='HILL'):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=96, y_subdivisions=64, size=1, location=(cx, cy, 0))
    o = bpy.context.active_object; o.name = name
    o.scale = (sx, sy, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    me = o.data
    for v in me.vertices:
        u = v.co.x / (sx * 0.5); t = v.co.y / (sy * 0.5)
        base = max(0.0, 1 - u * u) * max(0.0, 1 - t * t)
        n = math.sin(v.co.x * 0.0022 + seed) * 0.5 + math.sin(v.co.y * 0.0035 + seed * 2.1) * 0.5
        v.co.z = max(0.0, amp * base * (0.78 + 0.22 * n))
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    o.data.materials.append(m)
    o.parent = root

def main():
    reset_scene()
    coll = new_collection('GZ_METRO')
    root = add_root('GZ_METRO_ROOT', coll)
    rnd = random.Random(20261206)

    # ---------- 水与陆地
    water = HM.pbr('GZM_Water', (0.035, 0.105, 0.125), rough=0.55, bump=0.03, bump_scale=2.0)
    bpy.ops.mesh.primitive_plane_add(size=32000, location=(0, 0, 0.0))
    o = bpy.context.active_object; o.name = 'GZM_River'; o.data.materials.append(water)
    o.parent = root
    landM = HM.pbr('GZM_Land', (0.40, 0.395, 0.345), rough=0.88, bump=0.18, bump_scale=8,
                   color2=(0.34, 0.34, 0.30), color_scale=2.2, color_detail=4)
    def land_strip(name, north=True):
        b = Builder(name, landM); bank = Builder(name + '_BANK', landM)
        xs = list(range(-16000, 16001, 400))
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            e0 = river_y(x0) + (river_w(x0) if north else -river_w(x0))
            e1 = river_y(x1) + (river_w(x1) if north else -river_w(x1))
            far = 18000 if north else -8000
            if north:
                b.quad((x0, e0, ZT), (x1, e1, ZT), (x1, far, ZT), (x0, far, ZT))
            else:
                b.quad((x0, far, ZT), (x1, far, ZT), (x1, e1, ZT), (x0, e0, ZT))
            dx = x1 - x0; dy = e1 - e0
            L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
            bank.box((x0 + x1) / 2, (e0 + e1) / 2, 0.0, 18, L, ZT, rot=ang)
        b.build(coll, root); bank.build(coll, root)
    land_strip('LAND_N', True)
    land_strip('LAND_S', False)
    # 二沙岛 / 沙面 / 海心沙基座
    landM2 = HM.pbr('GZM_Island', (0.20, 0.235, 0.185), rough=0.86, bump=0.24, bump_scale=7,
                    color2=(0.25, 0.29, 0.22), color_scale=2.0, color_detail=4)
    land(coll, root, landM2, -1520, 1780, 380, 980, name='ISL_ERSHA')
    land(coll, root, landM2, -2600, -1900, 440, 700, name='ISL_SHAMIAN')
    land(coll, root, landM2, -300, 300, 980, 1180, name='ISL_HAIXINSHA')

    # ---------- 白云山山脊
    hill = HM.pbr('GZM_Hill', (0.115, 0.155, 0.095), rough=0.9, bump=0.45, bump_scale=5,
                  color2=(0.15, 0.19, 0.12), color_scale=2.0, color_detail=5)
    heightfield(coll, root, hill, 0, 14300, 20000, 5200, 320, seed=3.0, name='GZM_Baiyun')
    heightfield(coll, root, hill, 5200, 14500, 9000, 4200, 260, seed=7.0, name='GZM_BaiyunE')
    # 越秀山
    heightfield(coll, root, hill, -3000, 2650, 2700, 2300, 78, seed=5.0, name='GZM_YuexiuHill')

    # ---------- 主干路网（避让弯曲江面）
    roadM = HM.pbr('GZM_Road', (0.10, 0.105, 0.11), rough=0.72, bump=0.12, bump_scale=8)
    lineM = HM.pbr('GZM_Line', (0.62, 0.58, 0.48), rough=0.6)
    rb = Builder('GZM_RoadV', roadM); rl = Builder('GZM_RoadVL', lineM)
    for x in range(-12000, 12001, 900):
        s0 = river_y(x) - river_w(x) - 30; s1 = river_y(x) + river_w(x) + 30
        if s0 > -7600:
            rb.box(x, (-7600 + s0) / 2, ZT + 0.03, 62, s0 + 7600, 0.12)
            rl.box(x, (-7600 + s0) / 2, ZT + 0.10, 0.8, s0 + 7600, 0.02)
        if s1 < 16600:
            rb.box(x, (s1 + 16600) / 2, ZT + 0.03, 62, 16600 - s1, 0.12)
            rl.box(x, (s1 + 16600) / 2, ZT + 0.10, 0.8, 16600 - s1, 0.02)
    rb.build(coll, root); rl.build(coll, root)
    rb = Builder('GZM_RoadH', roadM); rl = Builder('GZM_RoadHL', lineM)
    for y in range(-7000, 13001, 900):
        lo = min(river_y(x) - river_w(x) for x in range(-14000, 14001, 200))
        hi = max(river_y(x) + river_w(x) for x in range(-14000, 14001, 200))
        if lo - 30 < y < hi + 30:
            continue
        rb.box(0, y, ZT + 0.03, 28000, 56, 0.12)
        rl.box(0, y, ZT + 0.10, 28000, 0.8, 0.02)
    rb.build(coll, root); rl.build(coll, root)

    # ---------- 程序化街区（按片区配色 / 高度）
    pals = [
        ((0.60, 0.55, 0.45), (0.52, 0.34, 0.26), (0.84, 0.80, 0.70)),
        ((0.48, 0.45, 0.40), (0.40, 0.30, 0.24), (0.66, 0.62, 0.53)),
        ((0.42, 0.45, 0.46), (0.30, 0.34, 0.36), (0.56, 0.62, 0.64)),
        ((0.55, 0.48, 0.40), (0.45, 0.25, 0.20), (0.72, 0.50, 0.38)),
        ((0.65, 0.62, 0.55), (0.36, 0.38, 0.34), (0.86, 0.82, 0.72)),
        ((0.50, 0.42, 0.34), (0.36, 0.20, 0.15), (0.60, 0.34, 0.26)),
        ((0.38, 0.42, 0.40), (0.26, 0.30, 0.28), (0.42, 0.50, 0.48)),
    ]
    mats = []
    for i, p in enumerate(pals):
        mats.append((HM.pbr('GZM_B%d' % i, p[0], rough=0.72, bevel=0.03,
                            color2=p[1], color_scale=2.0, color_detail=4),
                     HM.pbr('GZM_R%d' % i, p[2], rough=0.66, bevel=0.02,
                            color2=tuple(c * 0.85 for c in p[2]), color_scale=2.4, color_detail=3)))
    builders = [(Builder('GZM_W%d' % i, mats[i][0]), Builder('GZM_RF%d' % i, mats[i][1])) for i in range(len(mats))]

    # 跳过：中心精细区、越秀山、白云山、江面
    tower_xy = [(0, 0), (-92, 1916), (167, 1909), (29, 4604), (-350, 2161), (-650, 2921), (500, 2111),
                (300, 2450), (950, 2800), (-1250, 3000), (1800, 2250), (2350, 3300), (-450, 3650),
                (1200, 4050), (2600, 1800), (-2200, 2450), (3000, 3550)]
    park_rects = [(-4250, -1750, 1500, 3450), (2050, 3150, 1100, 700), (-50, 650, 700, 900),
                  (-4950, -3450, 1500, 1100), (5500, 6300, 800, 1300), (-4650, -3750, 900, 700),
                  (-1500, -900, 600, 500), (8750, 9650, 900, 800), (100, 1500, 1400, 1200),
                  (-7450, -6950, 500, 700)]
    def skipped(x, y):
        if abs(y - river_y(x)) < river_w(x) + 40: return True
        for px, py, pw, pd in park_rects:
            if abs(x - px) < pw / 2 - 30 and abs(y - py) < pd / 2 - 30: return True
        if abs(x) < 850 and 1250 < y < 5250: return True      # 花城广场中轴
        if abs(x) < 520 and -650 < y < 280: return True       # 广州塔基座
        for tx, ty in tower_xy:
            if abs(x - tx) < 230 and abs(y - ty) < 230: return True
        if (-4400 < x < -1550) and (1450 < y < 3900): return True  # 越秀公园
        if (-2850 < x < -1650) and (380 < y < 780): return True    # 沙面
        if (-1700 < x < 1950) and (320 < y < 1010): return True     # 二沙岛
        if y > 11200: return True                              # 白云山
        return False

    cell = 300
    for x0 in range(-13200, 13200, cell):
        for y0 in range(-7200, 11200, cell):
            cx = x0 + cell * 0.5; cy = y0 + cell * 0.5
            if skipped(cx, cy): continue
            if rnd.random() < 0.08: continue
            j = rnd.randrange(len(mats))
            # 片区高度：天河偏高，海珠/荔湾偏低，白云山脚低
            if cy > 6500:
                h = rnd.uniform(8, 34)
            else:
                # 天河 CBD 核心最高，琶洲/白云新城/黄埔为次中心
                d1 = math.hypot((cx - 0) / 2600, (cy - 2300) / 3000)
                d2 = math.hypot((cx - 5400) / 2200, (cy - 300) / 2200)
                d3 = math.hypot((cx - 900) / 2600, (cy - 7600) / 2600)
                d4 = math.hypot((cx - 8800) / 2600, (cy - 1900) / 2600)
                k = max(0.0, 1 - d1) * 1.0 + max(0.0, 1 - d2) * 0.55 + max(0.0, 1 - d3) * 0.45 + max(0.0, 1 - d4) * 0.35
                base = 10 + 205 * (k ** 1.55)
                h = min(330, rnd.uniform(base * 0.6, base * 1.3))
            bw = rnd.uniform(110, 210); bd = rnd.uniform(110, 210)
            builders[j][0].box(cx, cy, ZT, bw, bd, h)
            builders[j][1].box(cx, cy, ZT + h - 1.2, bw * 0.82, bd * 0.82, 1.4)
    for b, r in builders:
        b.build(coll, root); r.build(coll, root)

    # ---------- 中心精细塔群复用
    append_coll(os.path.join(OLD, '00_广州塔_600m.blend'), 'CantonTower', (0, 0, ZT))
    for fn, cid, loc in [('pano_ifc.blend', 'IFC_West_Tower', (-92, 1916, ZT)),
                         ('pano_ctf.blend', 'CTF_East_Tower', (167, 1909, ZT)),
                         ('pano_citic.blend', 'CITIC_Plaza', (29, 4604, ZT)),
                         ('pano_prt.blend', 'PRT_Tower', (-350, 2161, ZT)),
                         ('pano_gs.blend', 'Guangsheng_Tower', (-650, 2921, ZT)),
                         ('pano_lt.blend', 'Leatop_Tower', (500, 2111, ZT))]:
        append_coll(os.path.join(NEW, fn), cid, loc)

    # 外围补充高层（简化体量）
    glass = HM.pbr('GZM_Glass', (0.07, 0.12, 0.13), rough=0.16, metal=0.25, bevel=0.02)
    crown = HM.pbr('GZM_Crown', (0.45, 0.42, 0.36), rough=0.5, bevel=0.02)
    gb = Builder('GZM_GTower', glass); cb = Builder('GZM_GCrown', crown)
    extra = [(300, 2450, 300, 42, 42), (950, 2800, 270, 38, 38), (-1250, 3000, 210, 36, 36),
             (1800, 2250, 240, 40, 40), (2350, 3300, 190, 34, 34), (-450, 3650, 175, 30, 30),
             (1200, 4050, 220, 36, 36), (2600, 1800, 185, 32, 32), (-2200, 2450, 155, 30, 30),
             (3000, 3550, 165, 30, 30)]
    for x, y, h, w, d in extra:
        gb.box(x, y, ZT, w, d, h)
        cb.box(x, y, ZT + h - 2.0, w * 0.9, d * 0.9, 4.0)
    gb.build(coll, root); cb.build(coll, root)

    # ---------- 地标：越秀山镇海楼、陈家祠、琶洲塔、会展、三座桥
    red = HM.pbr('GZM_Red', (0.34, 0.10, 0.075), rough=0.55, bevel=0.02)
    zhen = Builder('GZM_Zhenhai', red)
    for i in range(5):
        zhen.box(-2980, 2780, 68 + i * 9, 34 - i * 3, 26 - i * 2, 9)
    zhen.build(coll, root)
    gray = HM.pbr('GZM_Gray', (0.40, 0.38, 0.34), rough=0.7, bevel=0.02)
    chen = Builder('GZM_Chen', gray); chen.box(-6200, 900, ZT, 70, 50, 14); chen.build(coll, root)
    pag = Builder('GZM_Pagoda', red)
    for i in range(9):
        w = 28 - i * 2.2
        pag.box(5700, -1050, ZT + i * 5.5, w, w, 5.5)
    pag.build(coll, root)
    hall = Builder('GZM_Fair', gray)
    hall.box(4850, -450, ZT, 1200, 520, 24); hall.box(4850, -450, ZT + 24, 900, 360, 6)
    hall.build(coll, root)

    deck = HM.pbr('GZM_Deck', (0.30, 0.30, 0.28), rough=0.6, bevel=0.02)
    for name, bx, w in [('HZ', -1200, 220), ('LD', 1450, 260), ('PZ', 4200, 240)]:
        b = Builder('GZM_Br_%s' % name, deck)
        b.box(bx, 600, 8, w, 1240, 2.4)
        for yy in (250, 600, 950):
            b.box(bx, yy, 0, w - 40, 50, 8)
        b.build(coll, root)

    # ---------- 城市公园与水系绿地
    parkM = HM.pbr('GZM_Park', (0.085, 0.130, 0.070), rough=0.95, bump=0.30, bump_scale=6,
                   color2=(0.11, 0.16, 0.085), color_scale=2.4, color_detail=4)
    park = Builder('GZM_ParkPatches', parkM)
    def park_patch(name, x, y, w, d, h=0.25):
        park.box(x, y, ZT + 0.02, w, d, h)
    park_patch('Yuexiu', -3000, 2650, 2500, 2300)
    park_patch('Tianhe', 2600, 5200, 1100, 700)
    park_patch('Zhujiang', 300, 5600, 700, 900)
    park_patch('HaizhuLake', -4200, -2600, 1500, 1100)
    park_patch('Pazhou', 5900, 900, 800, 1300)
    park_patch('Liuhua', -4200, 3900, 900, 700)
    park_patch('Dongshan', -1200, 3600, 600, 500)
    park_patch('Huangpu', 9200, 4200, 900, 800)
    park_patch('BaiyunSouth', 800, 6600, 1400, 1200)
    park_patch('Lichee', -7200, 500, 500, 700)
    park.build(coll, root)

    # 公园内树丛（低多边形球）
    leafM = HM.pbr('GZM_Tree', (0.08, 0.14, 0.06), rough=0.9)
    tb = Builder('GZM_Trees', leafM)
    for px, py, pw, pd in [(-3000, 2650, 2400, 2200), (2600, 5200, 1000, 620), (300, 5600, 620, 820),
                           (-4200, -2600, 1400, 1000), (5900, 900, 700, 1200), (-4200, 3900, 800, 620)]:
        for i in range(90):
            tx = px + rnd.uniform(-pw / 2, pw / 2); ty = py + rnd.uniform(-pd / 2, pd / 2)
            r = rnd.uniform(14, 26)
            tb.box(tx, ty, ZT + 0.25, r * 1.7, r * 1.7, rnd.uniform(22, 40), rot=rnd.uniform(0, 3.14))
    tb.build(coll, root)

    # ---------- 地图文字标注
    fpath = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    if not os.path.exists(fpath):
        fpath = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
    try:
        font = None
    except Exception as e:
        font = None; print('FONTFAIL', e)
    inkM = HM.pbr('GZM_Ink', (0.05, 0.06, 0.07), rough=0.5)
    def label(txt, x, y, size, name, z=None):
        if font is None: return
        cu = bpy.data.curves.new(name, 'FONT')
        cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        cu.font = font; cu.extrude = 0.0
        o = bpy.data.objects.new(name, cu); o.location = (x, y, ZT + 0.35 if z is None else z)
        o.scale = (-1, 1, 1)
        o.data.materials.append(inkM)
        coll.objects.link(o); o.parent = root
    label('天 河 区', 2600, 5200, 820, 'LBL_Tianhe')
    label('越 秀 区', -3000, 2700, 900, 'LBL_Yuexiu')
    label('海 珠 区', -4200, -2600, 820, 'LBL_Haizhu')
    label('荔 湾 区', -7250, 520, 560, 'LBL_Liwan')
    label('白 云 区', 800, 6600, 820, 'LBL_Baiyun')
    label('黄 埔 区', 9200, 4200, 700, 'LBL_Huangpu')
    label('番 禺 区', 5200, -6100, 820, 'LBL_Panyu')
    label('白 云 山', 2200, 13200, 900, 'LBL_BaiyunMtn', z=360)
    label('珠  江', -5600, river_y(-5600), 620, 'LBL_River', z=0.6)
    label('广州塔', 0, -560, 380, 'LBL_Canton', z=0.6)
    label('珠江新城', 250, 3000, 380, 'LBL_ZJNT')
    label('琶 洲', 5900, 900, 340, 'LBL_Pazhou')
    label('沙 面', -2250, 560, 230, 'LBL_Shamian')
    label('二沙岛', 0, 650, 230, 'LBL_Ersha')

    # ---------- 地图标注贴图层（透明PNG，浮于城市上方）
    for o in list(bpy.data.objects):
        if o.name.startswith('LBL_'):
            bpy.data.objects.remove(o, do_unlink=True)
    img = bpy.data.images.load(os.path.join(ROOT, 'out', 'textures', 'gz_labels.png'))
    lm = bpy.data.materials.new('GZM_LabelLayer'); lm.use_nodes = True
    nt = lm.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes.get('Principled BSDF')
    tex = nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    tex.location = (-400, 200)
    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    bsdf.inputs['Roughness'].default_value = 0.9
    try: lm.surface_render_method = 'DITHERED'
    except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 4700, ZT + 345))
    lo = bpy.context.active_object; lo.name = 'GZM_LabelLayer'
    lo.scale = (29400, 23520, 1.0)
    lo.data.materials.append(lm)
    lo.visible_shadow = False
    lo.parent = root

    # ---------- 场景
    K.world_gradient(0.55, horizon=(0.92, 0.78, 0.58), mid=(0.34, 0.48, 0.60),
                     zenith=(0.10, 0.24, 0.46), zmax=0.36, mid_pos=0.22)
    K.sun(energy=10.0, elev=30, az=-42, color=(1.0, 0.85, 0.66), angle=1.1)
    K.area('Key', (-4000, -6000, 4200), (0, 1200, 60), 18000000, (1.0, 0.88, 0.70), (4000, 2500))
    K.area('Fill', (7000, -2000, 2600), (0, 1200, 40), 7000000, (0.55, 0.66, 0.95), (3000, 2000))
    K.area('Rim', (0, 9000, 3200), (0, 1800, 80), 10000000, (1.0, 0.60, 0.36), (3000, 2000))
    cam = K.camera((0, 4700, 32000), (0, 4700, 0), lens=50)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 29400
    cam.data.clip_start = 1.0
    cam.data.clip_end = 60000
    K.settings(3000, 2200, samples=48, exposure=-0.05, look='AgX - High Contrast',
               mist=(24000, 60000, (0.80, 0.70, 0.56), 0.18))
    out = os.path.join(NEW, 'guangzhou_metro.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))

main()
