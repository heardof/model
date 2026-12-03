"""cultural_lib.py — 文化建筑超级精细版。

广州图书馆、广东省博物馆、广州大剧院、广州市第二少年宫、
天河体育中心、海心沙看台。每栋仍是独立场景、独立 .blend。
"""
import bpy
import math
import os
import random
from city_lib import *


def _save(cfg, path):
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'PNG'
    save_as(path)
    print('BUILT_SUPER', cfg['id'], cfg['name'], path)


def _louvre_ring(name, coll, root, w, d, z, mat, depth=1.8, thick=0.18):
    b = Builder(name, mat)
    b.box(0, -d / 2 - depth * 0.35, z, w + depth * 0.7, depth, thick)
    b.box(0, d / 2 + depth * 0.35, z, w + depth * 0.7, depth, thick)
    b.box(-w / 2 - depth * 0.35, 0, z, depth, d + depth * 0.7, thick)
    b.box(w / 2 + depth * 0.35, 0, z, depth, d + depth * 0.7, thick)
    b.build(coll, root)


def build_library(cfg):
    """广州图书馆：两个错动玻璃体量、白色水平遮阳百叶、竖向玻璃肋。"""
    prefix = cfg['id'] + '_LIB'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.014, 0.040, 0.055),
                       stone=(0.24, 0.24, 0.22),
                       lit=(0.78, 0.86, 1.0), cool=(0.45, 0.66, 1.0))
    add_site_plate(prefix, coll, root, 168, 108)
    # black granite base and two shifted glass volumes
    add_box_obj(prefix + '_GraniteBase', coll, 0, 0, 0, 150, 92, 1.8, pal['stone'], root=root)
    volumes = [(-27, 55, 56, 92), (27, 50, 54, 100)]
    for k, (x, w, d, h) in enumerate(volumes):
        # structural glass volume
        b = Builder(f'{prefix}_Glass_{k}', pal['glass'])
        b.tapered(chamfer_rect(w, d, 2.0), chamfer_rect(w - 2.0, d - 2.0, 2.0), 1.8, h)
        b.build(coll, root)
        # horizontal white louvres every 2 m, all four sides
        lv = Builder(f'{prefix}_Louvres_{k}', pal['metal'])
        z = 5.0
        while z < h - 3.0:
            lv.box(x, -d / 2 - 1.0, z, w + 1.6, 2.2, 0.18)
            lv.box(x, d / 2 + 1.0, z, w + 1.6, 2.2, 0.18)
            lv.box(x - w / 2 - 1.0, 0, z, 2.2, d + 1.6, 0.18)
            lv.box(x + w / 2 + 1.0, 0, z, 2.2, d + 1.6, 0.18)
            z += 2.2
        lv.build(coll, root)
        # vertical glass fins on south / north faces
        vf = Builder(f'{prefix}_GlassFins_{k}', pal['metal'])
        for i in range(11):
            xx = x - w / 2 + 2 + i * (w - 4) / 10
            for sy in (-1, 1):
                vf.box(xx, sy * (d / 2 + 1.8), 3.5, 0.18, 3.0, h - 2.8)
        vf.build(coll, root)
        # warm reading-room interiors, visible through the glass
        warm = Builder(f'{prefix}_ReadingLit_{k}', pal['warm'])
        rnd = random.Random(cfg.get('seed', 23) + k)
        for iz in range(6, h - 6, 5):
            for ix in range(8):
                if rnd.random() < 0.42:
                    xx = x - w / 2 + 4 + ix * (w - 8) / 7
                    warm.box(xx, -d / 2 - 1.75, iz, 3.0, 0.12, 2.5)
        warm.build(coll, root)
        # white roof slab + parapet + roof garden
        add_box_obj(f'{prefix}_Roof_{k}', coll, x, 0, h, w + 2.0, d + 2.0, 1.2,
                    pal['metal'], root=root)
        add_box_obj(f'{prefix}_Parapet_{k}', coll, x, 0, h + 1.2, w + 2.2, d + 2.2, 0.8,
                    pal['stone'], root=root)
        for sy in (-1, 1):
            add_box_obj(f'{prefix}_RoofGarden_{k}_{sy}', coll, x, sy * d * 0.25, h + 1.4,
                        w * 0.55, 8, 0.45, pal['green'], root=root)
    # central glazed atrium / reading bridge
    at = Builder(prefix + '_Atrium', pal['glass'])
    at.box(0, 0, 1.8, 16, 38, 68)
    at.build(coll, root)
    br = Builder(prefix + '_ReadingBridge', pal['glass'])
    br.box(0, 0, 69.5, 62, 18, 5.0)
    br.build(coll, root)
    brf = Builder(prefix + '_BridgeFrame', pal['metal'])
    for x in (-30, 30):
        brf.box(x, 0, 69.2, 0.4, 18.4, 5.6)
    brf.build(coll, root)
    # entrance canopy / steps
    add_box_obj(prefix + '_Canopy', coll, 0, -39, 11.0, 82, 10, 0.55, pal['metal'], root=root)
    add_box_obj(prefix + '_CanopyGlass', coll, 0, -39, 10.8, 76, 8, 0.18, pal['glass'], root=root)
    for k in range(5):
        add_box_obj(f'{prefix}_Step_{k}', coll, 0, -46 - k * 1.2, k * 0.18, 88, 2.4, 0.18,
                    pal['stone'], root=root)
    # entrance doors and wayfinding
    add_box_obj(prefix + '_EntryGlass', coll, 0, -34, 1.8, 46, 1.2, 9.0, pal['glass'], root=root)
    add_box_obj(prefix + '_EntryFrame', coll, 0, -34.8, 1.6, 48, 0.4, 9.4, pal['metal'], root=root)
    # plaza trees
    tr = Builder(prefix + '_PlazaTrees', pal['green'])
    for x in (-60, -20, 20, 60):
        for y in (-52, 52):
            tr.cylinder(x, y, 0, 1.6, 10, seg=8, taper=0.8)
            tr.box(x, y, 8.0, 7.0, 7.0, 4.0)
    tr.build(coll, root)
    _save(cfg, os.path.join(OUT, 'out/models', cfg['file']))


def build_museum(cfg):
    """广东省博物馆：深色石盒、水平石肋、斜切玻璃缝、悬浮挑檐。"""
    prefix = cfg['id'] + '_MUS'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.010, 0.018, 0.025),
                       stone=(0.010, 0.004, 0.003),
                       lit=(1.0, 0.52, 0.20))
    H = 48.0
    add_site_plate(prefix, coll, root, 124, 96)
    add_box_obj(prefix + '_GranitePlinth', coll, 0, 0, 0, 112, 84, 2.0, pal['stone'], root=root)
    # main dark red-brown box with a slight outward batter
    b = Builder(prefix + '_Box', pal['stone'])
    b.tapered(chamfer_rect(80, 57, 7), chamfer_rect(84, 61, 9), 0, H - 4)
    b.build(coll, root)
    # deep horizontal stone ribs around the box
    ribs = Builder(prefix + '_StoneRibs', pal['metal_dark'])
    z = 5.0
    while z < H - 8:
        ribs.box(0, -31.0, z, 86, 1.4, 0.28)
        ribs.box(0, 31.0, z, 86, 1.4, 0.28)
        ribs.box(-42.0, 0, z, 1.4, 62, 0.28)
        ribs.box(42.0, 0, z, 1.4, 62, 0.28)
        z += 1.8
    ribs.build(coll, root)
    # vertical stone pilasters
    pil = Builder(prefix + '_Pilasters', pal['metal_dark'])
    for x in range(-40, 41, 8):
        pil.box(x, -31.4, 2.0, 0.55, 1.6, H - 8)
        pil.box(x, 31.4, 2.0, 0.55, 1.6, H - 8)
    for y in range(-28, 29, 8):
        pil.box(-42.4, y, 2.0, 1.6, 0.55, H - 8)
        pil.box(42.4, y, 2.0, 1.6, 0.55, H - 8)
    pil.build(coll, root)
    # the signature wide glass slot cutting through the east side / roof
    slot = Builder(prefix + '_GlassSlot', pal['glass'])
    slot.box(31.0, -3.0, 0.5, 1.2, 30.0, H + 4.0, rot=0.10)
    slot.box(20.0, -5.0, H - 2.0, 26.0, 9.0, 7.0, rot=0.12)
    slot.build(coll, root)
    # second narrower slot on the south side
    slot2 = Builder(prefix + '_GlassSlotSouth', pal['glass'])
    slot2.box(-14.0, -30.8, 1.0, 16.0, 1.2, 35.0, rot=0.06)
    slot2.build(coll, root)
    # slot mullions / steel edges
    edge = Builder(prefix + '_SlotEdges', pal['metal_dark'])
    for z in range(2, 46, 4):
        edge.box(31.0, -18.0, z, 2.2, 1.2, 0.22)
    edge.build(coll, root)
    # floating cantilever roof, with a deep fascia
    add_box_obj(prefix + '_Roof', coll, 0, 0, H - 4, 100, 76, 4.0, pal['stone'], root=root)
    add_box_obj(prefix + '_RoofFascia', coll, 0, 0, H - 4.6, 104, 80, 1.2, pal['metal_dark'], root=root)
    add_box_obj(prefix + '_RoofLip', coll, 0, -34, H - 3.2, 104, 8, 0.8, pal['metal_dark'], root=root)
    # south entrance glass wall + canopy
    add_box_obj(prefix + '_EntryGlass', coll, 0, -30.2, 2.0, 40, 1.4, 9.0, pal['glass'], root=root)
    add_box_obj(prefix + '_EntryCanopy', coll, 0, -37, 10.2, 52, 8, 0.5, pal['metal_dark'], root=root)
    add_box_obj(prefix + '_EntryCanopyGlass', coll, 0, -37, 10.7, 44, 6, 0.16, pal['glass'], root=root)
    for k in range(4):
        add_box_obj(f'{prefix}_EntryStep_{k}', coll, 0, -41 - k * 1.2, k * 0.2, 58, 2.4, 0.2,
                    pal['stone'], root=root)
    # interior warm light through the slot
    warm = Builder(prefix + '_InteriorLit', pal['warm'])
    for z in range(6, 40, 6):
        warm.box(30.0, -15.0, z, 0.3, 14.0, 2.2)
    warm.build(coll, root)
    # roof terrace planters
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box_obj(f'{prefix}_RoofPlanter_{sx}_{sy}', coll, sx * 28, sy * 18, H,
                        14, 7, 0.8, pal['green'], root=root)
    _save(cfg, os.path.join(OUT, 'out/models', cfg['file']))


def build_opera(cfg):
    """广州大剧院：两块多面三角壳体、白色石材基座、玻璃峡谷入口。"""
    prefix = cfg['id'] + '_OPERA'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.018, 0.030, 0.040),
                       stone=(0.58, 0.56, 0.50),
                       lit=(0.72, 0.82, 1.0), cool=(0.42, 0.64, 1.0))
    add_site_plate(prefix, coll, root, 178, 118)
    add_box_obj(prefix + '_Podium', coll, 0, 0, 0, 160, 96, 2.2, pal['stone'], root=root)
    # steps / landscape terraces
    for k in range(5):
        add_box_obj(f'{prefix}_Step_{k}', coll, 0, -48 - k * 1.5, k * 0.2, 148, 3.0, 0.2,
                    pal['stone'], root=root)
    # two shells, each with a white stone base and faceted glass envelope
    shells = [(-20, -0.18, 20), (20, 0.18, 18)]
    for k, (x, ang, height) in enumerate(shells):
        # stone base
        add_box_obj(f'{prefix}_ShellBase_{k}', coll, x, 3, 1.4, 46, 58, 4.0,
                    pal['stone'], root=root)
        b = Builder(f'{prefix}_Shell_{k}', pal['glass'])
        base = [(x - 24, -26, 3), (x + 24, -26, 3), (x + 9, 28, 3), (x - 9, 28, 3)]
        peak1 = (x - 4, -8, height); peak2 = (x + 7, 10, height - 7)
        mid = [(x - 12, 0, height * 0.55), (x + 14, 4, height * 0.62)]
        # base ring
        b.quad(base[0], base[1], peak1, peak1)
        b.tri(base[0], base[1], peak1)
        b.tri(base[1], base[2], peak1)
        b.tri(base[2], base[3], peak2)
        b.tri(base[3], base[0], peak2)
        # faceted mid seams
        b.tri(base[0], peak1, peak2)
        b.tri(base[1], peak1, mid[0])
        b.tri(base[2], peak1, mid[1])
        b.tri(base[3], peak2, mid[0])
        b.quad(peak1, peak2, mid[0], mid[1])
        b.build(coll, root)
        # steel ridges: base edges, peak edges, mid seams
        ridge = Builder(f'{prefix}_Ridges_{k}', pal['metal'])
        for a, c in ((base[0], peak1), (base[1], peak1), (base[2], peak2), (base[3], peak2),
                     (base[0], peak2), (base[3], peak1), (peak1, peak2)):
            ridge.beam(a, c, w=0.45, h=0.45)
        for a, c in ((base[0], peak1), (base[1], peak1), (base[2], mid[1]), (base[3], mid[0])):
            ridge.beam(a, c, w=0.16, h=0.16)
        ridge.build(coll, root)
        # glass facet seams / vertical fins on the front slope
        seams = Builder(f'{prefix}_Seams_{k}', pal['metal'])
        for i in range(1, 5):
            t = i / 5
            p0 = (base[0][0] + (base[1][0] - base[0][0]) * t, base[0][1] + (base[1][1] - base[0][1]) * t, 3)
            p1 = (peak1[0] + (peak2[0] - peak1[0]) * t, peak1[1] + (peak2[1] - peak1[1]) * t, peak1[2])
            seams.beam(p0, p1, w=0.12, h=0.12)
        seams.build(coll, root)
        # warm lobby glass under the shell
        add_box_obj(f'{prefix}_Lobby_{k}', coll, x, -24.0, 3.2, 34, 1.2, 9.0, pal['glass'], root=root)
        add_box_obj(f'{prefix}_LobbyLit_{k}', coll, x, -24.6, 4.0, 30, 0.15, 6.5, pal['warm'], root=root)
        # stone end wall
        add_box_obj(f'{prefix}_EndWall_{k}', coll, x, 27.0, 2.0, 28, 1.8, 12, pal['stone'], root=root)
        # roof skylight at peak
        add_box_obj(f'{prefix}_Skylight_{k}', coll, x, -1, height - 1.2, 13, 8, 1.2,
                    pal['cool'], root=root)
    # central glass canyon / entrance between shells
    add_box_obj(prefix + '_CanyonGlass', coll, 0, -33, 2.0, 16, 1.2, 20, pal['glass'], root=root)
    add_box_obj(prefix + '_CanyonLit', coll, 0, -33.7, 2.2, 14, 0.12, 16, pal['warm'], root=root)
    add_box_obj(prefix + '_CanyonCanopy', coll, 0, -36, 21.0, 22, 6, 0.5, pal['metal'], root=root)
    # white ramp / promenade
    ramp = Builder(prefix + '_Ramp', pal['stone'])
    ramp.beam((-64, -42, 2.2), (64, -42, 2.2), w=8, h=0.6)
    ramp.build(coll, root)
    # plaza trees
    tr = Builder(prefix + '_Trees', pal['green'])
    for x in (-64, -36, 36, 64):
        for y in (-52, 50):
            tr.cylinder(x, y, 0, 1.8, 11, seg=8, taper=0.8)
            tr.box(x, y, 9.0, 8.0, 8.0, 4.0)
    tr.build(coll, root)
    _save(cfg, os.path.join(OUT, 'out/models', cfg['file']))


def build_youth(cfg):
    """广州市第二少年宫：堆叠白盒、彩色玻璃、竖向遮阳片、室外坡道。"""
    prefix = cfg['id'] + '_YOUTH'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.020, 0.030, 0.042),
                       stone=(0.66, 0.64, 0.58),
                       lit=(1.0, 0.58, 0.20))
    add_site_plate(prefix, coll, root, 108, 86)
    orange = material(prefix + '_OrangeGlass', (0.50, 0.16, 0.035), rough=0.2,
                      emission=(1.0, 0.18, 0.02), strength=0.8)
    blue = material(prefix + '_BlueGlass', (0.03, 0.12, 0.32), rough=0.2,
                    emission=(0.05, 0.30, 1.0), strength=0.7)
    green = material(prefix + '_GreenGlass', (0.03, 0.22, 0.10), rough=0.2,
                     emission=(0.05, 0.9, 0.25), strength=0.6)
    blocks = [(-12, 0, 54, 40, 0, 18), (13, 6, 46, 32, 18, 16),
              (-5, -8, 38, 26, 34, 12)]
    for k, (x, y, w, d, z0, h) in enumerate(blocks):
        b = Builder(f'{prefix}_Block_{k}', pal['stone'])
        b.box(x, y, z0, w, d, h)
        b.build(coll, root)
        # white vertical sunshades, all four sides
        f = Builder(f'{prefix}_Fins_{k}', pal['metal'])
        for i in range(12):
            xx = x - w / 2 + 2 + i * (w - 4) / 11
            f.box(xx, y - d / 2 - 0.8, z0 + 1.0, 0.42, 1.6, h - 2.0)
            f.box(xx, y + d / 2 + 0.8, z0 + 1.0, 0.42, 1.6, h - 2.0)
        for i in range(7):
            yy = y - d / 2 + 2 + i * (d - 4) / 6
            f.box(x - w / 2 - 0.8, yy, z0 + 1.0, 1.6, 0.42, h - 2.0)
            f.box(x + w / 2 + 0.8, yy, z0 + 1.0, 1.6, 0.42, h - 2.0)
        f.build(coll, root)
        # colored glass bands
        for mat, yy, zb, hh in ((orange, -d / 2 - 0.6, z0 + 3, h * 0.28),
                                (blue, -d / 2 - 0.6, z0 + 3 + h * 0.34, h * 0.26),
                                (green, -d / 2 - 0.6, z0 + 3 + h * 0.68, h * 0.18)):
            g = Builder(f'{prefix}_Color_{k}_{yy}_{zb}', mat)
            g.box(x, yy, zb, w * 0.72, 0.32, hh)
            g.build(coll, root)
        # roof terrace edge
        add_box_obj(f'{prefix}_RoofEdge_{k}', coll, x, y, z0 + h, w + 1.5, d + 1.5, 0.45,
                    pal['metal'], root=root)
    # external ramp between volumes
    ramp = Builder(prefix + '_Ramp', pal['stone'])
    ramp.beam((-30, -22, 0.2), (25, -22, 17.0), w=7.0, h=0.5)
    ramp.build(coll, root)
    # entrance canopy and stairs
    add_box_obj(prefix + '_EntryCanopy', coll, 0, -34, 10.0, 54, 8, 0.45, pal['metal'], root=root)
    add_box_obj(prefix + '_EntryGlass', coll, 0, -30, 2.0, 36, 1.2, 9.0, pal['glass'], root=root)
    for k in range(4):
        add_box_obj(f'{prefix}_EntryStep_{k}', coll, 0, -38 - k * 1.3, k * 0.2, 48, 2.6, 0.2,
                    pal['stone'], root=root)
    # roof top play terrace / planters
    add_box_obj(prefix + '_RoofDeck', coll, 0, 0, 46, 34, 22, 0.5, pal['stone'], root=root)
    tr = Builder(prefix + '_Trees', pal['green'])
    for x in (-34, 34):
        for y in (-30, 30):
            tr.cylinder(x, y, 0, 1.5, 9, seg=8, taper=0.8)
            tr.box(x, y, 7.5, 7.0, 7.0, 3.6)
    tr.build(coll, root)
    _save(cfg, os.path.join(OUT, 'out/models', cfg['file']))


def build_stadium(cfg):
    """天河体育中心 / 海心沙看台：椭圆碗、看台环、环桁架屋盖、灯柱、球场。"""
    prefix = cfg['id'] + '_STAD'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.025, 0.032, 0.042),
                       stone=(0.52, 0.48, 0.42),
                       lit=(1.0, 0.62, 0.24))
    rx = float(cfg.get('rx', 110))
    ry = float(cfg.get('ry', 80))
    H = float(cfg.get('height', 50))
    add_site_plate(prefix, coll, root, rx * 2.25, ry * 2.6)
    add_box_obj(prefix + '_Annex', coll, 0, -ry * 1.4, 0, rx * 0.55, 24, 5,
                pal['stone'], root=root)

    def ring_wall(name, rxo, ryo, rxi, ryi, z0, z1, mat, cap=True):
        b = Builder(name, mat)
        seg = 64
        for i in range(seg):
            j = (i + 1) % seg
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * j / seg
            ob0 = (rxo * math.cos(a0), ryo * math.sin(a0), z0)
            ob1 = (rxo * math.cos(a1), ryo * math.sin(a1), z0)
            ot0 = (rxo * math.cos(a0), ryo * math.sin(a0), z1)
            ot1 = (rxo * math.cos(a1), ryo * math.sin(a1), z1)
            ib0 = (rxi * math.cos(a0), ryi * math.sin(a0), z0)
            ib1 = (rxi * math.cos(a1), ryi * math.sin(a1), z0)
            it0 = (rxi * math.cos(a0), ryi * math.sin(a0), z1)
            it1 = (rxi * math.cos(a1), ryi * math.sin(a1), z1)
            b.quad(ob0, ob1, ot1, ot0)
            b.quad(ib0, it0, it1, ib1)
            if cap:
                b.quad(ot0, ot1, it1, it0)
                b.quad(ob0, ib0, ib1, ob1)
        b.build(coll, root)

    # pitch and field markings
    f = Builder(prefix + '_Field', pal['green'])
    f.tapered(ellipse_prof(rx * 0.64, ry * 0.64, 48), ellipse_prof(rx * 0.64, ry * 0.64, 48), 0, 0.12)
    f.build(coll, root)
    lines = Builder(prefix + '_PitchLines', material(prefix + '_LineWhite', (0.85, 0.85, 0.78), rough=0.5))
    for y in (-22, 22):
        lines.box(0, y, 0.15, 92, 0.3, 0.02)
    for x in (-46, 46):
        lines.box(x, 0, 0.15, 0.3, 44, 0.02)
    lines.box(0, 0, 0.15, 0.3, 44, 0.02)
    lines.box(0, 0, 0.15, 26, 0.3, 0.02)
    lines.build(coll, root)
    # outer facade wall and vertical ribs
    ring_wall(prefix + '_OuterWall', rx, ry, rx - 5, ry - 4, 0, H - 9, pal['stone'])
    ribs = Builder(prefix + '_FacadeRibs', pal['metal'])
    for i in range(48):
        a = 2 * math.pi * i / 48
        x, y = rx * math.cos(a), ry * math.sin(a)
        ribs.box(x, y, 1.0, 0.55, 0.55, H - 10)
    ribs.build(coll, root)
    # tiered seating bowl: 14 descending rings
    for k in range(14):
        z0 = 1.0 + k * 1.25
        scale = 0.92 - k * 0.018
        ring_wall(f'{prefix}_Seat_{k:02d}', rx * scale, ry * scale,
                  rx * scale - 2.0, ry * scale - 1.8, z0, z0 + 1.1,
                  pal['stone'], cap=True)
    # concourse / vomitory boxes
    conc = Builder(prefix + '_Concourse', pal['stone'])
    for i in range(16):
        a = 2 * math.pi * i / 16
        x, y = rx * 0.78 * math.cos(a), ry * 0.78 * math.sin(a)
        conc.box(x, y, 1.0, 7, 5, 3.0, rot=-a)
    conc.build(coll, root)
    # ring truss roof: outer ring, radial beams, inner compression ring
    roof = Builder(prefix + '_RoofTruss', pal['metal'])
    for i in range(48):
        a0 = 2 * math.pi * i / 48
        a1 = 2 * math.pi * (i + 1) / 48
        roof.beam((rx * 1.02 * math.cos(a0), ry * 1.02 * math.sin(a0), H - 8),
                  (rx * 1.02 * math.cos(a1), ry * 1.02 * math.sin(a1), H - 8), w=0.45, h=0.55)
        roof.beam((rx * 1.02 * math.cos(a0), ry * 1.02 * math.sin(a0), H - 8),
                  (rx * 0.66 * math.cos(a0), ry * 0.66 * math.sin(a0), H - 2), w=0.32, h=0.32)
    for i in range(24):
        a0 = 2 * math.pi * i / 24
        a1 = 2 * math.pi * (i + 1) / 24
        roof.beam((rx * 0.66 * math.cos(a0), ry * 0.66 * math.sin(a0), H - 2),
                  (rx * 0.66 * math.cos(a1), ry * 0.66 * math.sin(a1), H - 2), w=0.3, h=0.3)
    roof.build(coll, root)
    # membrane roof surface
    mem = Builder(prefix + '_Membrane', material(prefix + '_MembraneMat', (0.75, 0.76, 0.72), rough=0.6))
    for i in range(48):
        a0, a1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
        mem.quad((rx * 1.01 * math.cos(a0), ry * 1.01 * math.sin(a0), H - 8.2),
                 (rx * 1.01 * math.cos(a1), ry * 1.01 * math.sin(a1), H - 8.2),
                 (rx * 0.78 * math.cos(a1), ry * 0.78 * math.sin(a1), H - 2.2),
                 (rx * 0.78 * math.cos(a0), ry * 0.78 * math.sin(a0), H - 2.2))
    if cfg.get('id') != '28':
        mem.build(coll, root)
    # floodlight masts
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = rx * 0.72 * math.cos(a), ry * 0.76 * math.sin(a)
        add_cyl_obj(f'{prefix}_Mast_{i}', coll, x, y, H - 4, 0.22, 12, pal['metal'], seg=8, root=root)
        add_box_obj(f'{prefix}_LightHead_{i}', coll, x, y, H + 7.8, 2.4, 1.2, 0.8,
                    pal['warm'], rot=-a, root=root)
    # scoreboard
    add_box_obj(prefix + '_Scoreboard', coll, rx * 0.62, -ry * 0.9, H - 4,
                18, 1.2, 6, material(prefix + '_Score', (0.01, 0.02, 0.03), rough=0.3), root=root)
    _save(cfg, os.path.join(OUT, 'out/models', cfg['file']))
