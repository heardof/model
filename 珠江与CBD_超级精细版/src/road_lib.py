"""road_lib.py — 广州塔—珠江新城独立街景道路库。

每条道路是一个独立 .blend：独立 collection、独立根空物体。
道路本地坐标沿 +X，y=0 为道路中心线；compose 时按 loc/rot 摆放。
"""
import bpy
import math
import os
import random
from city_lib import *
from detail_lib import Builder, add_box_obj, add_cyl_obj, material


def _leafball(name, coll, root, x, y, z, r, sx, sy, sz, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, z))
    o = bpy.context.object
    o.name = name
    o.scale = (sx, sy, sz)
    o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    o.parent = root
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _tree(name, coll, root, x, y, h, pal):
    trunk = Builder(name + '_Trunk', pal['trunk'])
    trunk.cylinder(x, y, 0, 0.24, h * 0.56, seg=7, taper=0.78)
    trunk.build(coll, root)
    # broadleaf canopy: three overlapping low-poly lobes, Guangzhou street-tree look
    _leafball(name + '_LobeA', coll, root, x, y, h * 0.58, h * 0.27, 1.15, 1.05, 0.78, pal['leaf'])
    _leafball(name + '_LobeB', coll, root, x - h * 0.12, y - h * 0.04, h * 0.56, h * 0.22, 1.0, 1.0, 0.76, pal['leaf2'])
    _leafball(name + '_LobeC', coll, root, x + h * 0.10, y + h * 0.06, h * 0.62, h * 0.20, 0.95, 0.95, 0.7, pal['leaf'])


def _car(name, coll, root, x, y, color, pal, direction=1):
    body = Builder(name + '_Body', color)
    body.box(x, y, 0.18, 4.3, 1.85, 0.62)
    body.box(x - direction * 0.20, y, 0.78, 2.15, 1.62, 0.52)
    body.build(coll, root)
    glass = Builder(name + '_Glass', pal['glass'])
    glass.box(x - direction * 0.22, y, 0.84, 1.72, 1.48, 0.38)
    glass.build(coll, root)
    wheels = Builder(name + '_Wheels', pal['dark'])
    for dx in (-1.35, 1.35):
        for dy in (-0.95, 0.95):
            wheels.box(x + dx, y + dy, 0.12, 0.82, 0.26, 0.62)
    wheels.build(coll, root)
    lights = Builder(name + '_Lights', pal['warm'])
    lights.box(x + direction * 2.16, y - 0.55, 0.35, 0.10, 0.35, 0.16)
    lights.box(x + direction * 2.16, y + 0.55, 0.35, 0.10, 0.35, 0.16)
    lights.build(coll, root)
    tail = Builder(name + '_Tail', pal['red'])
    tail.box(x - direction * 2.16, y - 0.55, 0.38, 0.08, 0.30, 0.12)
    tail.box(x - direction * 2.16, y + 0.55, 0.38, 0.08, 0.30, 0.12)
    tail.build(coll, root)


def _lamp(name, coll, root, x, y, side, pal):
    pole = Builder(name + '_Pole', pal['metal'])
    pole.cylinder(x, y, 0, 0.16, 8.0, seg=8, taper=0.9)
    pole.beam((x, y, 7.8), (x, y + side * 3.2, 7.8), w=0.12, h=0.12)
    pole.build(coll, root)
    head = Builder(name + '_Head', pal['warm'])
    head.box(x, y + side * 3.2, 7.7, 1.1, 0.6, 0.25)
    head.build(coll, root)


def _traffic_light(name, coll, root, x, y, pal):
    pole = Builder(name + '_Pole', pal['metal'])
    pole.cylinder(x, y, 0, 0.20, 6.5, seg=8)
    pole.box(x, y, 6.0, 0.30, 0.30, 1.8)
    pole.build(coll, root)
    housing = Builder(name + '_Housing', pal['dark'])
    housing.box(x, y, 6.7, 0.55, 0.55, 1.5)
    housing.build(coll, root)
    for k, (mat, dz) in enumerate(((pal['red'], 1.15), (pal['warm'], 0.75), (pal['green'], 0.35))):
        b = Builder(f'{name}_Light_{k}', mat)
        b.box(x, y - 0.31, 6.7 + dz, 0.22, 0.08, 0.22)
        b.build(coll, root)


def build_road(cfg):
    prefix = cfg['id'] + '_ROAD'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    L = int(float(cfg.get('length', 600)))
    W = float(cfg.get('width', 36))
    sw = float(cfg.get('sidewalk', 5.0))
    median = float(cfg.get('median', 0.0))
    lanes = int(cfg.get('lanes', 4))
    seed = int(cfg.get('seed', 1))
    pal = {
        'asphalt': material(prefix + '_Asphalt', (0.025, 0.028, 0.032), rough=0.78),
        'base': material(prefix + '_Base', (0.12, 0.12, 0.115), rough=0.82),
        'sidewalk': material(prefix + '_Sidewalk', (0.40, 0.375, 0.33), rough=0.66),
        'paver': material(prefix + '_Paver', (0.30, 0.29, 0.27), rough=0.7),
        'line_white': material(prefix + '_WhiteLine', (0.82, 0.82, 0.76), rough=0.55),
        'line_yellow': material(prefix + '_YellowLine', (0.85, 0.55, 0.08), rough=0.55),
        'curb': material(prefix + '_Curb', (0.52, 0.50, 0.45), rough=0.6),
        'bike': material(prefix + '_Bike', (0.06, 0.22, 0.10), rough=0.7),
        'metal': material(prefix + '_Metal', (0.06, 0.07, 0.08), rough=0.42, metallic=0.55),
        'dark': material(prefix + '_Dark', (0.015, 0.018, 0.022), rough=0.45),
        'warm': material(prefix + '_Warm', (0.9, 0.55, 0.20), rough=0.38,
                         emission=(1.0, 0.55, 0.18), strength=3.0),
        'red': material(prefix + '_Red', (0.4, 0.02, 0.01), rough=0.4,
                        emission=(1, 0.02, 0.005), strength=2.0),
        'green': material(prefix + '_GreenLight', (0.01, 0.3, 0.05), rough=0.4,
                          emission=(0.02, 1.0, 0.10), strength=2.0),
        'cool': material(prefix + '_Cool', (0.02, 0.10, 0.22), rough=0.35,
                        emission=(0.05, 0.35, 1.0), strength=1.6),
        'trunk': material(prefix + '_Trunk', (0.10, 0.05, 0.02), rough=0.8),
        'leaf': material(prefix + '_Leaf', (0.025, 0.075, 0.035), rough=0.82),
        'leaf2': material(prefix + '_Leaf2', (0.035, 0.095, 0.040), rough=0.80),
        'glass': material(prefix + '_ShelterGlass', (0.10, 0.18, 0.22), rough=0.18, metallic=0.2),
    }
    # subgrade / asphalt
    add_box_obj(prefix + '_Subgrade', coll, 0, 0, -0.35, L, W + sw * 2, 0.35, pal['base'], root=root)
    add_box_obj(prefix + '_Asphalt', coll, 0, 0, 0.0, L, W, 0.08, pal['asphalt'], root=root)
    # sidewalks and curbs
    for side in (-1, 1):
        y = side * (W / 2 + sw / 2)
        add_box_obj(f'{prefix}_Sidewalk_{side}', coll, 0, y, 0.08, L, sw, 0.16, pal['sidewalk'], root=root)
        add_box_obj(f'{prefix}_Curb_{side}', coll, 0, side * (W / 2 + 0.12), 0.10, L, 0.28, 0.30,
                    pal['curb'], root=root)
        # paver joints
        pv = Builder(f'{prefix}_PaverJoints_{side}', pal['paver'])
        for x in range(int(-L / 2), int(L / 2), 4):
            pv.box(x, y, 0.19, 0.08, sw - 0.5, 0.02)
        pv.build(coll, root)
        # bike lane
        add_box_obj(f'{prefix}_Bike_{side}', coll, 0, side * (W / 2 - 1.4), 0.09, L, 2.4, 0.02,
                    pal['bike'], root=root)
        # drainage grates
        dr = Builder(f'{prefix}_Drains_{side}', pal['dark'])
        for x in range(int(-L / 2) + 20, int(L / 2), 40):
            dr.box(x, side * (W / 2 - 0.7), 0.10, 1.2, 0.45, 0.03)
        dr.build(coll, root)
    # median
    if median > 0.1:
        add_box_obj(prefix + '_Median', coll, 0, 0, 0.10, L, median, 0.24, pal['bike'], root=root)
        add_box_obj(prefix + '_MedianCurbL', coll, 0, -median / 2, 0.12, L, 0.25, 0.30, pal['curb'], root=root)
        add_box_obj(prefix + '_MedianCurbR', coll, 0, median / 2, 0.12, L, 0.25, 0.30, pal['curb'], root=root)
        # median trees / shrubs
        for x in range(int(-L / 2) + 25, int(L / 2), 45):
            _tree(f'{prefix}_MedTree_{x}', coll, root, x, 0, 8.0, pal)
    # lane markings: dashed center lines and solid edges
    lm = Builder(prefix + '_LaneMarks', pal['line_white'])
    n_lane = max(1, lanes // 2)
    lane_w = W / max(1, lanes)
    if median <= 0.1:
        for k in range(1, n_lane):
            yy = -W / 2 + k * lane_w
            for x in range(int(-L / 2) + 15, int(L / 2) - 10, 14):
                lm.box(x, yy, 0.11, 6.0, 0.14, 0.02)
                lm.box(x, -yy, 0.11, 6.0, 0.14, 0.02)
    else:
        for side in (-1, 1):
            for k in range(1, n_lane):
                yy = side * (median / 2 + k * lane_w)
                for x in range(int(-L / 2) + 15, int(L / 2) - 10, 14):
                    lm.box(x, yy, 0.11, 6.0, 0.14, 0.02)
    # edge lines
    for side in (-1, 1):
        lm.box(0, side * (W / 2 - 0.5), 0.11, L, 0.18, 0.02)
    lm.build(coll, root)
    # yellow center/median line
    yl = Builder(prefix + '_YellowLines', pal['line_yellow'])
    if median > 0.1:
        for side in (-1, 1):
            yl.box(0, side * (median / 2 + 0.16), 0.12, L, 0.12, 0.02)
    else:
        yl.box(0, 0, 0.12, L, 0.12, 0.02)
    yl.build(coll, root)
    # crosswalk / stop line at both ends
    for x0 in (-L / 2 + 16, L / 2 - 16):
        cw = Builder(f'{prefix}_Crosswalk_{x0}', pal['line_white'])
        for k in range(10):
            cw.box(x0 + k * 2.7, 0, 0.12, 1.6, W - 2.0, 0.02)
        cw.build(coll, root)
        add_box_obj(f'{prefix}_StopLine_{x0}', coll, x0 + (18 if x0 < 0 else -18), 0, 0.12,
                    W * 0.75, 0.30, 0.02, pal['line_white'], root=root)
    # intersection asphalt apron + traffic lights at one end
    add_box_obj(prefix + '_Intersection', coll, L / 2 - 10, 0, 0.01, 48, W + sw * 2, 0.08,
                pal['asphalt'], root=root)
    for side in (-1, 1):
        _traffic_light(f'{prefix}_Signal_{side}', coll, root, L / 2 - 28, side * (W / 2 + sw - 1.0), pal)
    # trees and lamps along both sidewalks
    rnd = random.Random(seed)
    for x in range(int(-L / 2) + 30, int(L / 2) - 30, 32):
        for side in (-1, 1):
            _tree(f'{prefix}_Tree_{x}_{side}', coll, root, x + rnd.uniform(-4, 4),
                  side * (W / 2 + sw + 2.4), 9.0 + rnd.uniform(-1.5, 1.5), pal)
    for x in range(int(-L / 2) + 35, int(L / 2) - 30, 42):
        for side in (-1, 1):
            _lamp(f'{prefix}_Lamp_{x}_{side}', coll, root, x, side * (W / 2 + sw - 0.8), side, pal)
    # bus stop on the south side
    bx = -L * 0.20
    add_box_obj(prefix + '_BusShelter', coll, bx, -W / 2 - sw * 0.55, 0, 20, 4.0, 0.25,
                pal['metal'], root=root)
    add_box_obj(prefix + '_BusShelterGlass', coll, bx, -W / 2 - sw * 0.55, 0.3, 18, 3.6, 3.4,
                pal['glass'], root=root)
    add_box_obj(prefix + '_BusBench', coll, bx, -W / 2 - sw * 0.55, 0.1, 14, 1.0, 0.8,
                pal['dark'], root=root)
    add_box_obj(prefix + '_BusSign', coll, bx + 11, -W / 2 - sw * 0.55, 0, 0.5, 0.5, 4.2,
                pal['metal'], root=root)
    # wayfinding / street name marker
    add_box_obj(prefix + '_StreetSign', coll, -L / 2 + 42, W / 2 + sw - 1.5, 0, 0.25, 0.25, 5.2,
                pal['metal'], root=root)
    add_box_obj(prefix + '_StreetPlate', coll, -L / 2 + 42, W / 2 + sw - 1.5, 5.1, 3.2, 0.15, 0.7,
                pal['cool'], root=root)
    # low planting beds at sidewalk edge
    pl = Builder(prefix + '_Planting', pal['bike'])
    for x in range(int(-L / 2) + 50, int(L / 2) - 50, 60):
        for side in (-1, 1):
            pl.box(x, side * (W / 2 + sw + 4.2), 0.1, 22, 2.2, 0.8)
    pl.build(coll, root)
    # small roadside bollards near crosswalk
    bol = Builder(prefix + '_Bollards', pal['metal'])
    for x in range(-L // 2 + 12, L // 2, 80):
        for side in (-1, 1):
            bol.box(x, side * (W / 2 + sw - 0.6), 0.15, 0.18, 0.18, 1.0)
    bol.build(coll, root)
    # low-poly traffic for scale, one process per road still
    car_mats = [
        material(prefix + '_CarWhite', (0.65, 0.65, 0.62), rough=0.32, metallic=0.2),
        material(prefix + '_CarBlack', (0.018, 0.020, 0.022), rough=0.28, metallic=0.3),
        material(prefix + '_CarBlue', (0.02, 0.10, 0.24), rough=0.30, metallic=0.3),
        material(prefix + '_CarRed', (0.28, 0.015, 0.010), rough=0.30, metallic=0.3),
        material(prefix + '_CarSilver', (0.36, 0.38, 0.40), rough=0.26, metallic=0.5),
    ]
    lane_span = W / max(1, lanes)
    for k in range(10):
        xx = -L * 0.36 + k * (L * 0.072) + (k % 3) * 7
        lane_i = (k % max(1, lanes))
        if median > 0.1:
            yy = (-W / 2 + lane_span / 2 + lane_i * lane_span)
            if abs(yy) < median / 2 + 1.2:
                yy = median / 2 + lane_span / 2
        else:
            yy = -W / 2 + lane_span / 2 + lane_i * lane_span
        _car(f'{prefix}_Car_{k}', coll, root, xx, yy, car_mats[k % len(car_mats)], pal, 1)

    add_site_plate(prefix, coll, root, L + 2, W + sw * 2 + 8)
    path = os.path.join(OUT, 'out/models/roads', cfg['file'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_as(path)
    print('ROAD_BUILT', cfg['id'], cfg['name'], path)
