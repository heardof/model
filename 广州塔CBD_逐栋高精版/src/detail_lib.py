"""Shared ultra-detail building primitives for the Pearl River / CBD models.

All dimensions are metres, Z up, each standalone model is built at the origin
so it can later be placed at its surveyed world coordinate.
"""
import bpy
import math
import random
from mathutils import Vector


# ----------------------------------------------------------------------------- scene
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    return sc


def new_collection(name):
    sc = bpy.context.scene
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c


def add_root(name, coll, loc=(0.0, 0.0, 0.0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 8
    e.location = loc
    coll.objects.link(e)
    return e


# ----------------------------------------------------------------------------- materials
def material(name, base=(0.5, 0.5, 0.5), metallic=0.0, rough=0.6,
             emission=None, strength=0.0, alpha=1.0, ior=1.45, transmission=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value = (*base, 1.0)
    n.inputs['Metallic'].default_value = metallic
    n.inputs['Roughness'].default_value = rough
    n.inputs['IOR'].default_value = ior
    n.inputs['Alpha'].default_value = alpha
    if transmission:
        n.inputs['Transmission Weight'].default_value = transmission
    if emission:
        n.inputs['Emission Color'].default_value = (*emission, 1.0)
        n.inputs['Emission Strength'].default_value = strength
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    return m


def mat_glass(name='Curtain_Glass', base=(0.012, 0.030, 0.045), rough=0.06, metallic=0.82, tint=None):
    return material(name, base, metallic=metallic, rough=rough, ior=1.52,
                    emission=tint or (0.006, 0.012, 0.020), strength=0.15)


def mat_metal(name='Brushed_Alu', base=(0.62, 0.66, 0.68), rough=0.28, metallic=0.78):
    return material(name, base, metallic=metallic, rough=rough)


def mat_concrete(name='Precast_Concrete', base=(0.38, 0.37, 0.34), rough=0.72, metallic=0.0):
    return material(name, base, metallic=metallic, rough=rough)


def mat_stone(name='Granite', base=(0.30, 0.28, 0.24), rough=0.55, metallic=0.05):
    return material(name, base, metallic=metallic, rough=rough)


def mat_lit(name='Warm_Window', color=(1.0, 0.55, 0.22), strength=3.0):
    return material(name, (0.05, 0.04, 0.02), metallic=0.0, rough=0.35,
                    emission=color, strength=strength)


def mat_cool_lit(name='Cool_Window', color=(0.35, 0.55, 0.85), strength=2.2):
    return material(name, (0.02, 0.03, 0.05), metallic=0.0, rough=0.35,
                    emission=color, strength=strength)


def mat_red(name='Aviation_Red', strength=8.0):
    return material(name, (0.35, 0.02, 0.01), metallic=0.0, rough=0.3,
                    emission=(1.0, 0.02, 0.005), strength=strength)


# ----------------------------------------------------------------------------- profiles
def chamfer_rect(w, d, ch):
    """CCW chamfered rectangle profile."""
    a, b = w / 2.0, d / 2.0
    ch = min(ch, a * 0.95, b * 0.95)
    return [(-a + ch, -b), (a - ch, -b), (a, -b + ch), (a, b - ch),
            (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch)]


def notch_rect(w, d, notch):
    """Square with cut corner notches, used for CTF."""
    a, b = w / 2.0, d / 2.0
    return [(-a + notch, -b), (a - notch, -b), (a, -b + notch), (a, b - notch),
            (a - notch, b), (-a + notch, b), (-a, b - notch), (-a, -b + notch)]


def rounded_rect(w, d, r, seg=6):
    a, b = w / 2.0, d / 2.0
    pts = []
    # four quarter arcs, CCW
    for cx, cy, a0 in [(a - r, -b + r, -90), (a - r, b - r, 0), (-a + r, b - r, 90), (-a + r, -b + r, 180)]:
        for i in range(seg + 1):
            ang = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def scale_prof(p, sx, sy=None):
    sy = sx if sy is None else sy
    return [(x * sx, y * sy) for x, y in p]


def offset_prof(p, t):
    # approximate outward offset by radial scale; sufficient for bands
    cx = sum(x for x, y in p) / len(p)
    cy = sum(y for x, y in p) / len(p)
    out = []
    for x, y in p:
        d = math.hypot(x - cx, y - cy)
        if d < 1e-6:
            out.append((x, y)); continue
        out.append((x + (x - cx) / d * t, y + (y - cy) / d * t))
    return out


# ----------------------------------------------------------------------------- mesh builder
class Builder:
    """Accumulates primitives into one mesh object; avoids thousands of objects."""
    def __init__(self, name, mat):
        self.name = name
        self.mat = mat
        self.verts = []
        self.faces = []
        self._v = {}
        self._uv = 0

    def v(self, p):
        key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        if key in self._v:
            return self._v[key]
        i = len(self.verts)
        self.verts.append(key)
        self._v[key] = i
        return i

    def quad(self, p0, p1, p2, p3, flip=False):
        a, b, c, d = self.v(p0), self.v(p1), self.v(p2), self.v(p3)
        if a == b or b == c or c == d or d == a:
            return
        self.faces.append((d, c, b, a) if flip else (a, b, c, d))

    def tri(self, p0, p1, p2):
        self.faces.append((self.v(p0), self.v(p1), self.v(p2)))

    def box(self, cx, cy, z0, sx, sy, h, rot=0.0):
        c, s = math.cos(rot), math.sin(rot)
        a, b = sx / 2.0, sy / 2.0
        def P(x, y, z):
            return (cx + x * c - y * s, cy + x * s + y * c, z)
        p = [P(-a, -b, z0), P(a, -b, z0), P(a, b, z0), P(-a, b, z0),
             P(-a, -b, z0 + h), P(a, -b, z0 + h), P(a, b, z0 + h), P(-a, b, z0 + h)]
        self.quad(p[0], p[1], p[2], p[3], flip=True)  # bottom
        self.quad(p[4], p[5], p[6], p[7])
        for i in range(4):
            j = (i + 1) % 4
            self.quad(p[i], p[j], p[j + 4], p[i + 4])

    def beam(self, p1, p2, w=0.3, h=0.3):
        p1, p2 = Vector(p1), Vector(p2)
        d = p2 - p1
        L = d.length
        if L < 1e-6:
            return
        d.normalize()
        ref = Vector((0, 0, 1))
        if abs(d.dot(ref)) > 0.95:
            ref = Vector((1, 0, 0))
        side = d.cross(ref)
        if side.length < 1e-6:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(d)
        up.normalize()
        a, b = w / 2, h / 2
        p = [p1 + side * a + up * b, p1 - side * a + up * b,
             p1 - side * a - up * b, p1 + side * a - up * b,
             p2 + side * a + up * b, p2 - side * a + up * b,
             p2 - side * a - up * b, p2 + side * a - up * b]
        self.quad(p[0], p[1], p[2], p[3], flip=True)
        self.quad(p[4], p[5], p[6], p[7])
        for i in range(4):
            j = (i + 1) % 4
            self.quad(p[i], p[j], p[j + 4], p[i + 4])

    def tapered(self, prof0, prof1, z0, z1, cap=True):
        n = len(prof0)
        b = [self.v((x, y, z0)) for x, y in prof0]
        t = [self.v((x, y, z1)) for x, y in prof1]
        for i in range(n):
            j = (i + 1) % n
            self.faces.append((b[i], b[j], t[j], t[i]))
        if cap:
            self.faces.append(tuple(reversed(b)))
            self.faces.append(tuple(t))

    def profile_band(self, prof, z, thick=0.35, height=0.22):
        # one ring of angled boxes along profile edges
        n = len(prof)
        for i in range(n):
            p1 = (prof[i][0], prof[i][1], z + height / 2)
            p2 = (prof[(i + 1) % n][0], prof[(i + 1) % n][1], z + height / 2)
            self.beam(p1, p2, w=thick, h=height)

    def floor_bands(self, profile_fn, floors, z0=0.0, floor_h=1.0, thick=0.38):
        for k in range(floors + 1):
            z = z0 + k * floor_h
            prof = profile_fn(z)
            self.profile_band(prof, z, thick=thick, height=0.2)

    def verticals(self, profile_fn, z0, z1, count, size=0.24, offset=0.05):
        # vertical mullions at evenly spaced points along each profile edge
        n = len(profile_fn(z0))
        for i in range(n):
            p1 = profile_fn(z0)[i]
            p2 = profile_fn(z0)[(i + 1) % n]
            for c in range(count):
                t = (c + 1) / (count + 1)
                x = p1[0] + (p2[0] - p1[0]) * t
                y = p1[1] + (p2[1] - p1[1]) * t
                self.box(x, y, z0, size, size, z1 - z0)

    def lit_panels(self, profile_fn, z0, floors, floor_h, cols, ratio=0.10,
                   seed=0, warm=True, inset=0.06, lit_floors=None):
        rnd = random.Random(seed)
        n = len(profile_fn(z0))
        for f in range(floors):
            za = z0 + f * floor_h + 0.35
            zb = z0 + (f + 1) * floor_h - 0.30
            if lit_floors and f % lit_floors != 0:
                continue
            for i in range(n):
                b0 = profile_fn(za)[i]; b1 = profile_fn(za)[(i + 1) % n]
                t0 = profile_fn(zb)[i]; t1 = profile_fn(zb)[(i + 1) % n]
                # outward normal for CCW profile
                dx, dy = b1[0] - b0[0], b1[1] - b0[1]
                L = math.hypot(dx, dy)
                if L < 1e-6:
                    continue
                nx, ny = dy / L, -dx / L
                for c in range(cols):
                    if rnd.random() > ratio:
                        continue
                    u0, u1 = c / cols, (c + 1) / cols
                    ins = inset
                    # bilinear corners, inset horizontally
                    def P(u, t, zb_):
                        x = (b0[0] + (b1[0] - b0[0]) * u) * (1 - t) + (t0[0] + (t1[0] - t0[0]) * u) * t
                        y = (b0[1] + (b1[1] - b0[1]) * u) * (1 - t) + (t0[1] + (t1[1] - t0[1]) * u) * t
                        return (x + nx * ins, y + ny * ins, zb_)
                    uu0 = u0 + (u1 - u0) * 0.12
                    uu1 = u1 - (u1 - u0) * 0.12
                    self.quad(P(uu0, 0, za + (zb - za) * 0.12),
                              P(uu1, 0, za + (zb - za) * 0.12),
                              P(uu1, 1, zb - (zb - za) * 0.12),
                              P(uu0, 1, zb - (zb - za) * 0.12))

    def facade_panels_all(self, profile_fn, z0, floors, floor_h, cols, inset=0.03):
        # continuous glass panels as slightly inset quads (optional)
        n = len(profile_fn(z0))
        for f in range(floors):
            za = z0 + f * floor_h + 0.3
            zb = z0 + (f + 1) * floor_h - 0.25
            for i in range(n):
                b0 = profile_fn(za)[i]; b1 = profile_fn(za)[(i + 1) % n]
                t0 = profile_fn(zb)[i]; t1 = profile_fn(zb)[(i + 1) % n]
                dx, dy = b1[0] - b0[0], b1[1] - b0[1]
                L = math.hypot(dx, dy) or 1
                nx, ny = dy / L, -dx / L
                for c in range(cols):
                    u0, u1 = c / cols, (c + 1) / cols
                    def P(u, t, zb_):
                        x = (b0[0] + (b1[0] - b0[0]) * u) * (1 - t) + (t0[0] + (t1[0] - t0[0]) * u) * t
                        y = (b0[1] + (b1[1] - b0[1]) * u) * (1 - t) + (t0[1] + (t1[1] - t0[1]) * u) * t
                        return (x + nx * inset, y + ny * inset, zb_)
                    self.quad(P(u0, 0, za), P(u1, 0, za), P(u1, 1, zb), P(u0, 1, zb))

    def cylinder(self, cx, cy, z0, r, h, seg=16, taper=1.0, cap=True):
        b = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z0) for i in range(seg)]
        t = [(cx + r * taper * math.cos(2 * math.pi * i / seg), cy + r * taper * math.sin(2 * math.pi * i / seg), z0 + h) for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg
            self.quad(b[i], b[j], t[j], t[i])
        if cap:
            self.faces.append(tuple(reversed([self.v(p) for p in b])))
            self.faces.append(tuple(self.v(p) for p in t))

    def build(self, collection, root=None, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        o = bpy.data.objects.new(self.name, me)
        collection.objects.link(o)
        me.materials.append(self.mat)
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        if root is not None:
            o.parent = root
        return o


# ----------------------------------------------------------------------------- object helpers
def add_object(name, collection, root=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_type = 'PLAIN_AXES'
    o.empty_display_size = 4
    collection.objects.link(o)
    if root:
        o.parent = root
    return o


def add_box_obj(name, coll, cx, cy, z0, sx, sy, h, mat, rot=0.0, root=None):
    b = Builder(name, mat)
    b.box(cx, cy, z0, sx, sy, h, rot=rot)
    return b.build(coll, root=root)


def add_cyl_obj(name, coll, cx, cy, z0, r, h, mat, seg=32, taper=1.0, root=None):
    b = Builder(name, mat)
    b.cylinder(cx, cy, z0, r, h, seg=seg, taper=taper)
    return b.build(coll, root=root)


# ----------------------------------------------------------------------------- save
def save_as(path):
    bpy.ops.wm.save_as_mainfile(filepath=path)


# ----------------------------------------------------------------------------- façade fins
def add_fin_facade(b, profile_fn, z0, z1, fin_w=0.22, fin_d=0.55, spacing=3.0):
    """Vertical projecting fins along all perimeter edges."""
    p0 = profile_fn(z0)
    n = len(p0)
    for i in range(n):
        a = p0[i]; c = p0[(i + 1) % n]
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        ux, uy = dx / L, dy / L
        nx, ny = uy, -ux
        count = max(1, int(L / spacing))
        for k in range(count + 1):
            t = k / count
            x, y = a[0] + dx * t, a[1] + dy * t
            # angled box approximated by a beam on vertical axis with small footprint
            b.box(x + nx * fin_d * 0.25, y + ny * fin_d * 0.25, z0,
                  fin_w, fin_d, z1 - z0)
