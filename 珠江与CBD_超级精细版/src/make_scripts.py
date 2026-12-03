"""make_scripts.py — 生成每栋楼独立脚本 + 场景清单。每栋一个脚本、一个 blend。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, 'src', 'buildings')
os.makedirs(BUILD, exist_ok=True)

B = []

def add(**kw):
    B.append(kw)

# ---- secondary towers around the river / axis, rebuilt with the new detailed library
add(id='05a', name='珠江城大厦', short='PRT', kind='office', file='05a_珠江城大厦_310m.blend',
    height=309.6, floors=71, base_w=44, base_d=42, top_w=35, top_d=33, shape='chamfer',
    podium_w=60, podium_d=48, podium_h=14, crown='taper', fins=True, fin_spacing=5.5,
    turbine=True, turbines=True, lit_ratio=0.14, cols=8, seed=51,
    tint=(0.010, 0.040, 0.040), stone=(0.30, 0.35, 0.33), loc=(-350, 1500))
add(id='05b', name='利通广场', short='LTT', kind='office', file='05b_利通广场_303m.blend',
    height=302.7, floors=64, base_w=42, base_d=44, top_w=34, top_d=35, shape='chamfer',
    podium_w=58, podium_d=56, podium_h=12, crown='taper', fins=True, fin_spacing=4.5,
    lit_ratio=0.12, cols=7, seed=52,
    tint=(0.012, 0.026, 0.040), stone=(0.36, 0.36, 0.32), loc=(500, 1450))
add(id='05c', name='富力中心', short='RFC', kind='office', file='05c_富力中心_243m.blend',
    height=243.0, floors=54, base_w=46, base_d=40, top_w=34, top_d=30, shape='chamfer',
    podium_w=66, podium_d=52, podium_h=16, crown='flat', fins=True, fin_spacing=6.0,
    lit_ratio=0.13, cols=7, seed=53,
    tint=(0.014, 0.028, 0.042), stone=(0.38, 0.35, 0.30), loc=(-600, 1300))
add(id='05d', name='广州银行大厦', short='GZB', kind='office', file='05d_广州银行大厦_268m.blend',
    height=267.8, floors=57, base_w=38, base_d=40, top_w=30, top_d=31, shape='chamfer',
    podium_w=54, podium_d=52, podium_h=13, crown='stepped', fins=True, fin_spacing=5.0,
    lit_ratio=0.12, cols=7, seed=54,
    tint=(0.012, 0.030, 0.046), stone=(0.34, 0.33, 0.29), loc=(650, 1750))

# ---- main Zhujiang New Town / axis 26 buildings
add(id='06', name='广晟国际大厦', short='GSI', kind='office', file='06_广晟国际大厦_360m.blend',
    height=360, floors=60, base_w=46, base_d=44, top_w=36, top_d=34, shape='chamfer',
    podium_w=64, podium_d=58, podium_h=16, crown='spire', spire_h=48, fins=True, fin_spacing=4.2,
    lit_ratio=0.10, cols=7, seed=61, stone=(0.55, 0.49, 0.38), tint=(0.020, 0.035, 0.042),
    loc=(-650, 2360))
add(id='07', name='越秀金融大厦', short='YXF', kind='office', file='07_越秀金融大厦_309m.blend',
    height=309.4, floors=68, base_w=44, base_d=42, top_w=34, top_d=32, shape='notch',
    podium_w=60, podium_d=56, podium_h=14, crown='taper', fins=True, fin_spacing=4.6,
    lit_ratio=0.13, cols=8, seed=71, tint=(0.010, 0.025, 0.042), loc=(-300, 1900))
add(id='08', name='广发证券大厦', short='GFS', kind='office', file='08_广发证券大厦_308m.blend',
    height=308, floors=58, base_w=43, base_d=41, top_w=35, top_d=34, shape='chamfer',
    podium_w=62, podium_d=54, podium_h=14, crown='taper', fins=True, fin_spacing=5.0,
    lit_ratio=0.11, cols=7, seed=81, tint=(0.012, 0.030, 0.052), loc=(300, 2200))
add(id='09', name='富力盈凯广场', short='RFK', kind='office', file='09_富力盈凯广场_296m.blend',
    height=296.2, floors=66, base_w=42, base_d=40, top_w=34, top_d=32, shape='notch',
    podium_w=58, podium_d=52, podium_h=14, crown='stepped', twist=6, fins=True, fin_spacing=4.0,
    lit_ratio=0.14, cols=7, seed=91, tint=(0.014, 0.030, 0.042), loc=(-500, 1600))
add(id='10', name='粤海金融中心', short='YHF', kind='office', file='10_粤海金融中心_284m.blend',
    height=283.9, floors=59, base_w=40, base_d=40, top_w=32, top_d=32, shape='round',
    podium_w=56, podium_d=52, podium_h=13, crown='stepped', fins=True, fin_spacing=5.0,
    lit_ratio=0.12, cols=7, seed=101, tint=(0.012, 0.028, 0.048), loc=(450, 2000))
add(id='11', name='高德置地冬广场南塔', short='GTD', kind='office', file='11_高德置地冬广场_283m.blend',
    height=282.8, floors=47, base_w=44, base_d=36, top_w=39, top_d=31, shape='chamfer',
    podium_w=72, podium_d=52, podium_h=18, crown='stepped', fins=True, fin_spacing=6.0,
    lit_ratio=0.13, cols=7, seed=111, tint=(0.020, 0.034, 0.045), loc=(-200, 2600))
add(id='12', name='天盈广场东塔', short='TYE', kind='office', file='12_天盈广场东塔_270m.blend',
    height=270, floors=60, base_w=36, base_d=34, top_w=30, top_d=28, shape='chamfer',
    podium_w=50, podium_d=45, podium_h=12, crown='taper', fins=True, fin_spacing=4.2,
    lit_ratio=0.12, cols=6, seed=121, tint=(0.014, 0.030, 0.046), loc=(800, 2100))
add(id='13', name='凯华国际中心', short='KHI', kind='office', file='13_凯华国际中心_253m.blend',
    height=252.6, floors=53, base_w=40, base_d=38, top_w=31, top_d=29, shape='chamfer',
    podium_w=58, podium_d=52, podium_h=14, crown='stepped', fins=True, fin_spacing=4.8,
    lit_ratio=0.11, cols=7, seed=131, tint=(0.010, 0.026, 0.044), loc=(-800, 2700))
add(id='14', name='合景国际金融广场', short='KWG', kind='office', file='14_合景国际金融广场_200m.blend',
    height=200, floors=39, base_w=36, base_d=34, top_w=29, top_d=27, shape='chamfer',
    podium_w=52, podium_d=48, podium_h=12, crown='flat', fins=True, fin_spacing=4.5,
    lit_ratio=0.13, cols=6, seed=141, tint=(0.014, 0.028, 0.040), loc=(-250, 2050))
add(id='15', name='侨鑫国际金融中心', short='CKI', kind='office', file='15_侨鑫国际金融中心_200m.blend',
    height=200, floors=45, base_w=38, base_d=36, top_w=33, top_d=31, shape='round',
    podium_w=54, podium_d=50, podium_h=12, crown='taper', fins=True, fin_spacing=3.8,
    lit_ratio=0.12, cols=8, seed=151, tint=(0.012, 0.026, 0.040), loc=(250, 2400))
add(id='16', name='富力丽思卡尔顿酒店', short='RIT', kind='residential', file='16_富力丽思卡尔顿_180m.blend',
    height=180, floors=40, base_w=36, base_d=26, podium_h=10, seed=161,
    tint=(0.028, 0.042, 0.050), stone=(0.48, 0.41, 0.32), loc=(-700, 2100))
add(id='17', name='广州海航威斯汀酒店', short='WST', kind='residential', file='17_海航威斯汀_175m.blend',
    height=174.9, floors=40, base_w=34, base_d=26, podium_h=9, seed=171,
    tint=(0.020, 0.040, 0.050), stone=(0.52, 0.48, 0.40), loc=(400, 2800))
add(id='18', name='广州W酒店', short='WHT', kind='office', file='18_广州W酒店_170m.blend',
    height=169.5, floors=38, base_w=36, base_d=34, top_w=30, top_d=28, shape='ellipse',
    podium_w=54, podium_d=48, podium_h=10, crown='taper', twist=8, fins=True, fin_spacing=3.5,
    lit_ratio=0.16, cols=8, seed=181, tint=(0.018, 0.038, 0.046), loc=(650, 2500))
add(id='19', name='合景科盛广场', short='KSC', kind='office', file='19_合景科盛广场_168m.blend',
    height=168, floors=38, base_w=36, base_d=32, top_w=30, top_d=27, shape='chamfer',
    podium_w=52, podium_d=46, podium_h=11, crown='flat', fins=True, fin_spacing=4.5,
    lit_ratio=0.12, cols=6, seed=191, tint=(0.012, 0.028, 0.044), loc=(-550, 2800))
add(id='20', name='保利国际广场', short='PLI', kind='office', file='20_保利国际广场_160m.blend',
    height=160, floors=32, base_w=38, base_d=34, top_w=32, top_d=29, shape='chamfer',
    podium_w=55, podium_d=48, podium_h=11, crown='flat', fins=True, fin_spacing=4.2,
    lit_ratio=0.12, cols=7, seed=201, tint=(0.012, 0.030, 0.042), loc=(900, 3000))
add(id='21', name='大都会广场', short='MET', kind='office', file='21_大都会广场_182m.blend',
    height=182, floors=45, base_w=42, base_d=34, top_w=34, top_d=28, shape='chamfer',
    podium_w=60, podium_d=50, podium_h=14, crown='taper', fins=True, fin_spacing=5.0,
    lit_ratio=0.14, cols=7, seed=211, tint=(0.016, 0.030, 0.040), loc=(-800, 3000))
add(id='22', name='中石化大厦', short='SIN', kind='office', file='22_中石化大厦_180m.blend',
    height=180, floors=40, base_w=40, base_d=36, top_w=32, top_d=29, shape='chamfer',
    podium_w=58, podium_d=50, podium_h=12, crown='taper', fins=True, fin_spacing=4.6,
    lit_ratio=0.11, cols=7, seed=221, tint=(0.010, 0.026, 0.042), loc=(-950, 2200))
add(id='23', name='广州图书馆', short='LIB', kind='library', file='23_广州图书馆_100m.blend',
    height=100, floors=10, loc=(300, 1850))
add(id='24', name='广东省博物馆', short='MUS', kind='museum', file='24_广东省博物馆_48m.blend',
    height=48, floors=5, loc=(500, 2000))
add(id='25', name='广州大剧院', short='OPR', kind='opera', file='25_广州大剧院_40m.blend',
    height=40, floors=5, loc=(-350, 1950))
add(id='26', name='广州市第二少年宫', short='YTH', kind='youth', file='26_广州市第二少年宫_46m.blend',
    height=46, floors=6, loc=(-500, 2250))
add(id='27', name='天河体育中心', short='STA', kind='stadium', file='27_天河体育中心_60m.blend',
    height=60, rx=110, ry=80, loc=(0, 3500))
add(id='28', name='海心沙看台', short='HXS', kind='stadium', file='28_海心沙看台_40m.blend',
    height=40, rx=80, ry=50, loc=(0, 500))
add(id='29', name='天汇广场西塔', short='TKW', kind='residential', file='29_天汇广场西塔_180m.blend',
    height=180, floors=45, base_w=36, base_d=27, podium_h=10, seed=291,
    tint=(0.022, 0.038, 0.050), stone=(0.46, 0.42, 0.35), loc=(850, 1700))
add(id='30', name='高德置地春广场', short='GTS', kind='office', file='30_高德置地春广场_160m.blend',
    height=160, floors=30, base_w=40, base_d=35, top_w=34, top_d=30, shape='chamfer',
    podium_w=62, podium_d=52, podium_h=16, crown='stepped', fins=True, fin_spacing=5.0,
    lit_ratio=0.13, cols=7, seed=301, tint=(0.016, 0.032, 0.044), loc=(-350, 2400))
add(id='31', name='珠江投资大厦', short='ZJI', kind='office', file='31_珠江投资大厦_150m.blend',
    height=150, floors=35, base_w=36, base_d=32, top_w=30, top_d=27, shape='chamfer',
    podium_w=50, podium_d=44, podium_h=10, crown='taper', fins=True, fin_spacing=4.2,
    lit_ratio=0.12, cols=6, seed=311, tint=(0.012, 0.030, 0.046), loc=(-900, 1500))

BUILD_CALL = {
    'office': 'build_office',
    'residential': 'build_residential',
    'library': 'build_library',
    'museum': 'build_museum',
    'opera': 'build_opera',
    'youth': 'build_youth',
    'stadium': 'build_stadium',
}

for cfg in B:
    kind = cfg['kind']
    fn = BUILD_CALL[kind]
    c = dict(cfg)
    c.pop('kind', None)
    c['file'] = cfg['file']
    # per-building scene; no shared scene building
    body = (
        "#!/usr/bin/env python3\n"
        "# 本文件只建这一栋楼，保存为独立 .blend，不与其他建筑共用场景。\n"
        "import sys, os\n"
        "sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\n"
        f"from city_lib import {fn}\n\n"
        f"CFG = {json.dumps(c, ensure_ascii=False, indent=2)}\n\n"
        f"{fn}(CFG)\n"
    )
    fn_name = cfg['id'] + '_' + cfg['short'].lower() + '.py'
    with open(os.path.join(BUILD, fn_name), 'w') as f:
        f.write(body)

# scene manifest
manifest = []
for cfg in B:
    manifest.append(dict(id=cfg['id'], name=cfg['name'], file=cfg['file'],
                         height=cfg['height'], loc=cfg['loc'], kind=cfg['kind']))
for core in [
    dict(id='00', name='广州塔', file='00_广州塔_600m.blend', height=600, loc=(0, 0), kind='existing'),
    dict(id='01', name='西塔 IFC', file='01_西塔_IFC_440m.blend', height=440.75, loc=(-92.4, 1255.5), kind='existing'),
    dict(id='02', name='东塔 CTF', file='02_东塔_CTF_530m.blend', height=530, loc=(167, 1248.2), kind='existing'),
    dict(id='03', name='中信广场', file='03_中信广场_390m.blend', height=390.2, loc=(29.3, 3943), kind='existing'),
]:
    manifest.append(core)
manifest = sorted(manifest, key=lambda x: x['id'])
with open(os.path.join(ROOT, 'src', 'manifest.json'), 'w') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

print('scripts', len(B), 'manifest', len(manifest))
