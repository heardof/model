"""05 — Four secondary CBD towers, each built and saved independently:
Pearl River Tower 309 m, Leatop Plaza 303 m, R&F Center 268 m, Guangzhou Bank 267 m.
"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from detail_lib import *

OUT = '/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔-珠江与CBD'


def build(name, height, floors, base_w, top_w, chamfer, tint, floors_per_band=1,
          rot=0.0, crown='taper', podium=(56, 26, 12), seed=1, turbines=False,
          twin_side=False):
    sc = reset_scene()
    coll = new_collection(name)
    root = add_root(name + '_Root', coll)

    glass = mat_glass(name + '_Glass', base=tint, rough=0.07, metallic=0.80,
                      tint=(tint[0] * 0.8, tint[1] * 0.9, tint[2] * 1.0))
    metal = mat_metal(name + '_Metal', base=(0.58, 0.62, 0.64), rough=0.28, metallic=0.72)
    stone = mat_stone(name + '_Stone', base=(0.25, 0.23, 0.20), rough=0.52)
    dark = material(name + '_Dark', (0.030, 0.036, 0.044), metallic=0.5, rough=0.38)
    lit = mat_lit(name + '_Warm', color=(1.0, 0.60, 0.26), strength=5.0)
    cool = mat_cool_lit(name + '_Cool', color=(0.45, 0.65, 1.0), strength=3.6)
    red = mat_red(name + '_Red')

    pod_w, pod_d, pod_h = podium
    ph = chamfer or 3.0

    def prof(z):
        t = max(0.0, min(1.0, z / height))
        w = base_w + (top_w - base_w) * t
        return chamfer_rect(w, w, ph * (1.0 - 0.35 * t))

    # podium
    pp = chamfer_rect(pod_w, pod_d, 6)
    pb = Builder(name + '_Podium_Stone', stone)
    pb.tapered(pp, chamfer_rect(pod_w - 2, pod_d - 2, 6), 0.0, pod_h * 0.65)
    pb.build(coll, root)
    pg = Builder(name + '_Podium_Glass', glass)
    pg.tapered(chamfer_rect(pod_w - 4, pod_d - 4, 5), chamfer_rect(pod_w - 5, pod_d - 5, 5),
               pod_h * 0.65, pod_h)
    pg.build(coll, root)
    pm = Builder(name + '_Podium_Bands', metal)
    for z in (0.6, pod_h * 0.3, pod_h * 0.55, pod_h * 0.65, pod_h * 0.95):
        pm.profile_band(pp, z, thick=0.45, height=0.28)
    pm.build(coll, root)
    # entrance canopy
    add_box_obj(name + '_Canopy', coll, 0, -pod_d / 2, pod_h * 0.55, pod_w * 1.15, 4.0, 0.4, metal, root=root)

    # tower shell
    b = Builder(name + '_Shell', glass)
    b.tapered(prof(pod_h), prof(height - 8), pod_h, height - 8, cap=False)
    b.build(coll, root, smooth=True)

    # floor bands
    fh = (height - 8 - pod_h) / floors
    fb = Builder(name + '_Floor_Bands', metal)
    for f in range(floors + 1):
        z = pod_h + f * fh
        if z > height - 8:
            break
        fb.profile_band(prof(z), z, thick=0.34, height=0.20)
    fb.build(coll, root)

    # vertical mullions
    vm = Builder(name + '_Mullions', metal)
    p0 = prof(pod_h)
    nv = 6
    for i in range(len(p0)):
        a, c = p0[i], p0[(i + 1) % len(p0)]
        for k in range(1, nv + 1):
            t = k / (nv + 1)
            x = a[0] + (c[0] - a[0]) * t; y = a[1] + (c[1] - a[1]) * t
            vm.box(x, y, pod_h, 0.18, 0.18, height - 8 - pod_h)
    vm.build(coll, root)

    # lit windows
    wb = Builder(name + '_Lit', lit)
    wb.lit_panels(prof, pod_h, int(floors * (height - 8 - pod_h) / (height - 8 - pod_h)),
                  fh, cols=5, ratio=0.10, seed=seed)
    wb.build(coll, root)
    wc = Builder(name + '_LitCool', cool)
    wc.lit_panels(prof, pod_h, floors, fh, cols=5, ratio=0.03, seed=seed + 1, warm=False)
    wc.build(coll, root)

    # crown
    zc = height - 8
    if crown == 'taper':
        cr = Builder(name + '_Crown', metal)
        cr.tapered(prof(zc), chamfer_rect(top_w * 0.55, top_w * 0.55, 2), zc, height - 2)
        cr.build(coll, root)
        add_box_obj(name + '_Roof', coll, 0, 0, height - 2, top_w * 0.55, top_w * 0.55, 0.8, metal, root=root)
    elif crown == 'stepped':
        cr = Builder(name + '_Crown', glass)
        cr.tapered(prof(zc), chamfer_rect(top_w * 0.78, top_w * 0.78, 2), zc, height - 5)
        cr.build(coll, root)
        cr2 = Builder(name + '_Crown2', metal)
        cr2.tapered(chamfer_rect(top_w * 0.78, top_w * 0.78, 2), chamfer_rect(top_w * 0.52, top_w * 0.52, 1.4), height - 5, height - 1)
        cr2.build(coll, root)
    else:
        add_box_obj(name + '_Roof', coll, 0, 0, height - 2, top_w * 0.7, top_w * 0.7, 1.0, metal, root=root)

    add_cyl_obj(name + '_Beacon', coll, 0, 0, height, 0.45, 3.0, red, seg=8, root=root)

    # optional twin side mass (R&F Center has a paired lower tower)
    if twin_side:
        xs = pod_w * 0.75
        tb = Builder(name + '_TwinShell', glass)
        tb.tapered(chamfer_rect(28, 28, 2), chamfer_rect(24, 24, 2), 0, height - 42)
        tb.build(coll, root, smooth=True)
        tf = Builder(name + '_TwinBands', metal)
        for f in range(0, int((height - 42) / 4.2) + 1):
            tf.profile_band(chamfer_rect(28, 28, 2), 8 + f * 4.2, thick=0.3, height=0.2)
        tf.build(coll, root)

    # twin wind turbines on Pearl River Tower roof
    if turbines:
        for sx in (-1, 1):
            # dark turbine slot on south facade
            add_box_obj(f'{name}_TurbineSlot_{sx}', coll, 0, -(base_w / 2 + 0.25), height - 55,
                        base_w * 0.30, 0.5, 38, dark, root=root)
            # roof turbine shroud and 3 blades
            add_cyl_obj(f'{name}_Shroud_{sx}', coll, sx * 9, 0, height - 2, 9.5, 2.0, metal,
                        seg=24, root=root)
            blades = Builder(f'{name}_Blades_{sx}', metal)
            for k in range(3):
                a = k * 2 * math.pi / 3
                blades.beam((sx * 9, 0, height + 1), (sx * 9 + 8 * math.cos(a), 8 * math.sin(a), height + 1),
                            w=1.2, h=0.4)
            blades.build(coll, root)

    sc.render.resolution_x = 2000
    sc.render.resolution_y = 2600
    sc.render.image_settings.file_format = 'PNG'
    path = os.path.join(OUT, f'out/models/{name}.blend')
    save_as(path)
    print('SAVED', path, 'H', height, 'FLOORS', floors, 'FLOOR_H', fh)


build('05a_珠江城大厦_309m', 309.0, 71, 42.0, 33.0, 4.0, (0.018, 0.030, 0.040),
      crown='taper', podium=(58, 44, 12), seed=5101, turbines=True)
build('05b_利通广场_303m', 303.0, 65, 44.0, 36.0, 3.5, (0.016, 0.032, 0.045),
      crown='stepped', podium=(62, 48, 14), seed=5201)
build('05c_富力中心_268m', 268.0, 60, 48.0, 36.0, 3.2, (0.020, 0.030, 0.042),
      crown='taper', podium=(64, 50, 13), seed=5301, twin_side=True)
build('05d_广州银行大厦_267m', 267.0, 58, 40.0, 32.0, 3.0, (0.022, 0.034, 0.048),
      crown='flat', podium=(56, 44, 11), seed=5401)
