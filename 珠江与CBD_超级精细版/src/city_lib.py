"""city_lib.py — 逐栋精细建模库。

每一栋楼都在独立的 Blender 场景中从 0 建模、独立保存为 .blend；
不在一个场景里批量摆体量块。所有尺寸为米，Z 向上，原点在建筑地面中心。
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
    chamfer_rect, notch_rect, rounded_rect, scale_prof, offset_prof,
    Builder, add_box_obj, add_cyl_obj, save_as,
)

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def clamp01(x):
    return max(0.0, min(1.0, x))


def rotate_prof(prof, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for x, y in prof]


def ellipse_prof(w, d, seg=32):
    return [(w / 2.0 * math.cos(2 * math.pi * i / seg),
             d / 2.0 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def superellipse_prof(w, d, n=4, seg=32):
    pts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s = math.cos(a), math.sin(a)
        x = (abs(c) ** (2.0 / n)) * (1 if c >= 0 else -1) * w / 2
        y = (abs(s) ** (2.0 / n)) * (1 if s >= 0 else -1) * d / 2
        pts.append((x, y))
    return pts


def shape_prof(shape, w, d, chamfer, seg=32):
    if shape == 'round':
        return rounded_rect(w, d, min(w, d) * 0.28, seg=max(4, seg // 8))
    if shape == 'ellipse':
        return ellipse_prof(w, d, seg=seg)
    if shape == 'superellipse':
        return superellipse_prof(w, d, n=4, seg=seg)
    if shape == 'notch':
        return notch_rect(w, d, max(3.0, chamfer))
    return chamfer_rect(w, d, chamfer)


def make_palette(prefix, tint=(0.015, 0.030, 0.045), stone=(0.34, 0.31, 0.26),
                 lit=(1.0, 0.58, 0.24), cool=(0.35, 0.56, 0.95)):
    glass = mat_glass(prefix + '_Glass', base=tint, rough=0.055, metallic=0.84,
                      tint=(tint[0] * 0.6, tint[1] * 0.8, tint[2] * 1.0))
    metal = mat_metal(prefix + '_Metal', base=(0.075, 0.085, 0.095), rough=0.38, metallic=0.55)
    metal_dark = material(prefix + '_MetalDark', (0.020, 0.024, 0.030), metallic=0.35, rough=0.42)
    stone_m = mat_stone(prefix + '_Stone', base=stone, rough=0.55)
    dark = material(prefix + '_Dark', (0.018, 0.023, 0.030), metallic=0.25, rough=0.48)
    warm = mat_lit(prefix + '_Warm', color=lit, strength=4.0)
    cool_m = mat_cool_lit(prefix + '_Cool', color=cool, strength=3.0)
    red = mat_red(prefix + '_Red', strength=9.0)
    green = material(prefix + '_Green', (0.035, 0.080, 0.045), rough=0.8)
    wood = material(prefix + '_Wood', (0.25, 0.12, 0.055), rough=0.62)
    return dict(glass=glass, metal=metal, metal_dark=metal_dark, stone=stone_m,
                dark=dark, warm=warm, cool=cool_m, red=red, green=green, wood=wood)


def add_site_plate(prefix, coll, root, w, d, z=0.0, mat=None):
    """A slim plinth so the building visibly meets the ground."""
    if mat is None:
        mat = material(prefix + '_Plinth', (0.19, 0.18, 0.165), rough=0.62)
    b = Builder(prefix + '_Plinth', mat)
    b.box(0, 0, z - 0.45, w, d, 0.45)
    b.build(coll, root)


def add_podium_urban_detail(prefix, coll, root, pal, pod_w, pod_d, pod_h):
    """Visible street-level detail: shopfront glazing, doors, steps, bollards,
    canopy soffit lights, wayfinding pylons, podium parapet."""
    # four sides, shopfront glass panels separated by stone piers
    for side, (nx, ny, span) in enumerate(((0, -1, pod_w), (1, 0, pod_d),
                                           (0, 1, pod_w), (-1, 0, pod_d))):
        glass = Builder(f'{prefix}_Shopfront_{side}', pal['glass'])
        frame = Builder(f'{prefix}_ShopFrame_{side}', pal['metal'])
        for k in range(5):
            t = (k - 2) * span / 6.0
            cx = nx * (pod_w / 2 - 0.8) + (0 if nx else t)
            cy = ny * (pod_d / 2 - 0.8) + (0 if ny else t)
            sx = 4.0 if nx else span / 7.0
            sy = 4.0 if ny else span / 7.0
            glass.box(cx, cy, 0.8, sx, sy, pod_h * 0.46)
            frame.box(cx, cy, 0.62, sx + 0.55, sy + 0.55, 0.18)
        glass.build(coll, root); frame.build(coll, root)
    # entrance steps and revolving-door drums on the four cardinal entries
    for s in range(4):
        ang = s * math.pi / 2
        x = math.sin(ang) * (pod_w / 2 + 3.0)
        y = math.cos(ang) * (pod_d / 2 + 3.0)
        step = Builder(f'{prefix}_EntrySteps_{s}', pal['stone'])
        for k in range(3):
            step.box(x * 0.92, y * 0.92, k * 0.18, 16 - k * 1.5, 5.0 - k * 0.6, 0.18, rot=ang)
        step.build(coll, root)
        door = Builder(f'{prefix}_RevolvingDoor_{s}', pal['dark'])
        door.box(x, y, 0.45, 3.2, 3.2, pod_h * 0.42, rot=ang)
        door.build(coll, root)
    # canopy soffit downlights
    lights = Builder(prefix + '_CanopyLights', pal['warm'])
    for s in range(4):
        ang = s * math.pi / 2
        for k in range(5):
            t = (k - 2) * 3.2
            x = math.sin(ang) * (pod_w / 2 - 2.0) + math.cos(ang) * t
            y = math.cos(ang) * (pod_d / 2 - 2.0) + math.sin(ang) * t
            lights.box(x, y, pod_h * 0.60, 0.55, 0.55, 0.12)
    lights.build(coll, root)
    # bollards / wayfinding pylons
    bol = Builder(prefix + '_Bollards', pal['metal'])
    for s in range(4):
        ang = s * math.pi / 2
        for k in range(7):
            t = (k - 3) * 4.2
            x = math.sin(ang) * (pod_w / 2 + 4.3) + math.cos(ang) * t
            y = math.cos(ang) * (pod_d / 2 + 4.3) + math.sin(ang) * t
            bol.box(x, y, 0.0, 0.18, 0.18, 1.0)
    bol.build(coll, root)
    for s in (0, 2):
        ang = s * math.pi / 2
        x = math.sin(ang) * (pod_w / 2 + 5.0)
        y = math.cos(ang) * (pod_d / 2 + 5.0)
        add_box_obj(f'{prefix}_Wayfinding_{s}', coll, x, y, 0, 1.4, 0.35, 3.2,
                    pal['metal_dark'], rot=ang, root=root)
        add_box_obj(f'{prefix}_WayfindingSign_{s}', coll, x, y, 3.0, 1.1, 0.12, 0.5,
                    pal['cool'], rot=ang, root=root)


def add_tower_upper_detail(prefix, coll, root, pal, prof, tower_h, pod_h, base_w, base_d):
    """Sky-lobby band, crown fins, corner LEDs and roof parapet."""
    z_sky = pod_h + (tower_h - pod_h) * 0.36
    sky = Builder(prefix + '_SkyLobby', pal['glass'])
    sky.tapered(prof(z_sky), prof(z_sky + 5.0), z_sky, z_sky + 5.0)
    sky.build(coll, root)
    band = Builder(prefix + '_SkyLobbyBands', pal['metal'])
    band.profile_band(prof(z_sky), z_sky, thick=0.42, height=0.28)
    band.profile_band(prof(z_sky + 5.0), z_sky + 5.0, thick=0.42, height=0.28)
    band.build(coll, root)
    lit = Builder(prefix + '_SkyLobbyLit', pal['warm'])
    lit.lit_panels(prof, z_sky + 0.4, 1, 4.2, cols=8, ratio=0.55, seed=811)
    lit.build(coll, root)
    # crown fins at top
    crown = Builder(prefix + '_CrownFins', pal['metal'])
    for i in range(16):
        a = 2 * math.pi * i / 16
        x = math.cos(a) * base_w * 0.32
        y = math.sin(a) * base_d * 0.32
        crown.box(x, y, tower_h - 12, 0.45, 0.9, 12)
    crown.build(coll, root)
    # 4 corner aircraft beacons
    beacons = Builder(prefix + '_CornerBeacons', pal['red'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            beacons.box(sx * base_w * 0.28, sy * base_d * 0.28, tower_h + 0.2, 0.5, 0.5, 0.8)
    beacons.build(coll, root)


def build_office(cfg):
    """Build one office / hotel tower in its own scene."""
    prefix = cfg['id'] + '_' + cfg.get('short', 'BLD')
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=cfg.get('tint', (0.015, 0.030, 0.045)),
                       stone=cfg.get('stone', (0.34, 0.31, 0.26)),
                       lit=cfg.get('lit', (1.0, 0.58, 0.24)))
    H = float(cfg['height'])
    floors = int(cfg['floors'])
    base_w = float(cfg.get('base_w', 42))
    base_d = float(cfg.get('base_d', base_w))
    top_w = float(cfg.get('top_w', base_w * 0.72))
    top_d = float(cfg.get('top_d', base_d * 0.72))
    shape = cfg.get('shape', 'chamfer')
    chamfer = float(cfg.get('chamfer', 4.0))
    twist = float(cfg.get('twist', 0.0))
    pod_w = float(cfg.get('podium_w', base_w * 1.55))
    pod_d = float(cfg.get('podium_d', base_d * 1.55))
    pod_h = float(cfg.get('podium_h', 14.0))
    roof_h = 7.0
    crown_pre = cfg.get('crown', 'flat')
    tower_h = H - roof_h
    if crown_pre == 'spire':
        tower_h = H - min(float(cfg.get('spire_h', 18)), H - 4)

    def wd(z):
        t = clamp01(z / max(1.0, tower_h))
        w = base_w + (top_w - base_w) * t
        d = base_d + (top_d - base_d) * t
        return w, d

    def prof(z):
        w, d = wd(z)
        p = shape_prof(shape, w, max(8.0, d), chamfer, seg=cfg.get('seg', 32))
        if twist:
            p = rotate_prof(p, twist * clamp01(z / tower_h))
        return p

    # ---- podium: two volumes, retail glass and stone base
    pp = shape_prof('chamfer', pod_w, pod_d, cfg.get('podium_chamfer', 5.0), seg=32)
    pb = Builder(prefix + '_Podium_Stone', pal['stone'])
    pb.tapered(pp, shape_prof('chamfer', pod_w - 1.2, pod_d - 1.2,
                              cfg.get('podium_chamfer', 5.0), seg=32), 0.0, pod_h * 0.56)
    pb.build(coll, root)
    pg = Builder(prefix + '_Podium_Glass', pal['glass'])
    pg.tapered(shape_prof('chamfer', pod_w - 3.0, pod_d - 3.0, 4.0, seg=32),
               shape_prof('chamfer', pod_w - 4.0, pod_d - 4.0, 4.0, seg=32),
               pod_h * 0.56, pod_h)
    pg.build(coll, root)
    pm = Builder(prefix + '_Podium_Bands', pal['metal'])
    for z in (0.7, pod_h * 0.28, pod_h * 0.56, pod_h * 0.86, pod_h - 0.28):
        pm.profile_band(pp, z, thick=0.48, height=0.26)
    pm.build(coll, root)
    # canopy and recessed entrances on four sides
    for s in range(4):
        ang = s * math.pi / 2
        x, y = math.sin(ang) * (pod_w / 2 - 1), math.cos(ang) * (pod_d / 2 - 1)
        cn = Builder(f'{prefix}_Canopy_{s}', pal['metal'])
        cn.box(x * 1.02, y * 1.02, pod_h * 0.62, 15.0, 5.0, 0.38, rot=ang)
        cn.build(coll, root)
        dr = Builder(f'{prefix}_Entry_{s}', pal['dark'])
        dr.box(x, y, 0.0, 10.0, 2.2, pod_h * 0.56, rot=ang)
        dr.build(coll, root)
    # podium roof terrace / planters
    pr = Builder(prefix + '_Podium_Roof', pal['stone'])
    pr.box(0, 0, pod_h, pod_w - 1.0, pod_d - 1.0, 0.25)
    pr.build(coll, root)
    pl = Builder(prefix + '_Podium_Planters', pal['green'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            pl.box(sx * (pod_w / 2 - 3), sy * (pod_d / 2 - 3), pod_h + 0.26, 3.5, 3.5, 1.1)
    pl.build(coll, root)
    add_podium_urban_detail(prefix, coll, root, pal, pod_w, pod_d, pod_h)

    # ---- main shell in 8 modules (tapers and twists cleanly)
    modules = int(cfg.get('modules', 8))
    z0 = pod_h
    for i in range(modules):
        za = z0 + (tower_h - z0) * i / modules
        zb = z0 + (tower_h - z0) * (i + 1) / modules
        b = Builder(f'{prefix}_Shell_{i:02d}', pal['glass'])
        b.tapered(prof(za), prof(zb), za, zb, cap=(i == 0))
        b.build(coll, root, smooth=True)

    # ---- floor bands: every occupied floor
    fh = (tower_h - pod_h) / max(1, floors)
    fl = Builder(prefix + '_Floor_Bands', pal['metal_dark'])
    for f in range(floors + 1):
        z = pod_h + f * fh
        if z > tower_h + 0.01:
            break
        fl.profile_band(prof(z), z, thick=cfg.get('band_thick', 0.26), height=0.16)
    fl.build(coll, root)

    # ---- vertical mullions / fins
    nv = int(cfg.get('mullions', max(5, int(base_w / 6))))
    vm = Builder(prefix + '_Mullions', pal['metal'])
    # vertical boxes with taper are approximated in 5 segments along the shaft
    for seg in range(5):
        za = pod_h + (tower_h - pod_h) * seg / 5
        zb = pod_h + (tower_h - pod_h) * (seg + 1) / 5
        p0 = prof(za)
        for i in range(len(p0)):
            a, c = p0[i], p0[(i + 1) % len(p0)]
            for k in range(1, nv + 1):
                t = k / (nv + 1)
                x = a[0] + (c[0] - a[0]) * t
                y = a[1] + (c[1] - a[1]) * t
                vm.box(x, y, za, cfg.get('fin_w', 0.20), cfg.get('fin_d', 0.20), zb - za)
    vm.build(coll, root)

    # ---- optional deep vertical fins for striped facades
    if cfg.get('fins'):
        fm = Builder(prefix + '_Fins', pal['metal'])
        for seg in range(4):
            za = pod_h + (tower_h - pod_h) * seg / 4
            zb = pod_h + (tower_h - pod_h) * (seg + 1) / 4
            p0 = prof(za)
            for i in range(len(p0)):
                a, c = p0[i], p0[(i + 1) % len(p0)]
                L = math.hypot(c[0] - a[0], c[1] - a[1])
                n = max(1, int(L / cfg.get('fin_spacing', 7.0)))
                for k in range(n + 1):
                    t = k / n
                    x, y = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
                    dx, dy = c[0] - a[0], c[1] - a[1]
                    nx, ny = dy / max(L, 1e-6), -dx / max(L, 1e-6)
                    fm.box(x + nx * 0.55, y + ny * 0.55, za, 0.30, 0.90, zb - za)
        fm.build(coll, root)

    # ---- lit windows (sparse warm + sparse cool)
    lr = float(cfg.get('lit_ratio', 0.12))
    wb = Builder(prefix + '_Lit_Warm', pal['warm'])
    wb.lit_panels(prof, pod_h, floors, fh, cols=int(cfg.get('cols', 6)),
                  ratio=lr, seed=int(cfg.get('seed', 1)))
    wb.build(coll, root)
    wc = Builder(prefix + '_Lit_Cool', pal['cool'])
    wc.lit_panels(prof, pod_h, floors, fh, cols=int(cfg.get('cols', 6)),
                  ratio=lr * 0.22, seed=int(cfg.get('seed', 1)) + 7, warm=False)
    wc.build(coll, root)

    # ---- corner columns
    cc = Builder(prefix + '_Corner_Columns', pal['metal'])
    for zz in (pod_h, tower_h * 0.45):
        p = prof(zz)
        for i in range(0, len(p), max(1, len(p) // 4)):
            x, y = p[i]
            cc.box(x, y, zz, cfg.get('corner_col', 0.9), cfg.get('corner_col', 0.9), tower_h - zz)
    cc.build(coll, root)

    # ---- crown
    crown = cfg.get('crown', 'flat')
    if crown == 'taper':
        cr = Builder(prefix + '_Crown', pal['glass'])
        cr.tapered(prof(tower_h - 2), shape_prof(shape, top_w * 0.72, top_d * 0.72, 2.0),
                   tower_h - 2, H - 2.0)
        cr.build(coll, root)
        cp = Builder(prefix + '_Roof_Parapet', pal['metal'])
        cp.box(0, 0, H - 2.0, top_w * 0.74, top_d * 0.74, 1.3)
        cp.build(coll, root)
    elif crown == 'stepped':
        levels = [(0.92, tower_h, H - 6), (0.72, H - 6, H - 3), (0.46, H - 3, H)]
        for k, (s, z0, z1) in enumerate(levels):
            cr = Builder(f'{prefix}_Crown_{k}', pal['glass'] if k < 2 else pal['metal'])
            base_scale = 1.0 if k == 0 else levels[k - 1][0]
            cr.tapered(shape_prof(shape, top_w * base_scale, top_d * base_scale, 3.0),
                       shape_prof(shape, top_w * s, top_d * s, 2.0), z0, z1)
            cr.build(coll, root)
    elif crown == 'spire':
        cr = Builder(prefix + '_Crown', pal['metal'])
        cr.tapered(prof(tower_h - 5), shape_prof(shape, top_w * 0.48, top_d * 0.48, 1.2),
                   tower_h - 5, H - 6)
        cr.build(coll, root)
        spire_h = min(float(cfg.get('spire_h', 18)), H - 4)
        add_cyl_obj(prefix + '_Spire', coll, 0, 0, H - spire_h, 1.6, spire_h,
                    pal['metal'], seg=12, taper=0.35, root=root)
    elif crown == 'twin_antenna':
        cr = Builder(prefix + '_Crown', pal['glass'])
        cr.tapered(prof(tower_h - 4), shape_prof(shape, top_w * 0.72, top_d * 0.72, 2.0),
                   tower_h - 4, H - 8)
        cr.build(coll, root)
        for sx in (-1, 1):
            add_cyl_obj(f'{prefix}_Antenna_{sx}', coll, sx * 8, 0, H - 8, 0.55,
                        cfg.get('antenna_h', 22), pal['metal'], seg=10, taper=0.25, root=root)
    else:
        add_box_obj(prefix + '_Roof', coll, 0, 0, H - 2.2, top_w * 0.8, top_d * 0.8, 2.2,
                    pal['metal'], root=root)

    # ---- rooftop mechanical plant: chillers, louvres, BMU rail
    mech = Builder(prefix + '_Roof_Plant', pal['metal_dark'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            mech.box(sx * top_w * 0.22, sy * top_d * 0.22, H + 0.2, 9, 5, 2.2)
    mech.build(coll, root)
    rail = Builder(prefix + '_BMU_Rail', pal['metal'])
    rail.profile_band(prof(H - 2.0), H + 0.4, thick=0.15, height=0.22)
    rail.build(coll, root)
    add_cyl_obj(prefix + '_Beacon', coll, 0, 0, H + 2.8, 0.42, 2.2, pal['red'], seg=8, root=root)
    add_tower_upper_detail(prefix, coll, root, pal, prof, tower_h, pod_h, base_w, base_d)

    # ---- optional twin wind turbines (Pearl River Tower)
    if cfg.get('turbines'):
        slots = Builder(prefix + '_Turbine_Slots', pal['dark'])
        slots.box(0, -base_d / 2 - 0.15, H - 56, base_w * 0.34, 0.4, 38)
        slots.build(coll, root)
        for sx in (-1, 1):
            add_cyl_obj(f'{prefix}_Turbine_Shroud_{sx}', coll, sx * 9, 0, H + 0.4, 8.5, 2.4,
                        pal['metal'], seg=24, root=root)
            blades = Builder(f'{prefix}_Turbine_Blades_{sx}', pal['metal'])
            for k in range(3):
                a = k * 2 * math.pi / 3
                blades.beam((sx * 9, 0, H + 1.6),
                            (sx * 9 + 7.8 * math.cos(a), 7.8 * math.sin(a), H + 1.6),
                            w=1.1, h=0.35)
            blades.build(coll, root)

    add_site_plate(prefix, coll, root, pod_w + 10, pod_d + 10)

    sc.render.resolution_x = cfg.get('res_x', 1600)
    sc.render.resolution_y = cfg.get('res_y', 2000)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file'])
    save_as(path)
    print('BUILT', cfg['id'], cfg['name'], H, floors, path)


def build_residential(cfg):
    prefix = cfg['id'] + '_' + cfg.get('short', 'RES')
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=cfg.get('tint', (0.028, 0.040, 0.050)),
                       stone=cfg.get('stone', (0.46, 0.40, 0.32)),
                       lit=(1.0, 0.65, 0.30))
    H = float(cfg['height']); floors = int(cfg['floors'])
    bw = float(cfg.get('base_w', 34)); bd = float(cfg.get('base_d', 26))
    pod_h = float(cfg.get('podium_h', 8))
    fh = (H - pod_h) / floors
    # podium
    add_box_obj(prefix + '_Podium', coll, 0, 0, 0, bw + 16, bd + 12, pod_h,
                pal['stone'], root=root)
    add_box_obj(prefix + '_Podium_Glass', coll, 0, 0, pod_h * 0.55, bw + 12, bd + 8,
                pod_h * 0.45, pal['glass'], root=root)
    add_podium_urban_detail(prefix, coll, root, pal, bw + 16, bd + 12, pod_h)
    # twin residential slab volumes, offset
    for sx in (-1, 1):
        x = sx * bw * 0.28
        shell = Builder(f'{prefix}_Slab_{sx}', pal['glass'])
        shell.tapered(chamfer_rect(bw * 0.55, bd, 2.0), chamfer_rect(bw * 0.50, bd * 0.96, 2.0),
                      pod_h, H - 5)
        shell.build(coll, root)
        # balconies every floor, alternating sides
        bal = Builder(f'{prefix}_Balconies_{sx}', pal['stone'])
        for f in range(floors):
            z = pod_h + f * fh
            for sy in (-1, 1):
                bal.box(x, sy * (bd / 2 + 1.2), z, bw * 0.58, 2.4, 0.26)
                # glass balustrade
                rail = Builder(f'{prefix}_Rail_{sx}_{f}_{sy}', pal['metal'])
                rail.box(x, sy * (bd / 2 + 2.25), z + 0.26, bw * 0.58, 0.08, 1.0)
                rail.build(coll, root)
        bal.build(coll, root)
        # vertical side wall accents
        fin = Builder(f'{prefix}_SideFins_{sx}', pal['metal'])
        for sy in (-1, 1):
            for k in range(5):
                fin.box(x + (k - 2) * 2.8, sy * (bd / 2 + 0.5), pod_h, 0.35, 1.0, H - pod_h - 5)
        fin.build(coll, root)
    # roof crowns
    for sx in (-1, 1):
        add_box_obj(f'{prefix}_Roof_{sx}', coll, sx * bw * 0.28, 0, H - 4, bw * 0.58, bd * 1.0,
                    3.0, pal['metal'], root=root)
    # lit windows
    w = Builder(prefix + '_Warm', pal['warm'])
    for f in range(floors):
        z = pod_h + f * fh + 1.0
        for sx in (-1, 1):
            for k in range(5):
                if random.Random(cfg.get('seed', 3) + f * 11 + k).random() < 0.28:
                    w.box(sx * bw * 0.28 + (k - 2) * 5.2, -bd / 2 - 1.1, z, 2.3, 0.12, 2.0)
    w.build(coll, root)
    add_site_plate(prefix, coll, root, bw + 22, bd + 18)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file'])
    save_as(path)
    print('BUILT_RES', cfg['id'], cfg['name'], H, floors, path)


def build_library(cfg):
    """广州图书馆：两个错动的玻璃体量、水平白色遮阳百叶、竖向玻璃肋。"""
    prefix = cfg['id'] + '_LIB'
    sc = reset_scene(); coll = new_collection(cfg['id']); root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.016, 0.040, 0.050), stone=(0.55, 0.53, 0.47),
                       lit=(0.75, 0.85, 1.0), cool=(0.55, 0.72, 1.0))
    volumes = [(-24, 52, 84, 0), (24, 48, 100, 0)]
    for k, (x, w, h, z0) in enumerate(volumes):
        b = Builder(f'{prefix}_Volume_{k}', pal['glass'])
        b.box(x, 0, z0, w, 56, h)
        b.build(coll, root)
        # white horizontal sun-shade fins, not a single white panel
        lv = Builder(f'{prefix}_Louvres_{k}', pal['metal'])
        for z in range(10, h - 4, 4):
            for sy in (-1, 1):
                lv.box(x, sy * 29.0, z, w + 1.4, 2.4, 0.20)
        lv.build(coll, root)
        # vertical mullions on the long faces
        mm = Builder(f'{prefix}_Mullions_{k}', pal['metal_dark'])
        for i in range(9):
            xx = x - w / 2 + 2 + i * (w - 4) / 8
            for sy in (-1, 1):
                mm.box(xx, sy * 28.8, 8, 0.22, 0.40, h - 12)
        mm.build(coll, root)
        # roof slab + terrace
        add_box_obj(f'{prefix}_Roof_{k}', coll, x, 0, h - 1.2, w + 1.2, 57, 1.2,
                    pal['metal'], root=root)
        for sy in (-1, 1):
            add_box_obj(f'{prefix}_RoofPlanter_{k}_{sy}', coll, x, sy * 20, h,
                        10, 4, 1.2, pal['green'], root=root)
    # central glazed atrium / reading room bridge
    at = Builder(prefix + '_Atrium', pal['glass'])
    at.box(-2, 0, 62, 32, 20, 46)
    at.build(coll, root)
    # entrance canopy and steps
    add_box_obj(prefix + '_Canopy', coll, 0, -35, 10.0, 72, 7, 0.5, pal['metal'], root=root)
    add_box_obj(prefix + '_Steps', coll, 0, -43, 0.2, 84, 11, 1.8, pal['stone'], root=root)
    # warm reading-room windows on south face
    w = Builder(prefix + '_Lit', pal['warm'])
    for k, (x, w_, h_, z0) in enumerate(volumes):
        for i in range(20):
            for j in range(0, h_ - 8, 6):
                if random.Random(cfg.get('seed', 7) + k * 100 + i * 7 + j).random() < 0.18:
                    w.box(x - w_ / 2 + 3 + i * (w_ - 6) / 19, -28.4, 8 + j, 2.2, 0.10, 2.8)
    w.build(coll, root)
    add_site_plate(prefix, coll, root, 150, 100)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file']); save_as(path)
    print('BUILT_LIB', path)


def build_museum(cfg):
    """广东省博物馆：深色方盒、斜切玻璃缝、悬浮挑檐。"""
    prefix = cfg['id'] + '_MUS'
    sc = reset_scene(); coll = new_collection(cfg['id']); root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.008, 0.014, 0.022), stone=(0.0025, 0.002, 0.0018),
                       lit=(1.0, 0.52, 0.20))
    H = 48.0
    # main dark box with chamfered corners
    b = Builder(prefix + '_Box', pal['stone'])
    b.tapered(chamfer_rect(78, 55, 8), chamfer_rect(82, 59, 10), 0, H)
    b.build(coll, root)
    # red/glass diagonal slot cuts
    for k in range(5):
        s = Builder(f'{prefix}_Slot_{k}', pal['glass'])
        s.box(-30 + k * 15, -27.6, 8 + k * 3, 3.4, 0.8, 30 - k * 2, rot=0.12)
        s.build(coll, root)
    # cantilevered dark roof
    add_box_obj(prefix + '_Roof', coll, 0, 0, H, 92, 68, 4.5, pal['stone'], root=root)
    add_box_obj(prefix + '_Roof_Lip', coll, 0, -31, H - 1.8, 96, 8, 1.2, pal['metal_dark'], root=root)
    # entrance glass wall
    add_box_obj(prefix + '_Entry', coll, 0, -29, 0, 30, 1.8, 10, pal['glass'], root=root)
    add_box_obj(prefix + '_Entry_Canopy', coll, 0, -35, 10, 44, 5, 0.45, pal['metal_dark'], root=root)
    add_site_plate(prefix, coll, root, 110, 85)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file']); save_as(path)
    print('BUILT_MUS', path)


def build_opera(cfg):
    """广州大剧院：两块三角/曲面壳体，玻璃与石材。"""
    prefix = cfg['id'] + '_OPERA'
    sc = reset_scene(); coll = new_collection(cfg['id']); root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.020, 0.028, 0.036), stone=(0.52, 0.51, 0.47),
                       lit=(0.7, 0.8, 1.0), cool=(0.45, 0.65, 1.0))
    # two angular shells; custom triangular prisms
    for k, (x, ang) in enumerate([(-18, -0.18), (18, 0.18)]):
        b = Builder(f'{prefix}_Shell_{k}', pal['glass'])
        base = [(x - 22, -24, 0), (x + 22, -24, 0), (x + 8, 26, 0), (x - 8, 26, 0)]
        peak1 = (x - 4, -6, 38); peak2 = (x + 6, 10, 31)
        b.tri(base[0], base[1], peak1)
        b.tri(base[1], base[2], peak1)
        b.tri(base[2], base[3], peak2)
        b.tri(base[3], base[0], peak2)
        b.quad(base[0], peak1, peak2, base[3])
        b.tri(base[1], base[2], peak2)
        b.build(coll, root)
        # stone end wall
        w = Builder(f'{prefix}_EndWall_{k}', pal['stone'])
        w.box(x, 26, 0, 30, 1.8, 30)
        w.build(coll, root)
    # podium and steps
    add_box_obj(prefix + '_Podium', coll, 0, 0, 0, 130, 70, 2.0, pal['stone'], root=root)
    add_box_obj(prefix + '_Steps', coll, 0, -40, 0, 120, 14, 1.2, pal['stone'], root=root)
    # glass entry
    add_box_obj(prefix + '_Entry', coll, 0, -34, 2, 32, 1.5, 18, pal['glass'], root=root)
    add_site_plate(prefix, coll, root, 160, 100)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file']); save_as(path)
    print('BUILT_OPERA', path)


def build_youth(cfg):
    """广州市第二少年宫：叠块 + 彩色竖向遮阳片。"""
    prefix = cfg['id'] + '_YOUTH'
    sc = reset_scene(); coll = new_collection(cfg['id']); root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.018, 0.028, 0.038), stone=(0.62, 0.60, 0.55),
                       lit=(1.0, 0.55, 0.18))
    # stacked volumes
    for k, (x, y, w, d, z0, h) in enumerate([(-10, 0, 50, 38, 0, 18),
                                             (12, 4, 42, 30, 18, 16),
                                             (-6, -6, 36, 24, 34, 12)]):
        b = Builder(f'{prefix}_Block_{k}', pal['stone'])
        b.box(x, y, z0, w, d, h)
        b.build(coll, root)
        # colorful vertical fins
        f = Builder(f'{prefix}_Fins_{k}', pal['metal'])
        for i in range(10):
            f.box(x - w / 2 + 2 + i * (w - 4) / 9, y - d / 2 - 0.3, z0 + 1, 0.45, 1.1, h - 2)
        f.build(coll, root)
        # glazed strip
        g = Builder(f'{prefix}_Glass_{k}', pal['glass'])
        g.box(x, y - d / 2 - 0.5, z0 + 4, w * 0.8, 0.25, h * 0.5)
        g.build(coll, root)
    add_box_obj(prefix + '_Entry', coll, 0, -30, 0, 30, 1.5, 14, pal['glass'], root=root)
    add_site_plate(prefix, coll, root, 90, 70)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file']); save_as(path)
    print('BUILT_YOUTH', path)


def build_stadium(cfg):
    """天河体育中心 / 海心沙看台：椭圆碗、看台环、环桁架屋盖、灯柱。"""
    prefix = cfg['id'] + '_STAD'
    sc = reset_scene(); coll = new_collection(cfg['id']); root = add_root(cfg['id'] + '_Root', coll)
    pal = make_palette(prefix, tint=(0.02, 0.03, 0.04), stone=(0.28, 0.26, 0.22),
                       lit=(1.0, 0.62, 0.24))
    rx = float(cfg.get('rx', 110)); ry = float(cfg.get('ry', 80)); H = float(cfg.get('height', 50))
    seg = 64

    def ring_wall(name, rxo, ryo, rxi, ryi, z0, z1, mat, cap=True):
        b = Builder(name, mat)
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

    # field
    f = Builder(prefix + '_Field', pal['green'])
    f.tapered(ellipse_prof(rx * 0.64, ry * 0.64, 48), ellipse_prof(rx * 0.64, ry * 0.64, 48), 0, 0.12)
    f.build(coll, root)
    # outer facade wall
    ring_wall(prefix + '_Outer_Wall', rx, ry, rx - 5.0, ry - 4.0, 0, H - 9, pal['stone'])
    # vertical facade ribs
    ribs = Builder(prefix + '_Facade_Ribs', pal['metal'])
    for i in range(40):
        a = 2 * math.pi * i / 40
        x, y = rx * 0.995 * math.cos(a), ry * 0.995 * math.sin(a)
        ribs.box(x, y, 2, 1.2, 1.2, H - 12)
    ribs.build(coll, root)
    # lower concourse / entrance band
    conc = Builder(prefix + '_Concourse', pal['glass'])
    conc.box(0, -ry * 1.01, 0.2, rx * 0.75, 3.0, 6.0)
    conc.build(coll, root)
    # three seating tiers as annular walls / steps
    for tier in range(3):
        rxo = rx * (0.92 - tier * 0.075); ryo = ry * (0.92 - tier * 0.075)
        rxi = rxo - 9.0; ryi = ryo - 8.0
        z0 = 6 + tier * 7.0; z1 = z0 + 6.0
        ring_wall(f'{prefix}_Tier_{tier}', rxo, ryo, rxi, ryi, z0, z1, pal['stone'])
        # seat strips (colored) inside each tier
        seats = Builder(f'{prefix}_Seats_{tier}', pal['metal'])
        for k in range(3):
            seats.profile_band(ellipse_prof(rxo - 1.0, ryo - 1.0, seg), z1 - 1.0 - k * 1.6,
                               thick=1.2, height=0.18)
        seats.build(coll, root)
    # roof ring / cantilever canopy
    ring_wall(prefix + '_Roof_Ring', rx * 1.02, ry * 1.02, rx * 0.82, ry * 0.82,
              H - 5, H - 3.2, pal['metal'])
    roof = Builder(prefix + '_Roof_Deck', pal['metal'])
    # radial roof beams every 10 degrees
    for i in range(36):
        a = 2 * math.pi * i / 36
        p0 = (rx * 0.82 * math.cos(a), ry * 0.82 * math.sin(a), H - 4.0)
        p1 = (rx * 1.02 * math.cos(a), ry * 1.02 * math.sin(a), H - 4.0)
        roof.beam(p0, p1, w=0.5, h=0.5)
    roof.build(coll, root)
    # masts / floodlights
    masts = Builder(prefix + '_Masts', pal['metal_dark'])
    for i in range(24):
        a = 2 * math.pi * i / 24
        x, y = rx * 1.03 * math.cos(a), ry * 1.03 * math.sin(a)
        masts.box(x, y, H - 6, 0.75, 0.75, 10)
    masts.build(coll, root)
    lights = Builder(prefix + '_Floodlights', pal['warm'])
    for i in range(12):
        a = 2 * math.pi * i / 12
        x, y = rx * 1.04 * math.cos(a), ry * 1.04 * math.sin(a)
        lights.box(x, y, H + 4, 2.5, 0.6, 1.4)
    lights.build(coll, root)
    # entry pylons
    for sx in (-1, 1):
        add_box_obj(f'{prefix}_Pylon_{sx}', coll, sx * rx * 0.55, -ry * 1.05, 0, 8, 8, 14,
                    pal['stone'], root=root)
    add_site_plate(prefix, coll, root, rx * 2.4, ry * 2.4)
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, 'out/models', cfg['file']); save_as(path)
    print('BUILT_STAD', path)
