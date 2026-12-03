import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_star, scene_kit as K

lib_star.build()
K.world_gradient(1.05, horizon=(0.62, 0.35, 0.19), mid=(0.22, 0.20, 0.23), zenith=(0.02, 0.035, 0.09))
K.sun(energy=5.6, elev=21, az=-42, color=(1.0, 0.70, 0.45), angle=1.2)
K.area('Key', (-180, -230, 120), (0, 0, 20), 2600000, (1.0, 0.80, 0.60), (90, 60))
K.area('Fill', (200, -120, 70), (0, 10, 22), 900000, (0.45, 0.60, 0.95), (110, 80))
K.area('Rim', (60, 210, 90), (0, 20, 30), 1400000, (1.0, 0.55, 0.35), (80, 60))
K.ground(6000, (0.050, 0.056, 0.046))
K.backdrop(cx=0, cy=2300, span=5200, seed=11, height=80)
K.camera((168, -232, 34), (-2, 6, 22), lens=80)
K.settings(1800, 1200, samples=128, exposure=-0.05)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'models', '01_星海音乐厅.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out, len(bpy.data.objects))
