"""An air-cooled water chiller: V-shaped coils and fans above an open machine bay."""
import math

from objects import _plant as p

L, D = 3.2, 1.2
DECK, MID, TOP = 0.175, 0.965, 1.7  # machine-bay floor, coil floor, underside of the fan deck
COMPRESSORS = (-0.58, -0.08, 0.42)


def flange(kit, parent, loc, r, axis="X"):
    """A pair of bolted flanges with the gasket between them."""
    g = kit.group("flange", loc, (0, 90, 0) if axis == "X" else (0, 0, 0), parent)
    for z in (-0.012, 0.012):
        kit.cylinder(r, 0.018, (0, 0, z), "steel", g, bevel=0.002)
    kit.cylinder(r * 0.93, 0.006, (0, 0, 0), "rubber", g, bevel=0)
    for i in range(8):
        a = math.pi * (i + 0.5) / 4
        q = (math.cos(a) * r * 0.82, math.sin(a) * r * 0.82)
        kit.cylinder(0.0055, 0.066, (*q, 0), "steel_dark", g, sides=10, bevel=0)
        for z in (-0.026, 0.026):
            kit.cylinder(0.0105, 0.009, (*q, z), "steel", g, sides=6, bevel=0.001)


def valve(kit, parent, loc, r):
    """A butterfly valve: thin body, neck, and a lever along the pipe."""
    g = kit.group("valve", loc, parent=parent)
    kit.cylinder(r, 0.045, (0, 0, 0), "paint_slate", g, "X", 0.004)
    kit.cylinder(0.016, 0.11, (0, 0, r + 0.045), "paint_slate", g)
    kit.cylinder(0.034, 0.012, (0, 0, r + 0.1), "steel", g)
    kit.box((0.25, 0.026, 0.009), (0.09, 0, r + 0.107), "paint_gold", g, bevel=0.004)
    kit.box((0.09, 0.034, 0.02), (0.2, 0, r + 0.102), "plastic_black", g, bevel=0.008)


def gauge(kit, parent, loc):
    """A small dial gauge facing the front; the face carries ticks and a needle only."""
    x, y, z = loc
    kit.cylinder(0.006, 0.06, (x, y, z - 0.055), "steel", parent)
    kit.cylinder(0.034, 0.026, loc, "steel_dark", parent, "Y", 0.004)
    kit.cylinder(0.029, 0.002, (x, y - 0.014, z), "paper", parent, "Y", 0)
    kit.box((0.003, 0.001, 0.034), (x, y - 0.0155, z - 0.006), "plastic_black", parent, bevel=0, rot=(0, -40, 0))


def lug(kit, parent, x):
    """A lifting point on the front rail."""
    kit.box((0.13, 0.014, 0.12), (x, -D / 2 - 0.008, 0.04), "paint_gold", parent, bevel=0.004)
    kit.lathe([(0.02, 0), (0.02, 0.014), (0.036, 0.014), (0.042, 0.008), (0.042, 0)], (x, -D / 2 - 0.013, 0.1), "paint_gold", parent, "Y", 40)
    kit.cylinder(0.02, 0.004, (x, -D / 2 - 0.0165, 0.1), "plastic_black", parent, "Y", 0)
    p.screws(kit, [(x + a, -D / 2 - 0.015, 0.055) for a in (-0.048, 0.048)], parent, r=0.009)


def coil_bank(kit, parent, side, bends):
    """One leaning half of the V. side -1 is the front."""
    tilt = -side * 27.5
    g = kit.group("bank", (0, side * 0.165, MID + 0.028), (tilt, 0, 0), parent)
    p.coil(kit, g, L - 0.18, 0.075, 0.775, pitch=0.011, rows=16, bends=bends, fin=kit.colour_mat("fins", "#C3C9D1", 0.42, 0.55))
    wire = [(0, side * 0.047, 0.03 + i * 0.0475, L - 0.2, 0.0016, 0.0016) for i in range(16)]
    wire += [(-1.47 + i * 0.098, side * 0.049, 0.02, 0.002, 0.002, 0.735) for i in range(31)]
    p.boxes(kit, wire, "steel", g, "guard")
    return g


def build(kit):
    root = kit.group("chiller")

    # ------------------------------------------------ base frame, rear posts and rear panel
    b = kit.part(root, "base_frame", (0, 0, 0))
    for y in (-1, 1):
        for z in (0.03, 0.155):
            kit.box((L, 0.07, 0.012), (0, y * (D / 2 - 0.035), z), "paint_slate", b, bevel=0.003)
        kit.box((L, 0.01, 0.137), (0, y * (D / 2 - 0.064), 0.03), "paint_slate", b, bevel=0.002)
        for x in (-1.4, -0.5, 0.5, 1.4):
            kit.cylinder(0.05, 0.03, (x, y * (D / 2 - 0.045), 0.015), "rubber", b, bevel=0.004)
    for x in (-1, 1):
        kit.box((0.01, D - 0.14, 0.137), (x * (L / 2 - 0.006), 0, 0.03), "paint_slate", b, bevel=0.003)
    for x in (-0.9, -0.3, 0.3, 0.9):
        kit.box((0.012, 0.03, 0.115), (x, -D / 2 + 0.045, 0.041), "paint_slate", b, bevel=0.002)
    kit.box((L - 0.02, D - 0.02, 0.008), (0, 0, 0.167), "galvanised", b, bevel=0.002)
    kit.box((L - 0.06, 0.02, 0.76), (0, D / 2 - 0.04, DECK), "panel_white", b, bevel=0.003)
    for x in (-1, 1):
        kit.box((0.06, 0.06, MID - DECK - 0.03), (x * (L / 2 - 0.03), D / 2 - 0.03, DECK), "paint_white", b, bevel=0.004)
    for x in (-1.15, 1.15):
        lug(kit, b, x)

    # ------------------------------------------------ evaporator: an insulated barrel
    e = kit.part(root, "evaporator", (2.6, 0.9, 0.2))
    r, y, z = 0.185, 0.29, 0.44
    kit.lathe([(0, -0.98), (r * 0.6, -0.965), (r * 0.94, -0.92), (r, -0.86), (r, 0.93)], (0, y, z), "galvanised", e, "X", 72, "barrel")
    kit.cylinder(r * 1.12, 0.03, (0.945, y, z), "steel", e, "X", 0.003, 64)
    kit.cylinder(r * 1.12, 0.03, (0.98, y, z), "paint_slate", e, "X", 0.006, 64)
    for i in range(16):
        a = math.pi * i / 8
        kit.cylinder(0.009, 0.014, (1.0, y + math.cos(a) * r, z + math.sin(a) * r), "steel", e, "X", 0.001, 6)
    for x in (-0.7, -0.25, 0.2, 0.65):
        kit.cylinder(r * 1.006, 0.022, (x, y, z), "steel", e, "X", 0.001, 72)
    for x in (-0.6, 0.6):
        kit.box((0.05, 0.3, 0.12), (x, y, DECK), "paint_slate", e, bevel=0.004)

    # ------------------------------------------------ electrical panel
    q = kit.part(root, "electrical_panel", (-0.9, -1.4, 0))
    x, w, h, front = -1.22, 0.56, 0.68, -0.545
    kit.box((w, 0.36, h), (x, front + 0.19, 0.21), "paint_white", q, bevel=0.006)
    kit.box((w - 0.02, 0.018, h - 0.02), (x, front, 0.22), "paint_white", q, bevel=0.005)
    kit.box((w - 0.03, 0.004, h - 0.03), (x, front + 0.0105, 0.225), "rubber", q, bevel=0)
    for z in (0.31, 0.76):
        kit.cylinder(0.008, 0.07, (x - w / 2 + 0.004, front - 0.006, z), "steel", q)
    for z in (0.32, 0.78):
        kit.cylinder(0.013, 0.008, (x + w / 2 - 0.045, front - 0.012, z), "steel_dark", q, "Y", 0.002, 24)
    kit.box((0.085, 0.006, 0.085), (x + 0.13, front - 0.012, 0.65), "plastic_grey", q, bevel=0.003)
    kit.cylinder(0.031, 0.02, (x + 0.13, front - 0.024, 0.6925), "plastic_black", q, "Y", 0.003)
    kit.box((0.016, 0.022, 0.066), (x + 0.13, front - 0.044, 0.66), "plastic_black", q, bevel=0.004)
    kit.box((0.17, 0.008, 0.11), (x - 0.1, front - 0.013, 0.64), "plastic_black", q, bevel=0.004)
    kit.box((0.13, 0.002, 0.075), (x - 0.1, front - 0.0175, 0.6575), kit.glow("chiller_screen", "#3B5F7A", 0.9), q, bevel=0)
    p.boxes(kit, [(x - 0.145 + i * 0.022, front - 0.019, 0.667, 0.012, 0.0006, 0.02 + 0.007 * (i * 3 % 5)) for i in range(5)], kit.glow("chiller_bars", "#DDEBF5", 1.2), q)
    p.warning(kit, q, (x - 0.1, front - 0.0095, 0.54), 0.07)
    for i in range(7):
        kit.box((0.22, 0.012, 0.004), (x, front - 0.012, 0.29 + i * 0.018), "paint_white", q, bevel=0.001, rot=(-35, 0, 0))
    kit.box((0.23, 0.002, 0.135), (x, front - 0.0095, 0.283), "plastic_black", q, bevel=0)
    for i in range(4):
        kit.cylinder(0.014, 0.03, (x - 0.15 + i * 0.1, front + 0.12, 0.195), "plastic_black", q, sides=20)

    # ------------------------------------------------ compressors
    c = kit.part(root, "compressors", (0, -1.5, 0))
    for x in COMPRESSORS:
        p.compressor(kit, c, (x, -0.29, DECK), 0.135, 0.42, "paint_slate", "plastic_black")
        kit.cylinder(0.1375, 0.022, (x, -0.29, DECK + 0.13), "steel", c, bevel=0.001)
        kit.cylinder(0.02, 0.03, (x - 0.105, -0.375, DECK + 0.14), "steel", c, rot=(90, 0, -52), sides=24)
        kit.cylinder(0.013, 0.034, (x - 0.105, -0.375, DECK + 0.14), "plastic_white", c, rot=(90, 0, -52), sides=24)
        kit.tube([(x + 0.03, -0.45, DECK + 0.16), (x + 0.03, -0.45, DECK + 0.02), (x + 0.03, -0.51, DECK + 0.02), (x - 0.25, -0.51, DECK + 0.02)], 0.009, "plastic_black", c, 0.03)

    # ------------------------------------------------ copper pipework over the compressors
    w = kit.part(root, "pipework", (0, -0.6, 0.75))
    hot, cold, zh, zc = -0.47, -0.2, 0.665, 0.665
    for x in COMPRESSORS:
        kit.tube([(x - 0.05, -0.33, 0.565), (x - 0.05, -0.33, zh), (x - 0.05, hot, zh)], 0.0145, "copper", w, 0.03)
        kit.tube([(x + 0.06, -0.24, 0.57), (x + 0.06, -0.24, zc), (x + 0.06, cold, zc)], 0.021, "copper", w, 0.03)
        for px, py, pr in ((x - 0.05, -0.33, 0.0175), (x + 0.06, -0.24, 0.025)):
            kit.cylinder(pr, 0.03, (px, py, 0.605), "copper", w, bevel=0.002, sides=28)
        for px in (x - 0.1, x):
            kit.cylinder(0.0225, 0.03, (px, hot, zh), "copper", w, "X", 0.002, 28)
    kit.tube([(-0.68, hot, zh), (0.68, hot, zh), (0.68, hot, 0.925)], 0.019, "copper", w, 0.05)
    kit.tube([(-0.56, cold, zc), (0.66, cold, zc), (0.66, 0.29, zc), (0.66, 0.29, 0.625)], 0.034, "rubber", w, 0.06)
    gauge(kit, w, (0.2, hot, zh + 0.085))
    # the liquid line comes down from the coils, through a filter and a valve, to the evaporator
    lx = 0.83
    kit.tube([(lx, hot, 0.925), (lx, hot, 0.27), (lx, 0.06, 0.27)], 0.0125, "copper", w, 0.05)
    kit.cylinder(0.036, 0.17, (lx, hot, 0.6), "paint_white", w, bevel=0.013)
    for z in (0.495, 0.705):
        kit.cylinder(0.02, 0.028, (lx, hot, z), "steel", w, sides=6)
    kit.cylinder(0.022, 0.05, (lx, hot, 0.4), "steel", w, sides=6)
    kit.cylinder(0.011, 0.07, (lx, hot - 0.03, 0.4), "steel", w, "Y")
    kit.cylinder(0.019, 0.016, (lx, hot - 0.07, 0.4), "plastic_black", w, "Y", sides=10)
    kit.box((0.04, 0.05, 0.075), (lx, -0.16, 0.262), "steel", w, bevel=0.006)
    kit.cylinder(0.021, 0.05, (lx, -0.16, 0.36), "plastic_black", w)

    # ------------------------------------------------ insulated water pipes out of the right end
    v = kit.part(root, "water_pipes", (1.6, -0.3, 0))
    for z0, y1, x1 in ((0.545, -0.08, 1.17), (0.335, -0.34, 1.13)):
        kit.tube([(1.01, 0.29, z0), (x1, 0.29, z0), (x1, y1, z0), (1.36, y1, z0)], 0.058, "rubber", v, 0.11)
        kit.cylinder(0.0595, 0.018, (x1, y1 + 0.2, z0), "steel", v, "Y", 0.001)
        flange(kit, v, (1.385, y1, z0), 0.088)
        kit.cylinder(0.042, 0.06, (1.42, y1, z0), "steel", v, "X")
        valve(kit, v, (1.475, y1, z0), 0.08)
        flange(kit, v, (1.525, y1, z0), 0.088)
        kit.cylinder(0.058, 0.13, (1.61, y1, z0), "rubber", v, "X", 0.004)
        flange(kit, v, (1.7, y1, z0), 0.088)
        kit.cylinder(0.05, 0.004, (1.7225, y1, z0), "plastic_black", v, "X", 0)
        kit.box((0.03, 0.03, z0 - DECK - 0.055), (1.3, y1, DECK), "galvanised", v, bevel=0.002)
        kit.cylinder(0.0605, 0.02, (1.3, y1, z0), "galvanised", v, "X", 0.001)

    # ------------------------------------------------ front posts, rails, floor under the coils
    f = kit.part(root, "frame", (0, 0, 1.15))
    for x in (-(L / 2 - 0.03), 1.03, L / 2 - 0.03):
        kit.box((0.06, 0.06, MID - DECK - 0.07), (x, -(D / 2 - 0.03), DECK), "paint_white", f, bevel=0.004)
    kit.box((L, 0.03, 0.065), (0, -(D / 2 - 0.015), MID - 0.07), "paint_white", f, bevel=0.004)
    for x in (-1, 1):
        kit.box((0.03, D - 0.062, 0.065), (x * (L / 2 - 0.015), 0, MID - 0.07), "paint_white", f, bevel=0.004)
        kit.box((0.06, 0.004, 0.06), (x * (L / 2 - 0.06), -(D / 2 + 0.002), MID - 0.0675), "paint_white", f, bevel=0.001)
    kit.box((L - 0.004, D - 0.004, 0.008), (0, 0, MID - 0.005), "paint_white", f, bevel=0.002)
    p.screws(kit, [(x, -(D / 2 + 0.001), MID - 0.0375) for x in (-1.4, -1.0, -0.6, -0.2, 0.2, 0.6, 1.0, 1.4)], f, r=0.008)
    p.plate(kit, f, (1.57, -(D / 2 + 0.001), 0.55), 0.045, 0.07)

    # ------------------------------------------------ the V: rear coil, front coil and end panel
    k = kit.part(root, "coil_back", (0, 0.7, 1.9))
    coil_bank(kit, k, 1, 0)
    for x in (-(L / 2 - 0.03), 0):
        kit.box((0.045, 0.045, TOP - MID - 0.006), (x, D / 2 - 0.028, MID + 0.004), "paint_white", k, bevel=0.003)
    end = [(-0.12, MID + 0.02), (0.12, MID + 0.02), (0.49, TOP - 0.006), (-0.49, TOP - 0.006)]
    kit.prism(end, 0.012, (-L / 2 + 0.073, 0, 0), "paint_white", k, "YZ", 0.002)
    k = kit.part(root, "coil_front", (0, -0.6, 1.9))
    g = coil_bank(kit, k, -1, 0.032)
    for x, y in ((L / 2 - 0.03, 1), (-(L / 2 - 0.03), -1), (-L / 6, -1), (L / 6, -1), (L / 2 - 0.03, -1)):
        kit.box((0.045, 0.045, TOP - MID - 0.006), (x, y * (D / 2 - 0.028), MID + 0.004), "paint_white", k, bevel=0.003)
    kit.tube([(L / 2 - 0.035, -0.02, 0.06), (L / 2 - 0.035, -0.02, 0.76)], 0.015, "copper", g)
    kit.prism(end, 0.012, (L / 2 - 0.085, 0, 0), "paint_white", k, "YZ", 0.002)
    p.screws(kit, [(L / 2 - 0.072, s * (0.12 + 0.088 * i), MID + 0.085 + 0.17 * i) for s in (-1, 1) for i in range(4)], k, "X", 0.008)
    p.warning(kit, k, (L / 2 - 0.0725, 0.0, 1.5), 0.1, (90, 0, 90))
    kit.tube([(L / 2 - 0.07, -0.07, 1.33), (L / 2 - 0.035, -0.07, 1.33), (L / 2 - 0.035, 0.07, 1.33), (L / 2 - 0.07, 0.07, 1.33)], 0.007, "steel", k, 0.015)

    # ------------------------------------------------ fan deck in three panels
    d = kit.part(root, "fan_deck", (0, 0, 3.0))
    bay, R = L / 3, 0.43
    for i in (-1, 0, 1):
        o = kit.box((bay - 0.005, D, 0.012), (i * bay, 0, TOP + 0.068), "paint_white", d, bevel=0.003)
        kit.cut(o, kit.cylinder(R, 0.1, (i * bay, 0, TOP + 0.07), None, d, bevel=0, sides=96))
        for y in (-1, 1):
            kit.box((bay - 0.005, 0.012, 0.07), (i * bay, y * (D / 2 - 0.006), TOP), "paint_white", d, bevel=0.002)
        p.screws(kit, [(i * bay + a * (bay / 2 - 0.05), -(D / 2 + 0.0005), TOP + 0.035) for a in (-1, 0, 1)], d, r=0.008)
        p.screws(kit, [(i * bay + a * (bay / 2 - 0.035), s * (D / 2 - 0.035), TOP + 0.08) for a in (-1, 1) for s in (-1, 1)], d, "Z", 0.008)
    for x in (-1, 1):
        kit.box((0.012, D - 0.026, 0.07), (x * (L / 2 - 0.008), 0, TOP), "paint_white", d, bevel=0.002)
    for i in (-0.5, 0.5):
        kit.box((0.02, D - 0.05, 0.05), (i * bay, 0, TOP + 0.015), "galvanised", d, bevel=0.002)

    # ------------------------------------------------ fans
    n = kit.part(root, "fans", (0, 0, 3.7))
    for i in (-1, 0, 1):
        o = (i * bay, 0, TOP + 0.081)
        kit.lathe([(R + 0.045, 0), (R + 0.045, 0.004), (R + 0.012, 0.007), (R + 0.004, 0.02), (R + 0.004, 0.092), (R + 0.012, 0.1), (R + 0.006, 0.104), (R - 0.004, 0.1), (R - 0.006, 0.085), (R - 0.006, -0.01)], o, "paint_slate", n, sides=112)
        p.fan(kit, n, (o[0], 0, TOP + 0.176), R - 0.012, (0, 0, i * 23), blades=5, rings=13, wire=0.0024, dome=0.03, guard="steel", ribs=8, depth=0.09)
        for j in range(4):
            a = math.radians(45 + 90 * j)
            kit.box((0.03, 0.03, 0.006), (o[0] + math.cos(a) * (R + 0.012), math.sin(a) * (R + 0.012), TOP + 0.183), "steel", n, bevel=0.002, rot=(0, 0, 45))
    return root
