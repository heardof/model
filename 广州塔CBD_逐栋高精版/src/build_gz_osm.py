"""广州主城区三维地图 v3 —— 真实 Esri 底图 + OpenStreetMap 真实建筑轮廓。
30×24 km，原点广州塔；建筑轮廓来自 OSM 广东 extract，经 bbox 过滤与 RDP 简化。
"""
import bpy, sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root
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
    coll = new_collection('GZ_OSM')
    root = add_root('GZ_OSM_ROOT', coll)

    # ---------- 真实底图地面
    img = bpy.data.images.load(os.path.join(ROOT, 'out', 'textures', 'gz_basemap_esri.jpg'))
    mat = bpy.data.materials.new('GZM_Basemap'); mat.use_nodes = True
    nt = mat.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes['Principled BSDF']
    tex = nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    try:
        links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 0.05
    except Exception: pass
    bsdf.inputs['Roughness'].default_value = 0.92
    bpy.ops.mesh.primitive_plane_add(size=1, location=(CX, CY, 0))
    g = bpy.context.active_object; g.name = 'GZM_Basemap'
    g.scale = (MAP_W, MAP_H, 1); g.data.materials.append(mat)
    g.parent = root

    # ---------- OSM 建筑
    pals = [
        (0.78, 0.74, 0.64), (0.68, 0.64, 0.55), (0.58, 0.64, 0.66),
        (0.72, 0.52, 0.40), (0.84, 0.80, 0.70), (0.62, 0.38, 0.30),
        (0.48, 0.56, 0.54),
    ]
    mats = [HM.pbr('GZM_O%d' % i, p, rough=0.74, bevel=0.02,
                   color2=tuple(c * 0.88 for c in p), color_scale=2.2, color_detail=3) for i, p in enumerate(pals)]
    verts = []; faces = []; fmats = []
    rnd = random.Random(20261207)
    clusters = [(0, 1900, 230, 2400, 2400), (2800, 3200, 95, 1900, 1900),
                (5000, 500, 85, 1900, 1900), (-2600, 2500, 45, 1900, 1900),
                (-7200, 900, 32, 2200, 2200), (1100, 7800, 75, 2300, 2300),
                (9000, 2200, 60, 2400, 2400), (0, -3600, 42, 2400, 2400),
                (5200, -6800, 30, 3200, 3200)]
    towers = [(0, 0), (-92, 1916), (167, 1909), (29, 4604), (-350, 2161), (-650, 2921), (500, 2111)]
    def near_tower(x, y, r=280):
        for tx, ty in towers:
            if (x - tx) ** 2 + (y - ty) ** 2 < r * r: return True
        return False
    n = 0; skipped = 0
    with open(os.path.join(ROOT, 'out', 'data', 'gz_buildings.jsonl')) as f:
        for line in f:
            d = json.loads(line); pts = d['p'][:-1]; ar = d['a']
            cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
            if near_tower(cx, cy, 300): skipped += 1; continue
            if cx < X0 or cx > X1 or cy < Y0 or cy > Y1: continue
            k = 0.0
            for ccx, ccy, peak, sx, sy in clusters:
                k = max(k, peak * max(0.0, 1 - math.hypot((cx - ccx) / sx, (cy - ccy) / sy)))
            h = d['h']
            if h is None:
                if ar > 2500: h = rnd.uniform(7, 16)          # 商场/厂房
                elif ar > 800: h = 10 + k * 0.35 + rnd.uniform(0, 8)
                else: h = 9 + k * 0.55 + rnd.uniform(0, 14)
            est = d['h'] is None
            h = max(4.0, min(400.0, float(h)))
            if est: h = min(320.0, h * 1.45)
            base = len(verts)
            ring = [(p[0], p[1], 0.0) for p in pts] + [(p[0], p[1], h) for p in pts]
            verts.extend(ring)
            nv = len(pts)
            # sides
            for i in range(nv):
                j = (i + 1) % nv
                faces.append((base + i, base + j, base + nv + j, base + nv + i))
                fmats.append(0 if h < 30 else (1 if h < 70 else (2 if h < 140 else 3)))
            # top ngon
            faces.append(tuple(base + nv + i for i in range(nv)))
            fmats.append(rnd.choice((4,4,4,5,6)) if h < 120 else rnd.choice((4,5,6)))
            n += 1
    print('OSM BUILDINGS', n, 'skipped_near_towers', skipped)
    me = bpy.data.meshes.new('GZM_OSM_Mesh')
    me.from_pydata(verts, [], faces)
    me.update()
    for m in mats: me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.material_index = fmats[i]
        if len(p.vertices) > 4: p.use_smooth = False
    ob = bpy.data.objects.new('GZM_OSM_Buildings', me)
    coll.objects.link(ob); ob.parent = root

    # ---------- 精细塔楼
    append_coll(os.path.join(OLD, '00_广州塔_600m.blend'), 'CantonTower', (0, 0, 0))
    for fn, cid, loc in [('pano_ifc.blend', 'IFC_West_Tower', (-92, 1916, 0)),
                         ('pano_ctf.blend', 'CTF_East_Tower', (167, 1909, 0)),
                         ('pano_citic.blend', 'CITIC_Plaza', (29, 4604, 0)),
                         ('pano_prt.blend', 'PRT_Tower', (-350, 2161, 0)),
                         ('pano_gs.blend', 'Guangsheng_Tower', (-650, 2921, 0)),
                         ('pano_lt.blend', 'Leatop_Tower', (500, 2111, 0))]:
        append_coll(os.path.join(NEW, fn), cid, loc)

    # ---------- 标题层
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

    K.world_gradient(0.55, horizon=(0.94, 0.90, 0.80), mid=(0.62, 0.72, 0.82),
                     zenith=(0.30, 0.48, 0.70), zmax=0.30, mid_pos=0.35)
    K.sun(energy=5.2, elev=45, az=-46, color=(1.0, 0.88, 0.72), angle=1.2)
    K.area('Key', (-6000, -7000, 5000), (0, 2000, 40), 10000000, (1.0, 0.90, 0.72), (5000, 3500))
    K.area('Fill', (6000, -2000, 3000), (0, 2000, 20), 4000000, (0.55, 0.70, 1.0), (3500, 2500))
    cam = K.camera((CX, CY, 32000), (CX, CY, 0), lens=50)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 30000; cam.data.clip_end = 60000
    K.settings(2400, 1920, samples=24, exposure=-0.35, look='AgX - High Contrast')
    bpy.context.scene.cycles.use_denoising = False
    for im in bpy.data.images:
        try: im.pack()
        except Exception: pass
    out = os.path.join(NEW, 'guangzhou_osm.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects), 'verts', len(verts))

main()
