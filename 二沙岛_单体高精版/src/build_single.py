import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_kit as K, lib_set, lib_star

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = sys.argv[sys.argv.index('--') + 1]

CFG = {
 'museum': dict(fn=lib_set.museum, cam=((146, -188, 20), (0, 4, 16), 70), size=(260, 200), city=(0, 1400, 80)),
 'sport':  dict(fn=lib_set.sport,  cam=((96, -136, 32), (-82, 2, 8), 46), size=(300, 220), city=(0, 1500, 70)),
 'villa_a':dict(fn=lambda: lib_set.villa('A'), cam=((46, -70, 15), (0, 6, 6.0), 30), size=(120, 100), city=(0, 700, 60)),
 'villa_b':dict(fn=lambda: lib_set.villa('B'), cam=((44, -68, 15), (0, 4, 6.0), 30), size=(120, 100), city=(0, 700, 60)),
 'apartment':dict(fn=lib_set.apartment, cam=((92, -118, 30), (0, 2, 21), 48), size=(140, 110), city=(0, 900, 70)),
 'star':  dict(fn=lib_star.build, cam=((206, -304, 36), (8, 4, 21), 74), size=(260, 190), city=(0, 1800, 85)),
}
c = CFG[name]
c['fn']()
K.world_gradient(0.95, horizon=(0.66, 0.37, 0.19), mid=(0.20, 0.185, 0.215), zenith=(0.015, 0.03, 0.08), zmax=1.0, mid_pos=0.16)
K.sun(energy=7.4, elev=23, az=-42, color=(1.0, 0.70, 0.45), angle=0.9)
K.area('Key', (-200, -240, 160), (0, 0, 18), 900000, (1.0, 0.80, 0.60), (110, 70))
K.area('Fill', (230, -140, 90), (0, 10, 20), 450000, (0.45, 0.60, 0.95), (120, 90))
K.area('Rim', (80, 240, 110), (0, 20, 28), 1200000, (1.0, 0.55, 0.35), (90, 70))
K.ground(9000, (0.042, 0.058, 0.036))
cx, cy, ch = c['city']
K.backdrop(cx=cx, cy=cy * 2.2, span=7000, seed=13, height=ch * 0.85)
loc, tgt, lens = c['cam']
K.camera(loc, tgt, lens=lens)
K.settings(1600, 1067, samples=136, exposure=-0.28)
out = os.path.join(ROOT, 'out', 'models', name + '.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out, len(bpy.data.objects))
