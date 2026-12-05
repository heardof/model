"""广州塔 CBD 逐栋高精建模：幕墙塔楼引擎 + 四座文化/体育建筑专用形体。
所有尺寸单位米，每栋在原点独立建模，root 空物体承载，便于后面放回真实坐标合成。"""
import bpy, math, random
from detail_lib import Builder, new_collection, add_root, chamfer_rect, rounded_rect, notch_rect
import hero_mat as HM
import tree_kit as TK


# ------------------------------------------------------------------ 材质组
def M(key, glass=(0.085, 0.115, 0.145), metal=(0.55, 0.57, 0.60),
      stone=(0.30, 0.28, 0.24), band=(0.62, 0.63, 0.62), white=None, spandrel=(0.42, 0.43, 0.43)):
    st = stone
    return dict(
        glass=HM.pbr(key + '_G', glass, rough=0.13, metal=0.22, bevel=0.02, bump=0.04, bump_scale=26, emission=(0.030, 0.045, 0.065), strength=0.22),
        metal=HM.pbr(key + '_M', metal, rough=0.28, metal=0.72, bevel=0.02, bump=0.06, bump_scale=30),
        band=HM.pbr(key + '_B', band, rough=0.40, metal=0.30, bevel=0.015),
        spandrel=HM.pbr(key + '_Sp', spandrel, rough=0.42, metal=0.30, bevel=0.012, bump=0.05, bump_scale=22),
        stone=HM.pbr(key + '_S', st, rough=0.62, bevel=0.03,
                     color2=(st[0] * 0.72, st[1] * 0.72, st[2] * 0.72), color_scale=1.6, color_detail=4),
        dark=HM.pbr(key + '_D', (0.035, 0.037, 0.040), rough=0.42, metal=0.55),
        lit=HM.lit(key + '_L', (1.0, 0.72, 0.42), 0.35),
        cool=HM.lit(key + '_C', (0.62, 0.74, 0.96), 1.2),
        white=HM.pbr(key + '_W', white or (0.82, 0.82, 0.80), rough=0.48, bevel=0.04,
                     bump=0.05, bump_scale=8),
        red=HM.lit(key + '_R', (1.0, 0.04, 0.02), 10.0),
        leaf=HM.pbr(key + '_Leaf', (0.10, 0.19, 0.055), rough=0.78, bevel=0.0, bump=0.35, bump_scale=6, color2=(0.045, 0.095, 0.025), color_scale=3.0, color_detail=5),
    )


def prof_at(w0, d0, w1, d1, ch, z0, z1):
    def fn(z):
        t = 0.0 if z1 == z0 else max(0.0, min(1.0, (z - z0) / (z1 - z0)))
        w = w0 + (w1 - w0) * t
        d = d0 + (d1 - d0) * t
        return chamfer_rect(w, d, ch)
    return fn


# ------------------------------------------------------------------ 通用塔楼
def tower(coll, root, name, m, tiers, floor_h=4.2, band_th=0.30, mull_sp=3.2,
          podium=None, crown=None, diagrid=False, fins=None, seed=0, lit_ratio=0.05,
          plaza=True, plaza_pad=26):
    rnd = random.Random(seed)
    gb = Builder(name + '_Glass', m['glass'])
    bb = Builder(name + '_Bands', m['spandrel'])
    mb = Builder(name + '_Mull', m['metal'])
    lb = Builder(name + '_Lit', m['lit'])
    cb = Builder(name + '_LitC', m['cool'])
    db = Builder(name + '_Diag', m['metal'])

    for ti, t in enumerate(tiers):
        z0, z1 = t['z0'], t['z1']
        w0, d0, w1, d1 = t['w0'], t['d0'], t['w1'], t['d1']
        ch = t.get('ch', 2.0)
        fn = prof_at(w0, d0, w1, d1, ch, z0, z1)
        p0, p1 = fn(z0), fn(z1)
        # 不透明内衬（阻挡玻璃壳体透光，避免边缘“鬼影”）
        ins = Builder(name + '_In%d' % ti, m['spandrel'])
        ccx = sum(q[0] for q in p0) / len(p0); ccy = sum(q[1] for q in p0) / len(p0)
        p0i = [(ccx + (q[0] - ccx) * 0.94, ccy + (q[1] - ccy) * 0.94) for q in p0]
        p1i = [(ccx + (q[0] - ccx) * 0.94, ccy + (q[1] - ccy) * 0.94) for q in p1]
        ins.tapered(p0i, p1i, z0, z1, cap=True)
        ins.build(coll, root)
        if ti == len(tiers) - 1:
            gb.tapered(p0, p1, z0, z1, cap=True)
        else:
            # 中间段顶部内缩 1% 封口，避免与上一段底面重叠产生透光鬼影
            cx = sum(q[0] for q in p1) / len(p1); cy = sum(q[1] for q in p1) / len(p1)
            p1s = [(cx + (q[0] - cx) * 0.99, cy + (q[1] - cy) * 0.99) for q in p1]
            gb.tapered(p0, p1s, z0, z1, cap=True)
        floors = max(1, int(round((z1 - z0) / floor_h)))
        fh = (z1 - z0) / floors
        for k in range(floors + 1):
            z = z0 + k * fh
            bb.profile_band(fn(z), z, thick=band_th * 0.62, height=0.26)
        # 竖挺
        for e in range(len(p0)):
            a, b = p0[e], p0[(e + 1) % len(p0)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            if L < 1e-6:
                continue
            ux, uy = dx / L, dy / L
            nx, ny = uy, -ux
            cnt = max(2, int(L / mull_sp))
            for k in range(cnt):
                u = (k + 0.5) / cnt
                x, y = a[0] + dx * u, a[1] + dy * u
                mb.box(x - nx * 0.02, y - ny * 0.02, z0, 0.12, 0.12, z1 - z0)
        # 亮窗
        cols = max(4, int(max(w0, d0) / 5.0))
        lb.lit_panels(fn, z0, floors, fh, cols, ratio=lit_ratio * 0.28, seed=seed + ti * 17, warm=True, inset=0.05)
        cb.lit_panels(fn, z0, floors, fh, cols, ratio=lit_ratio * 0.12, seed=seed + ti * 31 + 7, warm=False, inset=0.05)
        if diagrid:
            segs = max(2, floors // 2)
            for i in range(segs):
                za = z0 + (z1 - z0) * i / segs
                zb = z0 + (z1 - z0) * (i + 1) / segs
                pa, pb = fn(za), fn(zb)
                for e in range(len(pa)):
                    a0, a1 = pa[e], pa[(e + 1) % len(pa)]
                    b0, b1 = pb[e], pb[(e + 1) % len(pb)]
                    if i % 2 == 0:
                        db.beam((a0[0], a0[1], za), (b1[0], b1[1], zb), w=0.42, h=0.42)
                    else:
                        db.beam((a1[0], a1[1], za), (b0[0], b0[1], zb), w=0.42, h=0.42)
        if fins and t.get('fins'):
            fz0 = z0 + t.get('fin_from', 0.0)
            for e in range(len(p0)):
                a, b = p0[e], p0[(e + 1) % len(p0)]
                dx, dy = b[0] - a[0], b[1] - a[1]
                L = math.hypot(dx, dy)
                if L < 1e-6:
                    continue
                nx, ny = dy / L, -dx / L
                cx0 = sum(q[0] for q in p0) / len(p0); cy0 = sum(q[1] for q in p0) / len(p0)
                if (a[0] - cx0) * nx + (a[1] - cy0) * ny < 0:
                    nx, ny = -nx, -ny     # 统一朝外
                cnt = max(2, int(L / 2.4))
                for k in range(cnt + 1):
                    u = k / cnt
                    mb.box(a[0] + dx * u + nx * 0.16, a[1] + dy * u + ny * 0.16, fz0,
                           0.18, 0.36, z1 - fz0)

    # 顶板
    top = tiers[-1]
    roof_p = prof_at(top['w0'], top['d0'], top['w1'], top['d1'], top.get('ch', 2.0), top['z0'], top['z1'])(top['z1'])
    db.tapered(roof_p, [(x * 0.98, y * 0.98) for x, y in roof_p], top['z1'], top['z1'] + 0.06, cap=True)
    gb.build(coll, root)
    bb.build(coll, root)
    mb.build(coll, root)
    lb.build(coll, root)
    cb.build(coll, root)
    db.build(coll, root)

    # 裙房
    if podium:
        pw, pd, ph = podium.get('w'), podium.get('d'), podium.get('h', 22)
        ps = Builder(name + '_PodCore', m['stone'])
        ps.box(0, 0, 0.0, pw - 5, pd - 5, ph - 1.2)
        ps.build(coll, root)
        # 幕墙玻璃（贴外皮）
        pg = Builder(name + '_PodGlass', m['glass'])
        pg.box(0, pd / 2 - 0.15, 1.2, pw - 1.4, 0.3, ph - 3.4)
        pg.box(0, -pd / 2 + 0.15, 1.2, pw - 1.4, 0.3, ph - 3.4)
        pg.box(pw / 2 - 0.15, 0, 1.2, 0.3, pd - 1.4, ph - 3.4)
        pg.box(-pw / 2 + 0.15, 0, 1.2, 0.3, pd - 1.4, ph - 3.4)
        pg.build(coll, root)
        # 竖向石柱 + 顶部檐带 + 底部基座
        pp = Builder(name + '_PodPiers', m['stone'])
        for k in range(int(pw / 9)):
            x = -pw / 2 + 4.5 + k * 9.0
            pp.box(x, pd / 2 - 0.35, 0.0, 1.4, 0.85, ph - 2.0)
            pp.box(x, -pd / 2 + 0.35, 0.0, 1.4, 0.85, ph - 2.0)
        for k in range(int(pd / 9)):
            y = -pd / 2 + 4.5 + k * 9.0
            pp.box(pw / 2 - 0.35, y, 0.0, 0.85, 1.4, ph - 2.0)
            pp.box(-pw / 2 + 0.35, y, 0.0, 0.85, 1.4, ph - 2.0)
        pp.box(0, 0, ph - 2.0, pw + 0.8, pd + 0.8, 1.4)
        pp.build(coll, root)
        base = Builder(name + '_PodBase', m['stone'])
        base.box(0, 0, 0.0, pw + 2.5, pd + 2.5, 1.2)
        base.build(coll, root)
        # 雨篷
        cv = Builder(name + '_Canopy', m['white'])
        cv.box(0, 0, ph, pw + 7, pd + 7, 0.55)
        cv.box(0, 0, ph + 0.55, pw + 5, pd + 5, 0.25)
        cv.build(coll, root)
        # 台阶
        st = Builder(name + '_Steps', m['stone'])
        st.box(0, pd / 2 + 3.0, 0.0, pw * 0.7, 4.0, 1.0)
        st.box(0, pd / 2 + 5.0, 0.0, pw * 0.7 + 4, 2.0, 0.6)
        st.build(coll, root)

    # 屋顶
    if crown:
        ctype = crown.get('type', 'parapet')
        zc = top['z1']
        if ctype in ('parapet', 'fins', 'spire'):
            cp = Builder(name + '_Parapet', m['metal'])
            cp.tapered(roof_p, [(x * 1.02, y * 1.02) for x, y in roof_p], zc, zc + crown.get('h', 4.0), cap=False)
            cp.build(coll, root)
        if ctype == 'fins':
            fz0 = crown.get('z_from', zc - 18)
            pf = Builder(name + '_CrownFins', m['metal'])
            fn = prof_at(top['w0'], top['d0'], top['w1'], top['d1'], top.get('ch', 2.0), top['z0'], top['z1'])
            for e in range(len(roof_p)):
                a, b = roof_p[e], roof_p[(e + 1) % len(roof_p)]
                dx, dy = b[0] - a[0], b[1] - a[1]
                L = math.hypot(dx, dy)
                if L < 1e-6:
                    continue
                nx, ny = dy / L, -dx / L
                cnt = max(4, int(L / 3.0))
                for k in range(cnt + 1):
                    u = k / cnt
                    pf.box(a[0] + dx * u + nx * 0.5, a[1] + dy * u + ny * 0.5, fz0, 0.3, 1.1, zc + crown.get('h', 4.0) - fz0)
            pf.build(coll, root)
        if ctype == 'spire':
            sp = Builder(name + '_Spires', m['metal'])
            for x in crown.get('spires', [0.0]):
                sp.cylinder(x, 0.0, zc + crown.get('h', 0.0), 1.1, crown.get('sh', 30.0), seg=12, taper=0.35)
            sp.build(coll, root)
            rb = Builder(name + '_Beacon', m['red'])
            for x in crown.get('spires', [0.0]):
                rb.cylinder(x, 0.0, zc + crown.get('h', 0.0) + crown.get('sh', 30.0), 0.5, 1.2, seg=8, taper=0.7)
            rb.build(coll, root)
        if ctype == 'flat':
            cp = Builder(name + '_Parapet', m['metal'])
            cp.tapered(roof_p, [(x * 1.01, y * 1.01) for x, y in roof_p], zc, zc + 1.2, cap=False)
            cp.build(coll, root)

    # 屋顶机电
    if crown is None or crown.get('type') in ('parapet', 'fins', 'flat'):
        eq = Builder(name + '_RoofEq', m['dark'])
        top_w = max(top['w1'], 6)
        for k in range(3):
            eq.box(rnd.uniform(-top_w * 0.22, top_w * 0.22), rnd.uniform(-top_w * 0.22, top_w * 0.22),
                   top['z1'] + 0.4, rnd.uniform(5, 9), rnd.uniform(5, 9), rnd.uniform(1.5, 3.0))
        eq.build(coll, root)

    # 场地
    if plaza:
        pl = Builder(name + '_Plaza', m['stone'])
        pw = podium.get('w', tiers[0]['w0']) if podium else tiers[0]['w0']
        pd = podium.get('d', tiers[0]['d0']) if podium else tiers[0]['d0']
        pl.box(0, 0, 0.0, pw + plaza_pad * 2, pd + plaza_pad * 2, 0.35)
        pl.box(0, 0, 0.0, pw + plaza_pad * 4, pd + plaza_pad * 4, 0.18)
        pl.build(coll, root)
        # 行道树
        tb = Builder(name + '_Trunks', m['stone'])
        tlb = Builder(name + '_Leaves', m['leaf'])
        r2 = random.Random(seed + 91)
        step = 16
        nx = int((pw + plaza_pad * 3.2) / step)
        ny = int((pd + plaza_pad * 3.2) / step)
        for i in range(nx + 1):
            for j in range(ny + 1):
                if i in (0, nx) or j in (0, ny):
                    x = -(pw / 2 + plaza_pad * 1.6) + i * step
                    y = -(pd / 2 + plaza_pad * 1.6) + j * step
                    TK.tree(tb, tlb, x + r2.uniform(-1, 1), y + r2.uniform(-1, 1), r2.uniform(7, 12), r2)
        tb.build(coll, root)
        tlb.build(coll, root)


# ------------------------------------------------------------------ 特殊形体
def ellipse_prof(rx, ry, seg=64, cx=0.0, cy=0.0):
    return [(cx + rx * math.cos(2 * math.pi * i / seg), cy + ry * math.sin(2 * math.pi * i / seg))
            for i in range(seg)]


def ellipsoid(b, cx, cy, cz, rx, ry, rz, seg=44, rings=22, zmin=None):
    """UV 椭球；zmin 给定时只保留高于该高度的部分（用于地埋壳体）。"""
    rows = []
    for i in range(1, rings):
        t = math.pi * i / rings
        rows.append([(cx + rx * math.sin(t) * math.cos(2 * math.pi * j / seg),
                      cy + ry * math.sin(t) * math.sin(2 * math.pi * j / seg),
                      cz + rz * math.cos(t)) for j in range(seg)])
    top = (cx, cy, cz + rz)
    bot = (cx, cy, cz - rz)
    for j in range(seg):
        k = (j + 1) % seg
        b.tri(top, rows[0][j], rows[0][k])
    for i in range(len(rows) - 1):
        a, c = rows[i], rows[i + 1]
        for j in range(seg):
            k = (j + 1) % seg
            b.quad(a[j], c[j], c[k], a[k])
    if zmin is None:
        for j in range(seg):
            k = (j + 1) % seg
            b.tri(bot, rows[-1][k], rows[-1][j])


def ring_wall(b, rx0, ry0, rx1, ry1, z0, z1, seg=72):
    """斜环面（用于体育场罩棚），内外两圈半径线性过渡。"""
    lo = ellipse_prof(rx0, ry0, seg)
    hi = ellipse_prof(rx1, ry1, seg)
    n = seg
    for i in range(n):
        j = (i + 1) % n
        b.quad((lo[i][0], lo[i][1], z0), (lo[j][0], lo[j][1], z0),
               (hi[j][0], hi[j][1], z1), (hi[i][0], hi[i][1], z1))


# ---------------------------------------------------------------- 广州图书馆
def library(coll, root):
    m = M('GZLIB', glass=(0.08, 0.10, 0.11), metal=(0.86, 0.86, 0.83),
          stone=(0.55, 0.51, 0.44), band=(0.78, 0.78, 0.75), white=(0.90, 0.90, 0.87))
    # 北馆：长向双曲面书页，120 × 55，高 50
    gb = Builder('LIB_N_Glass', m['glass'])
    bb = Builder('LIB_N_Bands', m['metal'])
    mb = Builder('LIB_N_Mull', m['metal'])
    z0, z1 = 0.0, 46.0
    for k in range(11):
        z = z0 + (z1 - z0) * k / 10.0
        t = k / 10.0
        w = 118 - 10 * t
        d = 56 - 12 * t
        rx = d / 2
        p = rounded_rect(w, d, min(16.0, d * 0.42), seg=10)
        if k == 0:
            first = p
        bb.profile_band(p, z, thick=0.55, height=0.42)
        gb.tapered(p, p, z, z + 0.01, cap=False)
        if k < 10:
            nxt_w = 118 - 10 * (t + 0.1)
            nxt_d = 56 - 12 * (t + 0.1)
            gb.tapered(p, rounded_rect(nxt_w, nxt_d, min(16.0, nxt_d * 0.42), seg=10), z, z + 4.6, cap=False)
    gb.build(coll, root)
    bb.build(coll, root)
    # 顶部盖板
    cp = Builder('LIB_N_Roof', m['white'])
    cp.tapered(rounded_rect(108, 44, 16, seg=10), rounded_rect(106, 42, 15, seg=10), z1, z1 + 1.2, cap=True)
    cp.build(coll, root)
    # 底部基座与入口
    bs = Builder('LIB_N_Base', m['stone'])
    bs.tapered(rounded_rect(126, 64, 18, seg=10), rounded_rect(118, 56, 16, seg=10), 0.0, 2.0, cap=True)
    bs.box(0, -32, 0.0, 34, 10, 2.0)
    bs.build(coll, root)
    # 南馆：80 × 40，高 32，向东错开 78 m，形成"两册书"
    DX = 78.0
    def sh(p):
        return [(x + DX, y) for x, y in p]
    gb2 = Builder('LIB_S_Glass', m['glass'])
    bb2 = Builder('LIB_S_Bands', m['metal'])
    z0, z1 = 0.0, 30.0
    for k in range(8):
        t = k / 7.0
        w = 78 - 8 * t
        d = 40 - 8 * t
        p = sh(rounded_rect(w, d, min(12.0, d * 0.4), seg=10))
        bb2.profile_band(p, z0 + (z1 - z0) * k / 7.0, thick=0.5, height=0.4)
        nxt_w = 78 - 8 * (t + 1 / 7.0)
        nxt_d = 40 - 8 * (t + 1 / 7.0)
        gb2.tapered(p, sh(rounded_rect(nxt_w, nxt_d, min(12.0, nxt_d * 0.4), seg=10)),
                    z0 + (z1 - z0) * k / 7.0, z0 + (z1 - z0) * (k + 1) / 7.0, cap=False)
    gb2.build(coll, root)
    bb2.build(coll, root)
    cp2 = Builder('LIB_S_Roof', m['white'])
    cp2.tapered(sh(rounded_rect(70, 32, 12, seg=10)), sh(rounded_rect(68, 30, 11, seg=10)), z1, z1 + 1.0, cap=True)
    cp2.build(coll, root)
    bs2 = Builder('LIB_S_Base', m['stone'])
    bs2.tapered(sh(rounded_rect(84, 46, 13, seg=10)), sh(rounded_rect(78, 40, 12, seg=10)), 0.0, 1.8, cap=True)
    bs2.build(coll, root)
    # 台阶、广场、树
    st = Builder('LIB_Steps', m['stone'])
    st.box(0, -44, 0.0, 60, 12, 0.9)
    st.box(0, -50, 0.0, 70, 4, 0.45)
    st.build(coll, root)
    pl = Builder('LIB_Plaza', m['stone'])
    pl.box(0, -6, 0.0, 176, 116, 0.22)
    pl.build(coll, root)
    tb = Builder('LIB_Trunk', m['stone']); tl = Builder('LIB_Leaf', m['leaf'])
    r2 = random.Random(303)
    for i in range(14):
        TK.tree(tb, tl, -80 + i * 12 + r2.uniform(-2, 2), r2.choice([-62, -70, 60]), r2.uniform(8, 13), r2)
    tb.build(coll, root); tl.build(coll, root)


# ---------------------------------------------------------------- 广东省博物馆
def museum_crystal(coll, root):
    m = M('GZMUS', glass=(0.06, 0.08, 0.08), metal=(0.44, 0.14, 0.075),
          stone=(0.36, 0.32, 0.28), band=(0.42, 0.15, 0.085), white=(0.76, 0.73, 0.67), spandrel=(0.40, 0.14, 0.08))
    z0, z1 = 0.0, 44.0
    p0 = chamfer_rect(86, 74, 8)
    p1 = [(x * 1.02 + 9.0, y * 1.02) for x, y in p0]
    shell = Builder('MUS_Shell', m['band'])
    shell.tapered(p0, p1, z0, z1, cap=True)
    shell.build(coll, root)
    # 层间玻璃缝
    g = Builder('MUS_Glass', m['glass'])
    for k in range(1, 9):
        z = z1 * k / 9.0
        t = k / 9.0
        p = [(x * (1 + 0.02 * t) + 9.0 * t, y * (1.0 + 0.02 * t)) for x, y in p0]
        g.tapered(p, [(x * 0.995, y * 0.995) for x, y in p], z - 0.9, z, cap=False)
    g.build(coll, root)
    # 斜切玻璃面（南立面）
    gf = Builder('MUS_Face', m['glass'])
    gf.box(0, -37.5, 6.0, 78, 0.5, 30, rot=0.0)
    gf.build(coll, root)
    mf = Builder('MUS_Mull', m['metal'])
    for k in range(26):
        mf.box(-37.5 + k * 3.0, -37.9, 6.0, 0.34, 0.5, 30.0)
    for k in range(7):
        mf.box(0, -37.9, 6.0 + k * 4.6, 78, 0.5, 0.4)
    mf.build(coll, root)
    # 红色内庭 / 屋顶
    rf = Builder('MUS_Roof', m['band'])
    rf.tapered(p1, [(x * 0.94 + 0.5, y * 0.94) for x, y in p1], z1, z1 + 0.5, cap=True)
    rf.build(coll, root)
    # 基座平台
    pl = Builder('MUS_Plaza', m['white'])
    pl.box(0, 0, 0.0, 118, 100, 0.4)
    pl.box(0, 0, 0.0, 132, 114, 0.2)
    pl.build(coll, root)
    tb = Builder('MUS_Trunk', m['stone']); tl = Builder('MUS_Leaf', m['leaf'])
    r2 = random.Random(404)
    for i in range(12):
        TK.tree(tb, tl, -56 + i * 10, r2.choice([-48, 48]), r2.uniform(6, 10), r2)
    tb.build(coll, root); tl.build(coll, root)


# ---------------------------------------------------------------- 广州大剧院
def opera(coll, root):
    m = M('GZOP', glass=(0.08, 0.10, 0.11), metal=(0.70, 0.70, 0.68),
          stone=(0.58, 0.54, 0.47), band=(0.82, 0.82, 0.80), white=(0.90, 0.89, 0.85))
    # 两枚"砾石"：大剧场 + 多功能剧场
    for name, cx, cy, rx, ry, rz in [('OP_Big', -18, 0, 58, 42, 26), ('OP_Small', 62, -8, 34, 26, 18)]:
        shell = Builder(name + '_Shell', m['white'])
        ellipsoid(shell, cx, cy, 0.0, rx, ry, rz, seg=56, rings=26, zmin=0.0)
        shell.build(coll, root)
        # 玻璃基座带
        g = Builder(name + '_Glass', m['glass'])
        g.cylinder(cx, cy, 0.0, 1.0, 4.2, seg=8, cap=False)
        g.build(coll, root)
        gl = Builder(name + '_GlassBand', m['glass'])
        seg = 48
        for j in range(seg):
            a0 = 2 * math.pi * j / seg
            a1 = 2 * math.pi * (j + 1) / seg
            rm = 0.86
            x0 = cx + rx * rm * math.cos(a0); y0 = cy + ry * rm * math.sin(a0)
            x1 = cx + rx * rm * math.cos(a1); y1 = cy + ry * rm * math.sin(a1)
            gl.quad((x0, y0, 0.2), (x1, y1, 0.2), (x1, y1, 3.4), (x0, y0, 3.4))
        gl.build(coll, root)
        # 屋顶开口（天窗）
        sk = Builder(name + '_Sky', m['glass'])
        sk.tapered([(cx + rx * 0.4 * math.cos(2 * math.pi * i / 24), cy + ry * 0.4 * math.sin(2 * math.pi * i / 24))
                    for i in range(24)],
                   [(cx + rx * 0.36 * math.cos(2 * math.pi * i / 24), cy + ry * 0.36 * math.sin(2 * math.pi * i / 24))
                    for i in range(24)], rz * 0.98, rz * 1.02, cap=False)
        sk.build(coll, root)
    pl = Builder('OP_Plaza', m['stone'])
    pl.box(20, -4, 0.0, 210, 150, 0.3)
    pl.build(coll, root)
    st = Builder('OP_Steps', m['stone'])
    st.box(20, -80, 0.0, 160, 14, 0.6)
    st.build(coll, root)
    tb = Builder('OP_Trunk', m['stone']); tl = Builder('OP_Leaf', m['leaf'])
    r2 = random.Random(505)
    for i in range(12):
        TK.tree(tb, tl, -70 + i * 16, r2.choice([-70, 66]), r2.uniform(8, 12), r2)
    tb.build(coll, root); tl.build(coll, root)


# ---------------------------------------------------------------- 天河体育中心
def stadium(coll, root):
    m = M('GZST', glass=(0.06, 0.10, 0.13), metal=(0.66, 0.67, 0.66),
          stone=(0.55, 0.52, 0.46), band=(0.72, 0.72, 0.70), white=(0.88, 0.88, 0.85))
    seg = 72
    # 外圈看台体
    outer = Builder('ST_Outer', m['stone'])
    ring_wall(outer, 128, 108, 120, 100, 0.0, 22.0, seg=seg)
    outer.build(coll, root)
    # 外立面：竖向分隔 + 玻璃带
    f = Builder('ST_Fins', m['metal'])
    g = Builder('ST_Glass', m['glass'])
    for i in range(seg):
        a = 2 * math.pi * i / seg
        x, y = 128 * math.cos(a), 108 * math.sin(a)
        f.box(x, y, 0.0, 1.2, 1.2, 22.0)
    for z in (6.0, 13.0, 19.0):
        for i in range(seg):
            a0 = 2 * math.pi * i / seg
            a1 = 2 * math.pi * (i + 1) / seg
            x0, y0 = 126 * math.cos(a0), 106 * math.sin(a0)
            x1, y1 = 126 * math.cos(a1), 106 * math.sin(a1)
            g.quad((x0, y0, z), (x1, y1, z), (x1, y1, z + 1.6), (x0, y0, z + 1.6))
    f.build(coll, root); g.build(coll, root)
    # 罩棚
    roof = Builder('ST_Roof', m['white'])
    ring_wall(roof, 132, 112, 96, 78, 34.0, 40.0, seg=seg)
    ring_wall(roof, 96, 78, 92, 74, 40.0, 40.4, seg=seg)
    roof.build(coll, root)
    # 罩棚支柱
    c = Builder('ST_Cols', m['metal'])
    for i in range(36):
        a = 2 * math.pi * i / 36
        c.cylinder(122 * math.cos(a), 104 * math.sin(a), 22.0, 1.4, 12.0, seg=10, taper=0.8)
    c.build(coll, root)
    # 内场：跑道 + 草坪
    field = Builder('ST_Field', m['white'])
    ring_wall(field, 74, 58, 46, 32, 2.2, 2.4, seg=64)
    field.build(coll, root)
    grass_m = HM.pbr('ST_GrassM', (0.07, 0.19, 0.045), rough=0.85, bevel=0.0,
                     color2=(0.035, 0.105, 0.022), color_scale=2.2, color_detail=5, bump=0.25)
    track_m = HM.pbr('ST_TrackM', (0.36, 0.085, 0.045), rough=0.78, bevel=0.0,
                     color2=(0.24, 0.05, 0.03), color_scale=3.0)
    tr = Builder('ST_Track', track_m)
    ring_wall(tr, 76, 60, 72, 56, 2.15, 2.35, seg=64)
    tr.build(coll, root)
    grass = Builder('ST_Grass', grass_m)
    grass.tapered(ellipse_prof(44, 30, 64), ellipse_prof(44, 30, 64), 2.4, 2.8, cap=True)
    grass.build(coll, root)
    # 看台阶梯
    stands = Builder('ST_Stands', m['stone'])
    for k in range(7):
        r = 0.96 - k * 0.012
        ring_wall(stands, 120 * r, 100 * r, 118 * r, 98 * r, 22.0 - k * 2.6, 24.2 - k * 2.6, seg=seg)
    stands.build(coll, root)
    pl = Builder('ST_Plaza', m['stone'])
    pl.box(0, 0, 0.0, 330, 290, 0.25)
    pl.build(coll, root)
    tb = Builder('ST_Trunk', m['stone']); tl = Builder('ST_Leaf', m['leaf'])
    r2 = random.Random(606)
    for i in range(16):
        ang = 2 * math.pi * i / 16
        TK.tree(tb, tl, 160 * math.cos(ang), 140 * math.sin(ang), r2.uniform(8, 13), r2)
    tb.build(coll, root); tl.build(coll, root)


# ---------------------------------------------------------------- 场地城市语境
def context(coll, root, m, seed=0, count=22, rmin=280, rmax=1100, hmin=35, hmax=150, skip_front=True):
    """场地外围街区：多种立面配色，避免一片米色。"""
    rnd = random.Random(seed)
    pals = [
        ((0.62, 0.56, 0.45), (0.10, 0.11, 0.10)),   # 米色石材 + 深玻璃
        ((0.46, 0.42, 0.38), (0.07, 0.10, 0.13)),   # 灰石 + 蓝玻璃
        ((0.52, 0.30, 0.22), (0.08, 0.07, 0.06)),   # 陶土 + 暖玻璃
        ((0.36, 0.40, 0.42), (0.10, 0.14, 0.13)),   # 冷灰 + 绿玻璃
        ((0.70, 0.68, 0.62), (0.12, 0.13, 0.12)),   # 浅米 + 灰玻璃
    ]
    mats = []
    for i, (st, gl) in enumerate(pals):
        mats.append((HM.pbr('CTX_S%d_%d' % (seed, i), st, rough=0.6, bevel=0.02,
                            color2=(st[0] * 0.8, st[1] * 0.8, st[2] * 0.8), color_scale=1.8, color_detail=4),
                    HM.pbr('CTX_G%d_%d' % (seed, i), gl, rough=0.14, metal=0.18, bevel=0.01,
                           bump=0.05, bump_scale=24, emission=(0.03, 0.04, 0.05), strength=0.2),
                    HM.pbr('CTX_B%d_%d' % (seed, i), (st[0] * 0.75, st[1] * 0.75, st[2] * 0.75),
                           rough=0.5, metal=0.2, bevel=0.01)))
    for i in range(count):
        ang = rnd.uniform(0, 2 * math.pi)
        if skip_front and math.sin(ang) < -0.55:
            ang += math.pi * 0.9
        r = rnd.uniform(rmin, rmax)
        x, y = r * math.cos(ang), r * math.sin(ang)
        w = rnd.uniform(26, 52)
        d = rnd.uniform(26, 52)
        h = rnd.uniform(hmin, hmax)
        j = rnd.randrange(len(mats))
        sm, gm, bm = mats[j]
        sb = Builder('CTX_S_%d_%d' % (seed, i), sm)
        sb.box(x, y, 0.0, w, d, h)
        sb.build(coll, root)
        gb = Builder('CTX_G_%d_%d' % (seed, i), gm)
        gb.box(x, y, 2.0, w - 1.2, d - 1.2, h - 3.0)
        gb.build(coll, root)
        bb = Builder('CTX_B_%d_%d' % (seed, i), bm)
        for k in range(int(h / 6)):
            bb.box(x, y, 2.0 + k * 6.0, w + 0.4, d + 0.4, 0.3)
        bb.build(coll, root)
