"""海心桥：2021 年建成的曲梁斜拱人行桥（“粤曲·水袖”）
   主拱跨 198 m、拱顶约 60 m、桥面 8–13 m 变宽、S 形平面曲线、扇形斜拉索。
   本地坐标：跨向沿 y（-155 二沙岛 → +155 广州塔岸），x 为桥宽方向。
   用法：blender -b -P src/build_haixin.py   （CBD_PANO=1 出无环境版）
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'

ZT0 = 0.0
L = 310.0            # 桥全长
HALF = L / 2
N = 62               # 纵向分段
ARCH_SPAN = 198.0    # 主拱跨
ARCH_H = 58.0        # 拱顶高
LEAN = 17.0           # 拱平面横向倾斜（拱顶向 +x 偏）


def deck_center(y):
    """桥面平面曲线：一条缓 S（水袖）"""
    return 24.0 * math.sin(math.pi * (y + HALF) / L) - 6.0


def deck_z(y):
    """桥面竖曲线：中间起拱 3.2 m"""
    t = y / HALF
    return 7.0 + 3.2 * (1 - t * t)


def deck_w(y):
    t = abs(y) / HALF
    return 13.0 - 5.0 * t * t


def arch_pt(t):
    """t∈[-1,1] 沿主拱；返回 (x, y, z)"""
    y = t * ARCH_SPAN / 2 + 0.10 * ARCH_SPAN
    z = ARCH_H * (1 - t * t * 0.94) + 6.0
    x = LEAN * (1 - t * t)
    return x, y, z


def build():
    coll = new_collection('Haixin_Bridge')
    root = add_root('HX_ROOT', coll)
    white = HM.pbr('HX_White', (0.94, 0.93, 0.90), rough=0.30, metal=0.15)
    steel = HM.pbr('HX_Steel', (0.70, 0.72, 0.72), rough=0.28, metal=0.85)
    deckm = HM.pbr('HX_Deck', (0.44, 0.44, 0.42), rough=0.72)
    pave = HM.pbr('HX_Pave', (0.62, 0.61, 0.57), rough=0.78, bevel=0.0)
    cablem = HM.pbr('HX_Cable', (0.86, 0.86, 0.84), rough=0.35, metal=0.6)
    light = HM.lit('HX_Light', (1.0, 0.82, 0.58), 3.4)

    # ---------- 桥面：S 曲线、变宽、竖曲线，逐段 quad 成板
    dk = Builder('HX_Deck', deckm)
    pv = Builder('HX_Pave', pave)
    ys = [-HALF + i * L / N for i in range(N + 1)]
    for i in range(N):
        y0, y1 = ys[i], ys[i + 1]
        x0, x1 = deck_center(y0), deck_center(y1)
        w0, w1 = deck_w(y0) / 2, deck_w(y1) / 2
        z0, z1 = deck_z(y0), deck_z(y1)
        th = 0.9
        # 桥面板（底面 + 顶面 + 两侧腹板）
        dk.quad((x0 - w0, y0, z0 - th), (x0 + w0, y0, z0 - th),
                (x1 + w1, y1, z1 - th), (x1 - w1, y1, z1 - th), flip=True)
        pv.quad((x0 - w0 + 0.6, y0, z0 + 0.02), (x0 + w0 - 0.6, y0, z0 + 0.02),
                (x1 + w1 - 0.6, y1, z1 + 0.02), (x1 - w1 + 0.6, y1, z1 + 0.02))
        for sx in (-1, 1):
            dk.quad((x0 + sx * w0, y0, z0 - th), (x0 + sx * w0, y0, z0),
                    (x1 + sx * w1, y1, z1), (x1 + sx * w1, y1, z1 - th), flip=(sx < 0))
    dk.build(coll, root)
    pv.build(coll, root)

    # ---------- 栏杆：立柱 + 双道扶手 + 底部灯带
    rl = Builder('HX_Rail', steel)
    gl = Builder('HX_Light', light)
    for i in range(0, N + 1):
        y = ys[i]
        x = deck_center(y); w = deck_w(y) / 2; z = deck_z(y)
        for sx in (-1, 1):
            rl.box(x + sx * (w + 0.12), y, z + 0.05, 0.12, 0.12, 1.25)
    # 通长扶手：沿曲线分段折线
    for sx in (-1, 1):
        for i in range(N):
            y0, y1 = ys[i], ys[i + 1]
            x0 = deck_center(y0) + sx * (deck_w(y0) / 2 + 0.12)
            x1 = deck_center(y1) + sx * (deck_w(y1) / 2 + 0.12)
            z0 = deck_z(y0) + 1.30; z1 = deck_z(y1) + 1.30
            rl.beam((x0, y0, z0), (x1, y1, z1), 0.10, 0.10)
            z0 = deck_z(y0) + 0.72; z1 = deck_z(y1) + 0.72
            rl.beam((x0, y0, z0), (x1, y1, z1), 0.07, 0.07)
    for i in range(N):
        y0, y1 = ys[i], ys[i + 1]
        for sx in (-1, 1):
            x0 = deck_center(y0) + sx * (deck_w(y0) / 2 - 0.02)
            x1 = deck_center(y1) + sx * (deck_w(y1) / 2 - 0.02)
            gl.box((x0 + x1) / 2, (y0 + y1) / 2, deck_z(y0) - 0.02, 0.10, abs(y1 - y0) * 0.9, 0.08)
    rl.build(coll, root)
    gl.build(coll, root)

    # ---------- 主拱：斜拱 loft（方箱截面，沿曲线 26 段）
    an = 26
    ard = Builder('HX_Arch', white)
    for i in range(an):
        t0 = -1 + 2 * i / an; t1 = -1 + 2 * (i + 1) / an
        p0 = arch_pt(t0); p1 = arch_pt(t1)
        s0 = 1.55 - 0.55 * abs(t0)     # 拱脚粗、拱顶细
        s1 = 1.55 - 0.55 * abs(t1)
        d0 = 2.2 - 0.9 * abs(t0)
        d1 = 2.2 - 0.9 * abs(t1)
        ard.tapered([(p0[0] - s0, p0[1] - d0), (p0[0] + s0, p0[1] - d0),
                     (p0[0] + s0, p0[1] + d0), (p0[0] - s0, p0[1] + d0)],
                    [(p1[0] - s1, p1[1] - d1), (p1[0] + s1, p1[1] - d1),
                     (p1[0] + s1, p1[1] + d1), (p1[0] - s1, p1[1] + d1)],
                    p0[2], p1[2], cap=False)
    # 拱脚：两个混凝土基座（落在岸/水中承台）
    for sgn in (-1, 1):
        p = arch_pt(sgn * 0.985)
        ard.box(p[0], p[1], 0, 7.5, 9.0, p[2] * 0.55)
        ard.box(deck_center(p[1]), p[1], 0, 11.0, 13.0, 4.0)
    ard.build(coll, root)

    # ---------- 斜拉索：拱身向两侧桥面呈扇形（每侧 17 根）
    cb = Builder('HX_Cable', cablem)
    for k in range(17):
        t = -0.86 + 1.72 * k / 16
        p = arch_pt(t)
        yd = p[1]
        for sx in (-1, 1):
            xe = deck_center(yd) + sx * (deck_w(yd) / 2 - 0.25)
            ze = deck_z(yd) + 0.10
            cb.beam((p[0] + sx * 1.1, yd, p[2] - 1.2), (xe, yd, ze), 0.11, 0.11)
    cb.build(coll, root)

    # ---------- 桥面细部：玻璃栏板分格 + 铺装横向拼缝 + 盲道
    gls = HM.glass('HX_GlassPanel', base=(0.30, 0.36, 0.39), rough=0.05, tint=(0.10, 0.12, 0.14), glow=0.06)
    gp = Builder('HX_GlassPanel', gls)
    seam = Builder('HX_Seam', HM.pbr('HX_Seam', (0.30, 0.30, 0.29), rough=0.9))
    tact = Builder('HX_Tactile', HM.pbr('HX_Tactile', (0.72, 0.62, 0.30), rough=0.75))
    for i in range(N):
        y0, y1 = ys[i], ys[i + 1]
        x0, x1 = deck_center(y0), deck_center(y1)
        w0, w1 = deck_w(y0) / 2, deck_w(y1) / 2
        z0, z1 = deck_z(y0), deck_z(y1)
        for sx in (-1, 1):
            gp.quad((x0 + sx * (w0 - 0.10), y0, z0 + 0.18), (x0 + sx * (w0 - 0.10), y0, z0 + 1.08),
                    (x1 + sx * (w1 - 0.10), y1, z1 + 1.08), (x1 + sx * (w1 - 0.10), y1, z1 + 0.18),
                    flip=(sx > 0))
        seam.box((x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.015, deck_w(y0) - 1.6, 0.06, 0.012)
        tact.box((x0 + x1) / 2 - 1.2, (y0 + y1) / 2, z0 + 0.02, 0.30, abs(y1 - y0) * 0.96, 0.02)
    gp.build(coll, root); seam.build(coll, root); tact.build(coll, root)

    # ---------- 拱肋加劲肋 + 索锚节点板 + 拱顶连续灯带
    rib = Builder('HX_Rib', white)
    node = Builder('HX_Node', steel)
    arc_l = Builder('HX_ArchLight', HM.lit('HX_ArchLight', (1.0, 0.86, 0.62), 4.2))
    for i in range(an):
        t0 = -1 + 2 * i / an; t1 = -1 + 2 * (i + 1) / an
        p0 = arch_pt(t0); p1 = arch_pt(t1)
        s0 = 1.55 - 0.55 * abs(t0); s1 = 1.55 - 0.55 * abs(t1)
        for sx in (-1, 1):
            rib.beam((p0[0] + sx * (s0 + 0.10), p0[1] - 0.9, p0[2] + 0.15),
                     (p1[0] + sx * (s1 + 0.10), p1[1] - 0.9, p1[2] + 0.15), 0.14, 0.34)
    nl = 56
    for i in range(nl):
        t0 = -1 + 2 * i / nl; t1 = -1 + 2 * (i + 1) / nl
        p0 = arch_pt(t0); p1 = arch_pt(t1)
        arc_l.box((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 + 1.05,
                  0.13, math.hypot(p1[1] - p0[1], p1[2] - p0[2]) * 1.02, 0.11)
    for k in range(17):
        t = -0.86 + 1.72 * k / 16
        p = arch_pt(t)
        for sx in (-1, 1):
            node.box(p[0] + sx * 1.25, p[1], p[2] - 1.25, 0.55, 0.75, 1.5)
    rib.build(coll, root); node.build(coll, root); arc_l.build(coll, root)

    # ---------- 桥墩：两座 V 形水中墩 + 承台
    pr = Builder('HX_Pier', white)
    for sgn in (-1, 1):
        y = sgn * 66
        x = deck_center(y)
        pr.box(x, y, -1.0, 9.0, 7.0, deck_z(y) - 2.2)     # 墩身
        for sx in (-1, 1):
            pr.beam((x + sx * 3.0, y - 3.2, deck_z(y) - 2.0), (x + sx * 1.4, y, deck_z(y) - 0.9), 1.4, 1.2)
        pr.box(x, y, -1.6, 15.0, 12.0, 1.2)                # 承台
    pr.build(coll, root)

    # ---------- 两端引桥 / 桥头台阶
    ap = Builder('HX_Approach', pave)
    for sgn in (-1, 1):
        y = sgn * (HALF - 10)
        x = deck_center(y)
        ap.box(x, y + sgn * 10, 6.4, 13.0, 20.0, 0.9)      # 引桥板
        for k in range(6):                                  # 6 级台阶
            ap.box(x, y + sgn * (20 + k * 1.4), 6.4 - 0.36 * (k + 1), 13.0, 1.4, 0.36)
    ap.build(coll, root)
    # ---------- 桥头：二沙岛侧小广场 / 塔侧接驳台阶 + 无障碍坡道
    plaza = Builder('HX_Plaza', pave)
    kerb = Builder('HX_Kerb', HM.pbr('HX_Kerb', (0.70, 0.69, 0.64), rough=0.8))
    yE = HALF
    for sgn, yy in ((1, 172), (-1, -168)):
        x0 = deck_center(sgn * yE)
        plaza.box(x0, yy, ZT0, 46, 26, 0.35)
        # 广场铺装分格
        for k in range(-2, 3):
            kerb.box(x0 + k * 9, yy, ZT0 + 0.36, 0.12, 25.6, 0.03)
        for k in range(-1, 2):
            kerb.box(x0, yy + k * 8, ZT0 + 0.36, 45.6, 0.12, 0.03)
    # 广场树池 + 长椅 + 灯柱
    lampm = HM.pbr('HX_LampPost', (0.55, 0.56, 0.56), rough=0.4, metal=0.7)
    bulb = HM.lit('HX_Bulb', (1.0, 0.84, 0.60), 3.0)
    seat = HM.pbr('HX_Seat', (0.36, 0.26, 0.16), rough=0.6)
    lamp = Builder('HX_Lamp', lampm); bl = Builder('HX_BulbB', bulb); st = Builder('HX_SeatB', seat)
    planter = Builder('HX_Planter', HM.pbr('HX_Planter', (0.62, 0.60, 0.55), rough=0.85, bevel=0.0))
    for sgn, yy in ((1, 172), (-1, -168)):
        x0 = deck_center(sgn * yE)
        for k in range(-2, 3):
            px = x0 + k * 9.5
            planter.box(px, yy + sgn * 9.5, ZT0 + 0.36, 3.6, 3.6, 0.55)
            lamp.box(px, yy - sgn * 10.0, ZT0 + 0.36, 0.24, 0.24, 4.6)
            bl.box(px, yy - sgn * 10.0, ZT0 + 4.9, 0.55, 0.55, 0.45)
        for k in range(-1, 2):
            st.box(x0 + k * 12.0, yy + sgn * 4.2, ZT0 + 0.42, 2.6, 0.55, 0.45)
            st.box(x0 + k * 12.0, yy + sgn * 4.2, ZT0 + 0.86, 2.6, 0.10, 0.50)
    lamp.build(coll, root); bl.build(coll, root); st.build(coll, root); planter.build(coll, root)
    plaza.build(coll, root); kerb.build(coll, root)

    # 无障碍坡道（塔侧，1:12，沿 x 向折返两次）
    ramp = Builder('HX_Ramp', pave)
    ramp_wall = Builder('HX_RampWall', HM.pbr('HX_RampWall', (0.80, 0.78, 0.72), rough=0.85, bevel=0.0))
    yb = -HALF - 2
    x1 = deck_center(-HALF) + 24
    run = 7.0 * 12
    seg = 6
    for i in range(seg):
        t0 = i / seg; t1 = (i + 1) / seg
        xa = deck_center(-HALF) + (x1 - deck_center(-HALF)) * t0
        xb = deck_center(-HALF) + (x1 - deck_center(-HALF)) * t1
        za = 7.0 - 7.0 * t0; zb = 7.0 - 7.0 * t1
        ramp.quad((xa, yb - 2.0, za), (xa, yb + 2.0, za), (xb, yb + 2.0, zb), (xb, yb - 2.0, zb))
        ramp.quad((xa, yb - 2.0, za - 0.4), (xa, yb + 2.0, za - 0.4), (xb, yb + 2.0, zb - 0.4), (xb, yb - 2.0, zb - 0.4), flip=True)
        for sy in (-1, 1):
            ramp_wall.box((xa + xb) / 2, yb + sy * 2.15, min(za, zb) - 0.2, abs(xb - xa) + 0.1, 0.3, 1.1)
    ramp.build(coll, root); ramp_wall.build(coll, root)

    # 塔侧接驳台阶（10 级）
    stp = Builder('HX_Steps', pave)
    for k in range(10):
        stp.box(deck_center(-HALF) + 6, yb - 2.0 - k * 1.4, 7.0 - 0.7 * (k + 1), 14.0, 1.4, 0.7)
    stp.build(coll, root)

    # ---------- 拱脚围堰：钢板桩环形围堰 + 抽水后的干施工坑
    cof = Builder('HX_Coffer', HM.pbr('HX_Coffer', (0.42, 0.40, 0.36), rough=0.8))
    for sgn in (-1, 1):
        p = arch_pt(sgn * 0.985)
        y = p[1]
        w, d = 30.0, 24.0
        for sx in (-1, 1):
            cof.box(p[0] + sx * w / 2, y, -2.0, 1.6, d, 3.0)
        for sy in (-1, 1):
            cof.box(p[0], y + sy * d / 2, -2.0, w, 1.6, 3.0)
    cof.build(coll, root)

    # ---------- 江水（低粗糙度，承接拱灯与桥面灯带倒影）
    if not PANO:
        wm = HM.pbr('HX_Water', (0.018, 0.030, 0.042), rough=0.035, metal=0.20)
        wt = Builder('HX_Water', wm)
        wt.quad((-900, -142, 0.04), (900, -142, 0.04), (900, 142, 0.04), (-900, 142, 0.04))
        wt.build(coll, root)

    return coll, root


def main():
    reset_scene()
    coll, root = build()
    NIGHT = os.environ.get('HX_NIGHT') == '1'
    if NIGHT:
        K.world_gradient(0.55, horizon=(0.055, 0.075, 0.110), mid=(0.020, 0.032, 0.060),
                         zenith=(0.004, 0.008, 0.020), zmax=1.0, mid_pos=0.12)
        K.sun(energy=0.25, elev=34, az=-58, color=(0.55, 0.68, 0.95), angle=1.2)
        K.area('Key', (-160, -360, 220), (0, 0, 40), 260000, (0.55, 0.70, 1.0), (160, 110))
        K.area('Fill', (220, -180, 80), (0, 10, 40), 150000, (0.30, 0.45, 0.85), (130, 100))
        K.area('Rim', (80, 320, 160), (0, 10, 60), 220000, (1.0, 0.62, 0.38), (100, 80))
        K.ground(9000, (0.020, 0.028, 0.035))
        K.camera((330, -520, 150), (0, 20, 34), lens=52)
        K.settings(1400, 1200, samples=110, exposure=0.85, look='AgX - Medium High Contrast')
    else:
        K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                         zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
        K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
        K.area('Key', (-160, -360, 220), (0, 0, 40), 900000, (1.0, 0.78, 0.56), (160, 110))
        K.area('Fill', (220, -180, 80), (0, 10, 40), 420000, (0.45, 0.60, 0.95), (130, 100))
        K.area('Rim', (80, 320, 160), (0, 10, 60), 900000, (1.0, 0.55, 0.35), (100, 80))
        K.ground(9000, (0.055, 0.075, 0.042))
        K.camera((330, -520, 150), (0, 20, 34), lens=52)
        K.settings(1400, 1200, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.visible_camera = False
            o.visible_glossy = False
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + ('haixin_night.blend' if NIGHT else 'haixin.blend'))
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
