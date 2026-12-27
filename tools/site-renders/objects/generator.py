"""A standby diesel generator set in its weather canopy, on a concrete slab.

Long axis along X: alternator and control panel at the left, engine in the middle,
radiator and fan at the right (+X) end. The canopy doors and the panel face -Y.
"""
import math

from objects import _fittings as fit

DECK, EAVES = 0.365, 1.34  # top of the base frame, underside of the roof
CRANK = 0.64
FAN_Z = 0.84


def _slab(kit, root):
    p = kit.part(root, "slab", (0, 0, -0.45))
    kit.box((2.62, 1.36, 0.10), (0, 0, 0), "concrete", p, bevel=0.012)


def _base(kit, root):
    p = kit.part(root, "base", (0, -0.1, -0.12))
    pads, plates = fit.Bits(), fit.Bits()
    for x in (-0.95, 0, 0.95):
        for y in (-0.42, 0.42):
            pads.box((x - 0.06, y - 0.045, 0.10), (x + 0.06, y + 0.045, 0.125))
    pads.make(kit, "pads", "rubber", p, bevel=0.004)

    skirt = kit.box((2.2, 0.95, DECK - 0.128), (0, 0, 0.125), "paint_slate", p, bevel=0.008)
    for x in (-0.38, 0.38):
        kit.cut(skirt, kit.box((0.25, 1.4, 0.095), (x, 0, 0.165), "paint_slate", p, bevel=0))
        for a, b in (((x - 0.137, 0.153), (x + 0.137, 0.165)), ((x - 0.137, 0.26), (x + 0.137, 0.272)),
                     ((x - 0.137, 0.165), (x - 0.125, 0.26)), ((x + 0.125, 0.165), (x + 0.137, 0.26))):
            plates.box((a[0], -0.484, a[1]), (b[0], -0.47, b[1]))
    plates.make(kit, "slot lips", "paint_slate", p, bevel=0.002)
    kit.box((2.215, 0.965, 0.014), (0, 0, DECK - 0.014), "paint_slate", p, bevel=0.004)

    feet = fit.Bits()
    for x in (-0.95, 0.95):
        feet.box((x - 0.05, -0.55, 0.10), (x + 0.05, -0.474, 0.108))
        feet.box((x - 0.05, -0.484, 0.108), (x + 0.05, -0.474, 0.20))
    for y in (-0.33, 0.33):
        feet.box((1.10, y - 0.05, 0.10), (1.176, y + 0.05, 0.108))
        feet.box((1.10, y - 0.05, 0.108), (1.11, y + 0.05, 0.20))
    feet.make(kit, "anchors", "galvanised", p, bevel=0.002)
    fit.screws(kit, p, [(x, -0.52, 0.108) for x in (-0.95, 0.95)] + [(1.145, y, 0.108) for y in (-0.33, 0.33)], face="top", r=0.012, out=0.014, sides=6)
    fit.screws(kit, p, [(x + d, -0.484, 0.165) for x in (-0.95, 0.95) for d in (-0.025, 0.025)], r=0.009, out=0.007, sides=6)

    # fuel filler, level gauge and drain, on the tank side
    kit.lathe([(0.0, 0.05), (0.03, 0.05), (0.036, 0.045), (0.036, 0.02), (0.026, 0.018), (0.026, 0.006), (0.045, 0.006), (0.045, 0)],
              (0.70, -0.475, 0.262), "plastic_black", p, axis="Y")
    kit.text("DIESEL", 0.034, (0.835, -0.4765, 0.262), "plastic_white", p, depth=0.0005)
    kit.cylinder(0.034, 0.012, (0.0, -0.48, 0.24), "chrome", p, axis="Y")
    kit.cylinder(0.028, 0.002, (0.0, -0.4865, 0.24), "plastic_white", p, axis="Y", bevel=0)
    kit.box((0.003, 0.001, 0.022), (0.004, -0.4882, 0.238), "plastic_black", p, bevel=0, rot=(0, 38, 0))
    kit.cylinder(0.012, 0.02, (0.98, -0.484, 0.155), "steel", p, axis="Y", sides=6)

    mounts = fit.Bits()
    for x in (-0.62, 0.42):
        mounts.box((x - 0.04, -0.33, DECK), (x + 0.04, 0.33, DECK + 0.045))
    mounts.make(kit, "bearers", "galvanised", p, bevel=0.004)
    for x in (-0.62, 0.42):
        for y in (-0.25, 0.25):
            kit.cylinder(0.034, 0.045, (x, y, DECK + 0.0675), "rubber", p, bevel=0.006)


def _back(kit, root):
    p = kit.part(root, "canopy_back", (0, 1.0, 0.1))
    kit.box((2.17, 0.03, EAVES - DECK), (-0.015, 0.46, DECK), "paint_gold", p, bevel=0.004)
    kit.box((0.03, 0.898, EAVES - DECK), (-1.085, -0.004, DECK), "paint_gold", p, bevel=0.004)
    foam = fit.Bits()  # the sound lining, in quilted panels
    for x in (-0.80, -0.27, 0.26, 0.79):
        for z in (0.40, 0.87):
            foam.box((x - 0.255, 0.42, z), (x + 0.255, 0.445, z + 0.455))
    foam.make(kit, "lining", kit.colour_mat("lining", "#565D6B", 0.95), p, bevel=0.01)


def _alternator(kit, root):
    p = kit.part(root, "alternator", (-0.75, 0, 0.0))
    body = kit.colour_mat("alternator_grey", "#A3ABB8", 0.42, 0.0, 0.2)
    prof = [(0.0, -0.80), (0.12, -0.80), (0.15, -0.785), (0.20, -0.78), (0.222, -0.76), (0.225, -0.69), (0.212, -0.685),
            (0.212, -0.30), (0.225, -0.295), (0.235, -0.27), (0.235, -0.17), (0.0, -0.17)]
    kit.lathe([(r, x) for r, x in prof], (0, 0, CRANK), body, p, axis="X")
    ribs, slots = fit.Bits(), fit.Bits()
    for i in range(36):
        a = 2 * math.pi * i / 36
        c, s = math.cos(a), math.sin(a)
        ribs.rod((-0.68, 0.213 * c, CRANK + 0.213 * s), (-0.305, 0.213 * c, CRANK + 0.213 * s), 0.006, 6)
        if i % 3:
            slots.rod((-0.255, 0.2345 * c, CRANK + 0.2345 * s), (-0.19, 0.2345 * c, CRANK + 0.2345 * s), 0.0055, 6)
            slots.rod((-0.745, 0.2235 * c, CRANK + 0.2235 * s), (-0.705, 0.2235 * c, CRANK + 0.2235 * s), 0.0055, 6)
    ribs.make(kit, "ribs", body, p)
    slots.make(kit, "vents", "plastic_black", p)
    for y in (-0.19, 0.19):
        kit.box((0.36, 0.09, 0.03), (-0.50, y, 0.455), body, p, bevel=0.006)
        kit.box((0.30, 0.035, 0.10), (-0.50, y * 0.92, 0.48), body, p, bevel=0.006)
    kit.box((0.34, 0.30, 0.15), (-0.50, -0.01, 0.845), "paint_slate", p, bevel=0.012)
    kit.box((0.355, 0.315, 0.012), (-0.50, -0.01, 0.995), "paint_slate", p, bevel=0.004)
    fit.screws(kit, p, [(-0.50 + sx * 0.155, -0.01 + sy * 0.135, 1.007) for sx in (-1, 1) for sy in (-1, 1)], face="top", r=0.007)
    fit.warning(kit, p, (-0.55, -0.161, 0.92), 0.075)
    fit.plate(kit, p, (-0.42, -0.161, 0.92), 0.10, 0.06)


def _belt(kit, parent, wheels, x, wide):
    """A drive belt stretched round pulleys given as (y, z, radius)."""
    pts = sorted({(round(y + r * math.cos(a), 5), round(z + r * math.sin(a), 5))
                  for y, z, r in wheels for a in (2 * math.pi * i / 48 for i in range(48))})

    def half(points):
        h = []
        for q in points:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]

    hull = half(pts) + half(pts[::-1])
    n = len(hull)
    v = [(x + dx, y, z) for dx in (-wide / 2, wide / 2) for y, z in hull]
    o = kit.add(kit.mesh("belt", v, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]), "belt", "rubber", parent)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness, s.offset = 0.007, 0


def _pulley(kit, parent, y, z, r, x):
    kit.lathe([(0, 0.016), (0.02, 0.016), (0.022, 0.006), (r * 0.72, 0.004), (r * 0.8, 0.013), (r, 0.015), (r, -0.015), (0, -0.015)],
              (x, y, z), "steel_dark", parent, axis="X")
    kit.cylinder(0.013, 0.012, (x + 0.02, y, z), "steel", parent, axis="X", sides=6, bevel=0.001)


def _engine(kit, root):
    p = kit.part(root, "engine", (0, 0, 0.62))
    paint = kit.colour_mat("engine_paint", "#7F8898", 0.4, 0.0, 0.25)
    alloy = kit.colour_mat("cast_alloy", "#C3C8CF", 0.5, 0.9)
    hot = kit.colour_mat("hot_iron", "#6B5A52", 0.72, 0.7)

    kit.lathe([(0, -0.16), (0.24, -0.16), (0.25, -0.15), (0.25, -0.08), (0.235, -0.06), (0, -0.06)], (0, 0, CRANK), paint, p, axis="X")
    kit.prism([(-0.13, 0.415), (0.13, 0.415), (0.165, 0.45), (0.165, 0.535), (-0.165, 0.535), (-0.165, 0.45)], 0.60, (-0.05, 0, 0), "plastic_black", p, plane="YZ", bevel=0.014)
    kit.prism([(-0.185, 0.537), (0.185, 0.537), (0.185, 0.70), (0.15, 0.745), (0.15, 0.90), (-0.15, 0.90), (-0.15, 0.745), (-0.185, 0.70)],
              0.62, (-0.06, 0, 0), paint, p, plane="YZ", bevel=0.01)
    ribs = fit.Bits()
    for x in (-0.03, 0.115, 0.26, 0.405, 0.53):
        ribs.box((x - 0.008, -0.166, 0.74), (x + 0.008, -0.14, 0.895))
        ribs.box((x - 0.007, -0.197, 0.55), (x + 0.007, -0.17, 0.69))
    ribs.box((-0.05, -0.196, 0.538), (0.55, -0.17, 0.552))
    ribs.make(kit, "block ribs", paint, p, bevel=0.004)
    for x in (0.043, 0.188, 0.333, 0.467):
        kit.lathe([(0, 0.0), (0.017, 0.001), (0.02, 0.005), (0.024, 0.005), (0.024, -0.004)], (x, -0.15, 0.82), "steel", p, axis="Y")
    fit.screws(kit, p, [(-0.03 + 0.056 * i, -0.185, 0.543) for i in range(11)], r=0.006, out=0.012, sides=6)

    kit.box((0.62, 0.30, 0.012), (0.25, 0, 0.90), "steel_dark", p, bevel=0.002)
    kit.box((0.61, 0.285, 0.10), (0.25, 0, 0.912), alloy, p, bevel=0.01)
    kit.box((0.58, 0.20, 0.075), (0.25, 0.02, 1.012), "plastic_black", p, bevel=0.028)
    kit.box((0.60, 0.225, 0.012), (0.25, 0.02, 1.012), "plastic_black", p, bevel=0.003)
    fit.screws(kit, p, [(-0.03 + 0.14 * i, -0.082, 1.024) for i in range(5)], face="top", r=0.007, out=0.01, sides=6)
    kit.cylinder(0.034, 0.03, (0.42, 0.02, 1.10), "paint_gold", p, bevel=0.006)
    kit.box((0.05, 0.012, 0.014), (0.42, 0.02, 1.113), "paint_gold", p, bevel=0.004)

    # exhaust manifold, turbo and silencer
    for x in (0.043, 0.188, 0.333, 0.467):
        kit.box((0.062, 0.012, 0.062), (x, -0.147, 0.928), hot, p, bevel=0.006)
        kit.tube([(x, -0.15, 0.96), (x, -0.215, 0.96), (x - 0.05, -0.23, 0.965)], 0.021, hot, p, bend=0.05)
    kit.cylinder(0.031, 0.50, (0.235, -0.228, 0.965), hot, p, axis="X", bevel=0.012)
    kit.lathe([(0, -0.045), (0.05, -0.045), (0.075, -0.03), (0.082, 0), (0.075, 0.03), (0.05, 0.045), (0, 0.045)], (-0.06, -0.228, 0.975), hot, p, axis="X", sides=48)
    kit.lathe([(0.03, -0.075), (0.036, -0.072), (0.036, -0.04), (0.068, -0.025), (0.075, 0), (0.068, 0.022), (0.03, 0.03)], (-0.135, -0.228, 0.975), alloy, p, axis="X", sides=48)
    kit.tube([(-0.05, -0.228, 1.03), (-0.05, -0.228, 1.15), (-0.12, 0.10, 1.16), (-0.24, 0.10, 1.16)], 0.027, hot, p, bend=0.08)
    can = [(0.03, 0.29), (0.03, 0.262), (0.07, 0.258), (0.085, 0.245), (0.088, 0.23), (0.084, 0.226), (0.084, -0.226), (0.088, -0.23), (0.085, -0.245), (0.07, -0.258), (0, -0.262)]
    kit.lathe([(r, h) for r, h in can], (-0.52, 0.10, 1.16), "steel", p, axis="X")
    kit.cylinder(0.032, 0.10, (-0.62, 0.10, 1.285), "steel", p)
    for x in (-0.68, -0.36):
        kit.lathe([(0.0845, -0.012), (0.091, -0.01), (0.091, 0.01), (0.0845, 0.012)], (x, 0.10, 1.16), "galvanised", p, axis="X")

    # air filter over the rocker cover
    kit.lathe([(0, 0.17), (0.055, 0.168), (0.075, 0.155), (0.08, 0.14), (0.08, 0.08), (0.075, 0.075), (0.075, -0.14), (0.06, -0.155), (0, -0.16)],
              (0.20, 0.09, 1.195), "plastic_black", p, axis="X")
    kit.lathe([(0.0755, -0.008), (0.08, -0.007), (0.08, 0.007), (0.0755, 0.008)], (0.10, 0.09, 1.195), "steel", p, axis="X")

    kit.tube([(0.04, 0.09, 1.195), (-0.01, 0.09, 1.19), (-0.03, 0.09, 1.06), (-0.16, -0.05, 1.02), (-0.25, -0.228, 0.975), (-0.19, -0.228, 0.975)], 0.03, "rubber", p, bend=0.05)
    for x in (0.10, 0.30):
        kit.box((0.03, 0.05, 0.05), (x, 0.09, 1.08), "galvanised", p, bevel=0.003)

    # filters, starter, injector pipes, dipstick
    kit.box((0.12, 0.06, 0.05), (0.255, -0.205, 0.715), alloy, p, bevel=0.01)
    for x, m in ((0.225, "paint_white"), (0.32, "paint_gold")):
        kit.lathe([(0, 0.0), (0.028, 0.002), (0.04, 0.016), (0.043, 0.03), (0.043, 0.135), (0.036, 0.142), (0, 0.142)], (x, -0.232, 0.575), m, p)
    kit.box((0.06, 0.05, 0.03), (0.32, -0.21, 0.715), alloy, p, bevel=0.006)
    kit.cylinder(0.048, 0.19, (0.03, -0.235, 0.60), "steel_dark", p, axis="X", bevel=0.008)
    kit.cylinder(0.027, 0.12, (0.045, -0.235, 0.675), "steel", p, axis="X", bevel=0.006)
    kit.cylinder(0.018, 0.025, (0.115, -0.235, 0.675), "copper", p, axis="X")
    kit.box((0.42, 0.028, 0.028), (0.25, -0.115, 1.04), "steel", p, bevel=0.006)
    for x in (0.043, 0.188, 0.333, 0.467):
        kit.tube([(x, -0.115, 1.055), (x, -0.115, 1.10), (x + 0.02, -0.075, 1.10), (x + 0.02, -0.055, 1.07)], 0.0045, "steel", p, bend=0.02)
        kit.cylinder(0.009, 0.016, (x, -0.115, 1.072), "copper", p, sides=6, bevel=0.001)
    kit.tube([(0.49, -0.20, 0.60), (0.49, -0.21, 0.86), (0.50, -0.19, 0.90)], 0.006, "steel", p, bend=0.05)
    kit.tube([(0.50, -0.19, 0.90), (0.485, -0.19, 0.925), (0.50, -0.19, 0.945), (0.515, -0.19, 0.925)], 0.005, "paint_gold", p, bend=0.012, closed=True)
    kit.tube([(0.13, -0.24, 0.675), (0.18, -0.21, 0.78), (0.52, -0.185, 0.79), (0.545, -0.19, 0.90)], 0.007, "rubber", p, bend=0.04)

    # front end: timing cover, pulleys, belt, charging alternator
    kit.prism(fit.rrect(0.34, 0.36, 0.05, 0, 0.72), 0.045, (0.56, 0, 0), alloy, p, plane="YZ", bevel=0.008)
    _pulley(kit, p, 0, 0.60, 0.085, 0.635)
    _pulley(kit, p, 0.02, 0.86, 0.068, 0.635)
    _pulley(kit, p, -0.21, 0.80, 0.034, 0.635)
    _belt(kit, p, [(0, 0.60, 0.085), (0.02, 0.86, 0.068), (-0.21, 0.80, 0.034)], 0.635, 0.022)
    kit.lathe([(0, 0.07), (0.045, 0.068), (0.058, 0.055), (0.06, -0.05), (0.045, -0.07), (0, -0.07)], (0.545, -0.21, 0.80), alloy, p, axis="X")

    feet = fit.Bits()
    for y in (-1, 1):
        feet.box((0.36, min(y * 0.29, y * 0.16), 0.458), (0.48, max(y * 0.29, y * 0.16), 0.472))
        feet.box((0.36, min(y * 0.20, y * 0.18), 0.472), (0.48, max(y * 0.20, y * 0.18), 0.60))
    feet.make(kit, "engine feet", "steel_dark", p, bevel=0.003)


def _radiator(kit, root):
    p = kit.part(root, "radiator", (0.75, 0, 0.0))
    black = "plastic_black"
    kit.box((0.05, 0.68, 0.70), (0.765, 0, 0.45), fit.recess(kit), p, bevel=0)
    fins, tubes = fit.Bits(), fit.Bits()
    for i in range(60):
        z = 0.46 + i * 0.0115
        fins.box((0.788, -0.33, z), (0.797, 0.33, z + 0.002))
    for i in range(34):
        y = -0.33 + i * 0.02
        tubes.box((0.787, y - 0.002, 0.45), (0.800, y + 0.002, 1.15))
    fins.make(kit, "fins", "steel_dark", p)
    tubes.make(kit, "tubes", "steel_dark", p)
    kit.box((0.10, 0.76, 0.075), (0.755, 0, 1.15), black, p, bevel=0.02)
    kit.box((0.10, 0.76, 0.055), (0.755, 0, 0.395), black, p, bevel=0.02)
    for y in (-0.36, 0.36):
        kit.box((0.09, 0.03, 0.72), (0.76, y, 0.44), "galvanised", p, bevel=0.004)
    kit.cylinder(0.026, 0.03, (0.755, -0.18, 1.235), "steel", p)
    kit.lathe([(0, 0.022), (0.026, 0.022), (0.036, 0.016), (0.036, 0), (0, 0)], (0.755, -0.18, 1.25), "chrome", p)

    shroud = kit.box((0.05, 0.80, 0.80), (0.835, 0, FAN_Z - 0.40), fit.recess(kit), p, bevel=0.012)
    kit.cut(shroud, kit.cylinder(0.342, 0.3, (0.84, 0, FAN_Z), black, p, axis="X", bevel=0, sides=96))
    kit.lathe([(0.342, -0.02), (0.342, 0.17), (0.35, 0.178), (0.358, 0.17), (0.358, 0.0)], (0.86, 0, FAN_Z), fit.recess(kit), p, axis="X", sides=96)
    fit.fan(kit, p, 0.33, 0.085, 7, 32, "paint_white", (0.955, 0, FAN_Z), fit.RIGHT, sweep=0.35, cover=0.78, hub_m=black, turn=12)
    fit.guard(kit, p, 0.352, "steel", (1.045, 0, FAN_Z), fit.RIGHT, rings=13, spokes=6, wire=0.0026, dome=0.035, eye=0.24)
    kit.cylinder(0.075, 0.004, (1.081, 0, FAN_Z), black, p, axis="X")
    kit.tube([(0.70, -0.22, 1.17), (0.64, -0.22, 1.17), (0.60, -0.10, 1.10), (0.585, -0.08, 0.98)], 0.024, "rubber", p, bend=0.06)
    fit.warning(kit, p, (0.861, -0.355, 1.20), 0.06, (0, 0, 90))


def _panel(kit, parent, m, size, x, z, y, holes=(), thick=0.02):
    """A flat front sheet with rounded openings given as (width, height, centre x, centre z)."""
    o = kit.prism(fit.rrect(*size, 0.012, x, z), thick, (0, y, 0), m, parent, bevel=0.004)
    for w, h, cx, cz in holes:
        kit.cut(o, kit.prism(fit.rrect(w, h, 0.02, cx, cz), 0.3, (0, y - 0.15, 0), m, parent, bevel=0))
    return o


def _end(kit, root):
    p = kit.part(root, "canopy_end", (1.25, 0, 0.0))
    sheet = kit.box((0.03, 0.95, EAVES - DECK), (1.085, 0, DECK), "paint_gold", p, bevel=0.005)
    kit.cut(sheet, kit.cylinder(0.375, 0.3, (1.085, 0, FAN_Z), "paint_gold", p, axis="X", bevel=0, sides=96))
    kit.lathe([(0.372, -0.02), (0.372, 0.008), (0.378, 0.013), (0.398, 0.013), (0.403, 0.008), (0.403, 0.0)], (1.099, 0, FAN_Z), "paint_slate", p, axis="X", sides=96)
    fit.screws(kit, p, [(1.112, 0.3875 * math.cos(a), FAN_Z + 0.3875 * math.sin(a)) for a in (math.pi * (k + 0.5) / 4 for k in range(8))], face="right", r=0.006)
    fit.screws(kit, p, [(1.10, y, z) for y in (-0.44, 0.44) for z in (0.40, 0.63, 1.07, 1.30)], face="right", r=0.007)


CELL = (0.44, 0.55, -0.81, 1.015)  # the control opening
DOORS = ((0.75, 0.875, -0.165, 0.852), (0.74, 0.875, 0.64, 0.852))


def _front(kit, root):
    p = kit.part(root, "canopy_front", (0, -1.0, 0.0))
    _panel(kit, p, "paint_gold", (2.17, EAVES - DECK), -0.015, (EAVES + DECK) / 2, -0.475, (CELL,) + DOORS)
    for w, h, x, z in DOORS:
        kit.prism(fit.rrect(w + 0.03, h + 0.03, 0.02, x, z), 0.012, (0, -0.455, 0), "rubber", p, bevel=0)
        kit.prism(fit.rrect(w - 0.014, h - 0.014, 0.015, x, z), 0.02, (0, -0.483, 0), "paint_gold", p, bevel=0.005)
        kit.prism(fit.rrect(w - 0.185, h - 0.12, 0.03, x, z), 0.006, (0, -0.4865, 0), "paint_gold", p, bevel=0.003)
        vents, dark = fit.Bits(), fit.Bits()
        for col in (-0.137, 0.137):
            for r in range(9):
                vents.louvre(x + col, 0.505 + r * 0.044, 0.24, 0.032, 0.017)
                dark.box((x + col - 0.105, -0.0012, 0.492 + r * 0.044), (x + col + 0.105, 0.001, 0.508 + r * 0.044))
        vents.make(kit, "louvres", "paint_gold", p, (0, -0.4865, 0))
        dark.make(kit, "louvre slots", "plastic_black", p, (0, -0.4865, 0))
    for side, (w, h, x, z) in zip((-1, 1), DOORS):
        for dz in (0.31, -0.02, -0.35):
            fit.hinge(kit, p, (x + side * w / 2, -0.483, z + dz))
        fit.latch(kit, p, (x - side * (w / 2 - 0.046), -0.483, 1.02))
    fit.warning(kit, p, (-0.165, -0.4865, 1.09), 0.12)
    fit.plate(kit, p, (0.64, -0.4865, 1.09), 0.15, 0.09)

    # gland plate under the controls, where the cables come out
    kit.prism(fit.rrect(0.34, 0.20, 0.012, -0.81, 0.56), 0.004, (0, -0.479, 0), "steel", p, bevel=0.001)
    fit.screws(kit, p, [(-0.81 + a * 0.15, -0.479, 0.56 + b * 0.08) for a in (-1, 1) for b in (-1, 1)], r=0.006)
    for x in (-0.91, -0.71):
        kit.cylinder(0.02, 0.012, (x, -0.484, 0.56), "plastic_black", p, axis="Y", sides=6, bevel=0.002)
    fit.screws(kit, p, [(x, -0.475, z) for x in (-1.08, 0.24, 1.045) for z in (0.40, 0.86, 1.31)], r=0.006)


def _controls(kit, root):
    # Painted before the canopy front, which hides its sides, so nothing may stand out of its opening at the edges.
    p = kit.part(root, "controls", (-0.9, -0.35, 0.25))
    w, h, x, z = CELL
    kit.box((w - 0.012, 0.012, h - 0.012), (x, -0.375, z - h / 2 + 0.006), "panel_white", p, bevel=0.002)
    sides = fit.Bits()
    a, b, lo, hi = x - w / 2 + 0.004, x + w / 2 - 0.004, z - h / 2 + 0.004, z + h / 2 - 0.004
    sides.box((a, -0.475, lo), (a + 0.004, -0.37, hi))
    sides.box((b - 0.004, -0.475, lo), (b, -0.37, hi))
    sides.box((a, -0.475, lo), (b, -0.37, lo + 0.004))
    sides.box((a, -0.475, hi - 0.004), (b, -0.37, hi))
    sides.make(kit, "box sides", "plastic_grey", p)

    # behind the window: controller and its buttons
    kit.prism(fit.rrect(0.27, 0.21, 0.014, x, 1.12), 0.022, (0, -0.403, 0), "plastic_black", p, bevel=0.004)
    kit.prism(fit.rrect(0.165, 0.095, 0.004, x - 0.03, 1.155), 0.003, (0, -0.4045, 0), kit.glow("panel_screen", "#CFE0EE", 1.1), p, bevel=0)
    trace = fit.Bits()
    for i, long in enumerate((0.13, 0.09, 0.11, 0.06)):
        trace.box((x - 0.10, -0.4052, 1.182 - i * 0.02), (x - 0.10 + long, -0.4044, 1.188 - i * 0.02))
    trace.make(kit, "screen lines", "paint_slate", p)
    for i, m in enumerate(("plastic_grey", "plastic_grey", "paint_gold", "plastic_white")):
        kit.cylinder(0.013, 0.008, (x - 0.095 + i * 0.045, -0.406, 1.06), m, p, axis="Y", bevel=0.002)
    for i in range(3):
        kit.cylinder(0.009, 0.006, (x + 0.095, -0.405, 1.185 - i * 0.03), "plastic_grey", p, axis="Y", bevel=0.0015)

    frame = kit.prism(fit.rrect(w - 0.012, 0.365, 0.016, x, 1.1), 0.022, (0, -0.477, 0), "plastic_black", p, bevel=0.005)
    kit.cut(frame, kit.prism(fit.rrect(w - 0.085, 0.29, 0.014, x, 1.1), 0.2, (0, -0.55, 0), "plastic_black", p, bevel=0))
    fit.window(kit, p, w - 0.075, 0.30, (x, -0.466, 1.1))
    kit.box((0.02, 0.016, 0.07), (x + w / 2 - 0.026, -0.484, 1.065), "chrome", p, bevel=0.005)

    # below it: the switch and the emergency stop
    kit.prism(fit.rrect(w - 0.012, 0.165, 0.014, x, 0.8305), 0.02, (0, -0.477, 0), "paint_slate", p, bevel=0.004)
    kit.cylinder(0.05, 0.006, (x + 0.12, -0.479, 0.83), kit.colour_mat("sign_yellow", "#FFD21F", 0.4), p, axis="Y", bevel=0.001)
    kit.cylinder(0.018, 0.03, (x + 0.12, -0.492, 0.83), "plastic_black", p, axis="Y")
    kit.lathe([(0, 0.022), (0.02, 0.021), (0.032, 0.015), (0.034, 0.008), (0.03, 0.0), (0, 0.0)], (x + 0.12, -0.504, 0.83), kit.colour_mat("stop_red", kit.RED, 0.35, 0, 0.3), p, axis="Y")
    kit.cylinder(0.024, 0.01, (x - 0.02, -0.481, 0.83), "chrome", p, axis="Y")
    kit.box((0.01, 0.02, 0.034), (x - 0.02, -0.494, 0.813), "plastic_black", p, bevel=0.003)
    kit.prism(fit.rrect(0.055, 0.085, 0.006, x - 0.135, 0.82), 0.01, (0, -0.485, 0), "plastic_black", p, bevel=0.002)
    kit.box((0.022, 0.018, 0.026), (x - 0.135, -0.494, 0.825), "plastic_white", p, bevel=0.003)
    kit.text("MAIN", 0.02, (x - 0.135, -0.4776, 0.886), "plastic_white", p, depth=0.0004)


def _cable(kit, root):
    p = kit.part(root, "cable", (0.1, -0.7, 0.0))
    x = -0.81
    kit.cylinder(0.031, 0.016, (x, -0.489, 0.56), "plastic_black", p, axis="Y", sides=6, bevel=0.002)
    kit.lathe([(0.017, 0.045), (0.022, 0.042), (0.027, 0.02), (0.027, 0.0)], (x, -0.497, 0.56), "plastic_black", p, axis="Y")
    kit.tube([(x, -0.49, 0.56), (x, -0.60, 0.555), (x + 0.02, -0.625, 0.118), (x + 0.24, -0.635, 0.118), (-0.15, -0.585, 0.118), (0.25, -0.62, 0.118), (0.44, -0.70, 0.112),
              (0.56, -0.79, 0.0185), (0.78, -0.90, 0.0185), (1.02, -0.88, 0.0185)], 0.0165, "cable_gold", p, bend=0.16)
    g = kit.group("coupler", (1.02, -0.88, 0.040), (0, 0, 5), p)
    kit.lathe([(0.017, -0.03), (0.024, -0.028), (0.028, 0.0), (0.038, 0.02), (0.038, 0.10), (0.046, 0.105), (0.046, 0.13), (0.04, 0.135), (0.04, 0.175), (0.034, 0.175), (0.034, 0.14), (0, 0.14)],
              (0, 0, 0), "plastic_black", g, axis="X")


def _roof(kit, root):
    p = kit.part(root, "roof", (0, 0, 0.95))
    z = EAVES
    outline = [(-0.492, z), (0.492, z), (0.492, z + 0.045), (0.40, z + 0.11), (-0.40, z + 0.11), (-0.492, z + 0.045)]
    kit.prism(outline, 2.24, (-1.12, 0, 0), "paint_slate", p, plane="YZ", bevel=0.01)
    seams = fit.Bits()
    for x in (-0.38, 0.36):
        seams.box((x - 0.02, -0.38, z + 0.108), (x + 0.02, 0.38, z + 0.116))
    seams.make(kit, "seams", "paint_slate", p, bevel=0.003)
    fit.screws(kit, p, [(x, -0.492, z + 0.022) for x in (-1.05, -0.75, -0.45, -0.15, 0.15, 0.45, 0.75, 1.05)], r=0.007)
    fit.screws(kit, p, [(1.12, y, z + 0.022) for y in (-0.4, 0, 0.4)], face="right", r=0.007)
    kit.box((0.24, 0.17, 0.008), (0.82, -0.20, z + 0.11), "paint_slate", p, bevel=0.003)  # over the radiator cap
    kit.box((0.05, 0.016, 0.016), (0.82, -0.265, z + 0.118), "plastic_black", p, bevel=0.004)
    fit.screws(kit, p, [(0.82 + a * 0.10, -0.20 + b * 0.065, z + 0.118) for a in (-1, 1) for b in (-1, 1)], face="top", r=0.007)
    for x in (-0.86, 0.62):  # lifting eyes
        kit.box((0.12, 0.08, 0.01), (x, 0, z + 0.11), "galvanised", p, bevel=0.002)
        fit.screws(kit, p, [(x + a * 0.043, b * 0.025, z + 0.12) for a in (-1, 1) for b in (-1, 1)], face="top", r=0.008, out=0.008, sides=6)
        kit.tube([(x - 0.028, 0, z + 0.115), (x - 0.028, 0, z + 0.175), (x + 0.028, 0, z + 0.175), (x + 0.028, 0, z + 0.115)], 0.009, "galvanised", p, bend=0.028)

    ex, ey, top = -0.62, 0.10, z + 0.30  # exhaust, over the silencer
    kit.lathe([(0.075, 0.0), (0.075, 0.006), (0.052, 0.012), (0.045, 0.03), (0.0365, 0.034)], (ex, ey, z + 0.11), "steel_dark", p)
    kit.lathe([(0.036, 0.0), (0.036, top - z - 0.11), (0.032, top - z - 0.11), (0.032, 0.05)], (ex, ey, z + 0.11), "steel", p)
    cap = kit.group("rain cap", (ex - 0.045, ey, top + 0.004), (0, -28, 0), p)
    kit.lathe([(0, 0.006), (0.04, 0.005), (0.047, 0.0), (0.047, -0.006), (0.043, -0.006), (0.043, -0.001), (0, 0.001)], (0.045, 0, 0), "steel", cap)
    kit.cylinder(0.006, 0.06, (0, 0, 0), "steel_dark", cap, axis="Y")
    kit.box((0.045, 0.02, 0.008), (-0.03, 0, -0.012), "steel_dark", cap, bevel=0.002)
    kit.lathe([(0.0365, -0.012), (0.042, -0.011), (0.042, 0.011), (0.0365, 0.012)], (ex, ey, top - 0.03), "steel_dark", p)


def build(kit):
    root = kit.group("generator")
    for make in (_slab, _base, _back, _alternator, _engine, _radiator, _end, _controls, _front, _cable, _roof):
        make(kit, root)
    return root
