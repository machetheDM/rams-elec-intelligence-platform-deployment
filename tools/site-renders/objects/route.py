"""Where the company works: the road south from its base, one stretch per part.

The places and their order from north to south are the ones on the website
(frontend AboutSection.tsx). Distances are NOT to scale, and the page says so.
"""
import math
import random

import nature

STRETCHES = (
    ("base", ("Polokwane", "Mankweng")),
    ("north", ("Mokopane", "Bela-Bela")),
    ("middle", ("Pretoria East", "Centurion")),
    ("south", ("Midrand", "Sandton", "Soweto")),
)
WIDE, LONG, THICK = 5.8, 2.9, 0.4
UP = THICK + 0.03  # the slabs stand on the floor, so their cut edge shows


def bend(y):
    return 0.85 * math.sin(y * 0.72 + 0.5)


def ribbon(kit, half, y0, y1, z, m, parent, shift=0.0, steps=26):
    v, f = [], []
    for i in range(steps + 1):
        y = y0 + (y1 - y0) * i / steps
        s = 0.85 * 0.72 * math.cos(y * 0.72 + 0.5)
        n = math.hypot(1, s)
        nx, ny = 1 / n, -s / n
        c = bend(y)
        v += [(c + nx * (shift - half), min(max(y + ny * (shift - half), y0), y1), z), (c + nx * (shift + half), min(max(y + ny * (shift + half), y0), y1), z)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps)]
    return kit.add(kit.mesh("ribbon", v, f), "ribbon", m, parent)


def sign(kit, name, x, y, parent, first=False):
    """A two-post road sign turned to face the reader."""
    g = kit.group("sign", (x, y, 0), (0, 0, 33), parent)
    w = 0.34 + 0.155 * len(name)
    for s in (-1, 1):
        kit.cylinder(0.026, 1.0, (s * w * 0.32, 0.03, 0.5), "galvanised", g)
    kit.box((w, 0.035, 0.46), (0, 0, 0.86), "paint_gold" if first else "paint_slate", g, bevel=0.016)
    kit.box((w - 0.05, 0.008, 0.41), (0, -0.02, 0.885), "paint_slate" if first else "paint_white", g, bevel=0.004)
    kit.box((w - 0.075, 0.008, 0.385), (0, -0.0235, 0.8975), "paint_gold" if first else "paint_slate", g, bevel=0.004)
    kit.text(name, 0.25, (0, -0.029, 1.085), "plastic_black" if first else "paint_white", g, depth=0.002)


def thorn_tree(kit, x, y, size, seed, parent):
    """A flat-topped bushveld tree: forked trunk, and a canopy of a few thousand small leaves."""
    rnd = random.Random(seed)
    g = kit.group("tree", (x, y, 0), (0, 0, rnd.uniform(0, 360)), parent)
    bark = kit.colour_mat("bark", "#6A5743", 0.95)
    leaves = [kit.colour_mat(f"leaf{i}", c, 0.7) for i, c in enumerate(("#5D7038", "#73834A", "#4B5F30", "#87905A"))]
    top, clumps = 0.95 * size, []
    for a in range(5):
        t = a * 1.257 + rnd.uniform(-0.35, 0.35)
        reach = rnd.uniform(0.2, 0.44) * size
        end = (math.cos(t) * reach, math.sin(t) * reach, top * rnd.uniform(0.93, 1.03))
        kit.tube([(0, 0, 0), (0.02, 0, top * rnd.uniform(0.34, 0.5)), end], 0.015 * size, bark, g, bend=0.15)
        clumps.append(end)
        for s in (-0.6, 0.6):
            twig = (end[0] + math.cos(t + s) * 0.15 * size, end[1] + math.sin(t + s) * 0.15 * size, end[2] + 0.05 * size)
            kit.tube([(end[0] * 0.7, end[1] * 0.7, end[2] * 0.86), twig], 0.007 * size, bark, g)
            clumps.append(twig)
    kit.cylinder(0.026 * size, top * 0.45, (0.008, 0, top * 0.22), bark, g, radius2=0.017 * size, sides=12)
    v, f, slot = [], [], []
    for cx, cy, cz in clumps:
        for _ in range(330):
            a, b, q = rnd.uniform(0, 6.283), rnd.uniform(-1, 1), rnd.random() ** 0.4
            flat = math.sqrt(1 - b * b)
            c = (cx + math.cos(a) * flat * q * 0.2 * size, cy + math.sin(a) * flat * q * 0.2 * size, cz + 0.03 + b * q * 0.062 * size)
            u, w, s = rnd.uniform(0, 6.283), rnd.uniform(-0.9, 0.9), rnd.uniform(0.011, 0.022) * size
            d = (math.cos(u) * s, math.sin(u) * s, w * s)
            e = (-math.sin(u) * s * 0.5, math.cos(u) * s * 0.5, rnd.uniform(-0.4, 0.4) * s)
            n = len(v)
            v += [tuple(c[k] - d[k] for k in range(3)), tuple(c[k] + e[k] for k in range(3)), tuple(c[k] + d[k] for k in range(3)), tuple(c[k] - e[k] for k in range(3))]
            f.append((n, n + 1, n + 2, n + 3))
            slot.append(rnd.choices(range(4), (4, 3, 3, 1))[0])
    me = kit.mesh("leaves", v, f)
    kit.add(me, "leaves", None, g)
    for m in leaves:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", slot)


def build(kit):
    root = kit.group("route")
    earth = nature.worn("earth", kit.rgb("#A8714A"), kit.rgb("#6E4630"), 2.6, 1.6)
    veld = nature.worn("veld", kit.rgb("#A48E62"), kit.rgb("#7D6A45"), 1.3, 1.0)
    dry = [kit.colour_mat(f"dry{i}", c, 0.8) for i, c in enumerate(("#B9A668", "#A39A58", "#8A8B4C", "#C9B87E", "#75803F"))]
    tar = nature.worn("tar", kit.rgb("#474A51"), kit.rgb("#34363D"), 3, 0.7)
    rnd = random.Random(4)
    # Every sign's place first, so that no tree hides a sign on a later stretch.
    stops, plan = [], []
    for i, (_, places) in enumerate(STRETCHES):
        for k, name in enumerate(places):
            y = (2 - i) * LONG - LONG * (k + 0.55) / len(places)
            side = 1 if len(stops) % 2 else -1
            stops.append((bend(y) + side * (0.68 + (0.34 + 0.155 * len(name)) * 0.42), y))
            plan.append((i, name))
    for i, (key, _) in enumerate(STRETCHES):
        y1 = 2 * LONG - i * LONG
        y0 = y1 - LONG + 0.03
        piece = kit.part(root, key, (0.5 * (-1) ** i, -1.4, 3.2))
        p = kit.group(key + "_top", (0, 0, UP), parent=piece)
        mid = (y0 + y1) / 2
        kit.box((WIDE, y1 - y0, THICK), (0, mid, -THICK - 0.03), earth, p, bevel=0.035)
        kit.box((WIDE, y1 - y0, 0.05), (0, mid, -0.05), veld, p, bevel=0.018)
        tufts = []
        while len(tufts) < 1500:
            x, y = rnd.uniform(-WIDE / 2 + 0.03, WIDE / 2 - 0.03), rnd.uniform(y0 + 0.02, y1 - 0.02)
            # grass grows in patches, and thins out towards the tar
            if abs(x - bend(y)) > 0.5 + rnd.random() * 0.3 and nature.patchy(x, y) > rnd.uniform(-0.5, 0.35):
                tufts.append((x, y, rnd.uniform(0.5, 1.1)))
        nature.blades(kit, "veld", tufts, 0.085, dry, p, rnd, per=11, lean=0.9)
        ribbon(kit, 0.5, y0, y1, 0.006, nature.worn("verge", kit.rgb("#9C8B6C"), kit.rgb("#7A6A50"), 6, 1.2), p)
        ribbon(kit, 0.42, y0, y1, 0.012, tar, p)
        for s in (-1, 1):
            ribbon(kit, 0.012, y0, y1, 0.016, "paint_white", p, shift=s * 0.37)
        # the company's gold cable runs down the middle of the road
        n = 14
        kit.tube([(bend(y0 + (y1 - y0) * k / n), y0 + (y1 - y0) * k / n, 0.05) for k in range(n + 1)], 0.04, parent=p, bend=0.05)
        for n_sign, ((stretch, name), (x, y)) in enumerate(zip(plan, stops)):
            if stretch == i:
                sign(kit, name, x, y, p, first=n_sign == 0)
        for _tree in range(34):
            x, y = rnd.uniform(-WIDE / 2 + 0.4, WIDE / 2 - 0.4), rnd.uniform(y0 + 0.4, y1 - 0.2)
            # never between a sign and the camera, which stands 40 degrees to the right
            clear = True
            for sx, sy in stops:
                dx, dy = x - sx, y - sy
                nearer, across = 0.64 * dx - 0.77 * dy, 0.77 * dx + 0.64 * dy
                clear = clear and not (nearer > -1.0 and abs(across) < 1.25)
            if abs(x - bend(y)) > 1.4 and clear:
                thorn_tree(kit, x, y, rnd.uniform(0.85, 1.25), rnd.randrange(99), p)
        for _stone in range(26):
            x, y = rnd.uniform(-WIDE / 2 + 0.1, WIDE / 2 - 0.1), rnd.uniform(y0 + 0.1, y1 - 0.1)
            if abs(x - bend(y)) > 0.62:
                s = rnd.uniform(0.02, 0.05)
                kit.cylinder(s, s, (x, y, 0.01), "concrete", p, sides=7, radius2=s * 0.5)
    return root
