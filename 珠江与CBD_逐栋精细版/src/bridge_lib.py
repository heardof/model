"""bridge_lib.py — 海心桥、猎德大桥、广州塔有轨电车站/观光列车。

桥和车站都建成独立 .blend，世界坐标由合成脚本摆放。
尺寸取自公开资料：海心桥 488 m 全长、198 m 主跨、56 m 拱高、15 m 宽；
猎德大桥 480 m 主桥、47+219+167+47 m 跨径、128 m 贝壳塔、36.1 m 宽。
"""
import bpy
import math
import random
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detail_lib import (
    reset_scene, new_collection, add_root, material, mat_glass, mat_metal,
    mat_concrete, mat_stone, mat_lit, mat_cool_lit, mat_red,
    chamfer_rect, Builder, add_box_obj, add_cyl_obj, save_as,
)

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pal(prefix):
    return dict(
        glass=mat_glass(prefix + '_Glass', base=(0.012, 0.026, 0.040), rough=0.06, metallic=0.72,
                        tint=(0.006, 0.016, 0.030)),
        metal=mat_metal(prefix + '_Metal', base=(0.66, 0.68, 0.68), rough=0.26, metallic=0.70),
        white=material(prefix + '_White', (0.76, 0.75, 0.70), rough=0.42),
        dark=material(prefix + '_Dark', (0.025, 0.030, 0.038), metallic=0.35, rough=0.38),
        metal_dark=material(prefix + '_MetalDark', (0.045, 0.050, 0.058), metallic=0.45, rough=0.32),
        stone=mat_stone(prefix + '_Stone', base=(0.34, 0.32, 0.28), rough=0.55),
        asphalt=material(prefix + '_Asphalt', (0.035, 0.038, 0.042), rough=0.62),
        grass=material(prefix + '_Grass', (0.035, 0.082, 0.045), rough=0.82),
        warm=mat_lit(prefix + '_Warm', color=(1.0, 0.56, 0.22), strength=8.0),
        cool=mat_lit(prefix + '_Cool', color=(0.38, 0.58, 0.95), strength=4.0),
        red=mat_red(prefix + '_Red', strength=7.0),
        pink=material(prefix + '_Pink', (0.55, 0.04, 0.20), rough=0.45,
                      emission=(0.30, 0.02, 0.10), strength=0.55),
        wood=material(prefix + '_Wood', (0.28, 0.14, 0.06), rough=0.55),
    )


def _ribbon(b, pts, width, z_off=0.0, thickness=0.8):
    """A vertical-sided deck ribbon along a polyline in x/y."""
    n = len(pts)
    for i in range(n - 1):
        p = pts[i]; q = pts[i + 1]
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * width / 2, dx / L * width / 2
        b.quad((p[0] + nx, p[1] + ny, z_off),
               (q[0] + nx, q[1] + ny, z_off),
               (q[0] - nx, q[1] - ny, z_off),
               (p[0] - nx, p[1] - ny, z_off))
        # underside
        b.quad((p[0] + nx, p[1] + ny, z_off - thickness),
               (p[0] - nx, p[1] - ny, z_off - thickness),
               (q[0] - nx, q[1] - ny, z_off - thickness),
               (q[0] + nx, q[1] + ny, z_off - thickness))
        # edge fascia
        for s in (1, -1):
            b.quad((p[0] + s * nx, p[1] + s * ny, z_off),
                   (q[0] + s * nx, q[1] + s * ny, z_off),
                   (q[0] + s * nx, q[1] + s * ny, z_off - thickness),
                   (p[0] + s * nx, p[1] + s * ny, z_off - thickness))


def build_haixin():
    prefix = 'Haixin'
    sc = reset_scene(); coll = new_collection('Haixin_Bridge'); root = add_root('Haixin_Bridge_Root', coll)
    p = pal(prefix)
    L = 488.0
    span = 198.0
    arch_h = 56.0
    width = 15.0
    deck_z = 10.0

    # curved plan: slight U, 129 m radius approximation
    ys = [(-L / 2) + L * i / 80 for i in range(81)]
    def x_at(y):
        # ends flare out, center bows north; a shallow arc
        return 8.0 * (1 - (y / (L / 2)) ** 2) - 4.0 * (y / (L / 2)) ** 2

    pts = [(x_at(y), y) for y in ys]
    deck = Builder(prefix + '_Deck', p['white'])
    _ribbon(deck, pts, width, z_off=deck_z, thickness=0.9)
    deck.build(coll, root)
    # deck paving / central walking strip
    pave = Builder(prefix + '_Paving', p['stone'])
    _ribbon(pave, pts, width - 2.0, z_off=deck_z + 0.03, thickness=0.08)
    pave.build(coll, root)
    # glass/wood parapets
    rail = Builder(prefix + '_Parapets', p['wood'])
    for side in (1, -1):
        for i in range(len(pts) - 1):
            a = pts[i]; b = pts[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]
            Ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / Ln, dx / Ln
            rail.beam((a[0] + side * nx * width / 2, a[1] + side * ny * width / 2, deck_z + 1.15),
                      (b[0] + side * nx * width / 2, b[1] + side * ny * width / 2, deck_z + 1.15),
                      w=0.12, h=0.12)
    rail.build(coll, root)
    # planter boxes along both edges: pink/green
    planter = Builder(prefix + '_Planters', p['grass'])
    for side in (1, -1):
        for i in range(1, len(pts) - 1, 4):
            a = pts[i]
            planter.box(a[0] + side * (width / 2 - 1.3), a[1], deck_z + 0.1, 5.0, 1.4, 1.0)
    planter.build(coll, root)
    flower = Builder(prefix + '_Flowers', p['pink'])
    for side in (1, -1):
        for i in range(1, len(pts) - 1, 4):
            a = pts[i]
            flower.box(a[0] + side * (width / 2 - 1.3), a[1], deck_z + 1.15, 5.0, 1.5, 0.25)
    flower.build(coll, root)

    # arch: parabola, leaning 10 degrees east
    arch_pts = []
    N = 28
    for i in range(N + 1):
        y = -span / 2 + span * i / N
        t = y / (span / 2)
        z = deck_z + arch_h * (1 - t * t)
        x = 10.0 * (1 - t * t) + 6.0 * t
        arch_pts.append((x, y, z))
    arch = Builder(prefix + '_Arch', p['white'])
    for i in range(N):
        arch.beam(arch_pts[i], arch_pts[i + 1], w=2.8, h=4.0)
    arch.build(coll, root)
    # 23 hangers
    hang = Builder(prefix + '_Hangers', p['metal'])
    for k in range(23):
        y = -span / 2 + span * (k + 1) / 24
        t = y / (span / 2)
        ztop = deck_z + arch_h * (1 - t * t)
        x = 10.0 * (1 - t * t) + 6.0 * t
        hang.beam((x, y, ztop), (x, y, deck_z + 0.2), w=0.14, h=0.14)
    hang.build(coll, root)
    # approach ramps (273 m east / 250 m west) as low ribbons
    for side, length in ((1, 273), (-1, 250)):
        yy = [side * (L / 2 + length * i / 20) for i in range(21)]
        ramp = Builder(f'{prefix}_Ramp_{side}', p['stone'])
        _ribbon(ramp, [(x_at(y), y) for y in yy], width, z_off=deck_z - 0.5, thickness=0.8)
        ramp.build(coll, root)
    # soft warm lighting under arch
    lights = Builder(prefix + '_Lights', p['warm'])
    for i in range(16):
        y = -span / 2 + span * i / 16
        lights.box(0, y, deck_z - 0.8, 0.35, 0.35, 0.25)
    lights.build(coll, root)
    add_cyl_obj(prefix + '_Beacon', coll, 0, 0, deck_z + arch_h + 6, 0.3, 2.0, p['red'], seg=8, root=root)

    path = os.path.join(OUT, 'out/models/04a_海心桥_488m.blend')
    save_as(path)
    print('HAIXIN_SAVED', path)


def build_liede():
    prefix = 'Liede'
    sc = reset_scene(); coll = new_collection('Liede_Bridge'); root = add_root('Liede_Bridge_Root', coll)
    p = pal(prefix)
    L = 480.0
    span = 219.0
    deck_z = 20.0
    width = 36.1
    tower_h = 128.0

    # deck: 47 + 219 + 167 + 47 arrangement, built as one continuous box with curved profile
    ys = [(-L / 2) + L * i / 60 for i in range(61)]
    deck = Builder(prefix + '_Deck', p['asphalt'])
    _ribbon(deck, [(0, y) for y in ys], width, z_off=deck_z, thickness=2.2)
    deck.build(coll, root)
    # road lanes + central median
    road = Builder(prefix + '_Road_Markings', p['white'])
    for y in ys[:-1]:
        road.box(-width / 4, y, deck_z + 0.03, 0.15, 2.0, 0.05)
        road.box(width / 4, y, deck_z + 0.03, 0.15, 2.0, 0.05)
    road.box(0, 0, deck_z + 0.05, 0.55, L, 0.08)
    road.build(coll, root)
    # walkways / railings
    rail = Builder(prefix + '_Railings', p['metal'])
    for side in (-1, 1):
        for i in range(len(ys) - 1):
            rail.beam((side * (width / 2 - 1.0), ys[i], deck_z + 1.1),
                      (side * (width / 2 - 1.0), ys[i + 1], deck_z + 1.1), w=0.12, h=0.12)
    rail.build(coll, root)

    # shell pylon: oval ring in X-Z plane, two shells
    for yo in (-4.8, 4.8):
        ring = Builder(f'{prefix}_Pylon_Shell_{yo}', p['white'])
        N = 32
        pts = []
        for i in range(N + 1):
            a = 2 * math.pi * i / N
            x = 28.0 * math.cos(a)
            z = deck_z + 0.5 + 54.0 + 53.0 * math.sin(a)
            pts.append((x, yo, z))
        for i in range(N):
            ring.beam(pts[i], pts[i + 1], w=3.0, h=4.0)
        ring.build(coll, root)
    # pylon legs / ring base
    base = Builder(prefix + '_Pylon_Base', p['stone'])
    for xo in (-20, 20):
        base.box(xo, 0, deck_z - 2, 10, 12, 24)
    base.build(coll, root)
    # cross beam / top tie
    add_box_obj(prefix + '_Pylon_Cross', coll, 0, 0, tower_h - 18, 34, 10, 3.5, p['white'], root=root)

    # main cables and 28 hangers: pylon top to deck ends
    top = (0, 0, tower_h + 2)
    cables = Builder(prefix + '_Cables', p['metal'])
    # main span + side spans
    for y_end in (-L / 2, L / 2):
        for xo in (-9, 9):
            # catenary approximated by 6 segments
            for i in range(6):
                t0, t1 = i / 6, (i + 1) / 6
                z0 = tower_h + 2 - (tower_h - deck_z) * (t0 ** 1.8)
                z1 = tower_h + 2 - (tower_h - deck_z) * (t1 ** 1.8)
                cables.beam((xo, y_end * t0, z0), (xo, y_end * t1, z1), w=0.16, h=0.16)
    # 28 hangers
    for k in range(28):
        y = -span / 2 + span * (k + 1) / 29
        t = abs(y) / (L / 2)
        ztop = tower_h + 2 - (tower_h - deck_z) * (t ** 1.8)
        for xo in (-9, 9):
            cables.beam((xo, y, ztop), (xo, y, deck_z + 0.3), w=0.10, h=0.10)
    cables.build(coll, root)

    # approach piers
    piers = Builder(prefix + '_Piers', p['stone'])
    for y in (-L / 2 + 20, -L / 2 + 70, L / 2 - 20, L / 2 - 80):
        piers.box(0, y, 0, 18, 10, deck_z - 2)
    piers.build(coll, root)
    # lamps along deck
    lamps = Builder(prefix + '_Lamps', p['warm'])
    for i in range(0, 60, 3):
        y = ys[i]
        for side in (-1, 1):
            lamps.box(side * (width / 2 - 1.2), y, deck_z + 2.5, 0.3, 0.3, 4.5)
    lamps.build(coll, root)
    add_cyl_obj(prefix + '_Beacon', coll, 0, 0, tower_h + 5, 5.0, 25, p['white'], seg=24,
                taper=0.55, root=root)
    add_cyl_obj(prefix + '_Beacon_Red', coll, 0, 0, tower_h + 30, 0.3, 2, p['red'], seg=8, root=root)

    path = os.path.join(OUT, 'out/models/04b_猎德大桥_480m.blend')
    save_as(path)
    print('LIEDE_SAVED', path)


def _tram_body(prefix, coll, root, x, y, z, scale=1.0, angle=0.0):
    p = pal('Tram')
    # three articulated modules, white body, magenta flower band, dark windows
    sections = [(-13, 9.5), (-2.5, 9.5), (8, 9.5)]
    body = Builder(prefix + '_Body', p['white'])
    for sx, ln in sections:
        body.box(x + sx, y, z, ln * scale, 2.65, 3.3, rot=angle)
        # window band
        win = Builder(prefix + f'_Windows_{sx}', p['dark'])
        win.box(x + sx, y - 1.33, z + 1.65, ln * scale - 1.0, 0.08, 1.15, rot=angle)
        win.build(coll, root)
        # flower decal band
        dec = Builder(prefix + f'_Flowers_{sx}', p['pink'])
        dec.box(x + sx, y - 1.36, z + 0.8, ln * scale - 1.2, 0.06, 0.55, rot=angle)
        dec.build(coll, root)
    body.build(coll, root)
    # front cab windshield / lights
    add_box_obj(prefix + '_Windshield', coll, x - 17.8, y, z + 1.7, 0.12, 2.4, 1.1, p['dark'], root=root)
    add_box_obj(prefix + '_Headlight', coll, x - 18.0, y, z + 1.1, 0.1, 0.6, 0.3, p['warm'], root=root)
    # roof AC and pantograph
    add_box_obj(prefix + '_Roof_AC', coll, x + 8, y, z + 3.3, 4.0, 1.8, 0.5, p['metal'], root=root)
    pan = Builder(prefix + '_Pantograph', p['metal'])
    pan.beam((x + 8, y, z + 3.8), (x + 8, y - 1.7, z + 5.4), w=0.14, h=0.14)
    pan.beam((x + 8, y - 1.7, z + 5.4), (x + 11, y - 2.4, z + 5.8), w=0.14, h=0.14)
    pan.build(coll, root)
    # wheels / bogies
    wheels = Builder(prefix + '_Wheels', p['dark'])
    for xx in (x - 14, x + 13):
        for yy in (-1.2, 1.2):
            wheels.cylinder(xx, y + yy, z + 0.35, 0.42, 0.22, seg=12)
    wheels.build(coll, root)


def build_tram_station():
    prefix = 'CantonTram'
    sc = reset_scene(); coll = new_collection('Canton_Tram_Station'); root = add_root('Canton_Tram_Root', coll)
    p = pal(prefix)
    # track corridor: x -250..750, y=0, grass bed and rails
    grass = Builder(prefix + '_Grass_Bed', p['grass'])
    grass.box(250, 0, 0.0, 1000, 7.0, 0.18)
    grass.build(coll, root)
    sleepers = Builder(prefix + '_Sleepers', p['stone'])
    for i in range(501):
        sleepers.box(-250 + i * 2.0, 0, 0.12, 0.6, 2.8, 0.18)
    sleepers.build(coll, root)
    rails = Builder(prefix + '_Rails', p['metal'])
    for yy in (-0.7175, 0.7175):
        rails.box(250, yy, 0.30, 1000, 0.14, 0.16)
        rails.box(250, yy + 0.10, 0.38, 1000, 0.06, 0.07)
    rails.build(coll, root)
    # station platforms at x 250..430, two sides
    for side in (-1, 1):
        plat = Builder(f'{prefix}_Platform_{side}', p['stone'])
        plat.box(360, side * 4.8, 0.0, 170, 3.2, 1.0)
        plat.build(coll, root)
        # white canopy: curved-ish lamella roof, supported by Y columns
        canopy = Builder(f'{prefix}_Canopy_{side}', p['white'])
        for i in range(18):
            x = 280 + i * 9.2
            canopy.box(x, side * 5.0, 7.5, 9.2, 2.6, 0.28)
            canopy.box(x, side * 5.0, 7.5, 9.0, 2.4, 0.12)
        # Y columns
        col = Builder(f'{prefix}_Columns_{side}', p['white'])
        for i in range(9):
            x = 290 + i * 18
            col.beam((x, side * 4.0, 0.0), (x, side * 5.4, 6.0), w=0.55, h=0.55)
            col.beam((x, side * 5.4, 6.0), (x, side * 6.2, 8.2), w=0.42, h=0.42)
        col.build(coll, root)
        canopy.build(coll, root)
    # station entrance / gates / signs
    add_box_obj(prefix + '_Gate_Left', coll, 270, -5.0, 0, 2.0, 2.0, 5.2, p['glass'], root=root)
    add_box_obj(prefix + '_Gate_Right', coll, 450, 5.0, 0, 2.0, 2.0, 5.2, p['glass'], root=root)
    add_box_obj(prefix + '_Sign', coll, 445, 0, 9.0, 12.0, 0.5, 2.0, p['cool'], root=root)
    # station building / 7-11-like kiosk
    add_box_obj(prefix + '_Kiosk', coll, 460, -8.5, 0, 8, 6, 4.0, p['glass'], root=root)
    add_box_obj(prefix + '_Kiosk_Canopy', coll, 460, -8.5, 4.0, 9, 7, 0.3, p['white'], root=root)
    # two trams: one at station, one approaching
    _tram_body(prefix + '_Tram_A', coll, root, 330, 0, 0.55, 1.0, 0.0)
    _tram_body(prefix + '_Tram_B', coll, root, -30, 0, 0.55, 1.0, 0.0)
    # overhead wires / poles
    poles = Builder(prefix + '_Owl_Poles', p['metal_dark'])
    for i in range(0, 1001, 40):
        x = -250 + i
        for side in (-1, 1):
            poles.box(x, side * 6.4, 0, 0.18, 0.18, 8.5)
        poles.box(x, 0, 8.2, 0.12, 12.8, 0.12)
    poles.build(coll, root)
    # station plaza
    add_site_plate = Builder(prefix + '_Plaza', p['stone'])
    add_site_plate.box(360, 0, -0.1, 210, 42, 0.1)
    add_site_plate.build(coll, root)
    add_cyl_obj(prefix + '_Beacon', coll, 360, 0, 12, 0.25, 1.5, p['red'], seg=8, root=root)

    path = os.path.join(OUT, 'out/models/04c_广州塔有轨电车站.blend')
    save_as(path)
    print('TRAM_SAVED', path)

if __name__ == '__main__':
    import sys
    if '--haixin' in sys.argv:
        build_haixin()
    elif '--liede' in sys.argv:
        build_liede()
    elif '--tram' in sys.argv:
        build_tram_station()
