"""A commercial ice machine: the ice-making head on an insulated storage bin, door up, bin full."""
import math
import random

from mathutils import Vector, noise

from objects import _fittings as fit
from objects import _kitchen as k
from objects import _plant as p

HX = 0.38  # half the width of both boxes
SIDE = [(-0.4, 0.15), (-0.4, 0.62), (-0.17, 1.0), (0.4, 1.0), (0.4, 0.15)]  # the bin from the side
LEAN = math.degrees(math.atan2(0.23, 0.38))  # how far the bin mouth leans back
SLOPE = math.hypot(0.23, 0.38)
SWING = 80  # how far the door is lifted


def heap(x, y):
    """Height of the ice: a cone under the chute, slumped against the walls."""
    r = math.sqrt((y - 0.1) ** 2 + (x * 0.55) ** 2 + 0.004)
    return 0.915 - 0.6 * r + 0.02 * noise.noise((x * 9, y * 9, 3.7))


def ice(kit):
    """Clear ice with a cloudy heart. Shadow rays pass through, because without that every
    cube throws a solid black shadow on the ones below."""
    if "ice" in kit._mats:
        return kit._mats["ice"]
    m = kit.colour_mat("ice", "#F4F9FF", 0.05)
    nt = m.node_tree
    n, link, b = nt.nodes, nt.links.new, nt.nodes["Principled BSDF"]
    b.inputs["IOR"].default_value = 1.31
    # Light that has crossed more cubes than the renderer follows would otherwise end as black.
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = kit.rgb("#EEF4FA"), 0.06
    at, who, off = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeObjectInfo"), n.new("ShaderNodeVectorMath")
    cloud, level = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
    cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = 70, 4
    scale = n.new("ShaderNodeMath")
    scale.operation, scale.inputs[1].default_value = "MULTIPLY", 40
    link(who.outputs["Random"], scale.inputs[0])
    link(at.outputs["Object"], off.inputs[0])
    link(scale.outputs[0], off.inputs[1])
    link(off.outputs[0], cloud.inputs["Vector"])
    level.inputs["From Min"].default_value, level.inputs["From Max"].default_value = 0.42, 0.72
    level.inputs["To Min"].default_value, level.inputs["To Max"].default_value = 0.92, 0.3
    link(cloud.outputs["Fac"], level.inputs["Value"])
    link(level.outputs["Result"], b.inputs["Transmission Weight"])
    path, clear, mix = n.new("ShaderNodeLightPath"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
    clear.inputs["Color"].default_value = (0.96, 0.985, 1, 1)
    out = n["Material Output"]
    link(path.outputs["Is Shadow Ray"], mix.inputs[0])
    link(b.outputs[0], mix.inputs[1])
    link(clear.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out.inputs["Surface"])
    return m


def cube(kit, parent, seed, a=0.0168):
    """One ice cube, corners melted round, a hollow in the face that froze last."""
    index, v, f, n = {}, [], [], 8
    off = Vector((seed * 5.1, seed * 2.3, 0))

    def point(q):
        key = tuple(round(c, 5) for c in q)
        if key not in index:
            d = Vector(q)
            s = 1 / sum(abs(c) ** 9 for c in d) ** (1 / 9)
            hollow = 0.30 * max(0, 1 - (d.x * d.x + d.y * d.y) * 1.9) if d.z > 0.98 else 0
            e = d * s * (1 + 0.07 * noise.noise(d * 1.4 + off))
            index[key] = len(v)
            v.append((e.x * a, e.y * a * 0.94, (e.z - hollow) * a * 0.9))
        return index[key]

    for axis in range(3):
        for side in (-1, 1):
            for i in range(n):
                for j in range(n):
                    quad = []
                    for u, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        q = [0.0] * 3
                        q[axis], q[(axis + 1) % 3], q[(axis + 2) % 3] = side, 2 * u / n - 1, 2 * w / n - 1
                        quad.append(point(q))
                    f.append(tuple(quad if side > 0 else reversed(quad)))
    o = kit.add(kit.mesh("cube", v, f), "cube", ice(kit), parent, (0, 0, -50))
    o.data.set_sharp_from_angle(angle=math.pi)
    o.hide_render = True
    return o


def scoop(kit, parent, loc, rot, m):
    """A plain sheet-steel scoop, its mouth toward +X."""
    g = kit.group("scoop", loc, rot, parent)
    v, f, rows, cols = [], [], 12, 18
    for i in range(rows + 1):
        t = i / rows
        r = 0.052 * (1 - 0.75 * (1 - min(1, t / 0.22)) ** 2.2)
        for j in range(cols + 1):
            a = math.pi * (j / cols - 0.5) * 1.12
            x = 0.19 * t - 0.045 * max(0, t - 0.4) / 0.6 * (1 - math.cos(a)) * 1.2
            v.append((x, r * math.sin(a), 0.052 - r * math.cos(a)))
    f = [(i * (cols + 1) + j, i * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j + 1, (i + 1) * (cols + 1) + j) for i in range(rows) for j in range(cols)]
    f.append(tuple(reversed(range(cols + 1))))
    o = kit.add(kit.mesh("bowl", v, f), "bowl", m, g)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness = 0.0014
    kit.tube([(0.004, 0, 0.04), (-0.035, 0, 0.052), (-0.15, 0, 0.066)], 0.0105, m, g, 0.03, "handle")


def build(kit):
    root = kit.group("ice_machine")
    rng = random.Random(5)
    steel = k.brushed(kit)
    liner = kit.colour_mat("liner", "#E9EDEF", 0.35)

    # ------------------------------------------------ bin: base, legs, back and left side
    b = kit.part(root, "bin", (0, 0, -0.55))
    kit.box((0.752, 0.79, 0.04), (0, 0, 0.152), "galvanised", b, bevel=0.003)
    kit.box((0.68, 0.7, 0.02), (0, 0, 0.193), liner, b, bevel=0.002)
    kit.prism(SIDE, 0.003, (-HX, 0, 0), steel, b, "YZ", 0.001)
    kit.prism([(-0.355, 0.2), (-0.355, 0.62), (-0.16, 0.96), (0.355, 0.96), (0.355, 0.2)], 0.034, (-0.3765, 0, 0), liner, b, "YZ", 0.002)
    kit.box((0.69, 0.034, 0.77), (0, 0.375, 0.2), liner, b, bevel=0.002)
    for x in (-0.32, 0.32):
        for y in (-0.33, 0.33):
            kit.cylinder(0.021, 0.11, (x, y, 0.097), steel, b, radius2=0.025)
            k.foot(kit, b, x, y, 0.045)

    # ------------------------------------------------ the ice
    i_ = kit.part(root, "ice", (0, -1.0, 0.1))
    nx, ny = 30, 30
    v = [(-0.325 + 0.65 * i / nx, -0.34 + 0.68 * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]
    v = [(x * 0.94, y * 0.94, heap(x, y) - 0.034) for x, y, _ in v]
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    # The front and right sides go down as well: they show while the parts are coming together.
    rim = [i for i in range(nx + 1)] + [(j + 1) * (nx + 1) - 1 for j in range(1, ny + 1)]
    base = len(v)
    v += [(v[i][0], v[i][1], 0.51) for i in rim]
    f += [(base + n, base + n + 1, rim[n + 1], rim[n]) for n in range(len(rim) - 1)]
    kit.add(kit.mesh("bed", v, f), "bed", kit.colour_mat("bed", "#EEF3F6", 0.35), i_)
    protos = [cube(kit, i_, s) for s in range(6)]
    spots = []
    for layer in range(3):
        placed, tries = {}, 0
        while tries < 9000:
            tries += 1
            x, y = rng.uniform(-0.322, 0.322), rng.uniform(-0.336, 0.336)
            cell = (int(x // 0.031), int(y // 0.031))
            near = (q for a in (-1, 0, 1) for c in (-1, 0, 1) for q in placed.get((cell[0] + a, cell[1] + c), ()))
            if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 0.0305**2 for q in near):
                continue
            placed.setdefault(cell, []).append((x, y))
            z = heap(x, y) - 0.022 + layer * 0.0195 + rng.uniform(-0.004, 0.004)
            if layer < 2 or rng.random() < 0.55:
                spots.append((rng.randrange(6), (x, y, z), tuple(rng.uniform(0, 360) for _ in range(3)), rng.uniform(0.92, 1.08)))
    for face in range(2):
        for n in range(21):
            u = (n - 10) * 0.0315 + rng.uniform(-0.004, 0.004)
            x, y = (u, -0.325) if face == 0 else (0.31, u * 1.02)
            z = 0.515 + rng.uniform(-0.008, 0.008)
            while z < heap(x, y) - 0.01:
                spots.append((rng.randrange(6), (x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.006, 0.006), z), tuple(rng.uniform(0, 360) for _ in range(3)), rng.uniform(0.95, 1.1)))
                z += rng.uniform(0.028, 0.034)
    k.copies(kit, protos, spots, i_)
    scoop(kit, i_, (0.13, -0.225, heap(0.13, -0.225) + 0.035), (14, 9, 158), kit.colour_mat("cast", "#D9DADB", 0.38, 0.8))

    # ------------------------------------------------ bin: front, right side, top and mouth
    s = kit.part(root, "bin_front", (0.75, -0.5, -0.1))
    kit.prism(SIDE, 0.003, (HX - 0.003, 0, 0), steel, s, "YZ", 0.001)
    kit.prism([(-0.355, 0.2), (-0.355, 0.62), (-0.16, 0.96), (0.355, 0.96), (0.355, 0.2)], 0.034, (HX - 0.038, 0, 0), liner, s, "YZ", 0.002)
    kit.box((0.752, 0.004, 0.462), (0, -0.398, 0.152), steel, s, bevel=0.0015)
    kit.box((0.68, 0.036, 0.42), (0, -0.376, 0.196), liner, s, bevel=0.003)
    kit.box((0.752, 0.575, 0.022), (0, 0.105, 0.976), "galvanised", s, bevel=0.003)
    mouth = kit.group("mouth", (0, -0.17, 1.0), (-LEAN, 0, 0), s)
    for x in (-1, 1):
        kit.box((0.056, 0.034, SLOPE - 0.004), (x * 0.348, 0.018, -SLOPE), steel, mouth, bevel=0.003)
        kit.box((0.012, 0.006, SLOPE - 0.075), (x * 0.33, -0.002, -SLOPE + 0.032), "rubber", mouth, bevel=0.002)
    kit.box((0.752, 0.034, 0.032), (0, 0.018, -SLOPE), steel, mouth, bevel=0.003)
    kit.box((0.752, 0.034, 0.04), (0, 0.018, -0.044), steel, mouth, bevel=0.003)
    for z in (-SLOPE + 0.022, -0.036):
        kit.box((0.672, 0.006, 0.012), (0, -0.002, z), "rubber", mouth, bevel=0.002)
    drain = [(0.38, 0.3, 0.24), (0.42, 0.3, 0.24), (0.42, 0.3, 0.05), (0.42, 0.34, 0.03)]
    kit.tube(drain, 0.0105, "plastic_grey", s, 0.03, "drain")
    kit.cylinder(0.021, 0.014, (0.387, 0.3, 0.24), "plastic_grey", s, "X", sides=6)

    # ------------------------------------------------ head: base, back, left side, cooling machine
    c = kit.part(root, "condensing_unit", (-0.35, 0.8, 0.15))
    kit.box((0.752, 0.565, 0.014), (0, 0.105, 1.002), "galvanised", c, bevel=0.002)
    kit.box((0.752, 0.003, 0.72), (0, 0.386, 1.016), "galvanised", c, bevel=0.001)
    kit.box((0.003, 0.57, 0.73), (-0.3785, 0.105, 1.004), steel, c, bevel=0.001)
    p.compressor(kit, c, (-0.24, 0.24, 1.016), 0.085, 0.215)
    p.coil(kit, c, 0.33, 0.06, 0.25, (-0.19, -0.11, 1.018), rows=6, bends=0.018)
    kit.box((0.32, 0.012, 0.25), (-0.19, -0.066, 1.018), "galvanised", c)
    p.fan(kit, c, (-0.19, -0.02, 1.145), 0.105, (90, 0, 0), rings=5, guard=None)
    kit.cylinder(0.03, 0.14, (-0.06, 0.2, 1.12), "paint_gold", c, bevel=0.011)
    kit.cylinder(0.045, 0.2, (-0.06, 0.31, 1.13), "steel_dark", c, bevel=0.018)
    kit.tube([(-0.19, 0.24, 1.22), (-0.19, 0.24, 1.28), (-0.06, 0.2, 1.28), (-0.06, 0.2, 1.18)], 0.0055, "copper", c, 0.025)
    kit.tube([(-0.28, 0.26, 1.22), (-0.28, 0.26, 1.33), (-0.06, 0.31, 1.33), (-0.06, 0.31, 1.22)], 0.007, "copper", c, 0.03)
    kit.tube([(-0.06, 0.2, 1.06), (-0.06, 0.2, 1.035), (-0.06, 0.02, 1.035), (-0.015, -0.11, 1.05)], 0.0055, "copper", c, 0.02)
    kit.box((0.2, 0.05, 0.16), (-0.24, 0.355, 1.46), "plastic_grey", c, bevel=0.004)

    # ------------------------------------------------ evaporator: grid, water curtain, trough
    evaporator(kit, kit.part(root, "evaporator", (-0.75, 0.3, 0.75)), liner)

    # ------------------------------------------------ head: right side and top
    a = kit.part(root, "casing", (0.9, 0.0, 0.35))
    kit.box((0.003, 0.57, 0.73), (0.3785, 0.105, 1.004), steel, a, bevel=0.001)
    kit.box((0.766, 0.586, 0.02), (0, 0.105, 1.735), steel, a, bevel=0.0035)
    side = kit.group("side", (HX, 0.105, 0), (0, 0, 90), a)
    vents = fit.Bits()
    for i in range(8):
        vents.louvre(0.06, 1.08 + i * 0.026, 0.3, 0.015, 0.009)
        kit.box((0.29, 0.0006, 0.004), (0.06, -0.0002, 1.0765 + i * 0.026), "plastic_black", side, bevel=0)
    vents.make(kit, "louvres", steel, side)
    fit.screws(kit, side, [(x, 0, z) for x in (-0.268, 0.268) for z in (1.03, 1.37, 1.71)], r=0.005, out=0.002)
    fit.plate(kit, side, (0.17, 0, 1.6), 0.09, 0.055)
    fit.warning(kit, side, (0.065, 0, 1.6), 0.055)

    # ------------------------------------------------ head: front panel and grille
    q = kit.part(root, "front_panel", (0, -0.95, 0.2))
    y, grey = -0.186, kit.colour_mat("grille", "#26272A", 0.5)
    kit.box((0.752, 0.012, 0.425), (0, y, 1.307), steel, q, bevel=0.003)
    for x in (-1, 1):
        kit.box((0.022, 0.014, 0.296), (x * 0.365, y, 1.006), grey, q, bevel=0.003)
    for z in (1.006, 1.282):
        kit.box((0.71, 0.014, 0.02), (0, y, z), grey, q, bevel=0.003)
    kit.box((0.71, 0.002, 0.26), (0, y + 0.0065, 1.024), grey, q, bevel=0)
    for i in range(12):
        kit.box((0.71, 0.013, 0.0032), (0, y - 0.001, 1.036 + i * 0.0205), grey, q, bevel=0.001, rot=(-35, 0, 0))
    kit.box((0.008, 0.008, 0.26), (0, y, 1.024), grey, q, bevel=0.001)
    kit.prism(fit.rrect(0.15, 0.052, 0.006), 0.004, (0.255, y - 0.0095, 1.665), "plastic_black", q, bevel=0.0015)
    kit.prism(fit.rrect(0.062, 0.03, 0.003), 0.001, (0.222, y - 0.0103, 1.665), kit.colour_mat("dark_glass", "#0B0C10", 0.16, coat=1.0), q, bevel=0)
    kit.cylinder(0.0035, 0.002, (0.27, y - 0.0105, 1.665), kit.glow("ice_run", kit.GOLD, 5), q, "Y", 0.0008, 16)
    kit.prism(fit.rrect(0.022, 0.03, 0.003), 0.004, (0.305, y - 0.013, 1.665), "plastic_grey", q, bevel=0.0012)
    fit.screws(kit, q, [(x * 0.35, y - 0.006, z) for x in (-1, 1) for z in (1.33, 1.71)], r=0.0045, out=0.002)

    # ------------------------------------------------ bin door, lifted
    d = kit.part(root, "bin_door", (-0.9, -0.3, 0.75))
    g = kit.group("door", (0, -0.178, 1.005), (-LEAN - SWING, 0, 0), d)
    long = SLOPE - 0.012
    kit.box((0.744, 0.024, long - 0.02), (0, -0.012, -long + 0.021), "panel_white", g, bevel=0.007)
    kit.box((0.68, 0.004, long - 0.1), (0, -0.0245, -long + 0.065), "panel_white", g, bevel=0.0019)
    kit.box((0.64, 0.02, long - 0.07), (0, 0.01, -long + 0.036), liner, g, bevel=0.008)
    kit.prism([(0.002, 0), (-0.034, 0), (-0.04, 0.005), (-0.037, 0.011), (-0.027, 0.012), (-0.024, 0.0205), (0.002, 0.0205)], 0.744, (-0.372, 0, -long), "plastic_black", g, "YZ", 0.002)
    for x in (-0.3, 0.3):
        kit.cylinder(0.007, 0.07, (x, 0.004, 0.0), "steel", g, "X", 0.001, 24)
        kit.box((0.06, 0.004, 0.034), (x, -0.0262, -0.045), "steel", g, bevel=0.001)
        fit.screws(kit, g, [(x + t, -0.0282, -0.028) for t in (-0.018, 0.018)], r=0.004, out=0.002)
    return root


def evaporator(kit, e, liner):
    """The plate the ice grows on, the clear curtain in front of it and the water below."""
    x, w = 0.195, 0.28
    kit.box((0.004, 0.42, 0.68), (0.012, 0.05, 1.02), "panel_white", e, bevel=0.001)
    kit.box((w + 0.05, 0.02, 0.5), (x, 0.045, 1.17), liner, e, bevel=0.004)
    tin = kit.colour_mat("tinned", "#C9C6BE", 0.25, 1.0)
    z0, h, n, rows = 1.215, 0.36, 11, 14
    kit.box((w, 0.003, h), (x, 0.032, z0), tin, e, bevel=0)
    grid = [(x + (i / n - 0.5) * w, 0.018, z0, 0.0018, 0.027, h) for i in range(n + 1)]
    grid += [(x, 0.018, z0 + j * h / rows, w, 0.027, 0.0018) for j in range(rows + 1)]
    p.boxes(kit, grid, tin, e, "grid")
    for z in (z0 - 0.012, z0 + h + 0.002):
        kit.box((w + 0.03, 0.045, 0.012), (x, 0.013, z), "plastic_black", e, bevel=0.003)
    kit.cylinder(0.011, w + 0.03, (x, 0.0, z0 + h + 0.032), "plastic_white", e, "X", sides=24)
    kit.tube([(x + 0.15, 0.0, z0 + h + 0.032), (x + 0.165, 0.0, z0 + h + 0.032), (x + 0.165, 0.0, 1.12)], 0.009, p.pane(kit, "hose", "#E4EEF2", 0.8), e, 0.02)
    kit.box((w + 0.05, 0.17, 0.008), (x, -0.03, 1.045), "plastic_black", e, bevel=0.002)
    for y in (-0.111, 0.051):
        kit.box((w + 0.05, 0.008, 0.075), (x, y, 1.045), "plastic_black", e, bevel=0.002)
    for sx in (-1, 1):
        kit.box((0.008, 0.17, 0.075), (x + sx * (w / 2 + 0.021), -0.03, 1.045), "plastic_black", e, bevel=0.002)
    kit.cylinder(0.026, 0.09, (x + 0.09, -0.03, 1.13), "plastic_grey", e, bevel=0.006)
    kit.tube([(0.03, 0.09, 1.5), (0.1, 0.09, 1.5), (0.1, 0.09, 1.62), (0.02, 0.09, 1.62)], 0.0055, "copper", e, 0.02)
    curtain = p.pane(kit, "curtain", "#DCE8EE", 0.82)
    for i in range(7):
        kit.box((w / 7 - 0.003, 0.0012, 0.36), (x + (i - 3) * w / 7, -0.028 - 0.002 * (i % 2), z0 - 0.02), curtain, e, bevel=0, rot=(-3, 0, 0))
    kit.cylinder(0.005, w + 0.02, (x, -0.022, z0 + 0.35), "plastic_white", e, "X", sides=16)
