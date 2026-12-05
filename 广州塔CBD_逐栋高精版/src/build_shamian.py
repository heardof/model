"""沙面岛历史街区：新古典/殖民风建筑群 + 中央大街 + 沙面堂
用法：blender -b -P src/build_shamian.py
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K
import cbd_kit as C
import hero_mat as HM
from detail_lib import reset_scene, new_collection, add_root, Builder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANO = os.environ.get('CBD_PANO') == '1'


def build_shamian():
    coll = new_collection('Shamian'); root = add_root('SM_ROOT', coll)
    cream = HM.pbr('SM_Cream', (0.88, 0.84, 0.72), rough=0.55)
    ochre = HM.pbr('SM_Ochre', (0.80, 0.62, 0.42), rough=0.6)
    pale = HM.pbr('SM_Pale', (0.86, 0.86, 0.82), rough=0.5)
    brick = HM.pbr('SM_Brick', (0.55, 0.28, 0.22), rough=0.7)
    trim = HM.pbr('SM_Trim', (0.94, 0.93, 0.88), rough=0.4)
    dark = HM.glass('SM_Glass', (0.10, 0.13, 0.15), rough=0.08)
    wood = HM.pbr('SM_Wood', (0.30, 0.20, 0.12), rough=0.7)
    roofm = HM.pbr('SM_Roof', (0.34, 0.22, 0.18), rough=0.6)
    pave = HM.pbr('SM_Pave', (0.60, 0.58, 0.53), rough=0.75)
    grass = HM.pbr('SM_Grass', (0.15, 0.28, 0.11), rough=0.9)
    trunk = HM.pbr('SM_Trunk', (0.22, 0.17, 0.12), rough=0.9)
    leaf = HM.pbr('SM_Leaf', (0.12, 0.26, 0.09), rough=0.9)

    # 岛体与路网
    isl = Builder('SM_Island', pave); isl.box(0, 0, 0, 880, 330, 1.0); isl.build(coll, root)
    gd = Builder('SM_Lawn', grass)
    for sx in (-1, 1):
        gd.box(sx * 300, 0, 1.0, 250, 300, 0.35)
    gd.build(coll, root)
    ave = Builder('SM_Ave', pave); ave.box(0, 0, 1.0, 880, 24, 0.2); ave.build(coll, root)
    for sy in (-1, 1):
        ave.box(0, sy * 90, 1.0, 880, 14, 0.2)
    ave.build(coll, root)

    # 24 栋沿街建筑（南北两排，逐栋不同）
    mats = [cream, ochre, pale, brick]
    random.seed(23)
    for side in (-1, 1):
        for i in range(12):
            x = -420 + i * 74
            w = 54 + random.choice((0, 6, 10))
            d = 34 + random.choice((0, 6))
            fl = random.choice((3, 3, 4))
            h = fl * 4.6 + 1.5
            y = side * 66
            m = mats[(i + (side > 0)) % 4]
            b = Builder('SM_%d%d' % (side, i), m)
            b.box(x, y, 1.0, w, d, h)
            b.build(coll, root)
            # 底层拱廊 + 楼层窗：正反两面都做（临街与临江）
            for fs in (-1, 1):
                yy = y + fs * (d / 2)
                arc = Builder('SM_%d%dc%d' % (side, i, fs), trim)
                n = int(w // 8)
                for k in range(n + 1):
                    arc.box(x - w / 2 + k * 8, yy + fs * 0.9, 1.0, 1.5, 1.8, fl * 4.6)
                for k in range(n):
                    arc.box(x - w / 2 + 4 + k * 8, yy + fs * 1.0, 1.0 + fl * 4.6 - 1.2, 7.4, 1.2, 1.2)
                arc.build(coll, root)
                win = Builder('SM_%d%dw%d' % (side, i, fs), dark)
                for f in range(1, fl):
                    for k in range(n):
                        wx = x - w / 2 + 4 + k * 8
                        win.box(wx, yy + fs * 1.1, 1.0 + f * 4.6 + 1.0, 3.6, 0.4, 2.8)
                win.build(coll, root)
            # 阳台/雨棚（偶数栋）
            if i % 2 == 0:
                bal = Builder('SM_%d%db' % (side, i), trim)
                bal.box(x, y - side * (d / 2 + 1.2), 1.0 + 4.6, w * 0.6, 3.2, 0.4)
                bal.box(x, y - side * (d / 2 + 2.9), 1.0 + 5.0, w * 0.6, 0.2, 0.9)
                bal.build(coll, root)
            # 檐口 + 女儿墙
            cr = Builder('SM_%d%dz' % (side, i), trim)
            cr.box(x, y, 1.0 + h, w + 1.4, d + 1.4, 0.55)
            cr.box(x, y, 1.0 + h + 0.55, w, d, 0.85)
            cr.build(coll, root)
            # 三分之一做四坡红瓦屋顶
            if i % 3 == 0:
                rr = Builder('SM_%d%dr' % (side, i), roofm)
                z0 = 1.0 + h + 1.4
                hw, hd = w * 0.5, d * 0.5
                tx, ty = hw * 0.45, hd * 0.35
                rr.quad((x - hw, y - hd, z0), (x + hw, y - hd, z0), (x + tx, y - ty, z0 + 3.2), (x - tx, y - ty, z0 + 3.2))
                rr.quad((x + hw, y + hd, z0), (x - hw, y + hd, z0), (x - tx, y + ty, z0 + 3.2), (x + tx, y + ty, z0 + 3.2))
                rr.quad((x + hw, y - hd, z0), (x + hw, y + hd, z0), (x + tx, y + ty, z0 + 3.2), (x + tx, y - ty, z0 + 3.2))
                rr.quad((x - hw, y + hd, z0), (x - hw, y - hd, z0), (x - tx, y - ty, z0 + 3.2), (x - tx, y + ty, z0 + 3.2))
                rr.build(coll, root)

    # 沙面堂（教堂）：白墙 + 山墙 + 钟塔 + 尖顶
    chb = Builder('SM_Chapel', pale); chb.box(210, 0, 1.0, 46, 30, 14); chb.build(coll, root)
    gb = Builder('SM_ChapelG', trim)
    gb.quad((210 - 23, 0, 15.0), (210 + 23, 0, 15.0), (210, 0, 22.0), (210, 0, 22.0)) if False else None
    gb.build(coll, root)
    tw = Builder('SM_Tower', pale); tw.box(210, -22, 1.0, 12, 12, 26); tw.build(coll, root)
    sp = Builder('SM_Spire', roofm); sp.cylinder(210, -22, 27, 8.0, 12, seg=8, taper=0.02); sp.build(coll, root)
    cr = Builder('SM_Cross', trim)
    cr.box(210, -22, 39, 0.4, 0.4, 3.0); cr.box(210, -22, 40.4, 2.4, 0.4, 0.4)
    cr.build(coll, root)

    # 行道树、路灯、长椅、喷泉
    tr = Builder('SM_Trunk', trunk); lf = Builder('SM_Canopy', leaf)
    random.seed(31)
    for i in range(26):
        x = -420 + i * 34
        y = random.choice((-30, 30)) + random.uniform(-4, 4)
        h = 6.5 + random.uniform(0, 2.5)
        tr.cylinder(x, y, 1.0, 0.34, h, seg=8)
        C.ellipsoid(lf, x, y, 1.0 + h, 3.2 + random.uniform(0, 1.2), 3.2, 3.0, seg=12, rings=6)
    tr.build(coll, root); lf.build(coll, root)
    lp = Builder('SM_Lamp', HM.lit('SM_L', (1.0, 0.78, 0.48), strength=4.2))
    for i in range(18):
        lp.cylinder(-400 + i * 48, 12.5, 1.2, 0.12, 4.2, seg=8)
    lp.build(coll, root)
    bn = Builder('SM_Bench', wood)
    for i in range(12):
        bn.box(-400 + i * 70, -12, 1.2, 4.0, 1.0, 0.45)
    bn.build(coll, root)
    fw = Builder('SM_Fountain', pave); fw.cylinder(0, 0, 1.1, 12, 1.2, seg=36); fw.build(coll, root)
    fww = Builder('SM_FountainW', HM.glass('SM_Wt', (0.10, 0.20, 0.24), rough=0.05))
    fww.cylinder(0, 0, 1.2, 10.6, 0.5, seg=36); fww.build(coll, root)
    return coll, root


def main():
    reset_scene()
    coll, root = build_shamian()
    K.world_gradient(0.92, horizon=(0.80, 0.46, 0.24), mid=(0.24, 0.28, 0.36),
                     zenith=(0.035, 0.065, 0.150), zmax=1.0, mid_pos=0.16)
    K.sun(energy=8.6, elev=23, az=-56, color=(1.0, 0.72, 0.48), angle=0.8)
    K.area('Key', (-240, -320, 260), (0, 0, 70), 1100000, (1.0, 0.78, 0.56), (150, 100))
    K.area('Fill', (300, -170, 100), (0, 10, 70), 550000, (0.45, 0.60, 0.95), (140, 110))
    K.area('Rim', (90, 280, 140), (0, 20, 90), 1400000, (1.0, 0.55, 0.35), (110, 80))
    K.ground(16000, (0.055, 0.075, 0.042))
    K.camera((270, -420, 82), (0, 0, 24), lens=44)
    K.settings(1600, 900, samples=80, exposure=-0.24, look='AgX - Medium High Contrast')
    out = os.path.join(ROOT, 'out', 'models', ('pano_' if PANO else '') + 'shamian.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))


main()
