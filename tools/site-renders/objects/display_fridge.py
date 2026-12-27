"""A two-door upright glass-door display fridge, as in a shop."""
import random

from objects import _plant as p

W, X = 1.25, 0.585  # outside width, inside half width
FLOOR, CEIL = 0.365, 1.735
LEVELS = (0.385, 0.695, 0.98, 1.22, 1.45)


def shelf(kit, parent, z):
    """A wire shelf with a price rail on its front edge."""
    n = 45
    p.boxes(kit, [((i - (n - 1) / 2) * 0.0255, 0.025, z - 0.004, 0.0032, 0.55, 0.0032) for i in range(n)], "steel", parent, "wires")
    for y in (-0.25, -0.05, 0.13, 0.3):
        kit.cylinder(0.0035, 2 * X - 0.03, (0, y, z - 0.008), "steel", parent, "X", 0, 10)
    kit.box((2 * X - 0.03, 0.003, 0.034), (0, -0.257, z - 0.03), "plastic_grey", parent, bevel=0.001, rot=(-12, 0, 0))
    kit.box((2 * X - 0.03, 0.007, 0.004), (0, -0.2575, z - 0.032), "steel", parent, bevel=0.001)
    kit.box((2 * X - 0.03, 0.007, 0.004), (0, -0.2505, z + 0.002), "steel", parent, bevel=0.001)


def wall(kit, parent, x):
    """One side of the cabinet, notched at the top where the header sits."""
    kit.prism([(-0.315, 0.07), (0.375, 0.07), (0.375, 2.03), (-0.245, 2.03), (-0.245, 1.765), (-0.315, 1.765)], 0.04, (x, 0, 0), "paint_white", parent, "YZ", 0.004)


def door(kit, parent, side):
    """side -1 is the left door, 1 the right; the handles meet in the middle."""
    w, z0, h, cx = 0.62, 0.345, 1.405, side * 0.3135
    g = kit.group("door", (cx, -0.366, z0), parent=parent)
    f, d = 0.046, 0.036
    for x in (-1, 1):
        kit.box((f, d, h), (x * (w - f) / 2, 0, 0), "paint_slate", g, bevel=0.005)
    for z in (0, h - f):
        kit.box((w - 2 * f - 0.0015, d - 0.002, f), (0, 0, z), "paint_slate", g, bevel=0.004)
    x, z = w / 2 - f, h - f
    kit.add(kit.mesh("glass", [(-x, -0.01, f), (x, -0.01, f), (x, -0.01, z), (-x, -0.01, z)], [(0, 1, 2, 3)]), "glass", p.pane(kit), g)
    band = [(0, 0.008, f, w - 2 * f, 0.012, 0.011), (0, 0.008, h - f - 0.011, w - 2 * f, 0.012, 0.011)]
    band += [(x * (w / 2 - f - 0.0055), 0.008, f, 0.011, 0.012, h - 2 * f) for x in (-1, 1)]
    p.boxes(kit, band, "steel_dark", g, "spacer")
    seal = [(0, d / 2 + 0.005, 0.006, w - 0.012, 0.011, 0.02), (0, d / 2 + 0.005, h - 0.026, w - 0.012, 0.011, 0.02)]
    seal += [(x * (w / 2 - 0.016), d / 2 + 0.005, 0.006, 0.02, 0.011, h - 0.012) for x in (-1, 1)]
    p.boxes(kit, seal, "rubber", g, "gasket")
    hx = -side * (w / 2 - f / 2)
    kit.tube([(hx, -0.062, 0.36), (hx, -0.062, 1.06)], 0.0125, "steel", g)
    for z in (0.42, 1.0):
        kit.cylinder(0.008, 0.05, (hx, -0.04, z), "steel", g, "Y")
        kit.cylinder(0.015, 0.005, (hx, -0.0205, z), "steel", g, "Y", 0.001)
    for z in (-0.007, h):
        kit.box((0.05, 0.03, 0.007), (side * (w / 2 - 0.035), 0, z), "steel_dark", g, bevel=0.002)


def build(kit):
    root = kit.group("display_fridge")
    rng = random.Random(4)

    # ------------------------------------------------ back, left side, floor
    a = kit.part(root, "cabinet", (0, 0.9, 0))
    wall(kit, a, -0.625)
    kit.box((2 * X, 0.04, 1.93), (0, 0.355, 0.1), "panel_white", a, bevel=0.002)
    kit.box((2 * X, 0.65, 0.02), (0, 0.01, 0.07), "galvanised", a, bevel=0.003)
    slots = [(x * 0.075, 0.334, z, 0.05, 0.002, 0.006) for x in range(-7, 8) for z in (0.5, 0.52, 0.77, 0.79, 1.04, 1.06, 1.31, 1.33, 1.58, 1.6)]
    p.boxes(kit, slots, "plastic_black", a, "air_slots")
    for x in (-0.4, 0.4):
        kit.box((0.026, 0.012, 1.34), (x, 0.328, FLOOR + 0.01), "steel", a, bevel=0.002)
        p.boxes(kit, [(x, 0.3215, FLOOR + 0.03 + i * 0.03, 0.005, 0.002, 0.016) for i in range(43)], "plastic_black", a, "holes")
    for x in (-0.55, 0.55):
        for y in (-0.27, 0.32):
            kit.cylinder(0.012, 0.05, (x, y, 0.045), "steel", a)
            kit.cylinder(0.026, 0.018, (x, y, 0.009), "rubber", a, radius2=0.02)

    p.inside_light(kit, a, (0, -0.3, 1.05), (1.1, 1.3), 2.4)

    # ------------------------------------------------ cooling machine in the base
    c = kit.part(root, "condensing_unit", (1.0, -1.1, 0))
    kit.box((1.04, 0.5, 0.012), (0, 0.0, 0.095), "steel_dark", c)
    p.compressor(kit, c, (-0.32, 0.03, 0.107), 0.083, 0.195)
    p.coil(kit, c, 0.42, 0.07, 0.19, (0.27, -0.17, 0.11), rows=6, bends=0.018)
    p.fan(kit, c, (0.27, -0.06, 0.205), 0.085, (90, 0, 0), rings=5, guard=None)
    kit.box((0.2, 0.014, 0.19), (0.27, -0.115, 0.11), "galvanised", c)
    kit.cylinder(0.035, 0.13, (-0.1, 0.12, 0.18), "paint_gold", c, bevel=0.012)
    kit.tube([(-0.27, 0.05, 0.27), (-0.27, 0.05, 0.305), (0.05, 0.05, 0.305), (0.05, -0.15, 0.305), (0.09, -0.15, 0.285)], 0.006, "copper", c, 0.025)
    kit.tube([(0.07, -0.18, 0.13), (-0.02, -0.18, 0.13), (-0.02, 0.12, 0.13), (-0.1, 0.12, 0.13)], 0.006, "copper", c, 0.025)
    kit.tube([(-0.37, 0.04, 0.27), (-0.37, 0.04, 0.3), (-0.48, 0.04, 0.3), (-0.48, 0.2, 0.3)], 0.009, "rubber", c, 0.025)
    kit.box((0.16, 0.09, 0.1), (-0.1, -0.14, 0.107), "plastic_grey", c)

    # ------------------------------------------------ shelves and what is on them
    kinds = p.stock(kit, root)
    rows = [
        [("water", 5, 1), ("juice", 3, 1), ("milk", 4, 1), ("water", 3, 1)],
        [("carton", 4, 1), ("cola", 4, 1), ("carton_cream", 4, 1), ("herb", 4, 1)],
        [("tub_white", 4, 2), ("tub_cream", 3, 2), ("tub_white", 3, 2)],
        [("can_steel", 5, 1), ("can_blue", 4, 2), ("can_gold", 3, 1), ("can_green", 4, 1)],
        [("juice", 4, 1), ("water", 4, 1), ("herb", 4, 1), ("milk", 3, 1)],
    ]
    low = kit.part(root, "shelves_lower", (0, -0.55, 0))
    kit.box((2 * X, 0.625, 0.03), (0, 0.02, FLOOR - 0.03), "panel_white", low, bevel=0.003)
    high = kit.part(root, "shelves_upper", (0, -0.45, 0.7))
    for i, (z, row) in enumerate(zip(LEVELS, rows)):
        part = low if i < 3 else high
        shelf(kit, part, z)
        width = sum(n * (kinds[k][1] + 0.004) for k, n, _ in row)
        x, gap = -X + 0.012, (2 * X - 0.024 - width) / len(row)
        for k, n, layers in row:
            for t in range(0, n, 2):  # blank price tickets
                kit.box((0.05, 0.001, 0.024), (x + gap / 2 + (t + 0.5) * kinds[k][1], -0.2595, z - 0.0255), "paper", part, bevel=0, rot=(-12, 0, 0))
            x = p.fill(kinds[k], part, x + gap / 2, -0.235, z, n, int(0.5 / kinds[k][2]), rng, layers=layers, short=layers == 1) + gap / 2

    p.inside_light(kit, low, (0, -0.3, 0.8), (1.1, 0.8), 1.8)
    p.inside_light(kit, high, (0, -0.3, 1.45), (1.1, 0.5), 1.2)

    # ------------------------------------------------ lights
    li = kit.part(root, "lights", (0, -1.25, 0.35))
    lamp = kit.glow("fridge_led", "#F4F8FF", 12.0)
    kit.box((2 * X - 0.04, 0.03, 0.012), (0, -0.287, 1.716), "steel", li, bevel=0.002)
    kit.box((2 * X - 0.06, 0.018, 0.006), (0, -0.287, 1.71), lamp, li, bevel=0.002)
    for x in (-0.565, 0, 0.565):
        kit.box((0.026, 0.012, 1.3), (x, -0.302, 0.385), "steel", li, bevel=0.002)
        kit.box((0.016, 0.006, 1.28), (x, -0.293, 0.395), lamp, li, bevel=0.002)

    # ------------------------------------------------ evaporator above the ceiling
    e = kit.part(root, "evaporator", (0, 0, 1.15))
    kit.box((2 * X - 0.004, 0.55, 0.022), (0, 0.055, 1.738), "panel_white", e, bevel=0.003)
    kit.box((1.0, 0.36, 0.02), (0, 0.13, 1.762), "galvanised", e, bevel=0.004)
    p.coil(kit, e, 0.94, 0.2, 0.18, (-0.02, 0.17, 1.784), rows=5, bends=0.03)
    kit.box((1.0, 0.012, 0.2), (0, 0.02, 1.782), "galvanised", e)
    for x in (-0.27, 0.27):
        kit.cylinder(0.092, 0.024, (x, 0.006, 1.882), "plastic_black", e, "Y", 0.004)
        p.fan(kit, e, (x, -0.012, 1.882), 0.084, (90, 0, 0), rings=7, dome=0.012)
    kit.tube([(0.5, 0.1, 1.83), (0.54, 0.1, 1.83), (0.54, 0.1, 1.99), (0.54, 0.3, 1.99)], 0.008, "copper", e, 0.02)
    kit.tube([(0.35, -0.15, 1.775), (0.5, -0.15, 1.775), (0.5, -0.06, 1.775)], 0.008, "plastic_grey", e, 0.02)

    # ------------------------------------------------ right side, roof, front surround
    s = kit.part(root, "shell", (1.9, 0, 0.5))
    wall(kit, s, X)
    kit.box((W, 0.62, 0.018), (0, 0.065, 2.032), "paint_white", s, bevel=0.004)
    edge = 0.05
    for x in (-(W - edge) / 2, 0, (W - edge) / 2):
        kit.box((edge if x else 0.036, 0.018, 1.36), (x, -0.325, 0.375), "panel_white", s, bevel=0.002)
    for z in (0.335, 1.73):
        kit.box((W, 0.018, 0.035), (0, -0.325, z), "panel_white", s, bevel=0.002)
    kit.box((0.0025, 0.6, 1.42), (0.6255, 0.03, 0.36), "paint_white", s, bevel=0.0012)
    for i in range(7):
        kit.prism([(0, 0), (0.013, 0.0), (0, 0.014)], 0.36, (0.625, -0.13, 0.125 + i * 0.028), "paint_white", s, "XZ", bevel=0.001)
        kit.box((0.002, 0.35, 0.009), (0.6252, 0.05, 0.1155 + i * 0.028), "plastic_black", s, bevel=0)
    p.screws(kit, [(0.628, y, z) for y in (-0.25, 0.31) for z in (0.4, 0.9, 1.4, 1.74)], s, "X", 0.006)
    p.plate(kit, s, (0.6275, 0.24, 1.6), 0.085, 0.055, (90, 0, 90))
    p.warning(kit, s, (0.6275, 0.24, 1.51), 0.05, (90, 0, 90))

    # ------------------------------------------------ grille across the base
    g = kit.part(root, "grille", (0, -1.5, 0))
    for x in (-1, 1):
        kit.box((0.05, 0.034, 0.25), (x * (W - 0.05) / 2, -0.362, 0.078), "paint_slate", g, bevel=0.004)
    for z in (0.078, 0.302):
        kit.box((W - 0.102, 0.034, 0.026), (0, -0.362, z), "paint_slate", g, bevel=0.004)
    for i in range(9):
        kit.box((W - 0.1, 0.03, 0.004), (0, -0.362, 0.118 + i * 0.0205), "paint_slate", g, bevel=0.001, rot=(-32, 0, 0))
    kit.box((W - 0.1, 0.004, 0.2), (0, -0.337, 0.1), "plastic_black", g, bevel=0)
    kit.box((0.15, 0.012, 0.075), (0.42, -0.381, 0.165), "plastic_black", g, bevel=0.005)
    kit.box((0.07, 0.002, 0.034), (0.395, -0.3875, 0.186), p.pane(kit), g, bevel=0)
    kit.cylinder(0.004, 0.004, (0.45, -0.388, 0.203), kit.glow("fridge_run", kit.GOLD, 4), g, "Y", 0.001, 16)
    for x in (0.445, 0.465, 0.485):
        kit.cylinder(0.006, 0.004, (x, -0.388, 0.183), "plastic_grey", g, "Y", 0.001, 20)

    # ------------------------------------------------ doors
    d = kit.part(root, "doors", (0, -2.0, 0.65))
    for side in (-1, 1):
        door(kit, d, side)

    # ------------------------------------------------ lit header, left blank
    h = kit.part(root, "header", (0, -1.0, 1.25))
    kit.prism([(-0.384, 1.768), (-0.384, 2.012), (-0.376, 2.034), (-0.354, 2.05), (-0.25, 2.05), (-0.25, 1.768)], W, (-W / 2, 0, 0), "paint_slate", h, "YZ", 0.004)
    kit.box((W - 0.07, 0.006, 0.196), (0, -0.386, 1.809), p.lightbox(kit, "fridge_header"), h, bevel=0.003)
    kit.box((W - 0.004, 0.006, 0.014), (0, -0.386, 1.776), "paint_gold", h, bevel=0.002)
    return root


