"""广州塔南岸（海珠侧）逐栋建模：媒体港双塔 / 保利天幕双塔 / 珠江帝景苑住宅群 / 广州塔南广场 / 琶醍仓库群。
用法：blender -b -P src/build_south.py -- <key>
     CBD_PANO=1 输出无广场、无街区的 pano_<key>.blend
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = sys.argv[sys.argv.index('--') + 1]
PANO = os.environ.get('CBD_PANO') == '1'

CFG = {
 'mediaport': dict(coll='Media_Port', seed=71, size=(1000, 1400),
                   cam=((300, -620, 150), (0, 0, 105), 55)),
 'polysky': dict(coll='Poly_Skyline', seed=72, size=(1000, 1400),
                 cam=((330, -680, 175), (0, 0, 128), 55)),
 'dijing': dict(coll='Zhujiang_Dijing', seed=73, size=(1400, 933),
                cam=((420, -820, 130), (0, 0, 95), 55)),
 'towerplaza': dict(coll='Tower_Plaza', seed=74, size=(1400, 933),
                    cam=((300, -560, 90), (0, 0, 30), 48)),
 'partypier': dict(coll='Party_Pier', seed=75, size=(1400, 933),
                   cam=((260, -820, 150), (-90, -10, 28), 48)),
 'chigang': dict(coll='Chigang_Pagoda', seed=76, size=(1000, 1400),
                 cam=((100, -168, 34), (0, 0, 15), 62)),
}



def shifted(build_fn, dx, dy):
    before = set(bpy.data.objects)
    build_fn()
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.location.x += dx
        o.location.y += dy

def slab_bands(coll, root, name, m, w, d, h, fh=3.15, band=1.1, z0=0.0):
    """住宅板楼：主体 + 每层阳台横带 + 顶部女儿墙。"""
    b = Builder(name, m['wall'])
    b.box(0, 0, z0, w, d, h)
    b.build(coll, root)
    bb = Builder(name + '_B', m['balc'])
    n = int(h / fh)
    for i in range(1, n):
        z = z0 + i * fh
        bb.box(0, -d / 2 - 0.55, z, w - 1.0, 1.5, band)
        bb.box(0, d / 2 + 0.55, z, w - 1.0, 1.5, band)
    bb.build(coll, root)
    g = Builder(name + '_G', m['glass'])
    for i in range(1, n):
        g.box(0, -d / 2 - 0.02, z0 + i * fh + 1.35, w - 4.0, 0.08, 1.3)
        g.box(0, d / 2 + 0.02, z0 + i * fh + 1.35, w - 4.0, 0.08, 1.3)
    g.build(coll, root)
    r = Builder(name + '_R', m['wall'])
    r.box(0, 0, z0 + h + 0.6, w, d, 1.2)
    r.box(w / 5, 0, z0 + h + 3.2, w / 4, d / 3, 5.0)
    r.build(coll, root)


def ell(w, d, n=28):
    return [(w / 2 * math.cos(2 * math.pi * i / n), d / 2 * math.sin(2 * math.pi * i / n)) for i in range(n)]


def glass_rib_block(coll, root, name, cx, cy, w, d, h, rib_mat, glass_mat, corner=1):
    """白肋幕墙 + 一角整块绿玻璃体（媒体港的典型立面）。"""
    base = Builder(name + '_Base', rib_mat)
    base.box(cx, cy, 0, w, d, h)
    base.build(coll, root)
    gb = Builder(name + '_Glass', glass_mat)
    gw = min(w, d) * 0.52
    gx = cx + corner * (w / 2 - gw / 2 + 0.4)
    gy = cy - d / 2 - 0.3
    gb.box(gx, gy, 0.6, gw, 2.2, h - 1.2)
    gb.build(coll, root)
    # 竖肋
    rb = Builder(name + '_Rib', rib_mat)
    for i in range(int(w / 2.6)):
        rb.box(cx - w / 2 + 1.3 + i * 2.6, cy - d / 2 - 0.35, 0, 0.55, 1.1, h)
    for i in range(int(d / 2.6)):
        rb.box(cx - w / 2 - 0.35, cy - d / 2 + 1.3 + i * 2.6, 0, 1.1, 0.55, h)
    rb.build(coll, root)
    # 顶部檐口与设备
    cp = Builder(name + '_Cap', rib_mat)
    cp.box(cx, cy, h, w + 1.2, d + 1.2, 1.6)
    cp.build(coll, root)


def build_mediaport():
    coll = new_collection('Media_Port'); root = add_root('Media_Port_ROOT', coll)
    rib = HM.pbr('GMP_Rib', (0.80, 0.81, 0.79), rough=0.45, bump=0.10)
    gl = HM.glass('GMP_Glass', (0.18, 0.34, 0.24), rough=0.04)
    stone = HM.pbr('GMP_Stone', (0.60, 0.60, 0.57), rough=0.5)
    # 东西两栋（约 60 m，横向板式，中间低连接体）
    glass_rib_block(coll, root, 'GMP_E', -58, 0, 78, 40, 58, rib, gl, corner=-1)
    glass_rib_block(coll, root, 'GMP_W', 58, 0, 78, 40, 58, rib, gl, corner=1)
    b = Builder('GMP_Link', stone); b.box(0, 6, 0, 44, 30, 34); b.build(coll, root)
    b = Builder('GMP_Canopy', rib); b.box(0, -24, 7, 214, 10, 1.0); b.build(coll, root)
    b = Builder('GMP_Plaza', stone); b.box(0, -30, 0, 230, 26, 1.0); b.build(coll, root)
    return coll, root


def build_polysky():
    coll = new_collection('Poly_Skyline'); root = add_root('Poly_Skyline_ROOT', coll)
    glass = HM.glass('PS_Glass', (0.10, 0.20, 0.24), rough=0.05)
    band = HM.pbr('PS_Band', (0.72, 0.75, 0.74), rough=0.35, metal=0.35)
    stone = HM.pbr('PS_Stone', (0.60, 0.60, 0.56), rough=0.5)
    for i, (dx, H) in enumerate(((-95, 311), (95, 246))):
        def _mk(i=i, H=H):
            W, D, W1, D1 = 46, 60, 33, 43
            z1 = H - 36
            gb = Builder('PS%d_G' % i, glass)
            gb.tapered(ell(W, D), ell(W1, D1), 0, z1, cap=False)
            gb.build(coll, root)
            bb = Builder('PS%d_B' % i, band)
            n = int(z1 / 4.2)
            for k in range(n + 1):
                t = k / n
                bb.profile_band(ell(W + (W1 - W) * t, D + (D1 - D) * t), z1 * t, thick=0.30, height=0.50)
            bb.build(coll, root)
            # 通高竖向白色肋（48 道，随椭圆收分）
            fb = Builder('PS%d_Fin' % i, band)
            for k in range(48):
                a = 2 * math.pi * k / 48
                x0, y0 = W / 2 * math.cos(a), D / 2 * math.sin(a)
                x1, y1 = W1 / 2 * math.cos(a), D1 / 2 * math.sin(a)
                fb.beam((x0, y0, 0.5), (x1, y1, z1), w=0.34, h=0.34)
            fb.build(coll, root)
            cb = Builder('PS%d_Crown' % i, band)
            cb.tapered(ell(W1, D1), ell(W1 * 0.90, D1 * 0.90), z1, H, cap=True)
            cb.build(coll, root)
            # 琶洲眼：正反两面椭圆开口（深色玻璃盘 + 白色眉环）
            for sgn in (-1, 1):
                ey = Builder('PS%d_Eye%d' % (i, sgn), glass)
                ey.tapered(ell(13.2, 15.5), ell(13.2, 15.5), 0, 0.45, cap=True)
                ob = ey.build(coll, root)
                ob.rotation_euler = (math.pi / 2, 0, 0)
                ob.location = (0, sgn * D1 * 0.43, H - 15.5)
                br = Builder('PS%d_Brow%d' % (i, sgn), band)
                br.tapered(ell(16.0, 18.4), ell(16.0, 18.4), 0, 0.30, cap=True)
                ob2 = br.build(coll, root)
                ob2.rotation_euler = (math.pi / 2, 0, 0)
                ob2.location = (0, sgn * (D1 * 0.43 - 0.12), H - 15.5)
                hl = Builder('PS%d_Hole%d' % (i, sgn), glass)
                hl.tapered(ell(12.6, 14.9), ell(12.6, 14.9), 0, 0.6, cap=True)
                ob3 = hl.build(coll, root)
                ob3.rotation_euler = (math.pi / 2, 0, 0)
                ob3.location = (0, sgn * (D1 * 0.43 + 0.08), H - 15.5)
            bs = Builder('PS%d_Base' % i, stone)
            bs.box(0, 0, 0, W + 14, D + 14, 8)
            bs.build(coll, root)
        shifted(_mk, dx, 0)
    b = Builder('PS_Podium', stone); b.box(0, 20, 0, 250, 70, 16); b.build(coll, root)
    b = Builder('PS_Canopy', band); b.box(0, -16, 16, 258, 8, 1.0); b.build(coll, root)
    return coll, root


def build_dijing():
    coll = new_collection('Dijing'); root = add_root('Dijing_ROOT', coll)
    wall = HM.pbr('DJ_W', (0.62, 0.56, 0.46), rough=0.65, bump=0.12)
    white = HM.pbr('DJ_P', (0.82, 0.79, 0.71), rough=0.5)
    glass = HM.glass('DJ_G', (0.09, 0.22, 0.20), rough=0.06)
    roofm = HM.pbr('DJ_R', (0.45, 0.40, 0.33), rough=0.6)
    # 6 栋：三排两列，art-deco 塔身 + 阶梯冠 + 小穹顶
    pos = [(-150, 40), (0, 40), (150, 40), (-150, -70), (0, -70), (150, -70)]
    for i, (x, y) in enumerate(pos):
        h = 104 + (i % 2) * 12
        b = Builder('DJ%d_W' % i, wall); b.box(x, y, 0, 30, 26, h); b.build(coll, root)
        p = Builder('DJ%d_P' % i, white)
        for k in range(-3, 4):
            p.box(x + k * 4.6, y - 13.4, 0, 1.5, 1.6, h)
            p.box(x + k * 4.6, y + 13.4, 0, 1.5, 1.6, h)
        p.box(x - 15.4, y, 0, 1.6, 26, h)
        p.box(x + 15.4, y, 0, 1.6, 26, h)
        p.build(coll, root)
        g = Builder('DJ%d_G' % i, glass)
        for k in range(3):
            g.box(x - 10 + k * 10, y - 12.2, 1, 6.4, 0.5, h - 8)
        g.build(coll, root)
        # 阶梯冠
        cr = Builder('DJ%d_C' % i, white)
        cr.box(x, y, h, 26, 22, 5)
        cr.box(x, y, h + 5, 20, 17, 4)
        cr.box(x, y, h + 9, 13, 11, 3)
        cr.build(coll, root)
        # 小穹顶
        dm = Builder('DJ%d_D' % i, roofm)
        dm.cylinder(x, y, h + 12, 3.6, 4.2, seg=16, taper=0.55)
        dm.cylinder(x, y, h + 16.2, 2.0, 2.0, seg=12, taper=0.2)
        dm.cylinder(x, y, h + 18.2, 0.35, 3.2, seg=8, taper=1.0)
        dm.build(coll, root)
    # 入口拱廊 + 中央穹顶
    arc = Builder('DJ_Arcade', wall)
    arc.box(0, -150, 0, 210, 30, 26)
    arc.build(coll, root)
    aw = Builder('DJ_ArcadeW', white)
    ar = Builder('DJ_ArcadeDark', glass)
    for k in range(8):
        ar.box(-84 + k * 24, -166, 4, 14, 0.6, 18)
    ar.build(coll, root)
    for k in range(9):
        aw.box(-96 + k * 24, -166, 0, 3.0, 3.0, 26)
    aw.box(0, -166, 24, 210, 6, 2)
    aw.build(coll, root)
    dome = Builder('DJ_Dome', roofm)
    for k, (r, zz) in enumerate(((20, 26), (19.4, 30), (17.4, 34.5), (14.2, 38.5), (9.6, 42), (4.6, 44.6))):
        dome.cylinder(0, -150, zz, r, 4.6 if k < 3 else 3.2, seg=24, taper=0.88)
    dome.cylinder(0, -150, 45, 1.2, 4.0, seg=8, taper=1.0)
    dome.build(coll, root)
    # 前广场水池与台阶
    w = Builder('DJ_Water', HM.pbr('DJ_Wt', (0.10, 0.18, 0.20), rough=0.08))
    w.cylinder(0, -260, 0.06, 46, 0.2, seg=36, taper=1.0)
    w.build(coll, root)
    st = Builder('DJ_Step', white); st.box(0, -215, 0, 120, 14, 1.6); st.build(coll, root)
    return coll, root


def oct_prof(r, seg=8, rot=math.pi / 8):
    return [(r * math.cos(2 * math.pi * i / seg + rot), r * math.sin(2 * math.pi * i / seg + rot))
            for i in range(seg)]


def build_towerplaza():
    coll = new_collection('Tower_Plaza'); root = add_root('TP_ROOT', coll)
    white = HM.pbr('TP_White', (0.87, 0.86, 0.82), rough=0.38)
    glass = HM.glass('TP_Glass', (0.10, 0.14, 0.16), rough=0.06)
    stone = HM.pbr('TP_Stone', (0.66, 0.62, 0.54), rough=0.55)
    deck = HM.pbr('TP_Deck', (0.72, 0.70, 0.64), rough=0.6)
    green = HM.pbr('TP_Green', (0.10, 0.24, 0.08), rough=0.75)
    litm = HM.lit('TP_Lamp', (1.0, 0.74, 0.42), strength=5.0)

    def bowl(cx, cy, rx, ry, name, band=30):
        def _mk():
            b = Builder(name + '_Shell', white)
            # 外墙（微收分）
            C.ring_wall(b, rx, ry, rx - 2, ry - 1.5, 0, 12.5, seg=72)
            # 屋面：外沿到内沿缓坡
            C.ring_wall(b, rx - 2, ry - 1.5, rx - band, ry - band, 12.5, 10.5, seg=72)
            # 内壁竖直落到下沉广场
            C.ring_wall(b, rx - band, ry - band, rx - band, ry - band, 10.5, 0, seg=72)
            b.build(coll, root)
            # 屋面上环形玻璃天窗带
            g = Builder(name + '_G', glass)
            C.ring_wall(g, rx - band - 6, ry - band - 5, rx - band - 6, ry - band - 5, 10.55, 10.45, seg=72)
            g.build(coll, root)
            # 下沉广场铺地
            d = Builder(name + '_P', deck)
            d.tapered(C.ellipse_prof(rx - band - 1, ry - band - 1, 64), C.ellipse_prof(rx - band - 1, ry - band - 1, 64), 0.0, 0.8, cap=True)
            d.build(coll, root)
            # 内圈幕墙竖挺
            fm = Builder(name + '_M', stone)
            nf = 72
            for i in range(nf):
                a = 2 * math.pi * i / nf
                px, py = (rx - band - 0.7) * math.cos(a), (ry - band - 0.7) * math.sin(a)
                fm.box(px, py, 0.6, 0.26, 0.26, 7.6, rot=a + math.pi / 2)
            fm.build(coll, root)
            # 四向台阶下到下沉广场
            st = Builder(name + '_S', stone)
            for k in range(10):
                for sgn in (-1, 1):
                    st.box(sgn * (rx - band - 1.0 - k * 1.9), 0, 0.0, 1.9, 9.0, 10.5 - k * 0.95)
                for sgn in (-1, 1):
                    st.box(0, sgn * (ry - band - 1.0 - k * 1.6), 0.0, 9.0, 1.6, 10.5 - k * 0.9)
            st.build(coll, root)
            # 屋面灯柱
            lp = Builder(name + '_L', litm)
            nl = 28
            for i in range(nl):
                a = 2 * math.pi * i / nl
                px, py = (rx - 6) * math.cos(a), (ry - 5) * math.sin(a)
                lp.cylinder(px, py, 12.4, 0.16, 4.2, seg=8)
                lp.cylinder(px, py, 16.6, 0.34, 0.35, seg=8)
            lp.build(coll, root)
            # 屋面栏杆
            rb = Builder(name + '_R', stone)
            C.ring_wall(rb, rx - 2, ry - 1.5, rx - 2, ry - 1.5, 12.5, 13.4, seg=72)
            rb.build(coll, root)
            # 屋面绿植
            tb = Builder(name + '_T', green)
            for i in range(40):
                a = 2 * math.pi * i / 40
                rr = 1 - (band * 0.55) / rx
                tb.cylinder(rx * rr * math.cos(a), ry * rr * math.sin(a), 12.5, 1.6, 4.5, seg=6, taper=0.25)
            tb.build(coll, root)
        shifted(_mk, cx, cy)

    bowl(0, -200, 104, 70, 'TP_N')
    bowl(0, -545, 78, 52, 'TP_S')
    # 连接平台与塔前台阶
    b = Builder('TP_Deck', deck); b.box(0, -370, 0, 100, 300, 1.2); b.build(coll, root)
    b = Builder('TP_Step', stone); b.box(0, -120, 0.6, 90, 26, 1.2); b.build(coll, root)
    # 广州塔剧院：椭圆壳体 + 玻璃基座（东北角）
    th = Builder('TP_Theater', white)
    C.ellipsoid(th, 150, -96, 13.0, 34, 26, 15, seg=40, rings=14, zmin=0.4)
    th.build(coll, root)
    tg = Builder('TP_TheaterG', glass)
    tg.tapered(C.ellipse_prof(33, 25, 40, 150, -96), C.ellipse_prof(33, 25, 40, 150, -96), 0, 6.5, cap=False)
    tg.build(coll, root)
    # 南广场水面
    w = Builder('TP_Water', HM.pbr('TP_Water', (0.045, 0.10, 0.13), rough=0.06, metal=0.3))
    w.tapered(C.ellipse_prof(30, 14, 40, 0, -672), C.ellipse_prof(30, 14, 40, 0, -672), 0, 0.35, cap=True)
    w.build(coll, root)
    return coll, root


def build_chigang():
    coll = new_collection('Chigang_Pagoda'); root = add_root('Chigang_ROOT', coll)
    white = HM.pbr('CG_White', (0.86, 0.84, 0.78), rough=0.55, bump=0.15)
    eave = HM.pbr('CG_Eave', (0.30, 0.15, 0.10), rough=0.62)
    col = HM.pbr('CG_Col', (0.48, 0.12, 0.09), rough=0.5)
    stone = HM.pbr('CG_Stone', (0.42, 0.40, 0.36), rough=0.72)
    dark = HM.pbr('CG_Niche', (0.10, 0.09, 0.08), rough=0.85)
    brick = HM.pbr('CG_Brick', (0.74, 0.70, 0.63), rough=0.7)
    gold = HM.pbr('CG_Gold', (0.62, 0.46, 0.16), rough=0.35, metal=0.7)

    # 须弥座：三层叠涩
    b = Builder('CG_Base', stone)
    b.tapered(oct_prof(8.2), oct_prof(8.2), 0, 0.5, cap=True)
    b.tapered(oct_prof(8.2), oct_prof(7.4), 0.5, 1.0, cap=True)
    b.tapered(oct_prof(7.4), oct_prof(7.6), 1.0, 1.45, cap=True)
    b.build(coll, root)
    # 基座栏杆
    rb = Builder('CG_BaseRail', stone)
    for (px, py) in oct_prof(8.0, 8):
        rb.box(px, py, 1.45, 0.45, 0.45, 1.05)
    rb.build(coll, root)

    z = 1.45
    n = 9
    r0, r1 = 6.25, 4.05
    for i in range(n):
        t = i / (n - 1)
        r = r0 + (r1 - r0) * t
        h = 2.8 if i == 0 else 4.3 - i * 0.10
        # 塔身
        tb = Builder('CG_B%d' % i, white)
        tb.tapered(oct_prof(r), oct_prof(r * 0.94), z, z + h, cap=True); tb.build(coll, root)
        # 砖砌横带（每 1.15m 一道细带）
        bb = Builder('CG_BK%d' % i, brick)
        k = 1
        while k * 1.15 < h - 0.4:
            zz = z + k * 1.15
            bb.tapered(oct_prof(r * (1 - 0.06 * k * 1.15 / h)), oct_prof(r * (1 - 0.06 * k * 1.15 / h)), zz, zz + 0.09, cap=False)
            k += 1
        bb.build(coll, root)
        # 朱红倚柱
        cb = Builder('CG_C%d' % i, col)
        for (px, py) in oct_prof(r * 0.965, 8):
            cb.box(px, py, z, 0.5, 0.5, h)
        cb.build(coll, root)
        # 四正面券门 + 四斜面佛龛
        nb = Builder('CG_N%d' % i, dark)
        nz = z + h * 0.18
        for j in range(8):
            a = 2 * math.pi * j / 8 + math.pi / 8
            d = 0.30 if j % 2 == 0 else 0.24
            px, py = r * 0.98 * math.cos(a), r * 0.98 * math.sin(a)
            w = 1.35 if j % 2 == 0 else 0.9
            hh = h * 0.55 if j % 2 == 0 else h * 0.3
            nb.box(px, py, nz, w, d, hh, rot=a + math.pi / 2)
        nb.build(coll, root)
        # 檐下斗拱
        db = Builder('CG_D%d' % i, eave)
        for j in range(8):
            a = 2 * math.pi * j / 8 + math.pi / 8
            px, py = (r + 0.55) * math.cos(a), (r + 0.55) * math.sin(a)
            db.box(px, py, z + h - 0.55, 0.8, 0.55, 0.55, rot=a)
        db.build(coll, root)
        # 腰檐（两皮叠涩，檐口起翘）
        eb = Builder('CG_E%d' % i, eave)
        eb.tapered(oct_prof(r + 2.3), oct_prof(r + 0.2), z + h, z + h + 0.55, cap=True)
        eb.tapered(oct_prof(r + 1.7), oct_prof(r + 0.2), z + h + 0.55, z + h + 1.05, cap=True)
        # 檐角起翘
        for j in range(8):
            a = 2 * math.pi * j / 8 + math.pi / 8
            px, py = (r + 2.0) * math.cos(a), (r + 2.0) * math.sin(a)
            eb.box(px, py, z + h + 0.55, 1.6, 0.8, 0.35, rot=a)
        eb.build(coll, root)
        # 平座 + 望柱栏杆
        pb = Builder('CG_P%d' % i, stone)
        C.ring_wall(pb, r + 0.15, r + 0.15, r + 0.15, r + 0.15, z + h + 1.05, z + h + 1.45, seg=8)
        pb.build(coll, root)
        rb = Builder('CG_PR%d' % i, eave)
        for j in range(8):
            a = 2 * math.pi * j / 8
            px, py = (r + 0.1) * math.cos(a), (r + 0.1) * math.sin(a)
            rb.box(px, py, z + h + 1.45, 0.32, 0.32, 1.15)
        rb.build(coll, root)
        z += h + 1.05
    # 攒尖塔顶
    sp = Builder('CG_Spire', eave)
    sp.tapered(oct_prof(3.9), oct_prof(0.15), z, z + 6.4, cap=True); sp.build(coll, root)
    # 刹：相轮五道 + 宝珠
    sb = Builder('CG_Sha', gold)
    for k in range(5):
        sb.cylinder(0, 0, z + 6.4 + k * 0.55, 1.0 - k * 0.14, 0.12, seg=16)
    sb.cylinder(0, 0, z + 6.4 + 2.9, 0.28, 1.6, seg=16, taper=0.4)
    sb.build(coll, root)
    return coll, root


def build_partypier():
    """琶醍啤酒文化区：厂房 + 锯齿屋面 + 筒仓 + 屋顶酒吧 + 集装箱 + 江岸步道"""
    coll = new_collection('Party_Pier'); root = add_root('PP_ROOT', coll)
    brick = HM.pbr('PP_B', (0.42, 0.20, 0.14), rough=0.8, bump=0.25, bump_scale=10)
    brick2 = HM.pbr('PP_B2', (0.52, 0.30, 0.22), rough=0.75)
    metal = HM.pbr('PP_M', (0.50, 0.51, 0.50), rough=0.5, metal=0.4)
    white = HM.pbr('PP_W', (0.86, 0.85, 0.80), rough=0.5)
    dark = HM.glass('PP_G', (0.10, 0.13, 0.16), rough=0.08)
    wood = HM.pbr('PP_WD', (0.48, 0.34, 0.22), rough=0.7)
    teak = HM.pbr('PP_TK', (0.60, 0.42, 0.26), rough=0.65)
    green = HM.pbr('PP_GR', (0.20, 0.35, 0.18), rough=0.7)
    redc = HM.pbr('PP_RC', (0.55, 0.16, 0.12), rough=0.6)
    bluec = HM.pbr('PP_BC', (0.16, 0.30, 0.48), rough=0.6)
    lampm = HM.lit('PP_L', (1.0, 0.74, 0.42), strength=5.0)

    for i in range(7):
        w = 44 + (i % 3) * 10; d = 26 + (i % 2) * 8; h = 12 + (i % 4) * 3
        cx = -360 + i * 110; cy = (i % 2) * 34; rot = (i % 2) * 0.06
        m = brick if i % 2 == 0 else brick2
        b = Builder('PP_S%d' % i, m)
        b.box(cx, cy, 0, w, d, h, rot=rot); b.build(coll, root)
        # 竖向窗带（南立面）
        g = Builder('PP_G%d' % i, dark)
        for k in range(int(w // 9)):
            g.box(cx - w / 2 + 4.5 + k * 9, cy - d / 2 - 0.2, 2.4, 4.2, 0.3, h - 4.4, rot=rot)
        g.build(coll, root)
        # 锯齿屋面（每榀一个斜板 + 立板）
        rf = Builder('PP_RF%d' % i, metal)
        n = int(w // 8)
        for k in range(n):
            x = cx - w / 2 + 4 + k * 8
            rf.box(x, cy, h + 0.9, 8.6, d + 1.4, 0.35, rot=rot)
            rf.box(x + 4.4, cy, h + 1.1, 0.3, d + 1.4, 2.2, rot=rot)
        rf.build(coll, root)
        # 屋顶栏杆 + 遮阳伞 + 平台
        p = Builder('PP_RP%d' % i, white)
        p.box(cx, cy + d / 2 + 0.6, h + 2.4, w + 1, 0.2, 1.1, rot=rot)
        p.build(coll, root)
        u = Builder('PP_U%d' % i, teak)
        for k in range(3):
            xx = cx - w / 4 + k * w / 4
            u.cylinder(xx, cy + 2, h + 2.4, 0.12, 2.6, seg=8)
            u.cylinder(xx, cy + 2, h + 4.9, 2.3, 0.5, seg=12, taper=0.15)
        u.build(coll, root)

    # 三座筒仓
    sil = Builder('PP_Silo', white)
    for k, (sx, sy, r, hh) in enumerate([(-390, -46, 7.5, 26), (-372, -64, 6.0, 22), (-410, -70, 5.0, 19)]):
        sil.cylinder(sx, sy, 0, r, hh, seg=20)
        sil.cylinder(sx, sy, 0, r + 0.4, 1.4, seg=20)
    sil.build(coll, root)
    # 筒仓顶输送廊
    cb = Builder('PP_Conv', metal); cb.box(-395, -60, 27, 3.2, 30, 2.4); cb.build(coll, root)

    # 集装箱堆场（南侧，两层叠放）
    for k in range(10):
        bx = -330 + (k % 5) * 14; by = -56 - (k // 5) * 12
        c = Builder('PP_C%d' % k, redc if k % 3 == 0 else (bluec if k % 3 == 1 else green))
        c.box(bx, by, 0, 12, 6, 2.6)
        if k % 2 == 0:
            c.box(bx + 0.6, by, 2.62, 11, 5.6, 2.6)
        c.build(coll, root)

    # 江岸步道：木平台 + 栏杆 + 灯柱 + 遮阳篷
    quay = Builder('PP_Quay', wood); quay.box(-300, -118, 0, 560, 26, 0.5); quay.build(coll, root)
    rl = Builder('PP_Rail', metal)
    for k in range(56):
        rl.box(-576 + k * 10, -131, 0.5, 0.12, 0.12, 1.1)
    rl.box(-300, -131, 1.5, 560, 0.18, 0.18)
    rl.build(coll, root)
    lp = Builder('PP_Lamp', lampm)
    for k in range(14):
        lp.cylinder(-560 + k * 40, -126, 0.5, 0.14, 4.4, seg=8); 
    lp.build(coll, root)
    aw = Builder('PP_Awning', teak)
    for k in range(7):
        aw.box(-360 + k * 110, -74, 3.6, 40, 12, 0.25, rot=0.0)
    aw.build(coll, root)
    # 露天酒吧散座
    tb = Builder('PP_Table', white)
    for k in range(10):
        tb.cylinder(-420 + k * 26, -104, 0.5, 0.9, 0.9, seg=12)
    tb.build(coll, root)
    return coll, root
BUILDERS = dict(mediaport=build_mediaport, polysky=build_polysky, dijing=build_dijing,
                towerplaza=build_towerplaza, partypier=build_partypier, chigang=build_chigang)


def main():
    sp = CFG[key]
    reset_scene()
    coll, root = BUILDERS[key]()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 180), (0, 0, 70), 1100000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(12000, (0.055, 0.075, 0.042))
    if not PANO:
        C.context(coll, None, C.M(key.upper() + 'CTX'), seed=sp['seed'] + 9, count=14,
                  rmin=420, rmax=1200, hmin=24, hmax=90)
    K.backdrop(cx=0, cy=-3800, span=8000, seed=37, height=90)
    K.camera(*sp['cam'])
    K.settings(sp['size'][0], sp['size'][1], samples=96, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + key + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
