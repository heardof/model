"""二沙岛合成场景：岛体 + 六栋单体（星海 / 美术馆 / 体育公园 / 别墅 A / 别墅 B / 公寓）。
   每栋仍是独立建模函数，独立根空物体，整体代入岛上的真实位置。"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, lib_set, lib_star, island_kit as IK
from detail_lib import reset_scene, new_collection, add_root

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZT = 3.2

def main():
    reset_scene()
    lib_set.FRESH = False
    lib_star.FRESH = False
    m = IK.M()

    coll = new_collection('ERSHA_ISLAND')
    root = add_root('ERSHA_ROOT', coll)
    o = IK.Outline(-120, 1820, 920, 405, cap=0.09)

    IK.water(coll, root, 16000, 0.0)
    IK.island_body(coll, root, o, m, ztop=ZT, n=96)
    IK.ring_road(coll, root, o, m, ztop=ZT, width=13, inset=32)
    IK.walkway(coll, root, o, m, ztop=ZT, width=4.5, inset=15)
    IK.riverside_trees(coll, root, o, m, ztop=ZT, inset=9, step=30, h=(9, 15))
    # 岛内公园散树（避开六栋的场地）
    IK.park_trees(coll, root, m, [
        (120, 700, 12), (120, 1120, 11), (560, 690, 13), (560, 1150, 12),
        (700, 1180, 13), (1010, 700, 12), (1010, 1140, 13), (1160, 640, 11),
        (1420, 700, 12), (1450, 1160, 12), (1660, 1080, 11), (1660, 760, 12),
        (480, 620, 10), (900, 640, 11), (1320, 1180, 11),
    ], seed=23)
    # 南岸 / 北岸地块
    IK.bank(coll, root, 'SK_SouthBank', -2600, 60, ZT, -7000, 7000, m, edge_y=60)
    IK.bank(coll, root, 'SK_NorthBank', 1600, 6000, ZT, -7000, 7000, m, edge_y=1600)
    IK.bank_detail(coll, root, m, 1600, +1, ZT, -6000, 6000, prom=26, roadw=26)
    IK.bank_trees(coll, root, m, 1660, -5600, 5600, step=46)
    IK.bank_detail(coll, root, m, 60, -1, ZT, -6000, 6000, prom=26, roadw=26)
    IK.bank_trees(coll, root, m, 0, -5600, 5600, step=52)
    # 北岸远景城市
    K.backdrop(cx=200, cy=3600, span=9000, seed=17, height=180)
    # 岛内成片林地（避开六栋场地）
    IK.grove(coll, root, m, o, [
        (160, 500, 800, 1120), (650, 1010, 790, 1070), (1100, 1440, 800, 1060),
        (1480, 1690, 660, 890), (1480, 1690, 950, 1180), (1600, 1780, 840, 1020),
    ], count=190, seed=41)

    def place(fn, x, y, rot=0.0):
        c, r = fn()
        r.location = (x, y, ZT)
        r.rotation_euler = (0, 0, math.radians(rot))
        print('PLACED', r.name, x, y)
        return c

    place(lib_star.build, 330, 960)
    place(lib_set.sport, 830, 930)
    place(lib_set.museum, 1270, 930)
    place(lambda: lib_set.villa('A'), 1585, 1065)
    place(lambda: lib_set.villa('B'), 1585, 775)
    place(lib_set.apartment, 1700, 930)

    K.world_gradient(0.95, horizon=(0.66, 0.37, 0.19), mid=(0.20, 0.185, 0.215), zenith=(0.015, 0.03, 0.08))
    K.sun(energy=8.6, elev=21, az=-46, color=(1.0, 0.66, 0.40), angle=0.8)
    K.area('Key', (-1500, -1500, 1150), (800, 920, 20), 60000000, (1.0, 0.80, 0.60), (1700, 900), glossy=False)
    K.area('Fill', (2300, -900, 720), (800, 920, 20), 26000000, (0.45, 0.60, 0.95), (1400, 1000), glossy=False)
    K.area('Rim', (600, 2700, 900), (800, 920, 40), 32000000, (1.0, 0.55, 0.35), (1300, 800))

    K.camera((760, -1240, 690), (830, 820, 15), lens=38)
    K.settings(1920, 1080, samples=110, exposure=-0.16, look='AgX - High Contrast')
    out = os.path.join(ROOT, 'out', 'models', 'ersha_island.blend')
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('SAVED', out, len(bpy.data.objects))

main()
