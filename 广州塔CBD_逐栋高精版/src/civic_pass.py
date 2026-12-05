"""文化建筑（图书馆/博物馆/体育场）专属细部增强。"""
import bpy, math
from detail_lib import Builder, material

def _add(b, coll):
    if b is not None: b.build(coll)

def _new(name, mat):
    c = bpy.data.collections.get(name + '_DET')
    if c is None:
        c = bpy.data.collections.new(name + '_DET')
        bpy.context.scene.collection.children.link(c)
    return c

def library():
    m1 = material('CIV_Metal', (0.72,0.72,0.69), 0.7, 0.35)
    m2 = material('CIV_Glass', (0.10,0.14,0.16), 0.3, 0.15, transmission=0.15)
    m3 = material('CIV_Band', (0.86,0.86,0.83), 0.2, 0.45)
    coll = _new('LIB', m1)
    # 北馆竖向遮阳鳍片（长边）
    f = Builder('LIB_Fins', m1)
    for x in range(-42, 43, 7):
        for sy in (-1, 1):
            f.beam((x, sy*27.6, 0.8), (x, sy*22.4, 44.4), w=0.34, h=0.34)
    for y in range(-15, 16, 7):
        for sx in (-1, 1):
            f.beam((sx*57.0, y, 0.8), (sx*52.4, y, 44.4), w=0.34, h=0.34)
    # 屋顶天窗
    for k in range(5):
        f.box(-24 + k * 12, 0, 46.2, 7.0, 16.0, 1.1)
    f.build(coll)
    # 入口雨棚 + 支柱
    cp = Builder('LIB_Canopy', m3)
    cp.box(0, -34.0, 7.0, 40.0, 12.0, 0.55)
    cp.box(0, -34.0, 7.55, 40.0, 12.0, 0.12)
    for x in (-16, -6, 6, 16):
        cp.cylinder(x, -39.0, 0.2, 0.5, 6.8, seg=10)
    cp.build(coll)
    # 南馆同款（偏移 78）
    f2 = Builder('LIB_S_Fins', m1)
    for x in range(-38, 39, 7):
        for y in (-20.0, 20.0):
            f2.box(78 + x, y, 0.6, 0.34, 0.5, 28.0)
    f2.build(coll)

def museum():
    m1 = material('CIV_Metal', (0.72,0.72,0.69), 0.7, 0.35)
    m2 = material('CIV_Red', (0.44,0.14,0.075), 0.1, 0.5)
    m3 = material('CIV_White', (0.82,0.80,0.75), 0.0, 0.55)
    coll = _new('MUS', m1)
    # 顶部檐口（八边形环）
    p0 = [(43,29),(35,37),(-35,37),(-43,29),(-43,-29),(-35,-37),(35,-37),(43,-29)]
    oct0 = [(x*1.02+9.0, y*1.02) for x, y in p0]
    def sc(p, k=1.04, dx=0.0):
        return [(x*k+dx, y*k) for x,y in p]
    co = Builder('MUS_Cornice', m2)
    co.profile_band(oct0, 43.0, thick=0.9, height=1.4)
    co.profile_band(sc(oct0), 43.6, thick=0.5, height=0.8)
    co.build(coll)
    # 屋顶采光盒 + 女儿墙栏杆
    r = Builder('MUS_RoofDet', m3)
    r.box(0, 4, 44.4, 26, 14, 2.2)
    r.box(0, 4, 46.6, 27, 15, 0.35)
    for i in range(14):
        x = -32 + i * 5.6
        r.box(x, -36.6, 44.0, 0.25, 0.25, 1.0)
    r.build(coll)

def stadium():
    m1 = material('CIV_Metal', (0.70,0.72,0.71), 0.65, 0.35)
    m2 = material('CIV_LED', (0.9,0.9,0.85), 0.0, 0.4, emission=(0.95,0.75,0.35), strength=1.6)
    coll = _new('ST', m1)
    seg = 72
    led = Builder('ST_LED', m2)
    for i in range(seg):
        a0 = 2*math.pi*i/seg; a1 = 2*math.pi*(i+1)/seg
        x0,y0 = 129*math.cos(a0), 109*math.sin(a0)
        x1,y1 = 129*math.cos(a1), 109*math.sin(a1)
        led.quad((x0,y0,21.2),(x1,y1,21.2),(x1,y1,22.0),(x0,y0,22.0))
    led.build(coll)
    # 四角灯塔
    fl = Builder('ST_Flood', m1)
    for sx in (-1,1):
        for sy in (-1,1):
            fl.cylinder(sx*152, sy*130, 0.0, 1.3, 46.0, seg=10, taper=0.55)
            fl.box(sx*152, sy*130, 45.4, 6.0, 3.2, 2.2)
    # 罩棚外缘压顶
    fl.build(coll)

def add(key):
    if key == 'library': library()
    elif key == 'museum': museum()
    elif key == 'stadium': stadium()
