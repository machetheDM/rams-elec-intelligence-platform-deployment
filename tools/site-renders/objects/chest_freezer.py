"""A supermarket island freezer: an open tank under two sliding curved glass lids."""
import math
import random

from objects import _plant as p

L, D = 1.95, 0.95
FLOOR, TOP = 0.32, 0.8  # tank floor, top of the walls
WALL = 0.06
IX, IY = L / 2 - WALL, D / 2 - WALL  # inside half sizes of the tank


def arc(t, lift=0.0):
    """The curve of the lids across the freezer, t from -1 (front) to 1 (back)."""
    return t * 0.425, 0.862 + 0.1 * (1 - abs(t) ** 2.4) + lift


def strip(kit, parent, x, w, lo, hi, m, name="strip"):
    """A band of the lid's curve: from x to x + w, between two heights above the glass."""
    n = 28
    up = [arc(-1 + 2 * i / n, hi) for i in range(n + 1)]
    down = [arc(1 - 2 * i / n, lo) for i in range(n + 1)]
    return kit.prism(up + down, w, (x, 0, 0), m, parent, "YZ", bevel=0.0015, name=name)


def lid(kit, parent, x0, x1, lift):
    """One curved sliding lid: glass, end frames, front and back runners, a handle."""
    n, v = 28, []
    for i in range(n + 1):
        y, z = arc(-1 + 2 * i / n, lift + 0.006)
        v += [(x0 + 0.02, y, z), (x1 - 0.02, y, z)]
    kit.add(kit.mesh("glass", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]), "glass", p.pane(kit), parent)
    for x in (x0, x1 - 0.032):
        strip(kit, parent, x, 0.032, lift, lift + 0.014, "paint_slate")
    for s in (-1, 1):
        y, z = arc(s, lift)
        kit.box((x1 - x0, 0.028, 0.024), ((x0 + x1) / 2, y - s * 0.006, z - 0.006), "paint_slate", parent, bevel=0.005)


def bag(kit, w, d, h, m, parent):
    """A sealed bag of frozen food: a pillow with crimped ends."""
    nx, ny, v, f = 16, 12, [], []
    for s in (1, -1):
        for i in range(nx + 1):
            for j in range(ny + 1):
                a, b = 2 * i / nx - 1, 2 * j / ny - 1
                fat = max(0.0, (1 - abs(a) ** 3.5) * (1 - abs(b) ** 2.6)) ** 0.6
                lump = 0.08 * math.sin(7 * a + 2 * b) * math.cos(6 * b - a)
                v.append((a * w / 2, b * d / 2 * (1 - 0.06 * (1 - abs(a))), h / 2 + s * h / 2 * fat * (1 + lump)))
    row = ny + 1
    for k in (0, 1):
        for i in range(nx):
            for j in range(ny):
                n = k * (nx + 1) * row + i * row + j
                q = (n, n + row, n + row + 1, n + 1)
                f.append(q if k == 0 else q[::-1])
    return kit.add(kit.mesh("bag", v, f), "bag", m, parent, (0, 0, -50))


def build(kit):
    root = kit.group("chest_freezer")
    rng = random.Random(3)

    # ------------------------------------------------ back, left side, tank floor, base
    a = kit.part(root, "tank_back", (0, 0.9, 0))
    for x in (-0.86, 0.86):
        for y in (-0.36, 0.36):
            kit.cylinder(0.035, 0.026, (x, y, 0.035), "rubber", a, "X", 0.006)
            kit.box((0.04, 0.05, 0.012), (x, y, 0.066), "steel", a, bevel=0.002)
    kit.box((L - 0.04, D - 0.04, 0.012), (0, 0, 0.078), "galvanised", a, bevel=0.002)
    kit.box((L, WALL, TOP - 0.3), (0, D / 2 - WALL / 2, 0.3), "panel_white", a, bevel=0.004)
    kit.box((WALL, D - WALL - 0.002, TOP - 0.3), (-L / 2 + WALL / 2, -WALL / 2, 0.3), "panel_white", a, bevel=0.004)
    kit.box((L - 0.1, 0.012, 0.21), (0, D / 2 - 0.03, 0.09), "paint_slate", a, bevel=0.002)
    kit.box((2 * IX, 2 * IY, 0.02), (0, 0, FLOOR - 0.02), "galvanised", a, bevel=0.002)

    # ------------------------------------------------ cooling machine under the tank
    c = kit.part(root, "condensing_unit", (1.2, -0.9, 0))
    p.compressor(kit, c, (0.62, 0.05, 0.092), 0.08, 0.2)
    p.coil(kit, c, 0.42, 0.07, 0.17, (0.22, -0.27, 0.095), rows=5, bends=0.018)
    p.fan(kit, c, (0.22, -0.165, 0.18), 0.076, (90, 0, 0), rings=5, guard=None)
    kit.cylinder(0.03, 0.13, (0.42, 0.12, 0.16), "steel", c)
    kit.tube([(0.67, 0.05, 0.27), (0.67, 0.05, 0.285), (0.48, 0.05, 0.285), (0.48, -0.27, 0.285), (0.44, -0.27, 0.23)], 0.006, "copper", c, 0.02)
    kit.tube([(0.43, -0.28, 0.12), (0.5, -0.28, 0.12), (0.5, 0.0, 0.12), (0.42, 0.12, 0.12)], 0.006, "copper", c, 0.02)

    # ------------------------------------------------ frozen stock between wire dividers
    s = kit.part(root, "stock", (0, 0, 0.75))
    colours = {"ice": "#C9DAE4", "deep": "#46678A", "leaf": "#6C8F76", "sand": "#DECFB0", "snow": "#F1F2F0", "corn": "#D9A13C", "ink": "#39425A"}
    tone = {k: kit.colour_mat(f"frozen_{k}", v, 0.38, coat=0.35) for k, v in colours.items()}
    cells = 5
    cw, cd = 2 * IX / cells, IY
    for i in range(1, cells):
        x = -IX + i * cw
        for z in (FLOOR + 0.02, FLOOR + 0.2, TOP - 0.02):
            kit.cylinder(0.003, 2 * IY - 0.01, (x, 0, z), "steel", s, "Y", 0, 10)
        p.boxes(kit, [(x, -IY + 0.03 + k * 0.032, FLOOR + 0.005, 0.0028, 0.0028, TOP - 0.025 - FLOOR) for k in range(int((2 * IY - 0.04) / 0.032))], "steel", s, "divider")
    for z in (FLOOR + 0.2, TOP - 0.02):
        kit.cylinder(0.003, 2 * IX - 0.01, (0, 0, z), "steel", s, "X", 0, 10)
    p.boxes(kit, [(-IX + 0.03 + k * 0.032, 0, FLOOR + 0.005, 0.0028, 0.0028, TOP - 0.025 - FLOOR) for k in range(int((2 * IX - 0.04) / 0.032))], "steel", s, "divider")

    bags = {k: bag(kit, 0.2, 0.14, 0.046, tone[k], s) for k in ("ice", "leaf", "corn", "snow")}
    tub = {k: [kit.lathe([(0, 0), (0.062, 0), (0.07, 0.085)], (0, 0, -50), tone[k], s, sides=40), kit.lathe([(0.074, 0.08), (0.074, 0.094), (0.07, 0.098), (0.063, 0.098), (0.061, 0.095), (0, 0.095)], (0, 0, -50), tone[lid_tone], s, sides=40)] for k, lid_tone in (("snow", "deep"), ("sand", "snow"))}
    for pattern in [*bags.values(), *(o for pair in tub.values() for o in pair)]:
        pattern.hide_render = True

    def show(o, loc, rot=(0, 0, 0)):
        p.clone(o, loc, s, rot).hide_render = False

    plan = [
        [("carton", "deep"), ("bag", "ice"), ("carton", "sand"), ("bag", "leaf"), ("tub", "snow")],
        [("bag", "corn"), ("tub", "sand"), ("flat", "snow"), ("carton", "leaf"), ("bag", "snow")],
    ]
    for r, kinds in enumerate(plan):
        for i, (kind, k) in enumerate(kinds):
            x0, y0 = -IX + i * cw, -IY + r * cd
            cx, cy = x0 + cw / 2, y0 + cd / 2
            level = TOP - 0.035 - rng.uniform(0.0, 0.035)
            if kind == "bag":
                kit.box((cw - 0.03, cd - 0.03, level - 0.14 - FLOOR), (cx, cy, FLOOR), tone[k], s, bevel=0.02)
                for j in range(16):
                    show(bags[k], (cx + (j % 4 // 2 - 0.5) * 0.14 + rng.uniform(-0.03, 0.03), cy + (j % 2 - 0.5) * 0.15 + rng.uniform(-0.03, 0.03), level - 0.15 + j * 0.0065), (rng.uniform(-9, 9), rng.uniform(-11, 11), 90 + rng.uniform(-30, 30)))
            elif kind == "tub":
                for q in range(int((level - FLOOR) / 0.1)):
                    for m in range(2):
                        for n in range(2):
                            if (q, m, n) != (int((level - FLOOR) / 0.1) - 1, 1, 0):
                                for o in tub[k]:
                                    show(o, (cx + (m - 0.5) * 0.155, cy + (n - 0.5) * 0.165, FLOOR + q * 0.1), (0, 0, rng.uniform(0, 90)))
            else:
                w, d, h = (0.1, 0.17, 0.06) if kind == "carton" else (0.27, 0.27, 0.035)
                nx, ny, nz = int((cw - 0.02) / w), int((cd - 0.02) / d), int((level - FLOOR) / h)
                for q in range(nz):
                    for m in range(nx):
                        for n in range(ny):
                            if q == nz - 1 and rng.random() < 0.35:
                                continue
                            px, py = cx + (m - (nx - 1) / 2) * (w + 0.003), cy + (n - (ny - 1) / 2) * (d + 0.003)
                            g = kit.group("box", (px, py, FLOOR + q * (h + 0.0006)), (0, 0, rng.uniform(-1.5, 1.5)), s)
                            kit.box((w, d, h), (0, 0, 0), tone[k], g, bevel=0.0015)
                            kit.box((w * 0.66, d * 0.5, 0.0005), (0, 0, h), tone["snow" if k != "snow" else "ice"], g, bevel=0)

    # ------------------------------------------------ kick panel with the air grille and controls
    g = kit.part(root, "grille", (0, -1.3, 0))
    kit.box((L - 0.03, 0.012, 0.205), (0, -D / 2 + 0.022, 0.092), "paint_slate", g, bevel=0.003)
    kit.box((0.012, 0.86, 0.205), (L / 2 - 0.022, -0.02, 0.092), "paint_slate", g, bevel=0.003)
    for i in range(8):
        z = 0.115 + i * 0.02
        kit.prism([(0, 0), (-0.012, 0), (0, 0.012)], 0.62, (-0.1, -D / 2 + 0.016, z), "paint_slate", g, "YZ", bevel=0.001)
        kit.box((0.6, 0.002, 0.008), (0.21, -D / 2 + 0.0155, z - 0.0085), "plastic_black", g, bevel=0)
    kit.box((0.17, 0.012, 0.085), (0.72, -D / 2 + 0.011, 0.152), "plastic_black", g, bevel=0.004)
    kit.box((0.075, 0.002, 0.036), (0.69, -D / 2 + 0.0045, 0.18), p.pane(kit), g, bevel=0)
    for i in range(3):
        kit.cylinder(0.006, 0.004, (0.75 + i * 0.018, -D / 2 + 0.004, 0.186), "plastic_grey", g, "Y", 0.001, 20)
    kit.cylinder(0.004, 0.004, (0.75, -D / 2 + 0.004, 0.21), kit.glow("freezer_run", kit.GOLD, 4), g, "Y", 0.001, 16)
    kit.cylinder(0.014, 0.05, (-0.8, -D / 2 + 0.0, 0.12), "steel", g, "Y", 0.002)
    kit.cylinder(0.021, 0.014, (-0.8, -D / 2 - 0.022, 0.12), "plastic_black", g, "Y", 0.003, 8)

    # ------------------------------------------------ front and right side
    f = kit.part(root, "body_front", (0.5, -0.7, 0))
    kit.box((L - WALL - 0.002, WALL, TOP - 0.3), (WALL / 2, -D / 2 + WALL / 2, 0.3), "paint_white", f, bevel=0.006)
    kit.box((WALL, D - 2 * WALL - 0.004, TOP - 0.3), (L / 2 - WALL / 2, 0, 0.3), "paint_white", f, bevel=0.004)
    kit.box((L + 0.026, 0.014, 0.05), (0, -D / 2 - 0.007, 0.6), "paint_gold", f, bevel=0.006)
    kit.box((0.014, D - 0.01, 0.05), (L / 2 + 0.007, 0.005, 0.6), "paint_gold", f, bevel=0.006)
    for z in (0.592, 0.65):
        kit.box((L + 0.012, 0.007, 0.008), (0, -D / 2 - 0.0035, z), "steel", f, bevel=0.002)
        kit.box((0.007, D, 0.008), (L / 2 + 0.0035, 0, z), "steel", f, bevel=0.002)
    for x in (-0.33, 0.33):
        kit.box((0.003, 0.002, 0.27), (x, -D / 2 - 0.0002, 0.31), "steel_dark", f, bevel=0)
    p.plate(kit, f, (L / 2 + 0.0005, 0.33, 0.52), 0.09, 0.055, (90, 0, 90))
    p.warning(kit, f, (L / 2 + 0.0005, 0.33, 0.44), 0.05, (90, 0, 90))

    # ------------------------------------------------ rim with the lid tracks and lamps
    r = kit.part(root, "rim", (0, 0, 1.35))
    lamp = kit.glow("freezer_led", "#F2F8FF", 42)
    for q in (1, -1):
        kit.box((L + 0.012, WALL + 0.012, 0.045), (0, q * (D / 2 - WALL / 2 + 0.003), TOP + 0.001), "steel", r, bevel=0.008)
        kit.box((L - 0.02, 0.012, 0.016), (0, q * (D / 2 - 0.012), TOP + 0.045), "steel", r, bevel=0.002)
        kit.box((2 * IX - 0.1, 0.008, 0.012), (0, q * (IY - 0.012), TOP + 0.014), lamp, r, bevel=0.002)
    for q in (-1, 1):
        kit.box((WALL + 0.012, D - 2 * WALL - 0.004, 0.045), (q * (L / 2 - WALL / 2 + 0.003), 0, TOP + 0.001), "steel", r, bevel=0.008)
        n = 28
        top = [arc(-1 + 2 * i / n, 0.034) for i in range(n + 1)]
        kit.prism([*top, (0.425, TOP + 0.046), (-0.425, TOP + 0.046)], 0.014, (q * (L / 2 - 0.018) - 0.007, 0, 0), "paint_white", r, "YZ", 0.003)

    # ------------------------------------------------ lids; the right one has been slid part open
    low = kit.part(root, "lid_lower", (-0.35, 0, 1.8))
    lid(kit, low, -L / 2 + 0.03, 0.02, 0.0)
    high = kit.part(root, "lid_upper", (0.35, 0, 2.1))
    x0, x1 = -0.34, 0.63
    lid(kit, high, x0, x1, 0.017)
    y, z = arc(-0.62, 0.031)
    kit.box((0.022, 0.2, 0.02), (x1 - 0.016, y + 0.1, z + 0.006), "steel", high, bevel=0.007, rot=(13, 0, 0))
    return root
