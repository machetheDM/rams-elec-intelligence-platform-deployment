"""A commercial walk-in cold room, cut open at the front and right so the system inside shows.

The box is 3.2 x 2.6 x 2.5 m and centred on the origin; the condensing unit stands
outside it on the right. Parts are in painting order, see kit.part().
"""
import math
import random

X0, X1, Y0, Y1 = -1.6, 1.6, -1.3, 1.3
T = 0.1  # panel thickness
FLOOR, TOP = 0.1, 2.4  # walls stand on the floor and carry the ceiling
CURB = 0.31  # height the front and right walls are cut down to
CUT_X = -0.32  # where the front wall is cut off
RETURN_Y = 0.80  # the right wall survives only behind this line
HINGES = (0.46, 1.09, 1.72)  # heights of the door hinges
CEIL_Y = 0.50  # the ceiling survives only behind this line


def build(kit, **options):
    k = _Shop(kit)
    root = kit.group("cold_room")
    parts = [
        ("floor", (0, 0, -0.9), _floor),
        ("back_wall", (0, 1.4, 0), _back_wall),
        ("left_wall", (-1.5, 0, 0), _left_wall),
        ("racking", (0, -1.3, 0.25), _racking),
        ("evaporator", (0, 0, 0.95), _evaporator),
        ("ceiling", (0, 0, 1.9), _ceiling),
        ("pipework", (0.9, 0, 0.6), _pipework),
        ("controls", (1.1, 0, 0), _controls),
        ("condensing_unit", (1.4, 0, 0), _condensing_unit),
        ("front_wall", (0, -1.3, 0), _front_wall),
        ("door", (0, -2.2, 0), _door),
    ]
    for name, explode, make in parts:
        make(k, kit.part(root, name, explode))
    return root


class _Shop:
    """The kit plus the few shapes and materials only this object needs."""

    def __init__(self, kit):
        self.kit, self.rng = kit, random.Random(7)
        self.foam = self.tint("plaster", "foam", "#D8CBA6")
        self.ply = self.tint("plaster", "ply", "#9A7348")
        self.lamp = kit.glow("lamp", "#FFF6E2", 5.0)
        self.tread = self.tint("steel", "tread", "#B4BBC6", 0.42, 0.45)
        self.sheet = self.tint("steel", "sheet", "#AEB5BF", 0.55, 0.5)
        self.brushed = self.tint("steel", "brushed", "#DDE1E8", 0.3, 0.8)
        self.pot = self.tint("paint_white", "pot", "#30343F", 0.3)
        self.tape = kit.colour_mat("tape", "#A27A4A", 0.25)
        self.ribbed = [self.ribs("X"), self.ribs("Y")]
        self.kraft = self.tint("cardboard", "kraft", "#C39C6E")
        self.greens = self.tint("plaster", "greens", "#87A04C", 0.4)
        self.roots = self.tint("plaster", "roots", "#C49A62", 0.7)

    def tint(self, base, name, colour, rough=None, metal=None):
        """A copy of a kit material in another colour."""
        m = self.kit.mat(base).copy()
        m.name = name
        b = m.node_tree.nodes["Principled BSDF"]
        for link in list(b.inputs["Base Color"].links):
            m.node_tree.links.remove(link)
        b.inputs["Base Color"].default_value = self.kit.rgb(colour)
        if rough is not None:
            b.inputs["Roughness"].default_value = rough
        if metal is not None:
            b.inputs["Metallic"].default_value = metal
        return m

    def ribs(self, axis):
        """Panel steel with the shallow rolled ribs that keep it flat, repeating along one axis."""
        m = self.tint("panel_white", f"ribbed_{axis}", "#E8EAED")
        nt = m.node_tree
        for n in [n for n in nt.nodes if n.type == "TEX_NOISE"]:
            nt.nodes.remove(n)
        wave, geo = nt.nodes.new("ShaderNodeTexWave"), nt.nodes.new("ShaderNodeNewGeometry")
        wave.bands_direction, wave.inputs["Scale"].default_value = axis, 2 * math.pi / 20 / 0.11
        shape = nt.nodes.new("ShaderNodeMapRange")
        shape.interpolation_type, shape.inputs["From Min"].default_value = "SMOOTHSTEP", 0.86
        bump = next(n for n in nt.nodes if n.type == "BUMP")
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.9, 0.0035
        nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Fac"], shape.inputs["Value"])
        nt.links.new(shape.outputs["Result"], bump.inputs["Height"])
        return m

    def span(self, lo, hi, m, parent, bevel=0.003, name="box"):
        """A box given by two opposite corners."""
        size = [b - a for a, b in zip(lo, hi)]
        mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
        return self.kit.box(size, mid, m, parent, bevel, name=name, segments=2)

    def boxes(self, spans, m, parent, name):
        """Many plain boxes as one mesh: fins, slats, treads."""
        v, f = [], []
        for (x0, y0, z0), (x1, y1, z1) in spans:
            n = len(v)
            v += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            f += [tuple(n + i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        return self.kit.add(self.kit.mesh(name, v, f), name, m, parent, smooth=False)

    def clone(self, thing, parent, loc, turn=0.0):
        """The same group again, sharing its meshes."""
        g = self.kit.group(thing.name, loc, (0, 0, turn), parent)
        for o in self.kit.descendants(thing)[1:]:
            c = o.copy()
            c.parent = g
            self.kit.bpy.context.scene.collection.objects.link(c)
        return g

    def slab(self, lo, hi, thick, along, joints, parent):
        """Insulated panels side by side: two steel skins, foil, foam, and a sealed joint between."""
        edges = [lo[along], *joints, hi[along]]
        for a, b in zip(edges, edges[1:]):
            a0, b0 = a + (0.003 if a != lo[along] else 0), b - (0.003 if b != hi[along] else 0)
            for depth, m, inset, bevel in (((0, 0.007), self.ribbed[along], 0, 0.002), ((0.007, 0.009), "steel", 0.002, 0),
                                           ((0.009, T - 0.009), self.foam, 0.014, 0),
                                           ((T - 0.009, T - 0.007), "steel", 0.002, 0), ((T - 0.007, T), self.ribbed[along], 0, 0.002)):
                p, q = list(lo), list(hi)
                p[along], q[along] = a0, b0
                p[thick], q[thick] = lo[thick] + depth[0], lo[thick] + depth[1]
                for i in range(3):
                    if i != thick and inset:
                        p[i], q[i] = p[i] + inset, q[i] - inset
                self.span(p, q, m, parent, bevel, "panel")
        for j in joints:
            p, q = list(lo), list(hi)
            p[along], q[along] = j - 0.0045, j + 0.0045
            p[thick], q[thick] = lo[thick] + 0.002, hi[thick] - 0.002
            for i in range(3):
                if i not in (thick, along):
                    p[i], q[i] = p[i] + 0.012, q[i] - 0.012
            self.span(p, q, "plastic_grey", parent, 0, "seal")

    def treads(self, x0, x1, y0, y1, z, parent, slope=0.0):
        """The raised lozenges of tread plate, turned alternately."""
        v, f, step = [], [], 0.055
        for i in range(int((x1 - x0) / step)):
            for j in range(int((y1 - y0) / step)):
                cx, cy = x0 + (i + 0.5) * step, y0 + (j + 0.5) * step
                ux, uy = (0.7071, 0.7071) if (i + j) % 2 else (0.7071, -0.7071)
                n = len(v)
                ring = ((1, 0), (0.35, 0.2), (-0.35, 0.2), (-1, 0), (-0.35, -0.2), (0.35, -0.2))
                for s, h in ((0.019, 0.0), (0.014, 0.0018)):
                    for a, b in ring:
                        px, py = cx + s * (a * ux - b * uy), cy + s * (a * uy + b * ux)
                        v.append((px, py, z + h + (py - y1) * slope))
                f += [tuple(n + 6 + t for t in range(6))] + [(n + t, n + (t + 1) % 6, n + 6 + (t + 1) % 6, n + 6 + t) for t in range(6)]
        self.kit.add(self.kit.mesh("treads", v, f), "treads", self.brushed, parent, smooth=False)

    def heap(self, lo, hi, across, stacked, h, m, parent):
        """Round produce: one layer on top of a crate, or two rows seen through its side."""
        down = max(1, round((hi[1] - lo[1]) / 0.062) + 1)
        v, f, sides, rows = [], [], 14, 9
        for z in (h * 0.24, h * 0.52) if stacked else (h - 0.055,):
            for i in range(across):
                for j in range(down):
                    x = lo[0] + (hi[0] - lo[0]) * (i / (across - 1) if across > 1 else 0.5) + self.rng.uniform(-0.006, 0.006)
                    y = lo[1] + (hi[1] - lo[1]) * (j / (down - 1) if down > 1 else 0.5)
                    zz, r, n = z + self.rng.uniform(-0.006, 0.008), self.rng.uniform(0.031, 0.036), len(v)
                    for t in range(rows):
                        a = math.pi * (t + 0.02) / (rows - 0.96)
                        v += [(x + r * math.sin(a) * math.cos(q), y + r * math.sin(a) * math.sin(q), zz - r * 0.93 * math.cos(a)) for q in (2 * math.pi * c / sides for c in range(sides))]
                    f += [(n + t * sides + c, n + t * sides + (c + 1) % sides, n + (t + 1) * sides + (c + 1) % sides, n + (t + 1) * sides + c) for t in range(rows - 1) for c in range(sides)]
        self.kit.add(self.kit.mesh("produce", v, f), "produce", m, parent)

    def fan(self, loc, r, parent, blades=5, blade="plastic_black", ring="paint_white"):
        """An axial fan facing the front: bellmouth, twisted blades, motor and wire guard."""
        kit = self.kit
        g = kit.group("fan", loc, parent=parent)
        kit.lathe([(r + 0.022, 0.0), (r + 0.02, 0.012), (r + 0.01, 0.022), (r + 0.002, 0.018), (r, 0.0), (r, -0.07)], (0, 0, 0), ring, g, "Y", 72)
        kit.cylinder(r * 0.27, 0.075, (0, 0.03, 0), blade, g, "Y", 0.006)
        kit.cylinder(r * 0.3, 0.09, (0, 0.105, 0), "steel_dark", g, "Y", 0.008)
        v, f, nr, nc = [], [], 9, 7
        for b in range(blades):
            n = len(v)
            for i in range(nr):
                t = i / (nr - 1)
                rad = r * (0.24 + 0.72 * t)
                half = (0.36 + 0.13 * math.sin(math.pi * t * 0.8)) * (1 if t < 0.9 else 0.9)
                pitch = math.radians(42 - 20 * t)
                for c in range(nc):
                    s = c / (nc - 1) * 2 - 1
                    a = 2 * math.pi * b / blades + s * half * math.cos(pitch) * 0.95 + 0.28 * t
                    v.append((rad * math.sin(a), 0.03 + s * half * rad * math.sin(pitch) * 0.55 + 0.01 * s * s, rad * math.cos(a)))
            f += [(n + i * nc + c, n + i * nc + c + 1, n + (i + 1) * nc + c + 1, n + (i + 1) * nc + c) for i in range(nr - 1) for c in range(nc - 1)]
        o = kit.add(kit.mesh("blades", v, f), "blades", blade, g)
        o.modifiers.new("thick", "SOLIDIFY").thickness = 0.003

        def wire(pts, rad=0.0016, closed=False):
            kit.tube(pts, rad, "chrome", g, 0.012, "guard", closed)

        def dome(q):
            return -0.03 - 0.016 * math.sqrt(max(0.0, 1 - q * q))

        rings = max(5, round(r / 0.024))
        for i in range(1, rings + 1):
            q = i / rings
            rr = (r + 0.012) * q
            wire([(rr * math.cos(2 * math.pi * s / 40), dome(q), rr * math.sin(2 * math.pi * s / 40)) for s in range(40)], closed=True)
        for i in range(8):
            a = math.pi * (i + 0.5) / 4
            c, s = math.cos(a), math.sin(a)
            wire([(q * (r + 0.014) * c, dome(q) + 0.002, q * (r + 0.014) * s) for q in (0.12, 0.4, 0.7, 1.0)] + [((r + 0.014) * c, -0.012, (r + 0.014) * s)], 0.0024)
        kit.cylinder(r * 0.15, 0.004, (0, dome(0) - 0.001, 0), "chrome", g, "Y", 0.001)
        return g

    def returns(self, x, ys, z0, z1, n, parent, radius=0.0055):
        """The copper hairpin ends of a coil, sticking out of its right-hand plate."""
        dz = (z1 - z0) / n
        for c, y in enumerate(ys):
            for i in range(n // 2):
                a = z0 + (2 * i + 0.5 + c % 2) * dz
                self.kit.tube([(x, y, a), (x + 0.026, y, a), (x + 0.026, y, a + dz), (x, y, a + dz)], radius, "copper", parent, dz * 0.48, "return")

    def screws(self, points, axis, parent, r=0.005, m="steel"):
        for p in points:
            self.kit.cylinder(r, 0.004, p, m, parent, axis, 0.001, 12, name="screw")


# ---------------------------------------------------------------- the box
def _floor(k, p):
    # The floor's own edge is left open: tread plate, plywood, foam, steel.
    k.span((X0, Y0, 0), (X1, Y1, 0.006), "galvanised", p, 0.001)
    k.span((X0 + 0.012, Y0 + 0.012, 0.006), (X1 - 0.012, Y1 - 0.012, 0.074), k.foam, p, 0)
    k.span((X0 + 0.001, Y0 + 0.001, 0.074), (X1 - 0.001, Y1 - 0.001, 0.092), k.ply, p, 0)
    k.span((X0, Y0, 0.092), (X1, Y1, FLOOR), k.tread, p, 0.002)
    k.treads(X0 + T, X1 - T, Y0 + T, Y1 - T, FLOOR, p)
    k.slab((CUT_X, Y0, FLOOR), (X1, Y0 + T, CURB), 1, 0, [0.32], p)
    k.slab((X1 - T, Y0 + T, FLOOR), (X1, RETURN_Y, CURB), 0, 1, [0.05], p)
    k.span((X1 - 0.004, Y0, FLOOR), (X1 + 0.001, Y0 + T, CURB), "panel_white", p, 0.001)  # the corner is a finished edge
    # The ramp up to the door.
    k.kit.prism([(-1.80, 0.0), (-1.80, 0.008), (Y0, FLOOR), (Y0, 0.0)], 0.96, (-1.4, 0, 0), k.tread, p, "YZ", 0.002)
    k.treads(-1.385, -0.455, -1.79, Y0 - 0.005, FLOOR - 0.001, p, slope=0.092 / 0.5)


def _cove(k, p, lo, hi, axis):
    """The rounded white strip where a wall meets the floor."""
    r = 0.045
    arc = [(r - r * math.sin(a), r - r * math.cos(a)) for a in (math.radians(d) for d in range(0, 91, 15))]
    outline = [(0, 0), *arc]
    if axis == "X":  # along the back wall, which faces the front
        k.kit.prism([(hi[1] - a, FLOOR + b) for a, b in outline], hi[0] - lo[0], (lo[0], 0, 0), "plastic_white", p, "YZ", 0)
    else:
        k.kit.prism([(lo[0] + a, FLOOR + b) for a, b in outline], hi[1] - lo[1], (0, lo[1], 0), "plastic_white", p, "XZ", 0)


def _caps(k, p, axis, at, joints, zs):
    """Plugs over the cam locks that pull the panels together."""
    for j in joints:
        for z in zs:
            loc = (j - 0.05, at, z) if axis == "Y" else (at, j - 0.05, z)
            k.kit.cylinder(0.011, 0.004, loc, "plastic_grey", p, axis, 0.0015, 20, name="cap")


def _back_wall(k, p):
    joints = [-0.55, 0.5]
    k.slab((X0, Y1 - T, FLOOR), (X1, Y1, TOP), 1, 0, joints, p)
    _caps(k, p, "Y", Y1 - T, joints, (0.5, 1.25, 1.95))
    _cove(k, p, (X0 + T, 0), (X1 - T, Y1 - T), "X")
    # What is left of the right-hand wall.
    k.slab((X1 - T, RETURN_Y, FLOOR), (X1, Y1 - T, TOP), 0, 1, [], p)
    k.span((X1 - 0.002, Y1 - T, FLOOR), (X1 + 0.002, Y1, TOP), "panel_white", p, 0.001)


def _left_wall(k, p):
    joints = [-0.45, 0.4]
    k.slab((X0, Y0 + T, FLOOR), (X0 + T, Y1 - T, TOP), 0, 1, joints, p)
    _caps(k, p, "X", X0 + T, joints, (0.5, 1.25, 1.95))
    _cove(k, p, (X0 + T, Y0 + T), (0, Y1 - T), "Y")
    # A bulkhead lamp, with its conduit up to the ceiling.
    x, y, z = X0 + T, 0.62, 2.02
    k.span((x, y - 0.13, z - 0.055), (x + 0.03, y + 0.13, z + 0.055), "plastic_grey", p, 0.02)
    k.span((x + 0.028, y - 0.115, z - 0.043), (x + 0.075, y + 0.115, z + 0.043), k.lamp, p, 0.02)
    k.kit.tube([(x + 0.014, y, z + 0.05), (x + 0.014, y, TOP - 0.002)], 0.009, "plastic_white", p)
    # The lamp alone is too small to light the room without grain, so a wide soft light helps it.
    bpy = k.kit.bpy
    data = bpy.data.lights.new("room", "AREA")
    data.energy, data.color, data.shape, data.size, data.size_y = 34, (1.0, 0.96, 0.9), "RECTANGLE", 1.8, 1.0
    lamp = bpy.data.objects.new("room", data)
    bpy.context.scene.collection.objects.link(lamp)
    lamp.location, lamp.rotation_euler, lamp.parent = (-0.1, -0.55, 2.2), (math.radians(28), 0, 0), p
    lamp.visible_camera = lamp.visible_glossy = False


def _ceiling(k, p):
    # The cut edge faces the visitor, so the tongue and groove is modelled for real here.
    joints = [-0.55, 0.5]
    edges = [X0, *joints, X1]
    y0, depth = CEIL_Y, Y1 - CEIL_Y
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a0, b0 = a + (0.003 if i else 0), b - (0.003 if i < 2 else 0)
        for z0, z1, m in ((0, 0.007, "panel_white"), (T - 0.007, T, k.ribbed[0]), (0.007, 0.009, "steel"), (T - 0.009, T - 0.007, "steel")):
            inset = 0.002 if m == "steel" else 0
            k.span((a0, y0 + inset, TOP + z0), (b0, Y1 - inset, TOP + z1), m, p, 0.0015 if not inset else 0)
        z = [TOP + q for q in (0.009, 0.036, 0.042, T - 0.042, T - 0.036, T - 0.009)]
        left = [(a0, z[5]), (a0, z[0])] if i == 0 else [(a0, z[5]), (a0, z[4]), (a0 + 0.022, z[3]), (a0 + 0.022, z[2]), (a0, z[1]), (a0, z[0])]
        right = [(b0, z[0]), (b0, z[5])] if i == 2 else [(b0, z[0]), (b0, z[1]), (b0 + 0.02, z[2]), (b0 + 0.02, z[3]), (b0, z[4]), (b0, z[5])]
        k.kit.prism(left + right, depth - 0.018, (0, y0 + 0.014, 0), k.foam, p, "XZ", 0)
    for j in joints:
        k.span((j - 0.004, y0 + 0.012, TOP + 0.002), (j + 0.004, Y1 - 0.01, TOP + T - 0.002), "plastic_grey", p, 0)
    # The right-hand edge is a finished one: a folded steel corner trim.
    k.span((X1 - 0.03, y0, TOP + T), (X1 + 0.003, Y1, TOP + T + 0.002), "panel_white", p, 0.001)
    k.span((X1 + 0.0005, y0, TOP - 0.03), (X1 + 0.003, Y1, TOP + T + 0.002), "panel_white", p, 0.001)


def _front_wall(k, p):
    ox0, ox1, oz = -1.36, -0.46, 2.0  # the doorway
    k.slab((X0, Y0, FLOOR), (ox0, Y0 + T, TOP), 1, 0, [], p)
    k.slab((ox0, Y0, oz), (ox1, Y0 + T, TOP), 1, 0, [], p)
    k.slab((ox1, Y0, FLOOR), (CUT_X, Y0 + T, TOP), 1, 0, [], p)
    # The door frame, folded round the opening.
    f, y = 0.05, Y0 - 0.006
    for lo, hi in (((ox0 - f, y, FLOOR), (ox0 + 0.004, Y0 + T + 0.004, oz + f)), ((ox1 - 0.004, y, FLOOR), (ox1 + f, Y0 + T + 0.004, oz + f)),
                   ((ox0 + 0.004, y, oz - 0.004), (ox1 - 0.004, Y0 + T + 0.004, oz + f))):
        k.span(lo, hi, "steel", p, 0.003)
    k.span((ox0, Y0 + 0.001, FLOOR), (ox1, Y0 + T, FLOOR + 0.006), "steel", p, 0.002)
    # The fixed halves of the hinges, and the latch keeper.
    for z in HINGES:
        k.span((-0.40, y - 0.014, z - 0.045), (-0.335, y - 0.0005, z + 0.045), "chrome", p, 0.004)
    k.span((ox0 - 0.04, y - 0.05, 1.08), (ox0 - 0.005, y, 1.16), "chrome", p, 0.005)
    # Corner trim at the left, and a pressure relief vent above the door.
    k.span((X0 - 0.002, Y0 - 0.002, FLOOR), (X0 + 0.035, Y0 + 0.001, TOP), "panel_white", p, 0.001)
    k.span((-1.0, Y0 - 0.012, 2.16), (-0.82, Y0, 2.29), "plastic_white", p, 0.006)
    k.boxes([((-0.985, Y0 - 0.018, 2.177 + i * 0.021), (-0.835, Y0 - 0.011, 2.186 + i * 0.021)) for i in range(5)], "plastic_grey", p, "louvre")


def _door(k, p):
    kit = k.kit
    # Hung on the right, standing open. Local axes: the leaf runs along -X from the hinge pin.
    g = kit.group("leaf", (-0.405, Y0 - 0.118, 0), (0, 0, 36), p)
    w, z0, z1 = 0.99, 0.125, 2.055
    kit.box((w, 0.092, z1 - z0), (-w / 2 - 0.012, 0.05, z0), "paint_white", g, 0.012, name="leaf")
    # The steel edge trim round the outside of the leaf, and the gasket behind it.
    a, b = -w - 0.012, -0.012
    for lo, hi in (((a - 0.002, 0.0005, z0 - 0.002), (a + 0.02, 0.097, z1 + 0.002)), ((b - 0.02, 0.0005, z0 - 0.002), (b + 0.002, 0.097, z1 + 0.002)),
                   ((a + 0.02, 0.0005, z1 - 0.018), (b - 0.02, 0.097, z1 + 0.002)), ((a + 0.02, 0.0005, z0 - 0.002), (b - 0.02, 0.097, z0 + 0.018))):
        k.span(lo, hi, "steel", g, 0.003, "trim")
    for lo, hi in (((a + 0.008, 0.097, z0 + 0.01), (a + 0.035, 0.115, z1 - 0.008)), ((b - 0.035, 0.097, z0 + 0.01), (b - 0.008, 0.115, z1 - 0.008)),
                   ((a + 0.035, 0.097, z1 - 0.035), (b - 0.035, 0.115, z1 - 0.008))):
        k.span(lo, hi, "rubber", g, 0.006, "gasket")
    # Kick plate.
    k.span((a + 0.04, -0.001, z0 + 0.04), (b - 0.04, 0.004, z0 + 0.34), k.brushed, g, 0.001)
    kick = kit.group("kick", (0, -0.001, z0 + 0.04), (90, 0, 0), g)
    k.treads(a + 0.05, b - 0.05, 0.012, 0.295, 0.0, kick)
    k.screws([(x, -0.002, z) for x in (a + 0.06, (a + b) / 2, b - 0.06) for z in (z0 + 0.06, z0 + 0.32)], "Y", g)
    # Strap hinges.
    for z in HINGES:
        kit.prism([(-0.40, z - 0.017), (-0.41, z), (-0.40, z + 0.017), (-0.03, z + 0.032), (-0.03, z - 0.032)], 0.012, (0, -0.012, 0), "chrome", g, "XZ", 0.003)
        kit.cylinder(0.016, 0.10, (0, -0.012, z), "chrome", g, "Z", 0.003, 32)
        kit.cylinder(0.020, 0.012, (0, -0.012, z + 0.055), "chrome", g, "Z", 0.004, 32)
        k.screws([(x, -0.013, z) for x in (-0.09, -0.21, -0.35)], "Y", g, 0.008, "steel_dark")
    # Lever handle.
    hx, hz = a + 0.085, 1.12
    k.span((hx - 0.03, -0.014, hz - 0.11), (hx + 0.03, 0.001, hz + 0.11), "chrome", g, 0.006)
    kit.cylinder(0.021, 0.05, (hx, -0.036, hz), "chrome", g, "Y", 0.004, 32)
    kit.tube([(hx, -0.055, hz), (hx + 0.03, -0.075, hz), (hx + 0.20, -0.078, hz - 0.012), (hx + 0.27, -0.066, hz - 0.012)], 0.0115, "chrome", g, 0.03)
    kit.cylinder(0.009, 0.004, (hx, -0.015, hz - 0.075), "steel_dark", g, "Y", 0.001, 20)
    # A small blank plate where the maker's label would be.
    k.span((-0.60, -0.0015, 1.70), (-0.46, 0.001, 1.76), "steel", g, 0.001)


# ---------------------------------------------------------------- what stands inside
def _crate(k, m, goods, w=0.36, d=0.44, h=0.22):
    """A ventilated plastic crate with a grip in the end, facing the front."""
    g = k.kit.group("crate")
    x, y, t = w / 2, d / 2, 0.012
    k.span((-x + 0.01, -y + 0.01, 0), (x - 0.01, y - 0.01, 0.01), m, g, 0.002)
    k.span((-x + 0.02, -y + 0.02, 0.01), (x - 0.02, y - 0.02, h - 0.075), "steel_dark", g, 0.02)
    for lo, hi, across, up in (((-x + 0.05, -y + 0.05), (x - 0.05, y - 0.05), 5, 0), ((-x + 0.05, -y + 0.048), (x - 0.05, -y + 0.05), 5, 1), ((x - 0.05, -y + 0.05), (x - 0.048, y - 0.05), 1, 1)):
        k.heap(lo, hi, across, up, h, goods, g)
    for a, b, z0, z1 in ((0.0, 1.0, h - 0.028, h), (0.006, 1.0, 0.0, 0.04), (0.007, 1.0, 0.084, 0.10)):
        s = a
        for lo, hi in (((-x + s, -y + s), (x - s, -y + s + t)), ((-x + s, y - s - t), (x - s, y - s)), ((-x + s, -y + s + t), (-x + s + t, y - s - t)), ((x - s - t, -y + s + t), (x - s, y - s - t))):
            k.span((*lo, z0), (*hi, z1), m, g, 0.003 if z1 == h else 0.002)
    n, e = 7, 9
    ribs = [((-x + 0.012 + i * (w - 0.032) / n, -y + 0.009, 0.03), (-x + 0.020 + i * (w - 0.032) / n, -y + 0.018, h - 0.02)) for i in range(n + 1) if i not in (3, 4)]
    ribs += [((x - 0.018, -y + 0.012 + i * (d - 0.032) / e, 0.03), (x - 0.009, -y + 0.020 + i * (d - 0.032) / e, h - 0.02)) for i in range(e + 1)]
    k.boxes(ribs, m, g, "ribs")
    k.span((-0.06, -y + 0.006, 0.09), (0.06, -y + 0.02, h - 0.075), m, g, 0.003)
    return g


def _carton(k, w, d, h, m="cardboard"):
    g = k.kit.group("carton")
    k.kit.box((w, d, h), (0, 0, 0), m, g, 0.006, segments=2)
    k.span((-0.024, -d / 2 - 0.0008, h - 0.06), (0.024, d / 2 + 0.0008, h + 0.0008), k.tape, g, 0)
    k.boxes([((-w / 2 + 0.004, -0.0012, h - 0.0002), (w / 2 - 0.004, 0.0012, h + 0.0004))], "plastic_black", g, "flap")
    return g


def _rack(k, parent, loc, turn, w, d, h, shelves):
    """Bolted steel shelving, facing the front before it is turned."""
    g = k.kit.group("rack", loc, (0, 0, turn), parent)
    s = 0.038
    for x in (-w / 2 + s / 2, w / 2 - s / 2):
        for y in (-d / 2 + s / 2, d / 2 - s / 2):
            k.kit.box((s, s, h), (x, y, 0.012), "galvanised", g, 0.003, segments=2)
            k.kit.box((s + 0.03, s + 0.03, 0.012), (x, y, 0), "plastic_black", g, 0.003, segments=2)
        k.boxes([((x - 0.004, -d / 2 - 0.0006, 0.07 + i * 0.05), (x + 0.004, -d / 2 + 0.001, 0.085 + i * 0.05)) for i in range(int((h - 0.08) / 0.05))], "plastic_black", g, "slots")
    for z in shelves:
        for y in (-d / 2 + 0.002, d / 2 - 0.022):
            k.span((-w / 2 + s, y, z - 0.045), (w / 2 - s, y + 0.02, z), "galvanised", g, 0.003)
        for x in (-w / 2 + 0.006, w / 2 - 0.026):
            k.span((x, -d / 2 + s, z - 0.04), (x + 0.02, d / 2 - s, z), "galvanised", g, 0.003)
        n = 9
        gap = (d - 0.05) / n
        for i in range(n):
            y = -d / 2 + 0.025 + i * gap
            k.span((-w / 2 + 0.004, y + 0.005, z), (w / 2 - 0.004, y + gap - 0.005, z + 0.007), "steel", g, 0.002)
    return g


def _racking(k, p):
    kit, rng = k.kit, k.rng
    depth, high, y = 0.48, 1.52, 0.90
    levels = (0.16, 0.62, 1.08, 1.50)
    # Patterns are built once, off to the side of the scene, then copied.
    store = kit.group("patterns")
    crates = {c: _crate(k, m, goods) for c, m, goods in (("w", "plastic_white", k.greens), ("g", "paint_gold", k.greens), ("s", "paint_slate", k.roots))}
    cartons = {"a": (_carton(k, 0.34, 0.38, 0.26), 0.34, 0.26), "b": (_carton(k, 0.26, 0.36, 0.17, k.kraft), 0.26, 0.17), "c": (_carton(k, 0.42, 0.38, 0.21), 0.42, 0.21)}
    for g in [*crates.values(), *(c[0] for c in cartons.values())]:
        g.parent = store

    def fill(rack, z, x, row):
        for piece in row:
            for level, one in enumerate(piece):
                if one in crates:
                    wide, tall, thing = 0.36, 0.222, crates[one]
                else:
                    thing, wide, tall = cartons[one]
                k.clone(thing, rack, (x + wide / 2, rng.uniform(-0.012, 0.004), z + 0.008 + level * tall), rng.uniform(-1.6, 1.6))
            x += wide + rng.uniform(0.012, 0.028)

    # Along the left wall first: it stands further from the camera's side.
    side = _rack(k, p, (-1.24, 0.13, FLOOR), 90, 0.94, 0.46, high, levels)
    fill(side, levels[0], -0.42, ["ww", "ss"])
    fill(side, levels[1], -0.42, ["a", "bb"])
    fill(side, levels[2], -0.42, ["w", "g"])
    fill(side, levels[3], -0.42, ["c", "b"])
    left = _rack(k, p, (-0.82, y, FLOOR), 0, 1.25, depth, high, levels)
    fill(left, levels[0], -0.58, ["ss", "ww", "ss"])
    fill(left, levels[1], -0.58, ["a", "bb", "a"])
    fill(left, levels[2], -0.58, ["g", "w", "w"])
    fill(left, levels[3], -0.55, ["b", "c", "b"])
    right = _rack(k, p, (0.445, y, FLOOR), 0, 1.25, depth, high, levels)
    fill(right, levels[0], -0.58, ["ww", "ww", "gg"])
    fill(right, levels[1], -0.58, ["bb", "a", "c"])
    fill(right, levels[2], -0.58, ["s", "s", "w"])
    fill(right, levels[3], -0.55, ["c", "b"])
    for o in kit.descendants(store):
        o.hide_render = True


# ---------------------------------------------------------------- the refrigeration system
def _evaporator(k, p):
    kit = k.kit
    x0, x1, front, back, z0, z1 = -0.66, 0.86, 0.60, 1.04, 1.85, 2.29
    end = x1 + 0.14  # the pipe end, shown with its cover off
    # Fan plate, with three openings.
    plate = k.span((x0 - 0.08, front, z0), (end, front + 0.004, z1), "paint_white", p, 0.0015)
    fans = [x0 + (x1 - x0) * (i + 0.5) / 3 for i in range(3)]
    zf = (z0 + z1) / 2
    for x in fans:
        kit.cut(plate, kit.cylinder(0.178, 0.1, (x, front, zf), None, p, "Y", 0, 72, name="cutter"))
        k.fan((x, front, zf), 0.178, p)
    k.span((x0 - 0.08, front + 0.004, z1 - 0.004), (end, back, z1), "paint_white", p, 0.001)
    k.span((x0 - 0.08, front, z1 - 0.004), (end, front + 0.02, z1 + 0.012), "paint_white", p, 0.002)
    k.span((x0 - 0.08, front + 0.004, z0), (x0 - 0.076, back, z1 - 0.004), "paint_white", p, 0.001)
    k.screws([(x, front - 0.001, z) for x in (x0 - 0.06, *[(a + b) / 2 for a, b in zip(fans, fans[1:])], end - 0.02) for z in (z0 + 0.03, z1 - 0.03)], "Y", p, 0.006)
    # The coil: fins on copper tubes between two end plates.
    c0, c1 = 0.80, 1.00
    k.boxes([((x0 + i * 0.0075, c0, z0 + 0.025), (x0 + i * 0.0075 + 0.0012, c1, z1 - 0.02)) for i in range(int((x1 - x0) / 0.0075))], "steel", p, "fins")
    for x in (x0 - 0.004, x1):
        k.span((x, c0 - 0.015, z0 + 0.01), (x + 0.003, c1 + 0.015, z1 - 0.012), "galvanised", p, 0.001)
    k.returns(x1 + 0.002, (0.835, 0.88, 0.925), z0 + 0.03, z1 - 0.05, 10, p, 0.007)
    # Suction header and its insulated riser, the expansion valve, and its small feed tubes.
    kit.cylinder(0.014, 0.34, (x1 + 0.055, 0.985, zf), "copper", p, "Z", 0.004, 24)
    kit.tube([(x1 + 0.055, 0.985, z0 + 0.10), (0.97, 0.985, z0 + 0.10), (0.97, 1.0, z0 + 0.12), (0.97, 1.0, TOP - 0.004)], 0.0125, "copper", p, 0.03)
    kit.tube([(0.97, 1.0, z0 + 0.24), (0.97, 1.0, TOP - 0.002)], 0.025, "rubber", p)
    kit.tube([(0.91, 1.02, TOP - 0.002), (0.91, 1.02, 2.31), (0.945, 0.80, 2.31), (0.945, 0.74, 2.24), (0.945, 0.74, 2.17)], 0.007, "copper", p, 0.03)
    kit.cylinder(0.017, 0.06, (0.945, 0.74, 2.15), "steel", p, "Z", 0.004, 24)
    kit.cylinder(0.026, 0.018, (0.945, 0.74, 2.19), "steel", p, "Z", 0.005, 32)
    kit.cylinder(0.012, 0.03, (0.945, 0.74, 2.105), "copper", p, "Z", 0.003, 24)
    for i in range(5):
        z = z0 + 0.06 + i * 0.062
        kit.tube([(0.945, 0.74, 2.095), (0.950, 0.755 + i * 0.006, 2.05), (0.915, 0.79, z + 0.02), (x1 + 0.002, 0.812, z)], 0.0028, "copper", p, 0.02)
    # Drain tray, wider than the coil, with its pipe run to the outside.
    kit.prism([(front - 0.012, 1.835), (front - 0.012, 1.858), (front - 0.009, 1.858), (front - 0.009, 1.838), (back + 0.012, 1.808), (back + 0.012, 1.858), (back + 0.015, 1.858), (back + 0.015, 1.804)],
              end - x0 + 0.10, (x0 - 0.09, 0, 0), "paint_white", p, "YZ", 0.001)
    kit.cylinder(0.022, 0.035, (0.93, 1.02, 1.795), "plastic_grey", p, "Z", 0.003, 32)
    kit.tube([(0.93, 1.02, 1.80), (0.93, 1.02, 1.755), (1.135, 1.02, 1.745), (1.135, 1.172, 1.74), (1.135, 1.172, 0.50), (1.135, 1.172, 0.42), (1.135, 1.199, 0.42)], 0.016, "plastic_grey", p, 0.035)
    for z in (1.5, 1.05, 0.62):
        k.span((1.113, 1.152, z), (1.157, 1.199, z + 0.018), "plastic_black", p, 0.004)
    # Hung from the ceiling on threaded rods.
    for x in (x0 + 0.02, 0.83):
        for y in (0.70, 0.96):
            kit.cylinder(0.006, TOP - 0.002 - z1, (x, y, (z1 + TOP - 0.002) / 2), "steel", p, "Z", 0.001, 16)
            kit.cylinder(0.014, 0.008, (x, y, z1 + 0.006), "steel", p, "Z", 0.001, 6)
    # Rating plate.
    k.span((x0 - 0.068, front - 0.001, zf - 0.03), (x0 - 0.018, front, zf + 0.03), "steel", p, 0.0004)


def _pipework(k, p):
    """Insulated suction line and bare liquid line: over the ceiling, down the wall, along to the unit."""
    kit = k.kit
    xs, top = X1 + 0.045, TOP + T
    suction = [(0.97, 1.0, top + 0.001), (0.97, 1.0, top + 0.05), (0.97, 1.15, top + 0.05), (xs, 1.15, top + 0.05), (xs, 1.15, 0.205), (xs, -0.10, 0.205), (1.955, -0.10, 0.205)]
    liquid = [(0.89, 1.02, top + 0.001), (0.89, 1.02, top + 0.032), (0.89, 1.225, top + 0.032), (xs, 1.225, top + 0.032), (xs, 1.225, 0.135), (xs, -0.02, 0.135), (1.955, -0.02, 0.135)]
    kit.tube(suction, 0.027, "rubber", p, 0.09, "suction")
    kit.tube(liquid, 0.009, "copper", p, 0.05, "liquid")
    for x, y, r in ((0.97, 1.0, 0.05), (0.89, 1.02, 0.028)):
        kit.lathe([(r, 0), (r, 0.004), (r * 0.62, 0.012), (r * 0.5, 0.012)], (x, y, top + 0.0005), "plastic_grey", p, "Z", 32)
    # Butt joints in the insulation, taped.
    for z in (0.62, 1.42, 2.1):
        kit.cylinder(0.0282, 0.05, (xs, 1.15, z), "plastic_black", p, "Z", 0.001, 32)
    # Brackets.
    for z in (0.45, 1.05, 1.65, 2.25):
        k.span((X1 + 0.003, 1.105, z), (X1 + 0.009, 1.255, z + 0.028), "galvanised", p, 0.001)
        for y, r in ((1.15, 0.029), (1.225, 0.011)):
            kit.lathe([(r, -0.012), (r + 0.003, -0.012), (r + 0.003, 0.012), (r, 0.012), (r, -0.012)], (xs, y, z + 0.014), "galvanised", p, "Z", 32)
            k.span((X1 + 0.008, y - 0.006, z + 0.004), (xs - r, y + 0.006, z + 0.024), "galvanised", p, 0.001)
    for x in (1.2, 1.45):
        k.span((x, 1.10, top + 0.0025), (x + 0.028, 1.255, top + 0.02), "galvanised", p, 0.001)
    # Filter drier and sight glass in the liquid line.
    kit.lathe([(0.009, -0.075), (0.014, -0.066), (0.028, -0.052), (0.028, 0.052), (0.014, 0.066), (0.009, 0.075)], (xs, 1.225, 0.86), "paint_white", p, "Z", 32)
    kit.cylinder(0.016, 0.034, (xs, 1.225, 1.26), "steel", p, "Z", 0.003, 6)
    kit.cylinder(0.011, 0.02, (xs + 0.014, 1.225, 1.26), "glass_dark", p, "X", 0.002, 24)


def _controls(k, p):
    kit = k.kit
    x, y0, y1, z0, z1 = X1 + 0.003, 0.835, 1.075, 1.22, 1.60
    k.span((x, y0, z0), (x + 0.10, y1, z1), "paint_white", p, 0.008, "back box")
    k.span((x + 0.101, y0 - 0.002, z0 - 0.002), (x + 0.118, y1 + 0.002, z1 + 0.002), "paint_white", p, 0.006, "lid")
    face, ym = x + 0.118, (y0 + y1) / 2
    # Main switch, lamps, a warning triangle and a rating plate.
    k.span((face, ym - 0.037, z0 + 0.05), (face + 0.005, ym + 0.037, z0 + 0.124), "plastic_black", p, 0.004)
    kit.cylinder(0.026, 0.02, (face + 0.014, ym, z0 + 0.087), "plastic_black", p, "X", 0.004, 32)
    k.span((face + 0.022, ym - 0.007, z0 + 0.062), (face + 0.036, ym + 0.007, z0 + 0.112), "plastic_black", p, 0.003)
    kit.text("MAIN", 0.02, (face + 0.0008, ym, z0 + 0.142), "plastic_black", p, (90, 0, 90), 0.0004)
    for y, m in ((ym - 0.045, kit.glow("run", "#38D07A", 2.2)), (ym, "plastic_white"), (ym + 0.045, "paint_red")):
        kit.cylinder(0.0155, 0.007, (face + 0.003, y, z1 - 0.062), "chrome", p, "X", 0.002, 32)
        kit.cylinder(0.0115, 0.014, (face + 0.008, y, z1 - 0.062), m, p, "X", 0.004, 32)
    kit.prism([(ym - 0.085, z1 - 0.170), (ym - 0.031, z1 - 0.170), (ym - 0.058, z1 - 0.123)], 0.001, (face, 0, 0), "paint_gold", p, "YZ", 0.0003)
    kit.text("!", 0.034, (face + 0.0014, ym - 0.058, z1 - 0.152), "plastic_black", p, (90, 0, 90), 0.0003)
    k.span((face, ym + 0.005, z1 - 0.166), (face + 0.001, ym + 0.085, z1 - 0.126), "steel", p, 0.0003)
    k.screws([(face, y, z) for y in (y0 + 0.014, y1 - 0.014) for z in (z0 + 0.014, z1 - 0.014)], "X", p, 0.006)
    # Glands, and the gold supply cable down the wall and along to the unit.
    xc = X1 + 0.035
    for y in (ym - 0.05, ym + 0.05):
        kit.cylinder(0.017, 0.012, (xc + 0.012, y, z0 - 0.006), "plastic_black", p, "Z", 0.002, 6)
        kit.cylinder(0.013, 0.022, (xc + 0.012, y, z0 - 0.02), "plastic_black", p, "Z", 0.004, 24)
    y = ym - 0.05
    kit.tube([(xc + 0.012, y, z0 - 0.02), (xc + 0.012, y, z0 - 0.08), (X1 + 0.02, y, z0 - 0.16), (X1 + 0.02, y, 0.272), (X1 + 0.02, -0.20, 0.272), (1.70, -0.24, 0.272), (1.955, -0.24, 0.235)], 0.0125, "cable_gold", p, 0.07)
    for z in (0.95, 0.68, 0.42):
        k.span((X1 + 0.003, y - 0.02, z), (X1 + 0.036, y + 0.02, z + 0.014), "plastic_black", p, 0.003)
    for yy in (0.62, 0.32, 0.02):
        k.span((X1 + 0.003, yy, 0.256), (X1 + 0.036, yy + 0.014, 0.289), "plastic_black", p, 0.003)


def _condensing_unit(k, p):
    kit = k.kit
    # Local axes: centred on the plinth, front towards the visitor.
    g = kit.group("unit", (2.41, -0.16, 0), parent=p)
    kit.box((0.98, 0.76, 0.10), (0, 0, 0), "concrete", g, 0.012)
    z = 0.112
    for y in (-0.30, 0.30):  # channel rails on rubber feet
        kit.prism([(y - 0.022, z), (y + 0.022, z), (y + 0.022, z + 0.05), (y - 0.022, z + 0.05)], 0.88, (-0.44, 0, 0), "paint_slate", g, "YZ", 0.004)
        for x in (-0.36, 0.36):
            kit.cylinder(0.026, 0.012, (x, y, z - 0.006), "rubber", g, "Z", 0.003, 32)
    z += 0.05
    k.span((-0.44, -0.33, z), (0.44, 0.33, z + 0.004), "paint_slate", g, 0.001)
    k.span((-0.44, -0.334, z - 0.02), (0.44, -0.330, z + 0.004), "paint_slate", g, 0.001)
    k.span((0.44, -0.334, z - 0.02), (0.444, 0.334, z + 0.004), "paint_slate", g, 0.001)
    z += 0.004
    # Condenser: finned block with its hairpins at the right-hand end, and a fan shroud before it.
    c0, c1, zt = 0.17, 0.30, z + 0.60
    k.boxes([((-0.42 + i * 0.006, c0, z + 0.02), (-0.4188 + i * 0.006, c1, zt - 0.01)) for i in range(int(0.80 / 0.006))], "steel", g, "fins")
    for x in (-0.425, 0.38):
        k.span((x, c0 - 0.012, z), (x + 0.004, c1 + 0.012, zt), "galvanised", g, 0.001)
    k.returns(0.383, (0.195, 0.235, 0.275), z + 0.03, zt - 0.05, 16, g, 0.0058)
    shroud = k.span((-0.43, c0 - 0.05, z), (0.386, c0 - 0.046, zt + 0.004), k.sheet, g, 0.0015)
    k.span((-0.43, c0 - 0.046, zt), (0.386, c1 + 0.014, zt + 0.004), k.sheet, g, 0.001)
    k.span((0.382, c0 - 0.046, z), (0.386, c0 - 0.013, zt), k.sheet, g, 0.001)
    fx, fz, r = -0.155, z + 0.315, 0.225
    kit.cut(shroud, kit.cylinder(r, 0.1, (fx, c0 - 0.05, fz), None, g, "Y", 0, 72, name="cutter"))
    k.fan((fx, c0 - 0.05, fz), r, g, 5, "steel", "plastic_black")
    k.screws([(x, c0 - 0.052, zz) for x in (-0.41, 0.366) for zz in (z + 0.05, z + 0.3, zt - 0.03)], "Y", g, 0.006)
    # Compressor: a welded steel pot.
    cx, cy = 0.25, -0.12
    prof = [(0.0, 0.0), (0.085, 0.0), (0.108, 0.012), (0.116, 0.035), (0.116, 0.155), (0.122, 0.158), (0.122, 0.172), (0.116, 0.175), (0.115, 0.25), (0.106, 0.288), (0.082, 0.318), (0.045, 0.334), (0.0, 0.338)]
    kit.lathe(prof, (cx, cy, z + 0.03), k.pot, g, "Z", 72)
    for a in range(45, 360, 90):
        fx1, fy1 = cx + 0.125 * math.cos(math.radians(a)), cy + 0.125 * math.sin(math.radians(a))
        kit.box((0.09, 0.034, 0.006), ((cx + fx1) / 2 + 0.03 * math.cos(math.radians(a)), (cy + fy1) / 2 + 0.03 * math.sin(math.radians(a)), z + 0.026), "steel_dark", g, 0.002, (0, 0, a))
        kit.cylinder(0.014, 0.026, (fx1, fy1, z + 0.013), "rubber", g, "Z", 0.004, 24)
        kit.cylinder(0.008, 0.012, (fx1, fy1, z + 0.038), "steel", g, "Z", 0.002, 6)
    k.span((cx - 0.045, cy - 0.158, z + 0.10), (cx + 0.045, cy - 0.105, z + 0.21), "plastic_black", g, 0.008, "terminal box")
    k.span((cx - 0.024, cy - 0.1595, z + 0.215), (cx + 0.03, cy - 0.1140, z + 0.2165), "steel", g, 0.0003)
    # Discharge up into the coil; suction back from the wall, insulated.
    kit.tube([(cx + 0.03, cy + 0.03, z + 0.35), (cx + 0.03, cy + 0.03, z + 0.45), (0.405, cy + 0.03, z + 0.45), (0.425, 0.20, z + 0.50), (0.425, 0.275, zt - 0.055), (0.384, 0.275, zt - 0.055)], 0.0075, "copper", g, 0.035)
    kit.tube([(cx - 0.05, cy, z + 0.345), (cx - 0.05, cy, z + 0.43), (0.095, cy + 0.02, z + 0.43), (0.095, cy + 0.02, z + 0.06), (0.02, 0.06, z + 0.045), (-0.455, 0.06, z + 0.045)], 0.013, "copper", g, 0.04)
    # Liquid receiver lying along the front, with its valve and pipe.
    ry, rz, rr = -0.235, z + 0.085, 0.062
    kit.lathe([(0.0, -0.20), (0.03, -0.196), (0.052, -0.18), (rr, -0.155), (rr, 0.155), (0.052, 0.18), (0.03, 0.196), (0.0, 0.20)], (-0.19, ry, rz), "paint_white", g, "X", 48)
    for x in (-0.30, -0.08):
        k.span((x - 0.012, ry - 0.05, z), (x + 0.012, ry + 0.05, rz - 0.04), "paint_slate", g, 0.002)
        kit.lathe([(rr + 0.001, -0.011), (rr + 0.003, -0.011), (rr + 0.003, 0.011), (rr + 0.001, 0.011)], (x, ry, rz), "steel", g, "X", 48)
    kit.cylinder(0.014, 0.035, (-0.05, ry, rz + 0.072), "steel", g, "Z", 0.003, 6)
    kit.cylinder(0.009, 0.05, (-0.05, ry, rz + 0.105), "steel", g, "Z", 0.002, 16)
    kit.tube([(-0.05, ry + 0.01, rz + 0.075), (-0.05, ry + 0.09, rz + 0.075), (-0.05, ry + 0.09, z + 0.02), (-0.455, ry + 0.09, z + 0.02)], 0.0065, "copper", g, 0.025)
    # Pressure switch on the shroud, joined to the pipes by a thin capillary.
    k.span((0.125, 0.065, z + 0.47), (0.195, 0.12, z + 0.565), "plastic_white", g, 0.005)
    k.span((0.137, 0.0635, z + 0.51), (0.183, 0.065, z + 0.55), "plastic_grey", g, 0.0005)
    kit.tube([(0.15, 0.09, z + 0.47), (0.15, 0.09, z + 0.40), (0.105, 0.0, z + 0.36), (0.095, cy + 0.033, z + 0.34)], 0.003, "copper", g, 0.03)
