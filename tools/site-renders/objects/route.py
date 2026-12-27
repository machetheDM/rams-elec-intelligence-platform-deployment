"""Where the company works: the road south from its base, one stretch per part.

The places and their order from north to south are the ones on the website
(frontend AboutSection.tsx). Distances are NOT to scale, and the page says so.
"""
import math
import random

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
    """A flat-topped bushveld tree."""
    import bmesh
    import bpy
    from mathutils import Vector, noise

    rnd = random.Random(seed)
    g = kit.group("tree", (x, y, 0), (0, 0, rnd.uniform(0, 360)), parent)
    bark = kit.colour_mat("bark", "#6B5846", 0.95)
    leaf = kit.colour_mat("leaf", "#5F7145", 0.95)
    top = 0.95 * size
    for a in range(4):
        t = a * math.pi / 2 + rnd.uniform(-0.4, 0.4)
        kit.tube([(0, 0, 0), (0.02, 0, top * 0.45), (math.cos(t) * 0.36 * size, math.sin(t) * 0.36 * size, top)], 0.022 * size, bark, g, bend=0.15)
    for k in range(9):
        t, r = rnd.uniform(0, 6.3), rnd.uniform(0, 0.42) * size
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        for v in bm.verts:
            v.co *= 1 + 0.42 * noise.noise(v.co * 2.6 + Vector((seed, k, 0))) + 0.16 * noise.noise(v.co * 9)
        me = bpy.data.meshes.new("canopy")
        bm.to_mesh(me)
        bm.free()
        o = kit.add(me, "canopy", leaf, g, (math.cos(t) * r, math.sin(t) * r, top + rnd.uniform(-0.04, 0.08) * size))
        o.scale = (0.33 * size, 0.33 * size, 0.12 * size)


def build(kit):
    root = kit.group("route")
    earth = kit.colour_mat("earth", "#B07E58", 0.95)
    veld = kit.colour_mat("veld", "#A89B6C", 0.98)
    tar = kit.colour_mat("tar", "#33363F", 0.9)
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
        ribbon(kit, 0.5, y0, y1, 0.006, kit.colour_mat("verge", "#8E8468", 1), p)
        ribbon(kit, 0.42, y0, y1, 0.012, tar, p)
        for s in (-1, 1):
            ribbon(kit, 0.012, y0, y1, 0.016, "paint_white", p, shift=s * 0.37)
        # the company's gold cable runs down the middle of the road
        n = 14
        kit.tube([(bend(y0 + (y1 - y0) * k / n), y0 + (y1 - y0) * k / n, 0.05) for k in range(n + 1)], 0.04, parent=p, bend=0.05)
        for n_sign, ((stretch, name), (x, y)) in enumerate(zip(plan, stops)):
            if stretch == i:
                sign(kit, name, x, y, p, first=n_sign == 0)
        for _tree in range(9):
            x, y = rnd.uniform(-WIDE / 2 + 0.4, WIDE / 2 - 0.4), rnd.uniform(y0 + 0.4, y1 - 0.2)
            # never between a sign and the camera, which stands 40 degrees to the right
            clear = True
            for sx, sy in stops:
                dx, dy = x - sx, y - sy
                nearer, across = 0.64 * dx - 0.77 * dy, 0.77 * dx + 0.64 * dy
                clear = clear and not (nearer > -0.3 and abs(across) < 1.35)
            if abs(x - bend(y)) > 1.5 and clear:
                thorn_tree(kit, x, y, rnd.uniform(0.7, 1.05), rnd.randrange(99), p)
        for _stone in range(26):
            x, y = rnd.uniform(-WIDE / 2 + 0.1, WIDE / 2 - 0.1), rnd.uniform(y0 + 0.1, y1 - 0.1)
            if abs(x - bend(y)) > 0.62:
                s = rnd.uniform(0.02, 0.05)
                kit.cylinder(s, s, (x, y, 0.01), "concrete", p, sides=7, radius2=s * 0.5)
    return root
