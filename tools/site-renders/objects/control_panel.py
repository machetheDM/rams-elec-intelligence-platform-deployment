"""A floor-standing three-phase control cabinet. The tall power door stands open; the
controls are on the closed door above it, because from the shared camera an open door
shows only its inside.
"""
import random

from objects import _plant as p

W, D, H = 0.8, 0.4, 1.9
FRONT, PLATE = -0.2, 0.05  # front edge of the cabinet, face of the mounting plate
SILL, SPLIT = 0.1, 1.49  # bottom of the power door, joint between the two doors
WIRE = {"brown": "#6B4631", "black": "#20222A", "grey": "#8F97A3", "blue": "#4E86B8", "earth": "#7FA23C", "white": "#E4E6EA"}
WIRES = {}  # filled by build(); materials do not survive kit.reset()


def trunk(kit, parent, x, z, length, upright=False):
    """Slotted cable trunking: side fingers with a plain lid clipped over them."""
    t, d = 0.045, 0.06
    g = kit.group("trunk", (x, PLATE, z), (0, -90 if upright else 0, 0), parent)
    n = int(length / 0.0125)
    fingers = [(-length / 2 + (i + 0.5) * 0.0125, -d / 2, s * (t / 2 - 0.001) - 0.001, 0.0082, d, 0.002) for i in range(n) for s in (-1, 1)]
    p.boxes(kit, fingers, "plastic_grey", g, "fingers")
    kit.box((length, d - 0.012, t - 0.01), (0, -d / 2 + 0.004, 0), "plastic_black", g, bevel=0, base=False)
    kit.box((length, 0.007, t + 0.004), (0, -d - 0.001, 0), "plastic_grey", g, bevel=0.002, base=False)


def rail(kit, parent, z, x0=-0.32, x1=0.32):
    kit.box((x1 - x0, 0.008, 0.035), ((x0 + x1) / 2, PLATE - 0.004, z - 0.0175), "galvanised", parent, bevel=0.001)


def terminals(kit, parent, x, y, z, n, pitch):
    """Screw terminals along the top or bottom of a device."""
    p.boxes(kit, [(x + (i - (n - 1) / 2) * pitch, y, z, pitch * 0.68, 0.004, 0.012) for i in range(n)], "plastic_black", parent, "mouths")
    p.screws(kit, [(x + (i - (n - 1) / 2) * pitch, y - 0.002, z + 0.006) for i in range(n)], parent, r=0.0042)


def contactor(kit, parent, x, z, w=0.062):
    y = PLATE - 0.008
    kit.box((w, 0.062, 0.088), (x, y - 0.031, z), "plastic_white", parent, bevel=0.003)
    kit.box((w - 0.006, 0.034, 0.052), (x, y - 0.078, z + 0.018), "plastic_black", parent, bevel=0.003)
    kit.box((w * 0.42, 0.004, 0.02), (x, y - 0.0965, z + 0.034), "plastic_white", parent, bevel=0.001)
    for dz in (0.003, 0.073):
        terminals(kit, parent, x, y - 0.063, z + dz, 3, w * 0.3)
    # the overload hangs off the contactor's lower terminals
    kit.box((w - 0.004, 0.07, 0.062), (x, y - 0.035, z - 0.068), "plastic_grey", parent, bevel=0.003)
    for i in (-1, 0, 1):
        kit.cylinder(0.003, 0.012, (x + i * w * 0.3, y - 0.05, z - 0.003), "copper", parent, sides=12, bevel=0)
    kit.cylinder(0.0085, 0.006, (x - w * 0.2, y - 0.072, z - 0.03), "plastic_white", parent, "Y", 0.001, 24)
    kit.box((0.002, 0.002, 0.012), (x - w * 0.2, y - 0.0755, z - 0.036), "plastic_black", parent, bevel=0)
    kit.box((0.01, 0.006, 0.01), (x + w * 0.22, y - 0.072, z - 0.035), WIRES["blue"], parent, bevel=0.002)
    terminals(kit, parent, x, y - 0.071, z - 0.064, 3, w * 0.3)


def breaker(kit, parent, x, z, poles):
    w, y = 0.0175 * poles, PLATE - 0.008
    kit.box((w - 0.0008, 0.044, 0.082), (x, y - 0.022, z - 0.041), "plastic_white", parent, bevel=0.0015)
    kit.box((w - 0.0008, 0.018, 0.044), (x, y - 0.052, z - 0.022), "plastic_white", parent, bevel=0.002)
    for i in range(poles):
        q = x + (i - (poles - 1) / 2) * 0.0175
        kit.box((0.009, 0.004, 0.022), (q, y - 0.0615, z - 0.011), "plastic_grey", parent, bevel=0.001)
        kit.box((0.008, 0.015, 0.008), (q, y - 0.068, z + 0.001), "plastic_black", parent, bevel=0.002, rot=(-20, 0, 0))
    if poles > 1:
        kit.box((w * 0.8, 0.005, 0.005), (x, y - 0.074, z + 0.004), "plastic_black", parent, bevel=0.001)
    for dz in (-0.037, 0.026):
        terminals(kit, parent, x, y - 0.045, z + dz, poles, 0.0175)


def drive(kit, parent, x, z, w=0.135, h=0.27):
    """A variable-speed drive: finned metal body, plastic front, keypad and screen."""
    y = PLATE - 0.004
    kit.box((w - 0.012, 0.06, h - 0.01), (x, y - 0.03, z), "steel_dark", parent, bevel=0.002)
    p.boxes(kit, [(x + (i - 6) * w / 14, y - 0.03, z - 0.004, 0.0025, 0.062, h + 0.002) for i in range(13)], "steel", parent, "sink")
    kit.box((w, 0.085, h), (x, y - 0.105, z), "plastic_grey", parent, bevel=0.007)
    kit.box((w - 0.012, 0.008, h * 0.42), (x, y - 0.149, z + h * 0.52), "plastic_black", parent, bevel=0.004)
    kit.box((w * 0.62, 0.002, 0.034), (x, y - 0.154, z + h * 0.79), kit.glow("drive_screen", "#7FA3BC", 0.7), parent, bevel=0)
    for i in range(3):
        for j in range(2):
            kit.box((0.018, 0.005, 0.011), (x + (i - 1) * 0.028, y - 0.1545, z + h * (0.68 - 0.075 * j)), "plastic_grey", parent, bevel=0.002)
    kit.box((w - 0.012, 0.004, h * 0.4), (x, y - 0.149, z + 0.012), "plastic_grey", parent, bevel=0.002)
    p.boxes(kit, [(x + (i - 4) * 0.0125, y - 0.105, z + h, 0.006, 0.06, 0.0006) for i in range(9)], "plastic_black", parent, "vents")
    p.screws(kit, [(x + s * (w / 2 - 0.016), y - 0.152, z + 0.026) for s in (-1, 1)], parent, r=0.005)


def wires(kit, parent, rng, spots, reach, colours):
    """Short drops from terminals into the nearest trunking. reach is up (+) or down (-)."""
    for i, (x, y, z) in enumerate(spots):
        c, sag, dx = WIRES[colours[i % len(colours)]], rng.uniform(0.012, 0.02), rng.uniform(-0.004, 0.004)
        s = 1 if reach > 0 else -1
        kit.tube([(x, y, z), (x, y - sag, z + s * 0.012), (x + dx, y - sag * 0.6, z + reach * 0.6), (x + dx, PLATE - 0.03, z + reach)], 0.0024, c, parent, 0.02)


def build(kit, door="open"):
    root = kit.group("control_panel")
    rng = random.Random(7)
    WIRES.update({k: kit.colour_mat(f"wire_{k}", v, 0.4, coat=0.2) for k, v in WIRE.items()})
    swing = -116 if door == "open" else 0

    # ------------------------------------------------ plinth, floor, back and left side
    a = kit.part(root, "enclosure", (0, 0.7, 0))
    kit.box((W - 0.03, D - 0.03, 0.09), (0, 0.0, 0), "plastic_black", a, bevel=0.004)
    kit.box((W, D, 0.014), (0, 0, 0.088), "paint_white", a, bevel=0.003)
    kit.box((W, 0.012, H - 0.12), (0, D / 2 - 0.006, SILL), "paint_white", a, bevel=0.003)
    kit.box((0.012, D - 0.014, H - 0.12), (-W / 2 + 0.006, -0.006, SILL), "paint_white", a, bevel=0.003)

    # ------------------------------------------------ mounting plate, rails, trunking, lamp
    m = kit.part(root, "mounting_plate", (0, -0.5, 0))
    kit.box((W - 0.06, 0.004, 1.34), (0, PLATE + 0.002, 0.125), "galvanised", m, bevel=0.001)
    for z in (0.245, 0.62, 0.91, 1.15):
        trunk(kit, m, 0.0, z, 0.62)
    for x in (-0.338, 0.338):
        trunk(kit, m, x, 0.79, 1.3, upright=True)
    for z in (0.18, 0.79, 1.03):
        rail(kit, m, z)
    kit.box((0.5, 0.03, 0.022), (-0.02, -0.1, 1.455), "plastic_white", m, bevel=0.005)
    kit.box((0.46, 0.022, 0.005), (-0.02, -0.1, 1.45), kit.glow("panel_lamp", "#FFF8EC", 60), m, bevel=0.002)

    # ------------------------------------------------ terminal strip
    t = kit.part(root, "terminals", (0, -1.1, -0.05))
    tones = ["grey"] * 12 + ["blue"] * 4 + ["grey"] * 14 + ["earth"] * 4 + ["grey"] * 10 + ["blue"] * 3 + ["earth"] * 3
    for i, tone in enumerate(tones):
        x = -0.29 + i * 0.0116
        kit.box((0.0106, 0.045, 0.058), (x, PLATE - 0.031, 0.151), WIRES[tone], t, bevel=0.001)
    p.boxes(kit, [(-0.29 + i * 0.0116, PLATE - 0.054, z, 0.006, 0.001, 0.006) for i in range(50) for z in (0.16, 0.193)], "steel", t, "clamps")
    p.boxes(kit, [(-0.29 + i * 0.0116, PLATE - 0.0545, 0.176, 0.008, 0.001, 0.007) for i in range(50)], "paper", t, "markers")

    for i, x in enumerate((-0.2, 0.0, 0.2)):
        kit.cylinder(0.021, 0.03, (x, -0.06, 0.118), "plastic_black", t, sides=6)
        kit.tube([(x, -0.06, 0.11), (x, -0.06, 0.138)], 0.013, "plastic_black", t)
        for j, tone in enumerate(("brown", "black", "grey", "earth")):
            q = x + (j - 1.5) * 0.0116
            kit.tube([(x + (j - 1.5) * 0.005, -0.06, 0.134), (q, -0.045, 0.143), (q, PLATE - 0.056, 0.163)], 0.0032, WIRES[tone], t, 0.02)

    # ------------------------------------------------ drives, relays and a controller
    v = kit.part(root, "drives", (0, -1.3, 0.05))
    drives = (-0.225, -0.07)
    for x in drives:
        drive(kit, v, x, 0.3)
    kit.box((0.09, 0.07, 0.13), (0.09, PLATE - 0.035, 0.37), "plastic_black", v, bevel=0.004)
    kit.box((0.078, 0.004, 0.05), (0.09, PLATE - 0.071, 0.42), "plastic_grey", v, bevel=0.002)
    p.boxes(kit, [(0.06 + i * 0.0085, PLATE - 0.0735, 0.45, 0.004, 0.001, 0.004) for i in range(8)], kit.glow("panel_led", "#BFE3C8", 2.5), v)
    for i in range(6):
        kit.box((0.021, 0.06, 0.085), (0.165 + i * 0.0225, PLATE - 0.03, 0.39), "plastic_white", v, bevel=0.002)
        kit.box((0.017, 0.012, 0.04), (0.165 + i * 0.0225, PLATE - 0.066, 0.41), p.pane(kit, "relay", "#C9D6DE", 0.8), v, bevel=0.002)

    # ------------------------------------------------ contactors with overloads
    c = kit.part(root, "contactors", (0, -1.5, 0.12))
    row = (-0.265, -0.19, -0.115, -0.04, 0.035, 0.14, 0.215)
    for x in row:
        contactor(kit, c, x, 0.765)

    # ------------------------------------------------ breakers
    b = kit.part(root, "breakers", (0, -1.7, 0.2))
    three = (-0.27, -0.213, -0.156, -0.099)
    singles = [-0.04 + i * 0.0178 for i in range(9)]
    for x in three:
        breaker(kit, b, x, 1.03, 3)
    for x in singles:
        breaker(kit, b, x, 1.03, 1)
    kit.box((0.05, 0.06, 0.09), (0.2, PLATE - 0.038, 0.985), "plastic_grey", b, bevel=0.003)

    # ------------------------------------------------ main isolator and busbars
    s = kit.part(root, "supply", (0, -1.9, 0.3))
    ix = -0.215
    kit.box((0.17, 0.085, 0.2), (ix, PLATE - 0.043, 1.205), "plastic_grey", s, bevel=0.005)
    kit.box((0.158, 0.02, 0.1), (ix, PLATE - 0.093, 1.255), "plastic_black", s, bevel=0.005)
    kit.cylinder(0.031, 0.02, (ix, PLATE - 0.112, 1.305), "plastic_black", s, "Y", 0.004)
    kit.box((0.018, 0.028, 0.085), (ix, PLATE - 0.13, 1.2625), "paint_gold", s, bevel=0.005)
    kit.text("MAIN", 0.017, (ix, PLATE - 0.0865, 1.236), "plastic_black", s, depth=0.0004)
    for i in (-1, 0, 1):
        kit.box((0.026, 0.006, 0.045), (ix + i * 0.05, PLATE - 0.055, 1.385), "copper", s, bevel=0.001)
        p.screws(kit, [(ix + i * 0.05, PLATE - 0.058, 1.417)], s, r=0.008)
    for i, z in enumerate((1.225, 1.295, 1.365)):
        kit.box((0.36, 0.007, 0.03), (0.105, PLATE - 0.062, z), "copper", s, bevel=0.001)
        p.screws(kit, [(-0.05 + j * 0.039, PLATE - 0.0655, z + 0.015) for j in range(9)], s, r=0.007)
        kit.tube([(ix + 0.082, PLATE - 0.05, z + 0.015), (-0.09, PLATE - 0.055, z + 0.015), (-0.06, PLATE - 0.056, z + 0.015)], 0.0075, WIRES[("brown", "black", "grey")[i]], s, 0.01)
    for x in (-0.055, 0.265):
        kit.box((0.026, 0.05, 0.2), (x, PLATE - 0.028, 1.21), kit.colour_mat("insulator", "#7C5A48", 0.5), s, bevel=0.003)
    kit.box((0.35, 0.003, 0.205), (0.105, PLATE - 0.088, 1.207), p.pane(kit), s, bevel=0)
    for x in (-0.055, 0.265):
        for z in (1.222, 1.397):
            kit.cylinder(0.004, 0.036, (x, PLATE - 0.071, z), "plastic_white", s, "Y", sides=16)

    # ------------------------------------------------ wiring
    w = kit.part(root, "wiring", (0, -0.5, 0))
    phases = ("brown", "black", "grey")
    y = PLATE - 0.074
    wires(kit, w, rng, [(x + i * 0.0186, y, 0.848) for x in row for i in (-1, 0, 1)], 0.036, phases)
    wires(kit, w, rng, [(x + i * 0.0186, y - 0.004, 0.704) for x in row for i in (-1, 0, 1)], -0.058, phases)
    wires(kit, w, rng, [(x + i * 0.0175, PLATE - 0.054, 1.068) for x in three for i in (-1, 0, 1)], 0.056, phases)
    wires(kit, w, rng, [(x + i * 0.0175, PLATE - 0.054, 0.994) for x in three for i in (-1, 0, 1)], -0.058, phases)
    wires(kit, w, rng, [(x, PLATE - 0.054, 1.068) for x in singles], 0.056, ("brown",))
    wires(kit, w, rng, [(x, PLATE - 0.054, 0.994) for x in singles], -0.058, ("white", "white", "blue"))
    wires(kit, w, rng, [(x + (i - 1.5) * 0.026, PLATE - 0.1, 0.302) for x in drives for i in range(4)], -0.033, (*phases, "earth"))
    wires(kit, w, rng, [(0.165 + i * 0.0225, PLATE - 0.05, 0.475) for i in range(6)], 0.12, ("blue", "white"))
    wires(kit, w, rng, [(0.165 + i * 0.0225, PLATE - 0.05, 0.392) for i in range(6)], -0.12, ("white", "blue"))
    wires(kit, w, rng, [(0.056 + i * 0.011, PLATE - 0.05, 0.5) for i in range(7)], 0.095, ("blue", "white", "blue"))
    wires(kit, w, rng, [(-0.29 + i * 0.0116, PLATE - 0.052, 0.203) for i in range(0, 50, 2)], 0.02, (*phases, "blue", "white"))
    wires(kit, w, rng, [(-0.29 + i * 0.0116, PLATE - 0.052, 0.158) for i in range(50) if i % 5 != 3], -0.045, (*phases, "blue", "white", "earth"))

    # ------------------------------------------------ right side, roof, front rails
    h = kit.part(root, "shell", (1.1, 0, 0.3))
    kit.box((0.012, D - 0.002, H - 0.115), (W / 2 - 0.006, 0, SILL + 0.003), "paint_white", h, bevel=0.003)
    kit.box((W + 0.004, D + 0.004, 0.018), (0, 0, H - 0.018), "paint_white", h, bevel=0.004)
    kit.box((W - 0.026, 0.02, 0.03), (0, FRONT + 0.012, SPLIT - 0.018), "paint_white", h, bevel=0.002)
    for z in (SPLIT + 0.0, H - 0.05):
        kit.box((W - 0.026, 0.02, 0.028), (0, FRONT + 0.012, z), "paint_white", h, bevel=0.002)
    for x in (-1, 1):
        kit.box((0.02, 0.022, SPLIT - SILL - 0.02), (x * (W / 2 - 0.023), FRONT + 0.012, SILL + 0.004), "paint_white", h, bevel=0.002)
    kit.box((0.003, 0.004, SPLIT - SILL - 0.05), (W / 2 - 0.03, FRONT - 0.001, SILL + 0.02), "rubber", h, bevel=0.001)
    for x in (-1, 1):
        for q in (-1, 1):
            o = (x * (W / 2 - 0.05), q * (D / 2 - 0.05), H)
            kit.cylinder(0.018, 0.008, (o[0], o[1], H + 0.004), "steel", h)
            g = kit.group("eye", (o[0], o[1], H + 0.028), (90, 0, 35), h)
            p.ring(kit, 0.018, 0.0055, 0, "steel", g, 32)
    kit.box((0.012, 0.2, 0.2), (W / 2 + 0.004, 0.0, 1.55), "plastic_grey", h, bevel=0.005)
    kit.box((0.003, 0.176, 0.176), (W / 2 + 0.0105, 0.0, 1.562), "plastic_black", h, bevel=0)
    for i in range(9):
        kit.box((0.004, 0.18, 0.017), (W / 2 + 0.013, 0.0, 1.564 + i * 0.0196), "plastic_grey", h, bevel=0.001, rot=(0, 28, 0))
    p.plate(kit, h, (W / 2 + 0.0005, 0.11, 1.42), 0.09, 0.06, (90, 0, 90))
    p.warning(kit, h, (W / 2 + 0.0005, -0.1, 1.42), 0.075, (90, 0, 90))

    # ------------------------------------------------ control door
    k = kit.part(root, "control_door", (0, -1.0, 0.95))
    z0, z1, f = SPLIT + 0.003, H - 0.022, FRONT - 0.011
    kit.box((W - 0.006, 0.018, z1 - z0), (0, f, z0), "paint_white", k, bevel=0.004)
    face = f - 0.009
    kit.box((0.225, 0.012, 0.165), (-0.215, face - 0.005, z0 + 0.11), "plastic_black", k, bevel=0.006)
    kit.box((0.186, 0.002, 0.116), (-0.215, face - 0.0115, z0 + 0.137), kit.glow("panel_screen", "#26384A", 1.0), k, bevel=0)
    lit = kit.glow("panel_lines", "#C9DEEC", 1.5)
    sy = face - 0.0128
    p.boxes(kit, [(-0.215, sy, z0 + 0.237, 0.172, 0.0004, 0.007), (-0.215, sy, z0 + 0.155, 0.1, 0.0004, 0.002)] + [(-0.257 + i * 0.021, sy, z0 + 0.157, 0.012, 0.0004, 0.018 + 0.011 * (i * 2 % 5)) for i in range(5)], lit, k)
    p.boxes(kit, [(-0.285, sy, z0 + 0.16 + i * 0.018, 0.024, 0.0004, 0.01) for i in range(4)], kit.glow("panel_keys", "#5E7E96", 1.0), k)
    p.boxes(kit, [(-0.144, sy, z0 + 0.16 + i * 0.018, 0.02, 0.0004, 0.01) for i in range(4)], kit.glow("panel_mark", kit.GOLD, 1.0), k)

    def bezel(x, z, r=0.0155):
        kit.lathe([(r * 1.18, 0), (r * 1.18, 0.004), (r, 0.0075), (r * 0.8, 0.0075), (r * 0.8, 0.003)], (x, face, z), "steel", k, "Y", 40)

    def tag(x, z):
        kit.box((0.042, 0.0015, 0.013), (x, face - 0.0007, z), "paint_slate", k, bevel=0.0005)
        kit.box((0.026, 0.0004, 0.003), (x, face - 0.0016, z + 0.005), "paper", k, bevel=0)

    lamps = (("#F3F1E8", 1.6), ("#8FD0A0", 1.8), (kit.GOLD, 1.8), ("#8FB9DC", 1.6))
    for i, (colour, power) in enumerate(lamps):
        x, z = -0.04 + i * 0.062, z0 + 0.275
        bezel(x, z)
        kit.lathe([(0.0125, 0.002), (0.0125, 0.008), (0.009, 0.0125), (0, 0.014)], (x, face, z), kit.glow(f"pilot_{i}", colour, power * 0.5), k, "Y", 32)
        tag(x, z + 0.026)
    for i, tone in enumerate(("plastic_white", "plastic_black", "plastic_grey", "plastic_black")):
        x, z = -0.04 + i * 0.062, z0 + 0.185
        bezel(x, z)
        kit.lathe([(0.0125, 0.002), (0.0125, 0.0105), (0.011, 0.012), (0, 0.0115)], (x, face, z), tone, k, "Y", 32)
        tag(x, z + 0.026)
    for i in range(2):
        x, z = -0.02 + i * 0.09, z0 + 0.09
        bezel(x, z, 0.018)
        kit.cylinder(0.014, 0.012, (x, face - 0.008, z), "plastic_black", k, "Y", 0.002, 32)
        kit.box((0.009, 0.014, 0.034), (x, face - 0.02, z), "plastic_black", k, bevel=0.003, base=False, rot=(0, 35 - 70 * i, 0))
        tag(x, z + 0.03)
    x, z = 0.265, z0 + 0.215
    kit.cylinder(0.05, 0.004, (x, face - 0.002, z), "paint_gold", k, "Y", 0.001, 64)
    kit.cylinder(0.017, 0.03, (x, face - 0.018, z), "steel", k, "Y")
    kit.lathe([(0.019, 0.026), (0.03, 0.03), (0.032, 0.038), (0.029, 0.046), (0.018, 0.0505), (0, 0.052)], (x, face, z), kit.colour_mat("stop", kit.RED, 0.35, coat=0.3), k, "Y", 64)
    for z in (z0 + 0.06, z1 - 0.06):
        kit.cylinder(0.007, 0.05, (-W / 2 + 0.002, f - 0.004, z), "steel", k)
    kit.cylinder(0.014, 0.008, (W / 2 - 0.035, face - 0.004, z0 + 0.06), "steel", k, "Y", 0.002, 32)
    kit.box((0.003, 0.002, 0.014), (W / 2 - 0.035, face - 0.0085, z0 + 0.053), "plastic_black", k, bevel=0)

    # ------------------------------------------------ power door, hinged on the left
    q = kit.part(root, "power_door", (-1.6, -0.9, 0.1))
    g = kit.group("leaf", (-W / 2 + 0.002, FRONT - 0.012, SILL + 0.002), (0, 0, swing), q)
    dw, dh = W - 0.006, SPLIT - SILL - 0.004
    kit.box((dw, 0.003, dh), (dw / 2, -0.007, 0), "paint_white", g, bevel=0.001)
    for x in (0.0015, dw - 0.0015):
        kit.box((0.003, 0.02, dh), (x, 0.0, 0), "paint_white", g, bevel=0.001)
    for z in (0, dh - 0.003):
        kit.box((dw, 0.02, 0.003), (dw / 2, 0.0, z), "paint_white", g, bevel=0.001)
    seal = [(dw / 2, -0.001, z, dw - 0.03, 0.01, 0.01) for z in (0.01, dh - 0.02)] + [(x, -0.001, 0.01, 0.01, 0.01, dh - 0.02) for x in (0.016, dw - 0.016)]
    p.boxes(kit, seal, "rubber", g, "gasket")
    for x in (0.06, dw - 0.06):
        kit.box((0.026, 0.016, dh - 0.09), (x, 0.003, 0.045), "galvanised", g, bevel=0.002)
        p.boxes(kit, [(x, 0.0115, 0.07 + i * 0.025, 0.012, 0.001, 0.012) for i in range(int((dh - 0.13) / 0.025))], "plastic_black", g, "holes")
    for z in (0.045, dh - 0.071):
        kit.box((dw - 0.148, 0.016, 0.026), (dw / 2, 0.003, z), "galvanised", g, bevel=0.002)
    # lock rods and their gearbox
    x = dw - 0.034
    kit.tube([(x, 0.012, 0.02), (x, 0.012, dh - 0.02)], 0.005, "steel", g)
    kit.box((0.05, 0.024, 0.1), (x, 0.008, dh / 2 - 0.05), "steel_dark", g, bevel=0.004)
    for z in (0.12, dh - 0.12):
        kit.box((0.026, 0.02, 0.012), (x, 0.008, z), "plastic_black", g, bevel=0.002)
    # drawing pocket with the drawings in it
    kit.box((0.4, 0.032, 0.012), (dw / 2, 0.014, 0.24), "plastic_grey", g, bevel=0.003)
    kit.box((0.4, 0.003, 0.19), (dw / 2, 0.03, 0.24), "plastic_grey", g, bevel=0.002)
    for s in (-1, 1):
        kit.box((0.003, 0.032, 0.19), (dw / 2 + s * 0.1985, 0.014, 0.24), "plastic_grey", g, bevel=0.001)
    for i, lift in enumerate((0.05, 0.035, 0.06)):
        kit.box((0.3, 0.0015, 0.23), (dw / 2 - 0.03 + i * 0.012, 0.007 + i * 0.006, 0.225 + lift), "paper", g, bevel=0, rot=(0, i - 1, 0))
    # filter fan seen from behind
    kit.box((0.2, 0.03, 0.2), (dw / 2, 0.008, 0.98), "plastic_black", g, bevel=0.006)
    fz = kit.group("fan_back", (dw / 2, 0.026, 1.08), (-90, 0, 0), g)
    kit.cylinder(0.088, 0.002, (0, 0, -0.0015), "steel_dark", fz, bevel=0)
    p.fan(kit, fz, (0, 0, 0.012), 0.082, (0, 0, 0), blades=7, rings=8, wire=0.0011, dome=0.004, m="plastic_grey", guard="steel", ribs=4, depth=0.018)
    kit.tube([(dw / 2 - 0.09, 0.018, 1.0), (dw / 2 - 0.16, 0.016, 0.96), (0.09, 0.016, 0.96), (0.09, 0.016, 0.72), (0.02, 0.022, 0.7)], 0.006, "plastic_black", g, 0.04)
    kit.tube([(0.09, 0.012, 0.6), (0.09, 0.03, 0.53), (0.03, 0.03, 0.53), (0.003, 0.012, 0.6)], 0.004, WIRES["earth"], g, 0.03)
    p.warning(kit, g, (dw / 2, -0.0056, 0.72), 0.12, (90, 0, 180))
    for z in (0.12, dh / 2, dh - 0.12):
        kit.cylinder(0.008, 0.06, (-0.002, -0.002, z), "steel", g)
    if door != "open":
        kit.box((0.034, 0.012, 0.16), (dw - 0.04, -0.0145, dh / 2 - 0.08), "plastic_black", g, bevel=0.005)
        p.warning(kit, g, (dw / 2, -0.009, dh * 0.72), 0.12)
    return root
