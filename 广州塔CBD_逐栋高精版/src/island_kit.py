"""二沙岛 / 珠江 地形与景观构件：岛体、岸线、江面、环岛路、行道树。"""
import bpy, math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import Builder, reset_scene, new_collection, add_root
import hero_mat as HM
import tree_kit

# ---------------------------------------------------------------- materials
def M():
    return dict(
        grass=HM.pbr('IK_Grass', (0.050, 0.076, 0.036), rough=0.86, bump=0.30, bump_scale=7, bevel=0.0, color2=(0.078, 0.098, 0.048), color_scale=0.55, color_detail=4),
        grass2=HM.pbr('IK_Grass2', (0.058, 0.086, 0.044), rough=0.85, bump=0.32, bump_scale=9, bevel=0.0, color2=(0.092, 0.108, 0.055), color_scale=0.5, color_detail=4),
        pave=HM.pbr('IK_Pave', (0.355, 0.345, 0.320), rough=0.62, bump=0.22, bump_scale=12, bevel=0.02, color2=(0.300, 0.292, 0.272), color_scale=1.6, color_detail=3),
        road=HM.pbr('IK_Road', (0.043, 0.045, 0.049), rough=0.68, bump=0.16, bump_scale=10, bevel=0.0),
        line=HM.pbr('IK_Line', (0.62, 0.60, 0.55), rough=0.6, bevel=0.0),
        prom=HM.pbr('IK_Prom', (0.255, 0.245, 0.225), rough=0.68, bump=0.20, bump_scale=14, bevel=0.02),
        cope=HM.pbr('IK_Cope', (0.335, 0.325, 0.305), rough=0.5, bevel=0.03, bump=0.10, bump_scale=26),
        wall=HM.pbr('IK_Seawall', (0.20, 0.195, 0.185), rough=0.62, bevel=0.02, bump=0.22, bump_scale=6),
        water=HM.pbr('IK_Water', (0.016, 0.030, 0.038), rough=0.105, metal=0.0, bevel=0.0, bump=0.05, bump_scale=2.4),
        sand=HM.pbr('IK_Sand', (0.40, 0.375, 0.330), rough=0.78, bump=0.25, bump_scale=18),
        trunk=HM.pbr('IK_Trunk', (0.085, 0.062, 0.038), rough=0.88, bump=0.35),
        leaf=HM.pbr('IK_Leaf', (0.032, 0.083, 0.028), rough=0.78, bump=0.5, bump_scale=5),
    )

# ---------------------------------------------------------------- island outline
class Outline:
    """elongated island: rectangle core + elliptical caps."""
    def __init__(self, x0, x1, yc, halfw, cap=0.10):
        self.x0, self.x1, self.yc, self.hw, self.cap = x0, x1, yc, halfw, cap

    def w(self, u):
        u = min(1.0, max(0.0, u))
        c = self.cap
        if u < c:
            return self.hw * math.sqrt(max(0.0, 1 - ((c - u) / c) ** 2))
        if u > 1 - c:
            return self.hw * math.sqrt(max(0.0, 1 - ((u - (1 - c)) / c) ** 2))
        return self.hw

    def edge(self, u, side, inset=0.0):
        x = self.x0 + (self.x1 - self.x0) * u
        return (x, self.yc + side * (self.w(u) - inset))

def island_body(coll, root, o, mat, ztop=3.2, zbot=-4.0, n=90, pave=True, m=None):
    """岛体：顶面 + 侧壁 + 花岗岩压顶，岛内草坪/铺装。"""
    m = m or M()
    b = Builder('IS_Body', mat['wall'])
    pts_n = [o.edge(i / n, 1) for i in range(n + 1)]
    pts_s = [o.edge(i / n, -1) for i in range(n + 1)]
    for i in range(n):
        b.quad((pts_s[i][0], pts_s[i][1], zbot), (pts_s[i + 1][0], pts_s[i + 1][1], zbot),
               (pts_s[i + 1][0], pts_s[i + 1][1], ztop), (pts_s[i][0], pts_s[i][1], ztop))
        b.quad((pts_n[i + 1][0], pts_n[i + 1][1], zbot), (pts_n[i][0], pts_n[i][1], zbot),
               (pts_n[i][0], pts_n[i][1], ztop), (pts_n[i + 1][0], pts_n[i + 1][1], ztop))
    # end caps
    for k in (0, n):
        s, t = pts_s[k], pts_n[k]
        b.quad((s[0], s[1], zbot), (t[0], t[1], zbot), (t[0], t[1], ztop), (s[0], s[1], ztop), flip=(k == n))
    b.build(coll, root)
    # green top (slightly inset so the coping reads)
    b = Builder('IS_Top', mat['grass'])
    for i in range(n):
        sn, sn2 = o.edge(i / n, -1, 2.4), o.edge((i + 1) / n, -1, 2.4)
        nn, nn2 = o.edge(i / n, 1, 2.4), o.edge((i + 1) / n, 1, 2.4)
        b.quad((sn[0], sn[1], ztop + 0.02), (sn2[0], sn2[1], ztop + 0.02),
               (nn2[0], nn2[1], ztop + 0.02), (nn[0], nn[1], ztop + 0.02))
    b.build(coll, root)
    # coping ring
    b = Builder('IS_Cope', mat['cope'])
    for i in range(n):
        for side in (-1, 1):
            a0 = o.edge(i / n, side)
            a1 = o.edge((i + 1) / n, side)
            am0 = o.edge(i / n, side, 3.6)
            am1 = o.edge((i + 1) / n, side, 3.6)
            b.quad((a0[0], a0[1], ztop + 0.14), (a1[0], a1[1], ztop + 0.14),
                   (am1[0], am1[1], ztop + 0.14), (am0[0], am0[1], ztop + 0.14))
            b.quad((a0[0], a0[1], ztop), (a1[0], a1[1], ztop),
                   (a1[0], a1[1], ztop + 0.14), (a0[0], a0[1], ztop + 0.14))
    b.build(coll, root)
    return pts_n, pts_s

def ring_road(coll, root, o, m, ztop=3.2, width=13.0, inset=30.0, spine_y=None):
    """环岛路 + 中线；路面随岛形收放。"""
    n = 84
    b = Builder('IS_Road', m['road'])
    for side in (-1, 1):
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            a0 = o.edge(u0, side, inset)
            a1 = o.edge(u1, side, inset)
            x0, y0 = a0; x1, y1 = a1
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * side, dx / L * side
            # normal pointing into the island
            if (nx * (o.yc - y0) + ny * 0) < 0:
                pass
            hw = width / 2
            b.quad((x0 - nx * hw, y0 - ny * hw, ztop + 0.06), (x1 - nx * hw, y1 - ny * hw, ztop + 0.06),
                   (x1 + nx * hw, y1 + ny * hw, ztop + 0.06), (x0 + nx * hw, y0 + ny * hw, ztop + 0.06))
    # 中线
    b.build(coll, root)
    b = Builder('IS_RoadLine', m['line'])
    for side in (-1, 1):
        for i in range(n):
            a0 = o.edge(i / n, side, inset)
            a1 = o.edge((i + 1) / n, side, inset)
            b.beam((a0[0], a0[1], ztop + 0.07), (a1[0], a1[1], ztop + 0.07), w=0.22, h=0.012)
    b.build(coll, root)

def walkway(coll, root, o, m, ztop=3.2, width=5.0, inset=14.0):
    b = Builder('IS_Walk', m['pave'])
    n = 84
    for side in (-1, 1):
        for i in range(n):
            a0 = o.edge(i / n, side, inset)
            a1 = o.edge((i + 1) / n, side, inset)
            x0, y0 = a0; x1, y1 = a1
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            hw = width / 2
            b.quad((x0 - nx * hw, y0 - ny * hw, ztop + 0.10), (x1 - nx * hw, y1 - ny * hw, ztop + 0.10),
                   (x1 + nx * hw, y1 + ny * hw, ztop + 0.10), (x0 + nx * hw, y0 + ny * hw, ztop + 0.10))
    b.build(coll, root)

def riverside_trees(coll, root, o, m, ztop=3.2, inset=7.0, step=34, seed=11, h=(9, 14)):
    rnd = random.Random(seed)
    tb = Builder('IS_TreeTrunk', m['trunk']); lb = Builder('IS_TreeLeaf', m['leaf'])
    L = o.x1 - o.x0
    count = int(L / step)
    for i in range(count):
        u = (i + 0.5) / count
        for side in (-1, 1):
            p = o.edge(u, side, inset + rnd.uniform(0, 3))
            tree_kit.tree(tb, lb, p[0], p[1], rnd.uniform(*h), rnd, z0=ztop)
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)

def park_trees(coll, root, m, pts, seed=21):
    rnd = random.Random(seed)
    tb = Builder('IS_ParkTrunk', m['trunk']); lb = Builder('IS_ParkLeaf', m['leaf'])
    for x, y, h in pts:
        tree_kit.tree(tb, lb, x, y, h, rnd)
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)

def water(coll, root, size=14000, z=0.0):
    m = M()['water']
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    o = bpy.context.active_object; o.name = 'IK_River'; o.data.materials.append(m)
    if root: o.parent = root
    return o

def bank(coll, root, name, y0, y1, ztop=3.2, x0=-7000, x1=7000, m=None, edge_y=None):
    """江岸地块：矩形板 + 临水侧压顶与挡墙。"""
    m = m or M()
    b = Builder(name + '_Body', m['grass2'])
    b.box((x0 + x1) / 2, (y0 + y1) / 2, -3.0, x1 - x0, abs(y1 - y0), 3.0 + ztop)
    b.build(coll, root)
    if edge_y is not None:
        b = Builder(name + '_Wall', m['wall'])
        b.box(0, edge_y + (4.0 if y1 > y0 else -4.0), 0.0, x1 - x0, 8.0, ztop + 0.2)
        b.build(coll, root)
        b = Builder(name + '_Cope', m['cope'])
        b.box(0, edge_y + (2.0 if y1 > y0 else -2.0), ztop + 0.2, x1 - x0, 4.0, 0.3)
        b.build(coll, root)

def bank_detail(coll, root, m, y_edge, side, ztop=3.2, x0=-7000, x1=7000, prom=22.0, roadw=26.0):
    """临江岸线：亲水步道 + 栏杆带 + 行道树 + 滨江路。side=+1 表示地块在 +y 方向（岸线在 y_edge）。"""
    b = Builder('BK_Prom', m['prom'])
    b.box(0, y_edge + side * prom / 2, ztop + 0.05, x1 - x0, prom, 0.16)
    b.build(coll, root)
    b = Builder('BK_Road', m['road'])
    b.box(0, y_edge + side * (prom + roadw / 2 + 6), ztop + 0.02, x1 - x0, roadw, 0.14)
    b.build(coll, root)
    b = Builder('BK_Line', m['line'])
    b.box(0, y_edge + side * (prom + roadw / 2 + 6), ztop + 0.10, x1 - x0, 0.2, 0.012)
    b.build(coll, root)
    b = Builder('BK_Rail', m['cope'])
    for x in range(int(x0), int(x1), 4):
        b.box(x, y_edge + side * 1.0, ztop + 0.2, 0.10, 0.10, 1.1)
    b.box(0, y_edge + side * 1.0, ztop + 1.25, x1 - x0, 0.12, 0.10)
    b.build(coll, root)

def bank_trees(coll, root, m, y, x0, x1, step=42, seed=31, h=(10, 16), jitter=6, ztop=0.0):
    rnd = random.Random(seed)
    tb = Builder('BK_Trunk', m['trunk']); lb = Builder('BK_Leaf', m['leaf'])
    for x in range(int(x0), int(x1), step):
        tree_kit.tree(tb, lb, x + rnd.uniform(-jitter, jitter), y + rnd.uniform(-jitter, jitter), rnd.uniform(*h), rnd, z0=ztop)
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)

def grove(coll, root, m, o, exclude, count=170, seed=41, ztop=3.2):
    """岛内成片林地：网格抖动布点，避开建筑场地矩形。"""
    rnd = random.Random(seed)
    tb = Builder('IS_GroveTrunk', m['trunk']); lb = Builder('IS_GroveLeaf', m['leaf'])
    placed = 0; tries = 0
    while placed < count and tries < count * 12:
        tries += 1
        u = rnd.uniform(0.03, 0.97)
        sd = rnd.choice((-1, 1))
        w = o.w(u)
        y = o.yc + sd * rnd.uniform(12, max(14, w - 12))
        x = o.x0 + (o.x1 - o.x0) * u
        skip = False
        for ex0, ex1, ey0, ey1 in exclude:
            if ex0 - 14 < x < ex1 + 14 and ey0 - 14 < y < ey1 + 14:
                skip = True; break
        if skip:
            continue
        tree_kit.tree(tb, lb, x, y, rnd.uniform(8, 17), rnd, z0=ztop)
        placed += 1
    tb.build(coll, root, smooth=True); lb.build(coll, root, smooth=True)
    print('GROVE', placed)

def urban_fabric(coll, root, m, x0, x1, y0, y1, avoid=(), seed=61, cell=78, hmin=10, hmax=58,
                 streets_x=(), streets_y=(), street_half=15):
    """滨江街区肌理：抖动网格 + 多材质 + 高矮错落 + 轻微转角。"""
    rnd = random.Random(seed)
    pal = [
        HM.pbr('UF_A', (0.62, 0.58, 0.50), rough=0.70, bump=0.22, bump_scale=16, bevel=0.02,
               color2=(0.54, 0.50, 0.43), color_scale=1.3),
        HM.pbr('UF_B', (0.50, 0.26, 0.15), rough=0.66, bump=0.22, bump_scale=16, bevel=0.02,
               color2=(0.40, 0.20, 0.11), color_scale=1.4),
        HM.pbr('UF_C', (0.58, 0.44, 0.23), rough=0.66, bump=0.22, bump_scale=16, bevel=0.02,
               color2=(0.50, 0.37, 0.19), color_scale=1.4),
        HM.pbr('UF_D', (0.24, 0.33, 0.42), rough=0.55, bump=0.18, bump_scale=18, bevel=0.02,
               color2=(0.18, 0.26, 0.34), color_scale=1.3),
        HM.pbr('UF_E', (0.40, 0.17, 0.13), rough=0.64, bump=0.22, bump_scale=16, bevel=0.02,
               color2=(0.32, 0.13, 0.10), color_scale=1.4),
        HM.pbr('UF_F', (0.31, 0.34, 0.25), rough=0.70, bump=0.20, bump_scale=16, bevel=0.02,
               color2=(0.25, 0.28, 0.20), color_scale=1.3),
        HM.pbr('UF_G', (0.36, 0.38, 0.40), rough=0.60, bump=0.18, bump_scale=18, bevel=0.02,
               color2=(0.29, 0.31, 0.34), color_scale=1.2),
        HM.pbr('UF_H', (0.68, 0.62, 0.48), rough=0.68, bump=0.20, bump_scale=18, bevel=0.02,
               color2=(0.60, 0.54, 0.41), color_scale=1.3),
        HM.pbr('UF_I', (0.15, 0.16, 0.18), rough=0.50, bump=0.18, bump_scale=18, bevel=0.02),
        HM.pbr('UF_J', (0.22, 0.31, 0.32), rough=0.60, bump=0.20, bump_scale=16, bevel=0.02,
               color2=(0.17, 0.25, 0.26), color_scale=1.3),
    ]
    groups = [Builder('UF_%d' % i, pal[i]) for i in range(len(pal))]
    trim_cols = [(0.46, 0.43, 0.37), (0.33, 0.16, 0.09), (0.42, 0.32, 0.17), (0.16, 0.23, 0.30),
                 (0.26, 0.10, 0.08), (0.20, 0.23, 0.17), (0.24, 0.26, 0.28), (0.50, 0.46, 0.35),
                 (0.09, 0.10, 0.11), (0.15, 0.22, 0.23)]
    trims_g = [Builder('UF_Trim_%d' % i, HM.pbr('UF_T%d' % i, trim_cols[i], rough=0.80, bevel=0.01))
               for i in range(len(pal))]
    roofs = [Builder('UF_Roof_%d' % i, pal[i]) for i in range(len(pal))]
    glow = Builder('UF_Win', HM.lit('UF_Glow', (1.0, 0.72, 0.44), 2.0))
    winG = Builder('UF_WinGlass', HM.pbr('UF_WG', (0.085, 0.105, 0.120), rough=0.10, metal=0.25,
                                         emission=(0.02, 0.025, 0.03), strength=0.15))
    pilG = Builder('UF_Pilaster', HM.pbr('UF_PL', (0.72, 0.70, 0.64), rough=0.75, bevel=0.01))
    ny = int((y1 - y0) // cell); nx = int((x1 - x0) // cell)
    for i in range(nx):
        for j in range(ny):
            cx = x0 + (i + 0.5) * cell + rnd.uniform(-cell * 0.18, cell * 0.18)
            cy = y0 + (j + 0.5) * cell + rnd.uniform(-cell * 0.18, cell * 0.18)
            skip = False
            for ax0, ax1, ay0, ay1 in avoid:
                if ax0 - 20 < cx < ax1 + 20 and ay0 - 20 < cy < ay1 + 20:
                    skip = True; break
            if skip:
                continue
            w = cell * rnd.uniform(0.44, 0.78); d = cell * rnd.uniform(0.44, 0.78)
            for sx in streets_x:
                if abs(cx - sx) < street_half + w * 0.5: skip = True; break
            if not skip:
                for sy in streets_y:
                    if abs(cy - sy) < street_half + d * 0.5: skip = True; break
            if skip:
                continue
            h = rnd.uniform(hmin, hmax)
            if rnd.random() < 0.10:
                h *= 1.8
            rot = rnd.uniform(-0.10, 0.10)
            k = rnd.randrange(len(pal))
            groups[k].box(cx, cy, 3.2, w, d, h, rot=rot)
            # 立面窗列：四向各排竖向玻璃条（读成开窗/窗墙，避免纯色盒子）
            ca, sa = math.cos(rot), math.sin(rot)
            nwx = max(2, int(w / 8.5)); nwy = max(2, int(d / 8.5))
            wh = h * 0.80
            for s in (1, -1):
                for t in range(nwx):
                    ly = -d * 0.42 + (t + 0.5) * (d * 0.84) / nwx
                    px, py = s * (w * 0.5 + 0.05), ly
                    winG.box(cx + px * ca - py * sa, cy + px * sa + py * ca, 3.2 + h * 0.11,
                             0.10, d * 0.84 / nwx * 0.52, wh, rot=rot)
                for t in range(nwy):
                    lx = -w * 0.42 + (t + 0.5) * (w * 0.84) / nwy
                    px, py = lx, s * (d * 0.5 + 0.05)
                    winG.box(cx + px * ca - py * sa, cy + px * sa + py * ca, 3.2 + h * 0.11,
                             w * 0.84 / nwy * 0.52, 0.10, wh, rot=rot)
            trims_g[k].box(cx, cy, 3.2 + h, w * 0.94, d * 0.94, 1.1, rot=rot)
            if rnd.random() < 0.45:
                roofs[rnd.randrange(len(pal))].box(cx, cy, 3.2 + h + 1.7, w * 0.82, d * 0.82, 2.4, rot=rot)
            if rnd.random() < 0.55:
                for k in range(int(h // 9)):
                    if rnd.random() < 0.3:
                        glow.box(cx, cy - d / 2 - 0.15, 3.2 + 4 + k * 9, w * 0.55, 0.3, 2.6, rot=rot)
    for g in groups:
        g.build(coll, root)
    for t in trims_g:
        t.build(coll, root)
    for r in roofs:
        r.build(coll, root)
    glow.build(coll, root)
    winG.build(coll, root)
