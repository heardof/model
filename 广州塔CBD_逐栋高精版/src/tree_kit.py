import math

def _sphere(b, cx, cy, cz, rx, ry, rz, seg=12, rings=8):
    # rings from top pole to bottom pole, with caps
    top = (cx, cy, cz + rz)
    bot = (cx, cy, cz - rz)
    rows = []
    for i in range(1, rings):
        t = math.pi * i / rings
        rows.append([(cx + rx * math.sin(t) * math.cos(2 * math.pi * j / seg),
                      cy + ry * math.sin(t) * math.sin(2 * math.pi * j / seg),
                      cz + rz * math.cos(t)) for j in range(seg)])
    first = rows[0]; last = rows[-1]
    for j in range(seg):
        k = (j + 1) % seg
        b.tri(top, first[j], first[k])
        b.tri(bot, last[k], last[j])
    for i in range(len(rows) - 1):
        a, c = rows[i], rows[i + 1]
        for j in range(seg):
            k = (j + 1) % seg
            b.quad(a[j], c[j], c[k], a[k])

def tree(tb, lb, x, y, h, rnd, leaf_rgb=None, z0=0.0):
    tb.cylinder(x, y, z0, 0.24, h * 0.58, seg=10, taper=0.72)
    # three-branch fork
    for a in (0.6, 2.7, 4.6):
        tb.beam((x, y, z0 + h * 0.45), (x + math.cos(a) * h * 0.13, y + math.sin(a) * h * 0.13, z0 + h * 0.66), w=0.16, h=0.16)
    blobs = [(0, 0, 0.72, 0.30, 0.29, 0.24), (0.17, 0.10, 0.64, 0.20, 0.18, 0.15),
             (-0.15, -0.09, 0.66, 0.19, 0.20, 0.14), (0.04, -0.18, 0.60, 0.16, 0.15, 0.12)]
    for dx, dy, dz, rx, ry, rz in blobs:
        _sphere(lb, x + dx * h + rnd.uniform(-0.2, 0.2), y + dy * h + rnd.uniform(-0.2, 0.2),
                z0 + dz * h, rx * h, ry * h, rz * h, seg=10, rings=7)
