"""Where the company works: Limpopo's five districts and Pretoria, one piece of land each.

Every town in Limpopo and, in Gauteng, Pretoria only (the owner, 28 December 2026; see
frontend/src/lib/areas.ts). The pieces lie roughly as the districts do, north at the far
side. It is a model, NOT to scale, and the page says so. Signs name the larger towns; the
page lists the rest.
"""
import math
import random

import nature

TW, TD, THICK = 6.2, 5.0, 0.5  # a piece of land
UP = THICK + 0.03  # the land stands on the floor, so its cut edge shows

# id: middle of the piece, how far it stands off when apart, its roads, its signs.
# In painting order, furthest from the camera first. Roads meet at the shared edges.
LAND = {
    "vhembe": ((0, TD), (0, 1.6, 2.6), [
        [(0.2, 2.5), (-0.5, 4.2), (0.1, 5.6), (-0.4, 7.5)],
        [(-0.35, 4.6), (1.2, 5.3), (2.2, 5.1)],
    ], [("Musina", -1.7, 6.6), ("Louis Trichardt", -1.55, 4.0), ("Thohoyandou", 1.75, 5.9)]),
    "waterberg": ((-TW, 0), (-2.4, 0, 2.6), [
        [(-3.1, -0.4), (-4.6, -1.3), (-4.4, -2.5)],
        [(-4.5, -1.2), (-6.0, -0.2), (-8.6, 0.8)],
    ], [("Lephalale", -8.2, -0.55), ("Modimolle", -6.2, 1.6), ("Mokopane", -4.1, 1.15), ("Bela-Bela", -6.4, -1.7)]),
    "capricorn": ((0, 0), (0, 0, 3.4), [
        [(-3.1, -0.4), (-1.4, 0.1), (0, 0), (1.6, 0.5), (3.1, 0.3)],
        [(0, 0), (0.6, 1.3), (0.2, 2.5)],
        [(0, 0), (0.5, -1.2), (1.4, -2.5)],
    ], [("Polokwane", -1.15, 1.15), ("Mankweng", 1.95, 1.45), ("Lebowakgomo", -0.95, -1.3)]),
    "mopani": ((TW, 0), (2.4, 0, 2.6), [
        [(3.1, 0.3), (4.8, -0.3), (6.6, 0.3), (9.2, 0.1)],
        [(5.0, -0.28), (5.4, 1.2), (6.2, 2.4)],
    ], [("Tzaneen", 4.3, 1.0), ("Giyani", 7.3, 1.7), ("Phalaborwa", 7.7, -0.95)]),
    "pretoria": ((-TW / 2 - 0.4, -TD), (-1.2, -2.0, 2.4), [
        [(-4.4, -2.5), (-4.1, -4.0), (-3.2, -5.4), (-3.4, -7.4)],
    ], [("Pretoria", -5.0, -5.2)]),
    "sekhukhune": ((TW / 2 + 0.4, -TD), (1.2, -2.0, 2.4), [
        [(1.4, -2.5), (2.0, -4.0), (3.8, -4.9), (6.6, -4.4)],
        [(2.3, -4.2), (1.6, -5.8), (0.9, -7.0)],
    ], [("Burgersfort", 4.6, -3.55), ("Groblersdal", 3.2, -6.4)]),
}


def smooth(pts, n=9):
    """A curve through the points, straight at both ends."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for k in range(n):
            t = k / n
            out.append(tuple(
                0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3)
                for j in (0, 1)))
    return [*out, tuple(pts[-1])]


def away(x, y, roads):
    """Distance from the nearest road."""
    return min(math.hypot(x - a, y - b) for r in roads for a, b in r)


def ribbon(kit, line, half, z, m, parent, inside, shift=0.0):
    """A strip along a line, kept within its own piece of land."""
    x0, x1, y0, y1 = inside
    v = []
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / n, (b[0] - a[0]) / n
        for s in (shift - half, shift + half):
            v.append((min(max(x + nx * s, x0), x1), min(max(y + ny * s, y0), y1), z))
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(line) - 1)]
    o = kit.add(kit.mesh("ribbon", v, f), "ribbon", m, parent)
    o.data.flip_normals() if o.data.polygons[0].normal.z < 0 else None
    return o


def sign(kit, name, x, y, parent, first=False, big=1.45):
    """A two-post road sign turned to face the reader."""
    g = kit.group("sign", (x, y, 0), (0, 0, 33), parent)
    g.scale = (big,) * 3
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
    veld = nature.worn("veld", kit.rgb("#A48E62"), kit.rgb("#7D6A45"), 0.9, 1.0)
    verge = nature.worn("verge", kit.rgb("#9C8B6C"), kit.rgb("#7A6A50"), 6, 1.2)
    tar = nature.worn("tar", kit.rgb("#474A51"), kit.rgb("#34363D"), 3, 0.7)
    dry = [kit.colour_mat(f"dry{i}", c, 0.8) for i, c in enumerate(("#B9A668", "#A39A58", "#8A8B4C", "#C9B87E", "#75803F"))]
    rnd = random.Random(4)
    signs = [(x, y) for _, _, _, s in LAND.values() for _, x, y in s]
    for key, ((cx, cy), apart, lines, names) in LAND.items():
        piece = kit.part(root, key, apart)
        p = kit.group(key + "_top", (0, 0, UP), parent=piece)
        x0, x1, y0, y1 = cx - TW / 2 + 0.02, cx + TW / 2 - 0.02, cy - TD / 2 + 0.02, cy + TD / 2 - 0.02
        inside = (x0, x1, y0, y1)
        kit.box((x1 - x0, y1 - y0, THICK), (cx, cy, -THICK - 0.03), earth, p, bevel=0.04)
        kit.box((x1 - x0, y1 - y0, 0.05), (cx, cy, -0.05), veld, p, bevel=0.018)
        roads = [smooth(line) for line in lines]
        for k, r in enumerate(roads):
            ribbon(kit, r, 0.5, 0.004 + 0.001 * k, verge, p, inside)
        for k, r in enumerate(roads):
            ribbon(kit, r, 0.4, 0.009 + 0.001 * k, tar, p, inside)
            for s in (-1, 1):
                ribbon(kit, r, 0.014, 0.014, "paint_white", p, inside, shift=s * 0.345)
        for k, r in enumerate(roads[1:]):  # clear the painted edge lines out of the junction
            ribbon(kit, r[:4], 0.36, 0.0155, tar, p, inside)
        for r in roads:  # the company's gold cable runs down the middle of every road
            kit.tube([(x, y, 0.06) for x, y in r], 0.05, parent=p, bend=0.05)
        for name, x, y in names:
            sign(kit, name, x, y, p, first=name == "Polokwane")
        tufts = []
        while len(tufts) < 2300:
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if away(x, y, roads) > 0.5 + rnd.random() * 0.3 and nature.patchy(x, y, 0.7) > rnd.uniform(-0.5, 0.35):
                tufts.append((x, y, rnd.uniform(0.6, 1.3)))
        nature.blades(kit, "veld", tufts, 0.11, dry, p, rnd, per=11, lean=0.9)
        for _tree in range(26):
            x, y = rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5)
            # never on a road, nor between a sign and the camera (40 degrees to the right)
            clear = away(x, y, roads) > 1.0
            for sx, sy in signs:
                nearer, across = 0.64 * (x - sx) - 0.77 * (y - sy), 0.77 * (x - sx) + 0.64 * (y - sy)
                clear = clear and not (-2.2 < nearer < 6 and abs(across) < 2.1)
            if clear:
                thorn_tree(kit, x, y, rnd.uniform(1.2, 1.8), rnd.randrange(99), p)
        for _stone in range(40):
            x, y = rnd.uniform(x0 + 0.1, x1 - 0.1), rnd.uniform(y0 + 0.1, y1 - 0.1)
            if away(x, y, roads) > 0.6:
                s = rnd.uniform(0.02, 0.06)
                kit.cylinder(s, s, (x, y, 0.01), "concrete", p, sides=7, radius2=s * 0.5)
    return root
