"""Small hardware shared by generator.py and aircon.py: many tiny pieces joined into
one mesh, louvres, fans, wire guards, screws, plates and signs.

Anything described as "facing out" is modelled facing -Y, or +Z for round things.
Turn it with FRONT or RIGHT for the front and right side of an object.
"""
import math

import bpy
from mathutils import Vector

FRONT, RIGHT = (90, 0, 0), (0, 90, 0)  # turns +Z to -Y, and +Z to +X


class Bits:
    """Collects many small shapes and makes one mesh of them."""

    def __init__(self):
        self.v, self.f = [], []

    def put(self, verts, faces):
        n = len(self.v)
        self.v += [tuple(p) for p in verts]
        self.f += [tuple(i + n for i in f) for f in faces]

    def box(self, lo, hi):
        (a, b, c), (d, e, f) = lo, hi
        v = [(x, y, z) for z in (c, f) for x, y in ((a, b), (d, b), (d, e), (a, e))]
        self.put(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def rod(self, a, b, r, sides=8):
        a, b = Vector(a), Vector(b)
        w = (b - a).normalized()
        u = w.orthogonal().normalized()
        t = w.cross(u)
        ring = [(u * math.cos(2 * math.pi * i / sides) + t * math.sin(2 * math.pi * i / sides)) * r for i in range(sides)]
        faces = [(i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)]
        faces += [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
        self.put([a + p for p in ring] + [b + p for p in ring], faces)

    def ring(self, radius, wire, z=0.0, sides=72, round_=6):
        v, f = [], []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            for k in range(round_):
                b = 2 * math.pi * k / round_
                r = radius + wire * math.cos(b)
                v.append((r * math.cos(a), r * math.sin(a), z + wire * math.sin(b)))
                f.append((i * round_ + k, (i + 1) % sides * round_ + k, (i + 1) % sides * round_ + (k + 1) % round_, i * round_ + (k + 1) % round_))
        self.put(v, f)

    def louvre(self, x, z, w, h, out):
        """A louvre pressed out of the sheet at y = 0, open at the bottom."""
        s = min(0.018, w * 0.12)
        prof = [(0.0, h), (-out * 0.55, h * 0.72), (-out, h * 0.3), (-out, 0.0)]
        v = [(x - w / 2 + s * k / 3, y, z + q) for k, (y, q) in enumerate(prof)]
        v += [(x + w / 2 - s * k / 3, y, z + q) for k, (y, q) in enumerate(prof)]
        v += [(x - w / 2, 0, z), (x + w / 2, 0, z)]
        self.put(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (0, 8, 3, 2, 1), (4, 5, 6, 7, 9)])

    def make(self, kit, name, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
        return kit.add(kit.mesh(name, self.v, self.f), name, m, parent, loc, rot, bevel, 2)


def rrect(w, h, r, cx=0.0, cz=0.0, n=6):
    """Outline of a rectangle with round corners, for kit.prism."""
    out = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cz + sz * (h / 2 - r) + r * math.sin(a)))
    return out


def circle(r, cx=0.0, cz=0.0, n=72):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def fan(kit, parent, radius, hub, blades, pitch, m, loc, rot, sweep=0.5, cover=0.92, hub_m=None, turn=0.0):
    """Twisted, swept blades on a hub, facing +Z."""
    g = kit.group("fan", loc, rot, parent)
    v, f = [], []
    NR, NC = 14, 9
    for b in range(blades):
        base = 2 * math.pi * b / blades + math.radians(turn)
        n0 = len(v)
        for i in range(NR + 1):
            t = i / NR
            r = hub * 0.9 + (radius - hub * 0.9) * t
            wide = 2 * math.pi / blades * cover * (0.62 + 0.38 * math.sin(math.pi * min(1, t * 0.9 + 0.1)))
            wide *= 1 - 0.55 * max(0.0, (t - 0.82) / 0.18) ** 2.2  # round off the tip
            lean = math.radians(pitch) * (1.25 - 0.6 * t)
            for j in range(NC + 1):
                s = j / NC - 0.5
                a = base + sweep * t * t + s * wide
                z = s * wide * r * math.tan(lean) + 0.05 * radius * (0.25 - s * s)
                v.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(NR):
            for j in range(NC):
                k = n0 + i * (NC + 1) + j
                f.append((k, k + 1, k + NC + 2, k + NC + 1))
    o = kit.add(kit.mesh("blades", v, f), "blades", m, g)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness, s.offset = 0.0035, 0
    d = hub * 0.55
    kit.lathe([(0, d), (hub * 0.55, d), (hub * 0.86, d * 0.8), (hub, d * 0.35), (hub, -d), (hub * 0.8, -d), (0, -d)], parent=g, m=hub_m or m)
    kit.cylinder(hub * 0.2, 0.012, (0, 0, d + 0.005), "steel", g, sides=6, bevel=0.001)
    return g


def guard(kit, parent, radius, m, loc, rot, rings=11, spokes=4, wire=0.0022, dome=0.03, eye=0.2):
    """A round wire guard, slightly domed, facing +Z."""
    b = Bits()

    def lift(r):
        return dome * (1 - (r / radius) ** 4)

    r0 = radius * eye
    for i in range(rings + 1):
        r = r0 + (radius - r0) * i / rings
        b.ring(r, wire * (1.7 if i == rings else 1), lift(r))
    for s in range(spokes):
        a = 2 * math.pi * (s + 0.5) / spokes
        steps = [r0 + (radius - r0) * i / 7 for i in range(8)]
        for p, q in zip(steps, steps[1:]):
            b.rod((p * math.cos(a), p * math.sin(a), lift(p) - wire * 1.6), (q * math.cos(a), q * math.sin(a), lift(q) - wire * 1.6), wire * 1.35)
    return b.make(kit, "guard", m, parent, loc, rot)


def screws(kit, parent, spots, m="steel", face="front", r=0.006, out=0.003, sides=12):
    """Screw or bolt heads (sides=6) standing out of a front, right or top face."""
    d = {"front": (0, -1, 0), "right": (1, 0, 0), "top": (0, 0, 1)}[face]
    b = Bits()
    for p in spots:
        b.rod(Vector(p) - Vector(d) * 0.001, Vector(p) + Vector(d) * out, r, sides)
    return b.make(kit, "screws", m, parent, bevel=out * 0.3)


def plate(kit, parent, loc, w=0.11, h=0.07, rot=(0, 0, 0)):
    """A rating plate: metal, with grey lines where the lettering is."""
    g = kit.group("plate", loc, rot, parent)
    kit.prism(rrect(w, h, 0.005), 0.0015, (0, -0.0015, 0), "steel", g, bevel=0.0004)
    b = Bits()
    b.box((-w * 0.42, -0.002, h * 0.24), (w * 0.42, -0.0014, h * 0.38))
    for i, long in enumerate((0.9, 0.6, 0.8, 0.5)):
        z = h * (0.1 - 0.15 * i)
        b.box((-w * 0.42, -0.002, z), (w * (-0.42 + 0.3 * long), -0.0014, z + h * 0.045))
        b.box((w * 0.02, -0.002, z), (w * (0.02 + 0.4 * long), -0.0014, z + h * 0.045))
    b.make(kit, "lines", "plastic_black", g)
    s = Bits()
    for x in (-1, 1):
        s.rod((x * w * 0.46, -0.0012, 0), (x * w * 0.46, -0.003, 0), 0.002)
    s.make(kit, "rivets", "steel_dark", g)


def warning(kit, parent, loc, size=0.07, rot=(0, 0, 0)):
    """The electric-shock triangle."""
    g = kit.group("warning", loc, rot, parent)
    for scale, m, y in ((1.0, "plastic_black", 0.0008), (0.8, kit.colour_mat("sign_yellow", "#FFD21F", 0.4), 0.0014)):
        pts = []
        for a in (90, 210, 330):
            c = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * size * 0.5 * scale
            for t in (-50, -25, 0, 25, 50):
                w = math.radians(a + t)
                pts.append((c.x + math.cos(w) * size * 0.07, c.y + math.sin(w) * size * 0.07))
        kit.prism(pts, y, (0, -y, 0), m, g, bevel=0)
    s = size
    bolt = [(0.03, 0.3), (-0.12, 0.02), (-0.01, 0.02), (-0.07, -0.2), (0.12, 0.09), (0.01, 0.09), (0.1, 0.3)]
    kit.prism([(x * s, z * s) for x, z in bolt], 0.0004, (0, -0.0018, 0), "plastic_black", g, bevel=0)


def latch(kit, parent, loc, rot=(0, 0, 0)):
    """A flush paddle latch with a key barrel."""
    g = kit.group("latch", loc, rot, parent)
    kit.prism(rrect(0.062, 0.125, 0.012), 0.005, (0, -0.005, 0), "plastic_black", g, bevel=0.0015)
    kit.prism(rrect(0.042, 0.07, 0.008), 0.012, (0, -0.014, -0.016), "plastic_black", g, bevel=0.004)
    kit.cylinder(0.011, 0.01, (0, -0.007, 0.04), "chrome", g, axis="Y", bevel=0.002)
    kit.box((0.002, 0.001, 0.011), (0, -0.0124, 0.0345), "plastic_black", g, bevel=0)


def hinge(kit, parent, loc, tall=0.09):
    g = kit.group("hinge", loc, parent=parent)
    kit.prism(rrect(0.062, tall, 0.006), 0.005, (0, -0.005, 0), "plastic_black", g, bevel=0.0015)
    for k in (-1, 0, 1):
        kit.cylinder(0.0085, tall / 3 - 0.002, (0, -0.009, k * tall / 3), "plastic_black", g, bevel=0.0012, sides=20)
    screws(kit, g, [(x, -0.005, z) for x in (-0.021, 0.021) for z in (-tall * 0.3, tall * 0.3)], r=0.004, out=0.002)


def window(kit, parent, w, h, loc):
    """A pane that lets light through, facing -Y: the kit's solid glass leaves a dark box behind it.

    One flat face only. A pane with thickness mirrors totally on its inner side.
    """
    if "clear_window" not in bpy.data.materials:
        m = bpy.data.materials.new("clear_window")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
        see, shine, edge = (nt.nodes.new(n) for n in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel"))
        see.inputs["Color"].default_value = (0.9, 0.93, 0.95, 1)
        shine.inputs["Roughness"].default_value = 0.03
        edge.inputs["IOR"].default_value = 1.5
        nt.links.new(edge.outputs[0], mix.inputs[0])
        nt.links.new(see.outputs[0], mix.inputs[1])
        nt.links.new(shine.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
    v = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    return kit.add(kit.mesh("window", v, [(0, 1, 2, 3)]), "window", bpy.data.materials["clear_window"], parent, loc)


def recess(kit):
    """The dark inside of a housing. A trace of light keeps it from closing up to pure black."""
    return kit.glow("recess", kit.SLATE, 0.16)
