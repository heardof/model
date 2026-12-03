"""fabric_lib.py — 广州塔周边街区建筑（逐栋独立 .blend）。
每栋一个 collection + 独立根空物体；所有细节最后合并为一个 mesh，
保留多材质，便于最终场景低对象数合成。
"""
import bpy, math, os, random, json
from city_lib import *


def clear_glass(prefix, name='ClearGlass'):
    import bpy
    m = bpy.data.materials.new(prefix + '_' + name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (0.86, 0.92, 0.96, 1)
    b.inputs['Roughness'].default_value = 0.04
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Transmission Weight'].default_value = 0.92
    b.inputs['IOR'].default_value = 1.45
    b.inputs['Alpha'].default_value = 0.22
    m.blend_method = 'BLEND'
    return m


def _interior_ground(prefix, coll, root, pal, w, d, lobby_h, kind):
    """Visible public interior behind ground-floor glass."""
    floor = Builder(prefix + '_LobbyFloor', material(prefix + '_LobbyFloorMat', (0.24, 0.22, 0.19), rough=0.32))
    floor.box(0, 0, 0.12, w - 1.6, d - 1.6, 0.18)
    floor.build(coll, root)
    ceil = Builder(prefix + '_LobbyCeiling', material(prefix + '_LobbyCeilMat', (0.40, 0.39, 0.36), rough=0.5))
    ceil.box(0, 0, lobby_h - 0.12, w - 1.6, d - 1.6, 0.18)
    ceil.build(coll, root)
    # elevator bank at back
    lift = Builder(prefix + '_ElevatorBank', pal['metal_dark'])
    lift.box(0, d / 2 - 2.4, 1.0, min(12.0, w * 0.32), 0.55, lobby_h - 1.0)
    for k in range(3):
        lift.box((k - 1) * min(3.6, w * 0.10), d / 2 - 2.8, 1.0, 2.4, 0.12, lobby_h - 2.2)
    lift.build(coll, root)
    # reception desk / turnstiles / planter / wayfinding
    desk = Builder(prefix + '_Reception', pal['stone'])
    desk.box(-w * 0.15, -d * 0.05, 0.3, 5.0, 1.3, 1.15)
    desk.build(coll, root)
    turn = Builder(prefix + '_Turnstiles', pal['metal'])
    for k in range(3):
        turn.box(1.9 + k * 1.8, -d * 0.18, 0.5, 0.18, 2.0, 0.9)
    turn.build(coll, root)
    # warm ceiling light lines
    lights = Builder(prefix + '_LobbyLights', pal['warm'])
    for k in range(5):
        lights.box((k - 2) * w * 0.14, 0, lobby_h - 0.28, w * 0.08, 0.12, 0.10)
    lights.build(coll, root)
    # shop interior for street-level shop-house
    if kind == 'shop':
        shelf = Builder(prefix + '_ShopShelves', pal['wood'])
        for sy in (-1, 1):
            for k in range(3):
                shelf.box(-w * 0.28 + k * 2.4, sy * d * 0.23, 0.5, 1.6, 0.45, 2.3)
        shelf.build(coll, root)


def build_fabric(cfg):
    prefix = cfg['id'] + '_FAB'
    sc = reset_scene()
    coll = new_collection(cfg['id'])
    root = add_root(cfg['id'] + '_Root', coll)
    H = float(cfg['height'])
    floors = int(cfg.get('floors', max(3, int(H / 3.4))))
    w = float(cfg['w']); d = float(cfg['d'])
    typ = cfg.get('type', 'shop')
    wall = cfg.get('wall', (0.23, 0.22, 0.20))
    tint = cfg.get('glass', (0.012, 0.022, 0.032))
    pal = make_palette(prefix, tint=tint, stone=wall, lit=cfg.get('lit', (1.0, 0.58, 0.24)),
                       cool=(0.42, 0.62, 1.0))
    pal['wood'] = material(prefix + '_Wood', (0.19, 0.09, 0.038), rough=0.65)
    pal['wall2'] = material(prefix + '_Wall2', tuple(min(1.0, c * 1.22) for c in wall), rough=0.72)
    clear = clear_glass(prefix)
    add_site_plate(prefix, coll, root, w + 8, d + 8)
    fh = H / max(1, floors)

    # body starts above the 4.2m shopfront / lobby; parapet and roof
    body = Builder(prefix + '_Body', pal['stone'])
    body.box(0, 0, 4.2, w, d, H - 4.2)
    body.build(coll, root)
    # base structural piers at 4 corners
    pier = Builder(prefix + '_GroundPiers', pal['metal_dark'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            pier.box(sx * (w / 2 - 0.7), sy * (d / 2 - 0.7), 0.0, 1.2, 1.2, 4.4)
    pier.build(coll, root)
    # shopfront / lobby glass on four sides (transparent), with dark frames
    shop = Builder(prefix + '_ShopGlass', clear)
    for sy in (-1, 1):
        shop.box(0, sy * (d / 2 - 0.15), 0.4, w - 3.0, 0.10, 3.4)
    for sx in (-1, 1):
        shop.box(sx * (w / 2 - 0.15), 0, 0.4, 0.10, d - 2.4, 3.4)
    shop.build(coll, root)
    frame = Builder(prefix + '_ShopFrames', pal['metal_dark'])
    for sy in (-1, 1):
        frame.box(0, sy * (d / 2 - 0.22), 0.3, w, 0.18, 0.12)
        frame.box(0, sy * (d / 2 - 0.22), 3.8, w, 0.18, 0.12)
    frame.build(coll, root)
    # interior lobby
    _interior_ground(prefix, coll, root, pal, w, d, 4.2, typ)
    # ground-floor entrance canopy and door
    cn = Builder(prefix + '_Canopy', pal['metal'])
    cn.box(0, -d / 2 - 1.6, 3.4, min(15, w * 0.65), 3.2, 0.25)
    cn.build(coll, root)

    # facade style: ribbon / grid / balcony
    band = Builder(prefix + '_FloorBands', pal['wall2'])
    for f in range(1, floors):
        z = 4.2 + f * fh
        if z > H - 1.0: break
        band.box(0, 0, z, w + 0.18, d + 0.18, 0.10)
    band.build(coll, root)
    glass = Builder(prefix + '_WindowBands', pal['glass'])
    if typ in ('office', 'hotel'):
        for f in range(1, floors):
            z = 4.2 + f * fh + fh * 0.20
            if z + fh * 0.52 > H - 0.8: break
            for sy in (-1, 1):
                glass.box(0, sy * (d / 2 + 0.04), z, w - 1.4, 0.12, fh * 0.52)
            for sx in (-1, 1):
                glass.box(sx * (w / 2 + 0.04), 0, z, 0.12, d - 1.4, fh * 0.52)
    else:
        # punched windows + balconies
        for f in range(1, floors):
            z = 4.2 + f * fh + fh * 0.22
            if z + fh * 0.52 > H - 0.8: break
            for sy in (-1, 1):
                nx = max(2, int((w - 3) / 4.0))
                for k in range(nx):
                    xx = -w / 2 + 2.0 + k * (w - 4.0) / max(1, nx - 1)
                    glass.box(xx, sy * (d / 2 + 0.05), z, 1.8, 0.12, fh * 0.48)
            for sx in (-1, 1):
                ny = max(2, int((d - 3) / 4.0))
                for k in range(ny):
                    yy = -d / 2 + 2.0 + k * (d - 4.0) / max(1, ny - 1)
                    glass.box(sx * (w / 2 + 0.05), yy, z, 0.12, 1.8, fh * 0.48)
    glass.build(coll, root)
    # vertical mullions / piers on the street faces
    fin = Builder(prefix + '_Mullions', pal['metal'])
    for sy in (-1, 1):
        n = max(4, int(w / 3.2))
        for k in range(n + 1):
            xx = -w / 2 + k * w / n
            fin.box(xx, sy * (d / 2 + 0.12), 4.2, 0.16, 0.18, H - 5.2)
    for sx in (-1, 1):
        n = max(3, int(d / 3.2))
        for k in range(n + 1):
            yy = -d / 2 + k * d / n
            fin.box(sx * (w / 2 + 0.12), yy, 4.2, 0.18, 0.16, H - 5.2)
    fin.build(coll, root)
    # balconies for residential / shop-house
    if typ in ('resid', 'shop', 'mixed'):
        bal = Builder(prefix + '_Balconies', pal['wall2'])
        for f in range(2, floors, 2):
            z = 4.2 + f * fh
            if z > H - 3: break
            for sy in (-1, 1):
                for k in range(2):
                    xx = (-0.24 + 0.48 * k) * w
                    bal.box(xx, sy * (d / 2 + 0.75), z, w * 0.34, 1.4, 0.16)
                # balcony rail verticals
                for k in range(2):
                    xx = (-0.24 + 0.48 * k) * w
                    bal.box(xx, sy * (d / 2 + 1.38), z + 0.65, w * 0.32, 0.08, 1.1)
        bal.build(coll, root)
    # air conditioners / vents
    ac = Builder(prefix + '_AC', pal['metal_dark'])
    rnd = random.Random(cfg.get('seed', 1))
    for k in range(max(3, floors // 3)):
        sx = rnd.choice((-1, 1)); sy = rnd.choice((-1, 1))
        z = 4.2 + rnd.uniform(0.2, 0.9) * (H - 5)
        if rnd.random() < 0.5:
            ac.box(sx * (w / 2 + 0.5), sy * (d / 2 - 2), z, 1.4, 0.7, 0.8)
        else:
            ac.box(sx * (w / 2 - 2), sy * (d / 2 + 0.5), z, 0.8, 1.4, 0.7)
    ac.build(coll, root)
    # roof: parapet, stair penthouse, water tanks, antennas
    roof = Builder(prefix + '_Roof', pal['metal_dark'])
    roof.box(0, 0, H, w + 0.4, d + 0.4, 0.22)
    for sy in (-1, 1):
        roof.box(0, sy * (d / 2 + 0.15), H + 0.2, w + 0.4, 0.25, 1.1)
    for sx in (-1, 1):
        roof.box(sx * (w / 2 + 0.15), 0, H + 0.2, 0.25, d + 0.4, 1.1)
    roof.box(w * 0.25, d * 0.22, H + 0.2, 4.5, 4.0, 3.2)  # stair / lift penthouse
    roof.build(coll, root)
    tank = Builder(prefix + '_RoofTanks', pal['metal'])
    for k in range(2):
        tank.cylinder(-w * 0.25 + k * 3.0, -d * 0.25, H + 0.3, 1.0, 2.2, seg=10)
    tank.build(coll, root)
    # signage / shop banner on front
    if typ == 'shop' or rnd.random() < 0.45:
        sign = Builder(prefix + '_Sign', pal['red'] if rnd.random() < 0.45 else pal['cool'])
        sign.box(0, -d / 2 - 0.35, 4.6, min(8.0, w * 0.42), 0.18, 0.9)
        sign.build(coll, root)

    # join all meshes into one object, keeping materials; parent stays root
    meshes = [o for o in coll.objects if o.type == 'MESH']
    for o in bpy.data.objects: o.select_set(False)
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    try:
        bpy.ops.object.join()
        meshes[0].name = cfg['id'] + '_BuildingMesh'
    except Exception as e:
        print('JOIN_FAIL', cfg['id'], e)
    for o in bpy.data.objects: o.select_set(False)
    path = os.path.join(OUT, 'out/models/fabric', cfg['file'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_as(path)
    print('FABRIC_BUILT', cfg['id'], cfg['type'], cfg['height'], path)
