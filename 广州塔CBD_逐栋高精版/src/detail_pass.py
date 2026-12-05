"""通用塔楼细部补强：塔冠栏杆 / 屋面设备 / 四角收分包边 / 入口雨棚 / 顶部桅杆。
   在 build_cbd / build_cbd_extra / build_cbd_extra2 的 main() 里、fn() 之后调用。
"""
import bpy, math
from detail_lib import Builder
import hero_mat as HM


def _bbox(coll):
    import mathutils
    objs = [o for o in coll.objects if o.type == 'MESH']
    if not objs:
        return None
    info = {}
    for o in objs:
        pts = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
        dx = max(p.x for p in pts) - min(p.x for p in pts)
        dy = max(p.y for p in pts) - min(p.y for p in pts)
        dz = max(p.z for p in pts) - min(p.z for p in pts)
        info[o.name] = (dx * dy, max(p.z for p in pts), pts, dz)
    # 主体＝「高度×水平面积」最大的壳（排除细长桅杆与低矮广场板）
    main = max(info.items(), key=lambda kv: kv[1][0] * kv[1][3])
    area0, ztop, _, _ = main[1]
    keep = [o for o in objs if info[o.name][3] >= ztop * 0.5 and info[o.name][1] <= ztop + 0.6]
    xs, ys, zs = [], [], []
    for o in keep:
        for p in info[o.name][2]:
            xs.append(p.x); ys.append(p.y); zs.append(p.z)
    zt = min(ztop, max(zs))
    band = max(3.0, (zt - min(zs)) * 0.05)
    tx = [p.x for o in keep for p in info[o.name][2] if p.z >= zt - band]
    ty = [p.y for o in keep for p in info[o.name][2] if p.z >= zt - band]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), zt,
            (max(tx) - min(tx)) / 2, (max(ty) - min(ty)) / 2)


def add_from_scene(style='tower'):
    coll = None
    for c in bpy.context.scene.collection.children:
        if len(c.objects) > 3:
            coll = c; break
    if coll is None:
        return
    root = None
    for o in coll.objects:
        if o.type == 'EMPTY' and o.parent is None:
            root = o; break
    if root is None:
        root = bpy.data.objects.new(coll.name + '_ROOT', None)
        coll.objects.link(root)
    bb = _bbox(coll)
    if bb is None:
        return
    x0, x1, y0, y1, z0, z1, thx, thy = bb
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    tx, ty = max(2.5, thx * 0.96), max(2.5, thy * 0.96)
    metal = HM.pbr('DP_Metal', (0.60, 0.61, 0.60), rough=0.34, metal=0.75)
    stone = HM.pbr('DP_Stone', (0.58, 0.56, 0.52), rough=0.78)
    roofm = HM.pbr('DP_Roof', (0.30, 0.31, 0.32), rough=0.7)
    glassm = HM.pbr('DP_Canopy', (0.10, 0.13, 0.15), rough=0.10, metal=0.3)

    # 塔冠栏杆（沿顶部轮廓内缩 1.4 m）
    r = Builder('DP_CrownRail', metal)
    tw, td = tx, ty
    n = max(16, int((tw + td) * 2 / 2.6))
    for i in range(n):
        a = 2 * math.pi * i / n
        # 椭圆近似顶部轮廓
        px, py = tw * math.cos(a), td * math.sin(a)
        r.box(cx + px, cy + py, z1 + 0.15, 0.13, 0.13, 1.15)
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        r.beam((cx + tw * math.cos(a0), cy + td * math.sin(a0), z1 + 1.32),
               (cx + tw * math.cos(a1), cy + td * math.sin(a1), z1 + 1.32), 0.09, 0.09)
    r.build(coll, root)

    # 屋面设备房
    eq = Builder('DP_RoofEq', roofm)
    eq.box(cx - tw * 0.28, cy + td * 0.18, z1 + 0.1, tw * 0.42, td * 0.30, 2.6)
    eq.box(cx + tw * 0.30, cy - td * 0.22, z1 + 0.1, tw * 0.30, td * 0.24, 1.8)
    eq.build(coll, root)

    # 四角收分包边（底 → 顶）
    fin = Builder('DP_CornerFin', metal)
    for sx in (-1, 1):
        for sy in (-1, 1):
            fin.beam((cx + sx * (hx - 1.0), cy + sy * (hy - 1.0), z0 + 18),
                     (cx + sx * (tw - 0.6), cy + sy * (td - 0.6), z1 - 1.0), 1.5, 1.5)
    fin.build(coll, root)

    # 入口雨棚（南向）
    can = Builder('DP_Canopy', glassm)
    can.box(cx, cy - hy - 8.0, 8.8, max(18.0, hx * 1.8), 14.0, 0.35)
    cm = Builder('DP_CanopyCol', metal)
    for k in (-1, 0, 1):
        cm.box(cx + k * hx * 0.55, cy - hy - 13.5, 0.0, 0.55, 0.55, 8.8)
    can.build(coll, root)
    cm.build(coll, root)

    # 顶部小桅杆（高于 220 m 的塔）
    if z1 > 220:
        mast = Builder('DP_Mast', metal)
        mast.box(cx, cy, z1 + 0.2, 1.6, 1.6, 9.0)
        mast.box(cx, cy, z1 + 8.4, 0.9, 0.9, 4.0)
        mast.build(coll, root)
