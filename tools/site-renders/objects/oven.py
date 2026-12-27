"""An electric convection oven on an open stand, lit inside, with bread rolls baking."""
import math
import random

from mathutils import Vector, noise

from objects import _fittings as fit
from objects import _kitchen as k
from objects import _plant as p

CX = -0.085  # middle of the baking chamber; the controls take up the right-hand side
BASE, TOP = 0.765, 1.585
LEVELS = [0.872 + i * 0.127 for i in range(5)]


def roll(kit, parent, seed, r=0.0475, h=0.05):
    """One bread roll: domed, a little lopsided, tucked under at the bottom."""
    v, f, rings, sides = [], [], 18, 32
    off = Vector((seed * 7.3, seed * 3.1, 0))
    mid = h * 0.34
    for i in range(rings + 1):
        a = math.radians(148) * i / rings
        up = (h - mid) * math.cos(a) if a < math.pi / 2 else mid * 1.25 * math.cos(a)
        out = r * math.sin(a) ** 0.8  # flatter on top than a ball
        for j in range(sides):
            b = 2 * math.pi * j / sides
            q = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
            s = 1 + 0.13 * noise.noise(q * 1.3 + off) + 0.05 * noise.noise(q * 3.5 + off)
            v.append((math.cos(b) * out * s, math.sin(b) * out * s, max(0, mid + up * s)))
    f = [(i * sides + j, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for i in range(rings) for j in range(sides)]
    f.append(tuple(rings * sides + j for j in reversed(range(sides))))
    o = kit.add(kit.mesh("roll", v, f), "roll", k.crust(kit), parent, (0, 0, -50))
    o.hide_render = True
    return o


def wheel(kit, parent, r, depth):
    """A centrifugal fan wheel facing +Z: curved blades between a disc and a ring."""
    kit.cylinder(r, 0.002, (0, 0, 0), "steel", parent, bevel=0, sides=72)
    kit.lathe([(r * 0.72, depth), (r, depth), (r, depth + 0.002), (r * 0.72, depth + 0.002)], m="steel", parent=parent)
    b = fit.Bits()
    for i in range(26):
        a = 2 * math.pi * i / 26
        pts = [(r * t * math.cos(a + 0.35 * (1 - t) * 2), r * t * math.sin(a + 0.35 * (1 - t) * 2)) for t in (0.7, 0.8, 0.9, 0.99)]
        b.put([(x, y, z) for z in (0.001, depth) for x, y in pts], [(j, j + 1, j + 5, j + 4) for j in range(3)])
    b.make(kit, "blades", "steel", parent)
    kit.lathe([(0, 0.022), (0.018, 0.022), (0.024, 0.016), (0.026, 0.001)], m="steel_dark", parent=parent)


def build(kit):
    root = kit.group("oven")
    rng = random.Random(11)
    steel = k.brushed(kit)
    satin = k.brushed(kit, "satin", "#CBC9C6", 0.34, 0.0, 0.05)  # tube and angle, no sheet grain
    bright = k.brushed(kit, "bright", "#D3D2CF", 0.24, 0.03, 0.06)

    # ------------------------------------------------ stand
    s = kit.part(root, "stand", (0, 0, -0.55))
    for x in (-0.415, 0.415):
        for y in (-0.31, 0.33):
            kit.box((0.04, 0.04, 0.675), (x, y, 0.045), satin, s, bevel=0.005)
            k.foot(kit, s, x, y, 0.046)
        for z in (0.12, 0.7):
            kit.box((0.03, 0.6, 0.03), (x, 0.01, z), satin, s, bevel=0.004)
    for y in (-0.31, 0.33):
        kit.box((0.79, 0.03, 0.04), (0, y, 0.69), satin, s, bevel=0.004)
    kit.box((0.79, 0.03, 0.03), (0, 0.33, 0.12), satin, s, bevel=0.004)
    kit.box((0.868, 0.68, 0.012), (0, 0.01, 0.73), satin, s, bevel=0.003)
    kit.box((0.77, 0.6, 0.004), (0, 0.01, 0.15), satin, s, bevel=0.0015)
    runs = [0.215 + i * 0.075 for i in range(6)]
    for side in (-1, 1):
        for y in (-0.22, 0.24):
            kit.box((0.022, 0.018, 0.54), (side * 0.37, y, 0.152), satin, s, bevel=0.002)
        for z in runs:
            kit.box((0.002, 0.6, 0.02), (side * 0.358, 0.01, z), satin, s, bevel=0.0008)
            kit.box((0.034, 0.6, 0.002), (side * 0.342, 0.01, z), satin, s, bevel=0.0008)
    for i, y in ((0, 0.0), (2, -0.012), (3, 0.008)):
        k.tray(kit, s, 0.7, 0.53, 0.022, (0.002, y, runs[i] + 0.0025))

    # ------------------------------------------------ floor pan, back and left side
    c = kit.part(root, "chassis", (0, 0.75, 0))
    kit.box((0.892, 0.72, 0.012), (0, 0.012, BASE), "galvanised", c, bevel=0.002)
    kit.box((0.892, 0.004, 0.8), (0, 0.376, BASE + 0.012), "galvanised", c, bevel=0.001)
    kit.box((0.003, 0.734, 0.812), (-0.4485, 0.011, BASE), steel, c, bevel=0.001)
    for x in (-0.38, 0.38):
        for y in (-0.3, 0.32):
            kit.cylinder(0.022, 0.022, (x, y, 0.7535), "rubber", c)

    # ------------------------------------------------ fan, motor and ring element
    e = kit.part(root, "fan", (-1.0, 0.7, 0.3))
    turned = kit.group("facing", (CX, 0.2, 1.18), (90, 0, 0), e)
    kit.prism(fit.rrect(0.56, 0.64, 0.02), 0.003, (0, 0, -0.002), bright, turned, "XY", 0.001)
    wheel(kit, kit.group("wheel", (0, 0, 0.022), parent=turned), 0.135, 0.05)
    kit.cylinder(0.062, 0.115, (0, 0, -0.065), "steel_dark", turned, bevel=0.012)
    for i in range(7):
        kit.cylinder(0.067, 0.004, (0, 0, -0.022 - i * 0.014), "steel_dark", turned, bevel=0.001)
    kit.box((0.05, 0.03, 0.06), (0, 0.075, -0.09), "plastic_grey", turned, bevel=0.004)
    hot = kit.colour_mat("element", "#6A5145", 0.42, 0.85)
    for r, z in ((0.178, 0.03), (0.178, 0.052), (0.196, 0.041)):
        arc = [math.radians(-84 + 348 * i / 60) for i in range(61)]
        kit.tube([(r * math.cos(a), r * math.sin(a), z) for a in arc], 0.0042, hot, turned, 0.004, "element")
        for a in (arc[0], arc[-1]):
            kit.tube([(r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), 0.002)], 0.0042, hot, turned, name="element")
    p.boxes(kit, [(x, y, 0.001, 0.012, 0.03, 0.055) for x, y in ((-0.19, 0.0), (0.19, 0.0), (0, 0.19))], "steel", turned, "clips")
    fit.screws(kit, turned, [(sx * 0.265, sy * u, 0.001) for sx in (-1, 1) for sy in (-1, 1) for u in (0.05, 0.3)], face="top", r=0.005)

    # ------------------------------------------------ baking chamber, racks, trays, bread
    v = kit.part(root, "cavity", (0, -0.75, 0))
    z0, z1, w = 0.83, 1.53, 0.6
    for x in (-1, 1):
        kit.box((0.003, 0.55, z1 - z0), (CX + x * w / 2, -0.08, z0), bright, v, bevel=0.001)
    for z in (z0, z1 - 0.003):
        kit.box((w, 0.55, 0.003), (CX, -0.08, z), bright, v, bevel=0.001)
    baffle = kit.box((w - 0.05, 0.003, 0.66), (CX, 0.108, z0 + 0.02), bright, v, bevel=0.001)
    kit.cut(baffle, kit.cylinder(0.098, 0.02, (CX, 0.108, 1.18), None, v, "Y", 0))
    fit.guard(kit, v, 0.1, "steel", (CX, 0.106, 1.18), fit.FRONT, rings=9, wire=0.0014, dome=0.008)
    slots = [(CX + sx * (0.225 + 0.012 * j), 0.1063, 0.9 + 0.045 * i, 0.005, 0.0006, 0.03) for sx in (-1, 1) for j in (0, 1) for i in range(12)]
    p.boxes(kit, slots, "plastic_black", v, "slots")
    lamp = kit.glow("oven_lamp", "#FFD9A8", 12)
    for x in (-1, 1):
        at = CX + x * (w / 2 - 0.004)
        kit.box((0.005, 0.05, 0.5), (at, -0.3, 0.93), "steel", v, bevel=0.002)
        kit.box((0.004, 0.015, 0.4), (at - x * 0.004, -0.3, 0.98), lamp, v, bevel=0.0015)
    kit.box((0.5, 0.045, 0.006), (CX, -0.31, 1.517), lamp, v, bevel=0.002)  # out of sight above the glass
    kit.box((0.5, 0.045, 0.006), (CX, 0.06, 1.519), lamp, v, bevel=0.002)
    wires = fit.Bits()
    for x in (-1, 1):
        at = CX + x * 0.284
        for y in (-0.262, -0.09, 0.07):
            wires.rod((at, y, 0.84), (at, y, 1.49), 0.0032)
        for z in LEVELS:
            for dz in (-0.0055, 0.022):
                wires.rod((at - x * 0.006, -0.31, z + dz), (at - x * 0.006, 0.09, z + dz), 0.003)
    for z in LEVELS:
        for y in (-0.315, -0.1, 0.085):
            wires.rod((CX - 0.283, y, z), (CX + 0.283, y, z), 0.0032)
        for i in range(21):
            x = CX + (i - 10) * 0.0265
            wires.rod((x, -0.317, z + 0.0042), (x, 0.087, z + 0.0042), 0.0014, 6)
    wires.make(kit, "racks", "chrome", v)
    protos = [roll(kit, v, i) for i in range(7)]
    spots = []
    for n, z in enumerate(LEVELS):
        k.tray(kit, v, 0.52, 0.385, 0.018, (CX, -0.115 + rng.uniform(-0.006, 0.004), z + 0.007))
        for i in range(5):
            for j in range(4):
                size = rng.uniform(0.94, 1.06)
                at = (CX + (i - 2) * 0.0945 + rng.uniform(-1, 1) * 0.003, -0.115 + (j - 1.5) * 0.089 + rng.uniform(-1, 1) * 0.003, z + 0.0085)
                spots.append((rng.randrange(7), at, (0, 0, rng.uniform(0, 360)), (size, size * rng.uniform(0.96, 1.04), size * rng.uniform(0.92, 1.1))))
    k.copies(kit, protos, spots, v)

    # ------------------------------------------------ insulation over the top and the right side
    j = kit.part(root, "insulation", (0.3, 0, 0.65))
    fluff = k.wool(kit)
    kit.box((0.046, 0.53, 0.695), (0.2435, -0.075, 0.832), fluff, j, bevel=0.012)
    kit.box((0.655, 0.53, 0.04), (-0.0575, -0.075, 1.533), fluff, j, bevel=0.012)
    for y in (-0.24, 0.09):
        kit.box((0.0012, 0.025, 0.69), (0.2676, y, 0.835), "steel", j, bevel=0)
        kit.box((0.64, 0.025, 0.0012), (-0.058, y, 1.5735), "steel", j, bevel=0)

    # ------------------------------------------------ control strip and the board behind it
    q = kit.part(root, "controls", (0, -0.9, 0))
    x = 0.3645
    kit.box((0.156, 0.012, 0.742), (x, -0.366, 0.802), steel, q, bevel=0.0025)
    kit.prism(fit.rrect(0.122, 0.2, 0.006), 0.003, (x, -0.375, 1.405), kit.colour_mat("dark_glass", "#0B0C10", 0.16, coat=1.0), q, bevel=0.001)
    k.knob(kit, q, (x, -0.372, 1.225), 0.027)
    for i in range(3):
        for sx in (-1, 1):
            z = 1.13 - i * 0.043
            kit.prism(fit.rrect(0.042, 0.026, 0.005), 0.004, (x + sx * 0.028, -0.376, z), "plastic_black", q, bevel=0.0015)
            kit.box((0.014, 0.0004, 0.0018), (x + sx * 0.028, -0.3763, z), "plastic_grey", q, bevel=0)
    kit.cylinder(0.0035, 0.003, (x + 0.049, -0.373, 1.283), kit.glow("oven_run", kit.GOLD, 5), q, "Y", 0.001, 16)
    fit.screws(kit, q, [(x + sx * 0.07, -0.372, z) for sx in (-1, 1) for z in (0.815, 1.532)], r=0.0035, out=0.0015)
    kit.box((0.003, 0.2, 0.44), (0.33, -0.258, 0.98), "galvanised", q, bevel=0.001)
    board(kit, kit.group("board", (0.345, -0.255, 1.2), (0, 0, 90), q))

    # ------------------------------------------------ outer casing
    a = kit.part(root, "casing", (0.95, 0, 0.3))
    kit.box((0.003, 0.734, 0.812), (0.4485, 0.011, BASE), steel, a, bevel=0.001)
    kit.box((0.906, 0.748, 0.022), (0, 0.009, TOP - 0.008), steel, a, bevel=0.0035)
    kit.box((0.9, 0.008, 0.03), (0, -0.362, 1.546), steel, a, bevel=0.002)
    kit.box((0.9, 0.008, 0.034), (0, -0.362, BASE), steel, a, bevel=0.002)
    kit.box((0.064, 0.008, 0.747), (-0.418, -0.362, 0.799), steel, a, bevel=0.002)
    kit.box((0.07, 0.008, 0.747), (0.249, -0.362, 0.799), steel, a, bevel=0.002)
    kit.prism([(-0.366, 0.789), (-0.432, 0.789), (-0.436, 0.797), (-0.438, 0.797), (-0.434, 0.784), (-0.366, 0.774)], 0.71, (CX - 0.357, 0, 0), steel, a, "YZ", 0.001)
    side = kit.group("side", (0.45, 0.01, 0), (0, 0, 90), a)
    vents = fit.Bits()
    for i in range(9):
        for sx in (-1, 1):
            vents.louvre(sx * 0.105 + 0.1, 0.86 + i * 0.026, 0.19, 0.015, 0.009)
    vents.make(kit, "louvres", steel, side)
    for i in range(9):
        for sx in (-1, 1):
            kit.box((0.18, 0.0006, 0.004), (sx * 0.105 + 0.1, -0.0002, 0.8565 + i * 0.026), "plastic_black", side, bevel=0)
    fit.screws(kit, side, [(sx, 0, z) for sx in (-0.345, 0.345) for z in (0.79, 1.17, 1.55)] + [(0, 0, 1.55), (0, 0, 0.79)], r=0.005, out=0.002)
    fit.plate(kit, side, (0.24, 0, 1.44), 0.09, 0.055)
    fit.warning(kit, side, (0.13, 0, 1.44), 0.055)
    kit.cylinder(0.045, 0.004, (0.09, 0.2, TOP + 0.016), steel, a, bevel=0.001)
    kit.lathe([(0.027, 0.0), (0.027, 0.042), (0.0285, 0.043), (0.0285, 0.0)], (0.09, 0.2, TOP + 0.014), steel, a)
    for i in range(3):
        t = 2 * math.pi * i / 3 + 0.4
        kit.box((0.005, 0.002, 0.026), (0.09 + 0.029 * math.cos(t), 0.2 + 0.029 * math.sin(t), TOP + 0.045), steel, a, bevel=0)
    kit.lathe([(0, 0.014), (0.02, 0.0125), (0.046, 0.002), (0.046, 0), (0, 0.006)], (0.09, 0.2, TOP + 0.069), steel, a)

    # ------------------------------------------------ glass door
    d = kit.part(root, "door", (-0.2, -1.35, 0))
    door(kit, d, steel)
    k.reflector(kit, 1.2)
    return root


def board(kit, g):
    """The control electronics, facing -Y in its own space: relays, capacitors, plugs, a heat sink."""
    kit.box((0.18, 0.0016, 0.4), (0, 0, -0.2), kit.colour_mat("pcb", "#1F5A40", 0.4, coat=0.3), g, bevel=0)
    relay, cap = kit.colour_mat("relay", "#2C5D92", 0.4), kit.colour_mat("cap", "#22252E", 0.35)
    p.boxes(kit, [(-0.065 + i * 0.026, -0.0105, 0.13, 0.021, 0.02, 0.03) for i in range(6)], relay, g, "relays", bevel=0.001)
    p.boxes(kit, [(-0.066 + i * 0.022, -0.0085, -0.19, 0.018, 0.016, 0.02) for i in range(7)], "plastic_white", g, "plugs", bevel=0.001)
    p.boxes(kit, [(0.05 + i * 0.006, -0.0155, 0.0, 0.0016, 0.03, 0.09) for i in range(6)] + [(0.065, -0.0035, 0.0, 0.034, 0.005, 0.09)], "steel", g, "sink")
    p.boxes(kit, [(-0.04, -0.003, 0.02, 0.034, 0.004, 0.034), (0.005, -0.0025, 0.055, 0.016, 0.003, 0.012), (-0.045, -0.0025, -0.04, 0.02, 0.003, 0.01), (0.012, -0.0025, -0.055, 0.03, 0.003, 0.012)], "plastic_black", g, "chips")
    p.boxes(kit, [(-0.075 + (i * 37 % 150) / 1000, -0.0015, -0.15 + (i * 53 % 260) / 1000, 0.003, 0.0016, 0.0018) for i in range(60)], "plastic_grey", g, "small")
    for x, z, r, h in ((-0.06, -0.11, 0.011, 0.03), (-0.03, -0.11, 0.011, 0.03), (0.0, -0.115, 0.008, 0.022), (0.02, -0.115, 0.008, 0.022)):
        kit.cylinder(r, h, (x, -h / 2, z), cap, g, "Y", 0.0015, 28)
        kit.cylinder(r * 0.85, 0.0004, (x, -h - 0.0001, z), "steel", g, "Y", 0, 28)
    kit.box((0.045, 0.034, 0.05), (0.058, -0.018, -0.14), "paint_gold", g, bevel=0.002)
    for i, z in enumerate((-0.19, -0.18)):
        kit.tube([(0.066 - i * 0.02, -0.018, z), (0.066 - i * 0.02, -0.018, -0.225), (0.1, -0.012, -0.235)], 0.0022, ("cable_gold", "rubber")[i], g, 0.015)


def door(kit, d, steel):
    w, h, zb, y = 0.718, 0.744, 0.8, -0.401
    g = kit.group("door", (-0.0875, y, zb), parent=d)
    f, t = 0.052, 0.056
    for x in (-1, 1):
        kit.box((f, t, h), (x * (w - f) / 2, 0, 0), steel, g, bevel=0.004)
    for z in (0, h - f):
        kit.box((w - 2 * f - 0.001, t - 0.001, f), (0, 0, z), steel, g, bevel=0.003)
    iw, ih = w - 2 * f, h - 2 * f
    black = kit.colour_mat("frit", "#0E0F13", 0.12, coat=0.6)
    for x in (-1, 1):
        kit.box((0.02, 0.003, ih), (x * (iw - 0.02) / 2, -0.0215, f), black, g, bevel=0)
    for z in (f, f + ih - 0.02):
        kit.box((iw - 0.04, 0.003, 0.02), (0, -0.0215, z), black, g, bevel=0)
    fit.window(kit, g, iw, ih, (0, -0.0245, h / 2))
    # The inner pane only tints: a second mirror makes the glass speckled when it is drawn alone.
    inner = fit.window(kit, g, iw, ih, (0, 0.017, h / 2))
    inner.data.materials[0] = k.tint(kit)
    seal = [(0, t / 2 + 0.003, z, w - 0.05, 0.007, 0.012) for z in (0.03, h - 0.042)] + [(x * (w / 2 - 0.031), t / 2 + 0.003, 0.03, 0.012, 0.007, h - 0.06) for x in (-1, 1)]
    p.boxes(kit, seal, "rubber", g, "gasket")
    hx, out = w / 2 - f / 2, -0.078
    kit.tube([(hx, -t / 2, 0.17), (hx, out, 0.17), (hx, out, h - 0.17), (hx, -t / 2, h - 0.17)], 0.0115, "steel", g, 0.03)
    kit.lathe([(0.0115, 0), (0.0165, 0.002), (0.0178, 0.012), (0.0172, 0.14), (0.0178, 0.288), (0.0165, 0.298), (0.0115, 0.3)], (hx, out, h / 2 - 0.15), "plastic_black", g, sides=40)
    for z in (0.17, h - 0.17):
        kit.cylinder(0.019, 0.005, (hx, -t / 2 - 0.0025, z), "steel", g, "Y", 0.0015)
    for z in (-0.003, h - 0.045):
        kit.box((0.024, 0.016, 0.044), (-w / 2 + 0.016, -t / 2 - 0.006, z), "steel", g, bevel=0.003)
