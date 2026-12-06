"""广州主城区三维地图 v2 —— 真实底图 + 3D 体量
30×24 km，坐标原点为广州塔；底图使用 Esri World Street Map z14 拼接（已在 out/textures 固化）。
建筑按 150 m 网格从底图颜色识别水域/绿地后程序化填充，中心 CBD 复用已建成的 7 栋精细塔楼。
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD-逐栋精细版/out/models'
NEW = os.path.join(ROOT, 'out', 'models')
X0, X1 = -18000.0, 12000.0
Y0, Y1 = -10000.0, 14000.0
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
MAP_W, MAP_H = X1 - X0, Y1 - Y0

def append_coll(path, name, loc):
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
    root.location = (loc[0], loc[1], loc[2])
    return c

def main():
    reset_scene()
    coll = new_collection('GZ_BASEMAP')
    root = add_root('GZ_BASEMAP_ROOT', coll)

    # ---------- 真实底图地面
    img = bpy.data.images.load(os.path.join(ROOT, 'out', 'textures', 'gz_basemap_esri.jpg'))
    mat = bpy.data.materials.new('GZM_Basemap'); mat.use_nodes = True
    nt = mat.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes['Principled BSDF']
    tex = nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    tex.location = (-400, 200)
    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    try:
        links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 0.28
    except Exception as e: print('emit fail', e)
    bsdf.inputs['Roughness'].default_value = 0.92
    bpy.ops.mesh.primitive_plane_add(size=1, location=(CX, CY, 0))
    g = bpy.context.active_object; g.name = 'GZM_Basemap'
    g.scale = (MAP_W, MAP_H, 1)
    g.data.materials.append(mat); g.parent = root
    g.visible_shadow = True

    # ---------- 底图颜色采样（识别水域/绿地/道路）
    arr = np.load(os.path.join(ROOT, 'out', 'textures', 'gz_basemap_colors.npy'))
    IH, IW = arr.shape[:2]
    def sample(x, y):
        c = int((x - X0) / MAP_W * IW); r = int((Y1 - y) / MAP_H * IH)
        c = max(2, min(IW - 3, c)); r = max(2, min(IH - 3, r))
        return arr[r-1:r+2, c-1:c+2].reshape(-1, 3).mean(0)
    def is_water(p): return p[2] > p[0] + 12 and p[2] > 170
    def is_green(p): return p[1] - p[0] > 4 and p[1] > 145 and p[2] < 205
    def is_road(p): return p[0] - p[1] > 38 and p[1] - p[2] > 10

    # ---------- 建筑体量
    pals = [
        (0.92, 0.88, 0.78), (0.82, 0.78, 0.68), (0.72, 0.78, 0.80),
        (0.84, 0.60, 0.46), (0.96, 0.92, 0.82), (0.74, 0.46, 0.36),
        (0.58, 0.66, 0.64),
    ]
    mats = [HM.pbr('GZM_Bld%d' % i, p, rough=0.72, bevel=0.02,
                   color2=tuple(c * 0.88 for c in p), color_scale=2.2, color_detail=3) for i, p in enumerate(pals)]
    builders = [Builder('GZM_BldMesh%d' % i, mats[i]) for i in range(len(mats))]
    rnd = random.Random(20261207)
    clusters = [(0, 1900, 250, 2400, 2400), (2800, 3200, 105, 1900, 1900),
                (5000, 500, 95, 1900, 1900), (-2600, 2500, 48, 1900, 1900),
                (-7200, 900, 36, 2200, 2200), (1100, 7800, 85, 2300, 2300),
                (9000, 2200, 68, 2400, 2400), (0, -3600, 48, 2400, 2400),
                (5200, -6800, 36, 3200, 3200)]
    towers = [(0, 0), (-92, 1916), (167, 1909), (29, 4604), (-350, 2161), (-650, 2921), (500, 2111)]
    def near_tower(x, y, r=300):
        for tx, ty in towers:
            if abs(x - tx) < r and abs(y - ty) < r: return True
        return False
    cell = 300.0
    count = 0
    for y0 in np.arange(Y0 + cell * 0.5, Y1, cell):
        for x0 in np.arange(X0 + cell * 0.5, X1, cell):
            x, y = float(x0), float(y0)
            if near_tower(x, y, 260): continue
            p = sample(x, y)
            if is_water(p) or is_green(p) or is_road(p): continue
            k = 0.0
            for cx, cy, peak, sx, sy in clusters:
                k = max(k, peak * max(0.0, 1 - math.hypot((x - cx) / sx, (y - cy) / sy)))
            prob = 0.94 if k > 40 else 0.78
            if rnd.random() > prob: continue
            h = min(150.0, max(7.0, (5.0 + k) * rnd.uniform(0.35, 0.65)))
            bw = rnd.uniform(215, 255); bd = bw * rnd.uniform(0.82, 1.12)
            mi = rnd.randrange(len(mats))
            builders[mi].box(x, y, 0.0, bw, bd, h, rot=rnd.uniform(0, 1.57))
            count += 1
    for b in builders: b.build(coll, root)
    print('BUILDINGS', count)

    # ---------- 中心精细塔楼
    append_coll(os.path.join(OLD, '00_广州塔_600m.blend'), 'CantonTower', (0, 0, 0))
    for fn, cid, loc in [('pano_ifc.blend', 'IFC_West_Tower', (-92, 1916, 0)),
                         ('pano_ctf.blend', 'CTF_East_Tower', (167, 1909, 0)),
                         ('pano_citic.blend', 'CITIC_Plaza', (29, 4604, 0)),
                         ('pano_prt.blend', 'PRT_Tower', (-350, 2161, 0)),
                         ('pano_gs.blend', 'Guangsheng_Tower', (-650, 2921, 0)),
                         ('pano_lt.blend', 'Leatop_Tower', (500, 2111, 0))]:
        append_coll(os.path.join(NEW, fn), cid, loc)

    # ---------- 外围高层
    glass = HM.pbr('GZM_Glass', (0.12, 0.20, 0.23), rough=0.22, metal=0.25, bevel=0.02)
    crown = HM.pbr('GZM_Crown', (0.55, 0.52, 0.46), rough=0.55, bevel=0.02)
    gb = Builder('GZM_GTower', glass); cb = Builder('GZM_GCrown', crown)
    extra = [(300, 2450, 300, 44, 44), (950, 2800, 270, 40, 40), (-1250, 3000, 210, 38, 38),
             (1800, 2250, 240, 42, 42), (2350, 3300, 190, 36, 36), (-450, 3650, 175, 32, 32),
             (1200, 4050, 220, 38, 38), (2600, 1800, 185, 34, 34), (-2200, 2450, 155, 32, 32),
             (3000, 3550, 165, 32, 32)]
    for x, y, h, w, d in extra:
        gb.box(x, y, 0, w, d, h)
        cb.box(x, y, h - 2.0, w * 0.9, d * 0.9, 4.0)
    gb.build(coll, root); cb.build(coll, root)

    # ---------- 标题/比例尺/版权图层
    tpath = os.path.join(ROOT, 'out', 'textures', 'gz_map_title.png')
    if os.path.exists(tpath):
        timg = bpy.data.images.load(tpath)
        tm = bpy.data.materials.new('GZM_Title'); tm.use_nodes = True
        tn = tm.node_tree.nodes; tl = tm.node_tree.links
        tb = tn['Principled BSDF']
        tt = tn.new('ShaderNodeTexImage'); tt.image = timg; tt.interpolation = 'Cubic'
        tl.new(tt.outputs['Color'], tb.inputs['Base Color'])
        tl.new(tt.outputs['Alpha'], tb.inputs['Alpha'])
        tb.inputs['Roughness'].default_value = 0.9
        bpy.ops.mesh.primitive_plane_add(size=1, location=(-13500, -8600, 420))
        to = bpy.context.active_object; to.name = 'GZM_Title'
        to.scale = (7200, 2250, 1); to.data.materials.append(tm)
        to.visible_shadow = False; to.parent = root

    # ---------- 场景/相机
    K.world_gradient(0.55, horizon=(0.94, 0.90, 0.80), mid=(0.62, 0.72, 0.82),
                     zenith=(0.30, 0.48, 0.70), zmax=0.30, mid_pos=0.35)
    K.sun(energy=6.5, elev=46, az=-38, color=(1.0, 0.88, 0.72), angle=1.1)
    K.area('Key', (-6000, -7000, 5000), (0, 2000, 40), 22000000, (1.0, 0.90, 0.72), (5000, 3500))
    K.area('Fill', (6000, -2000, 3000), (0, 2000, 20), 8000000, (0.55, 0.70, 1.0), (3500, 2500))
    cam = K.camera((CX, CY, 32000), (CX, CY, 0), lens=50)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 30000
    cam.data.clip_end = 60000
    K.settings(2400, 1920, samples=24, exposure=0.0, look='AgX - Medium High Contrast')
    bpy.context.scene.cycles.use_denoising = False
    out = os.path.join(NEW, 'guangzhou_map.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))

main()
