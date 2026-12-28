"""A split air conditioner on a freestanding piece of plastered brick wall: outdoor
unit on brackets below, indoor unit above, the pipes between them in trunking.
"""
import math

from objects import _fittings as fit

FOOT = 0.08  # top of the strip the wall stands on
OX, OZ = 0.08, 0.42  # outdoor unit: middle, and underside
BACK, FACE = -0.13, -0.45  # outdoor unit: rear and front
TOP = OZ + 0.58
FAN_X, FAN_Z = OX - 0.115, OZ + 0.30
IX, IZ = -0.22, 1.66  # indoor unit: middle, and underside
TRUNK = 0.70


def _wall(kit, root):
    p = kit.part(root, "wall", (0, 0, 0))
    kit.box((1.94, 0.86, FOOT), (0, -0.19, 0), "concrete", p, bevel=0.01)
    height = 2.10
    paint = kit.mat("plaster").copy()  # a shade down, so that white units stand out from it
    paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = kit.rgb("#9C958A")
    kit.box((1.796, 0.118, height - 0.004), (-0.002, 0.075, FOOT), "concrete", p, bevel=0.001)
    for y in (0.0075, 0.1425):
        kit.box((1.8, 0.015, height), (0, y, FOOT), paint, p, bevel=0.003)
    bricks = [fit.Bits() for _ in range(3)]
    course, rows = 0.084, 25
    for i in range(rows):
        z = FOOT + 0.006 + i * course
        bricks[i * 7 % 5 % 3].box((0.80, 0.022, z), (0.9 - 0.0015 * (i % 3), 0.128, z + 0.073))
    z = FOOT + 0.006 + (rows - 1) * course
    for i in range(8):
        x = -0.89 + i * 0.226
        bricks[i * 4 % 7 % 3].box((x, 0.022, z), (min(x + 0.216, 0.899), 0.128, FOOT + height))
    for i, (b, colour) in enumerate(zip(bricks, ("#8E6250", "#9C7260", "#7F5A4C"))):
        b.make(kit, "bricks", kit.colour_mat(f"brick {i}", colour, 0.95), p, bevel=0.005)

    steel = fit.Bits()
    for x in (OX - 0.27, OX + 0.27):
        steel.box((x - 0.02, -0.006, 0.17), (x + 0.02, 0.0, OZ - 0.02))
        steel.box((x - 0.02, -0.47, OZ - 0.056), (x + 0.02, 0.0, OZ - 0.052))
        steel.box((x + 0.016, -0.47, OZ - 0.052), (x + 0.02, 0.0, OZ - 0.018))
        steel.rod((x, -0.01, 0.20), (x, -0.34, OZ - 0.056), 0.009)
    steel.make(kit, "brackets", "galvanised", p, bevel=0.001)
    fit.screws(kit, p, [(x, -0.006, z) for x in (OX - 0.27, OX + 0.27) for z in (0.19, 0.28)], r=0.009, out=0.008, sides=6)
    for x in (OX - 0.27, OX + 0.27):
        for y in (-0.39, -0.19):
            kit.cylinder(0.016, 0.03, (x - 0.003, y, OZ - 0.037), "rubber", p, bevel=0.004)

    # the switch every outdoor unit has beside it
    kit.box((0.085, 0.045, 0.13), (OX + 0.36, -0.0225, 1.20), "plastic_grey", p, bevel=0.008)
    kit.cylinder(0.026, 0.008, (OX + 0.36, -0.048, 1.265), "plastic_black", p, axis="Y")
    kit.box((0.012, 0.018, 0.044), (OX + 0.36, -0.058, 1.243), "plastic_black", p, bevel=0.004)
    fit.screws(kit, p, [(OX + 0.36 + a * 0.032, -0.045, 1.265 + b * 0.054) for a in (-1, 1) for b in (-1, 1)], r=0.004, out=0.002)


def _indoor_body(kit, root):
    p = kit.part(root, "indoor_body", (0, -0.55, 0.12))
    kit.box((0.84, 0.02, 0.27), (IX, -0.011, IZ + 0.01), "galvanised", p, bevel=0.002)
    kit.box((0.82, 0.03, 0.25), (IX, -0.037, IZ + 0.02), "plastic_white", p, bevel=0.006)
    fins, tubes = fit.Bits(), fit.Bits()
    for i in range(150):
        x = IX - 0.36 + i * 0.0043
        v = [(x + dx, y, z) for dx in (0, 0.0012) for y, z in ((-0.165, IZ + 0.10), (-0.145, IZ + 0.095), (-0.07, IZ + 0.255), (-0.09, IZ + 0.265))]
        fins.put(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6), (1, 0, 4, 5)])
    for i in range(6):
        t = (i + 0.5) / 6
        y, z = -0.155 + 0.075 * t, IZ + 0.10 + 0.158 * t
        tubes.rod((IX - 0.38, y, z), (IX + 0.31, y, z), 0.0045)
    fins.make(kit, "evaporator", _fin_metal(kit), p)
    tubes.make(kit, "tubes", "copper", p)
    for i in range(0, 6, 2):
        t, u = (i + 0.5) / 6, (i + 1.5) / 6
        a, b = (-0.155 + 0.075 * t, IZ + 0.10 + 0.158 * t), (-0.155 + 0.075 * u, IZ + 0.10 + 0.158 * u)
        kit.tube([(IX + 0.30, *a), (IX + 0.325, *a), (IX + 0.325, *b), (IX + 0.30, *b)], 0.0045, "copper", p, bend=0.012)
    barrel = fit.Bits()  # the long blower behind the outlet
    for i in range(30):
        a = 2 * math.pi * i / 30
        c, s = math.cos(a), math.sin(a)
        barrel.rod((IX - 0.36, -0.10 + 0.04 * c, IZ + 0.062 + 0.04 * s), (IX + 0.29, -0.10 + 0.04 * c, IZ + 0.062 + 0.04 * s), 0.003, 5)
    barrel.make(kit, "blower", "plastic_grey", p)
    kit.cylinder(0.034, 0.65, (IX - 0.035, -0.10, IZ + 0.062), "plastic_black", p, axis="X")
    kit.box((0.70, 0.02, 0.012), (IX - 0.03, -0.158, IZ + 0.078), "plastic_white", p, bevel=0.003)
    kit.box((0.075, 0.11, 0.20), (IX + 0.375, -0.11, IZ + 0.05), "plastic_white", p, bevel=0.006)
    kit.box((0.05, 0.004, 0.09), (IX + 0.375, -0.167, IZ + 0.12), "paint_slate", p, bevel=0.001)
    for i, m in enumerate(("cable_gold", "plastic_black", "plastic_white")):
        kit.tube([(IX + 0.36 + i * 0.012, -0.168, IZ + 0.13), (IX + 0.36 + i * 0.012, -0.176, IZ + 0.10), (IX + 0.36 + i * 0.01, -0.168, IZ + 0.065)], 0.0028, m, p, bend=0.01)


def _indoor_front(kit, root):
    p = kit.part(root, "indoor_front", (0, -1.05, 0.12))
    white = "paint_white"

    def arc(cy, cz, r, a0, a1, n=8):
        return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    top, low = IZ + 0.295, IZ + 0.066
    outer = [(-0.004, top)] + arc(-0.165, top - 0.045, 0.045, 90, 172) + [(-0.2135, IZ + 0.17), (-0.211, low)]
    inner = [(-0.205, low), (-0.2075, IZ + 0.17)] + arc(-0.165, top - 0.045, 0.039, 172, 90) + [(-0.004, top - 0.006)]
    kit.prism(outer + inner, 0.86, (IX - 0.43, 0, 0), white, p, plane="YZ", bevel=0.0015)
    side = outer[:-1] + [(-0.211, low), (-0.198, IZ + 0.035), (-0.165, IZ + 0.004), (-0.004, IZ + 0.004)]
    for x in (IX - 0.44, IX + 0.43):
        kit.prism(side, 0.01, (x, 0, 0), white, p, plane="YZ", bevel=0.003)
    kit.box((0.86, 0.010, 0.004), (IX, -0.2095, low - 0.0045), "plastic_grey", p, bevel=0)

    # the outlet: dark mouth, little vanes, and the flap standing open
    kit.box((0.84, 0.006, 0.060), (IX, -0.186, IZ + 0.012), fit.recess(kit), p, bevel=0)
    vanes = fit.Bits()
    for i in range(16):
        x = IX - 0.375 + i * 0.05
        vanes.box((x, -0.194, IZ + 0.02), (x + 0.002, -0.188, IZ + 0.066))
    vanes.make(kit, "vanes", "paint_slate", p)
    flap = [(-0.186, IZ + 0.004), (-0.205, IZ + 0.006), (-0.222, IZ + 0.014), (-0.236, IZ + 0.027)]
    flap += [(y + 0.002, z + 0.005) for y, z in reversed(flap)]
    kit.prism(flap, 0.845, (IX - 0.4225, 0, 0), white, p, plane="YZ", bevel=0.0012)
    kit.cylinder(0.004, 0.002, (IX + 0.36, -0.2125, low + 0.03), kit.glow("indoor_light", "#DFF3E6", 2.0), p, axis="Y", bevel=0)

    slots = fit.Bits()
    for i in range(9):
        y = -0.028 - i * 0.0145
        for k in range(4):
            slots.box((IX - 0.40 + k * 0.205, y - 0.0045, top - 0.0008), (IX - 0.215 + k * 0.205, y + 0.0045, top + 0.0006))
    slots.make(kit, "intake", kit.colour_mat("slot_shade", "#4A505E", 0.8), p)


def _trunking(kit, root):
    p = kit.part(root, "trunking", (0.45, -0.25, 0.0))
    z, y, w, d = IZ + 0.07, -0.0275, 0.075, 0.053
    white = "plastic_white"
    kit.box((TRUNK - 0.045 - (IX + 0.442), d, w), (((IX + 0.442) + TRUNK - 0.045) / 2, y, z - w / 2), white, p, bevel=0.006)
    kit.box((w, d, z - 0.045 - 0.98), (TRUNK, y, 0.98), white, p, bevel=0.006)
    r = 0.05
    elbow = [(TRUNK - 0.05, z + 0.043), (TRUNK + 0.043 - r, z + 0.043)]
    elbow += [(TRUNK + 0.043 - r + r * math.sin(math.radians(a)), z + 0.043 - r + r * math.cos(math.radians(a))) for a in range(10, 91, 10)]
    elbow += [(TRUNK + 0.043, z - 0.05), (TRUNK - 0.043, z - 0.05), (TRUNK - 0.05, z - 0.043)]
    kit.prism(elbow, 0.058, (0, -0.059, 0), white, p, bevel=0.005)
    kit.box((0.084, 0.058, 0.045), (TRUNK, -0.029, 1.36), white, p, bevel=0.005)
    kit.box((0.084, 0.058, 0.03), (TRUNK, -0.029, 0.965), white, p, bevel=0.005)

    lag = kit.colour_mat("pipe_lagging", "#E4E6E8", 0.8)
    for x, rr, zz in ((TRUNK - 0.018, 0.0155, OZ + 0.22), (TRUNK + 0.016, 0.013, OZ + 0.13)):
        kit.tube([(x, -0.032, 0.97), (x, -0.032, zz), (x, -0.26, zz - 0.01), (OX + 0.508, -0.26, zz)], rr, lag, p, bend=0.09)
    kit.tube([(TRUNK + 0.032, -0.014, 0.97), (TRUNK + 0.032, -0.014, 0.15), (TRUNK + 0.03, -0.10, 0.105), (TRUNK + 0.03, -0.17, 0.092)], 0.0085, "plastic_grey", p, bend=0.06)
    clips = fit.Bits()
    for q in (0.80, 0.42, 0.22):
        clips.box((TRUNK + 0.012, -0.026, q), (TRUNK + 0.052, 0.0, q + 0.014))
    clips.make(kit, "clips", white, p, bevel=0.002)


def _fin_metal(kit):
    return kit.colour_mat("fin_metal", "#B4BCC8", 0.45, 0.35)


def _coil_path():
    """Points and inward normals along the L of the rear coil, from the right end to the front left."""
    y, x0, x1, r = BACK - 0.016, OX + 0.40, OX - 0.405, 0.05
    out = [(x0 + (x1 + r - x0) * i / 160, y, 0, -1) for i in range(161)]
    out += [(x1 + r - r * math.sin(a), y - r + r * math.cos(a), math.sin(a), -math.cos(a)) for a in (math.pi / 2 * i / 14 for i in range(1, 15))]
    return out + [(x1, y - r + (FACE + 0.02 - y + r) * i / 42, 1, 0) for i in range(1, 43)]


def _coil(kit, root):
    p = kit.part(root, "coil", (0, -0.5, 0.0))
    path, z0, z1 = _coil_path(), OZ + 0.032, TOP - 0.008
    fins, half = fit.Bits(), 0.010
    for x, y, nx, ny in path:
        tx, ty = -ny * 0.0006, nx * 0.0006
        v = [(x + s * nx * half + t * tx, y + s * ny * half + t * ty, z) for z in (z0, z1) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        fins.put(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    fins.make(kit, "fins", _fin_metal(kit), p)
    # The tube rows between the fins, as one sheet: without it the bend can be seen through.
    core = [(x + s * nx * 0.004, y + s * ny * 0.004) for s, run in ((1, path), (-1, path[::-1])) for x, y, nx, ny in run]
    kit.prism(core, z1 - z0 - 0.004, (0, 0, z0 + 0.002), "plastic_grey", p, plane="XY", bevel=0)
    few = path[:1] + path[160:176:2] + path[-1:]
    for i in range(14):
        z = z0 + 0.018 + i * 0.0378
        kit.tube([(x, y, z) for x, y, *_ in few], 0.0045, "copper", p, bend=0.001)
        if i % 2 == 0:
            kit.tube([(path[0][0] - 0.004, path[0][1], z), (path[0][0] + 0.018, path[0][1], z), (path[0][0] + 0.018, path[0][1], z + 0.0378), (path[0][0] - 0.004, path[0][1], z + 0.0378)],
                     0.0045, "copper", p, bend=0.016)
    ends = fit.Bits()
    x, y = path[0][:2]
    ends.box((x - 0.001, y - 0.014, z0 - 0.004), (x + 0.001, y + 0.014, z1 + 0.004))
    x, y = path[-1][:2]
    ends.box((x - 0.014, y - 0.001, z0 - 0.004), (x + 0.014, y + 0.001, z1 + 0.004))
    ends.box((OX - 0.41, BACK - 0.03, OZ + 0.018), (OX + 0.42, BACK - 0.002, z0 - 0.004))
    ends.make(kit, "coil frame", "galvanised", p)


def _base(kit, root):
    p = kit.part(root, "base", (0, -1.0, 0.0))
    # The pan stops short of the coil: this piece is painted after it and must not cover its foot.
    kit.box((0.80, 0.27, 0.018), (OX + 0.022, FACE + 0.142, OZ), "paint_white", p, bevel=0.004)
    kit.box((0.845, 0.010, 0.04), (OX, FACE + 0.008, OZ), "paint_white", p, bevel=0.003)
    kit.box((0.008, 0.27, 0.04), (OX + 0.419, FACE + 0.142, OZ), "paint_white", p, bevel=0.003)
    wall = [(0.10, -0.17), (0.155, -0.20), (0.18, -0.25), (0.18, FACE + 0.02)]
    wall += [(x + 0.002, y + 0.001) for x, y in reversed(wall)]
    kit.prism([(OX + x, y) for x, y in wall], TOP - OZ - 0.03, (0, 0, OZ + 0.018), "galvanised", p, plane="XY", bevel=0)

    cx, cy = OX + 0.30, -0.305
    felt = kit.colour_mat("jacket", "#4B5162", 0.95)
    kit.lathe([(0, 0), (0.062, 0), (0.068, 0.012), (0.070, 0.03), (0.070, 0.24), (0.064, 0.262), (0.045, 0.275), (0, 0.28)], (cx, cy, OZ + 0.045), felt, p)
    for z in (0.10, 0.23):
        kit.lathe([(0.0702, -0.007), (0.0725, -0.006), (0.0725, 0.006), (0.0702, 0.007)], (cx, cy, OZ + z), "plastic_black", p)
    kit.box((0.012, 0.006, 0.235), (cx + 0.02, cy - 0.069, OZ + 0.06), "plastic_black", p, bevel=0.002)
    for a in (90, 210, 330):
        x, y = cx + 0.075 * math.cos(math.radians(a)), cy + 0.075 * math.sin(math.radians(a))
        kit.cylinder(0.014, 0.027, (x, y, OZ + 0.0315), "rubber", p, bevel=0.004)
        kit.cylinder(0.006, 0.02, (x, y, OZ + 0.055), "steel", p, sides=6, bevel=0.001)
    kit.lathe([(0, 0), (0.018, 0.004), (0.028, 0.02), (0.029, 0.15), (0.02, 0.172), (0.008, 0.18), (0, 0.18)], (cx - 0.075, cy - 0.075, OZ + 0.10), "steel_dark", p, sides=40)
    c = "copper"
    kit.tube([(cx - 0.075, cy - 0.075, OZ + 0.275), (cx - 0.075, cy - 0.075, OZ + 0.385), (cx - 0.03, cy - 0.03, OZ + 0.385)], 0.0065, c, p, bend=0.025)
    kit.tube([(cx, cy, OZ + 0.32), (cx, cy, OZ + 0.41), (cx + 0.03, cy + 0.05, OZ + 0.41), (cx + 0.03, cy + 0.05, OZ + 0.36)], 0.005, c, p, bend=0.025)
    kit.cylinder(0.014, 0.12, (cx, cy + 0.03, OZ + 0.355), kit.colour_mat("brass", "#C9A453", 0.3, 1.0), p, axis="X", bevel=0.005)
    for dx in (-0.035, 0.0, 0.035):
        kit.tube([(cx + dx, cy + 0.03, OZ + 0.35), (cx + dx, cy + 0.03, OZ + 0.30), (cx + dx * 2, cy + 0.11, OZ + 0.27), (cx + dx * 2, cy + 0.11, OZ + 0.20)], 0.0055, c, p, bend=0.03)

    # control board on a tray above the compressor
    kit.box((0.22, 0.24, 0.006), (cx, -0.31, OZ + 0.435), "galvanised", p, bevel=0.001)
    kit.box((0.19, 0.20, 0.004), (cx, -0.315, OZ + 0.447), kit.colour_mat("board", "#2F5B4C", 0.5), p, bevel=0.001)
    for x, y, r, h in ((-0.06, -0.37, 0.017, 0.05), (-0.02, -0.37, 0.017, 0.05), (0.065, -0.25, 0.012, 0.03)):
        kit.cylinder(r, h, (cx + x, y, OZ + 0.451 + h / 2), "plastic_black", p, bevel=0.003)
    kit.box((0.06, 0.05, 0.03), (cx + 0.05, -0.36, OZ + 0.451), "steel", p, bevel=0.002)
    kit.box((0.05, 0.04, 0.028), (cx - 0.045, -0.27, OZ + 0.451), "plastic_white", p, bevel=0.003)


def _fan(kit, root):
    p = kit.part(root, "fan", (0, -1.5, 0.0))
    for x in (-0.045, 0.045):
        kit.box((0.022, 0.012, TOP - OZ - 0.03), (FAN_X + x, -0.20, OZ + 0.02), "galvanised", p, bevel=0.002)
    kit.box((0.13, 0.006, 0.12), (FAN_X, -0.21, FAN_Z - 0.06), "galvanised", p, bevel=0.002)
    kit.lathe([(0, 0.045), (0.03, 0.045), (0.05, 0.035), (0.055, 0.02), (0.055, -0.04), (0, -0.045)], (FAN_X, -0.26, FAN_Z), "steel_dark", p, axis="Y")
    kit.cylinder(0.006, 0.12, (FAN_X, -0.355, FAN_Z), "steel", p, axis="Y")
    blade = kit.glow("fan_blade", "#8790A0", 0.10)  # lifted a little, or the guard's shade hides them
    fit.fan(kit, p, 0.222, 0.05, 3, 27, blade, (FAN_X, -0.402, FAN_Z), fit.FRONT, sweep=0.55, cover=0.86, turn=20)


def _casing(kit, root):
    p = kit.part(root, "casing", (0, -2.05, 0.0))
    white, z0, h = "paint_white", OZ + 0.043, TOP - OZ - 0.045
    split = OX + 0.175
    left = OX - 0.425
    front = kit.prism(fit.rrect(split - 0.0015 - left, h, 0.008, (split - 0.0015 + left) / 2, z0 + h / 2), 0.012, (0, FACE, 0), white, p, bevel=0.004)
    kit.cut(front, kit.cylinder(0.243, 0.3, (FAN_X, FACE, FAN_Z), white, p, axis="Y", bevel=0, sides=96))
    kit.prism(fit.rrect(OX + 0.425 - split - 0.0015, h, 0.008, (split + 0.0015 + OX + 0.425) / 2, z0 + h / 2), 0.012, (0, FACE, 0), white, p, bevel=0.004)
    kit.lathe([(0.236, -0.055), (0.236, -0.002), (0.243, 0.007), (0.252, 0.007), (0.258, 0.0)], (FAN_X, FACE, FAN_Z), white, p, axis="Y", sides=96)
    fit.guard(kit, p, 0.243, "plastic_black", (FAN_X, FACE - 0.008, FAN_Z), fit.FRONT, rings=15, spokes=8, wire=0.0019, dome=0.018, eye=0.2)
    kit.lathe([(0, 0.004), (0.045, 0.004), (0.051, 0), (0.051, -0.003), (0, -0.003)], (FAN_X, FACE - 0.027, FAN_Z), "plastic_black", p, axis="Y")

    x = OX + 0.425
    side = kit.box((0.012, BACK - FACE - 0.016, h), (x - 0.006, (BACK + FACE) / 2 + 0.006, z0), white, p, bevel=0.003)
    kit.cut(side, kit.box((0.2, 0.10, 0.20), (x, -0.26, OZ + 0.075), white, p, bevel=0))
    kit.box((0.004, 0.17, 0.25), (x - 0.03, -0.25, OZ + 0.045), "galvanised", p, bevel=0)
    vents = fit.Bits()
    for r in range(5):
        vents.louvre(0, r * 0.024, 0.13, 0.018, 0.008)
    vents.make(kit, "side vents", white, p, (x, -0.33, OZ + 0.40), (0, 0, 90))
    kit.prism(fit.rrect(0.11, 0.032, 0.012), 0.004, (x + 0.003, -0.215, OZ + 0.335), "plastic_grey", p, rot=(0, 0, 90), bevel=0.002)
    fit.screws(kit, p, [(OX + 0.41, FACE, z) for z in (z0 + 0.02, z0 + h - 0.02)] + [(split + 0.018, FACE, z) for z in (z0 + 0.02, z0 + h - 0.02)], r=0.005, out=0.002)
    fit.screws(kit, p, [(x, y, z) for y in (BACK - 0.02, FACE + 0.03) for z in (z0 + 0.02, z0 + h - 0.02)], face="right", r=0.005, out=0.002)
    fit.warning(kit, p, (OX + 0.30, FACE, OZ + 0.49), 0.05)
    fit.plate(kit, p, (x, -0.29, OZ + 0.55 - 0.018), 0.09, 0.045, (0, 0, 90))


def _top(kit, root):
    p = kit.part(root, "top", (0, -1.0, 0.6))
    kit.box((0.866, 0.342, 0.020), (OX, (BACK + FACE) / 2 - 0.002, TOP), "paint_white", p, bevel=0.007)
    ribs = fit.Bits()
    for i in range(4):
        y = -0.20 - i * 0.06
        ribs.box((OX - 0.36, y - 0.009, TOP + 0.0185), (OX + 0.36, y + 0.009, TOP + 0.0225))
    ribs.make(kit, "ribs", "paint_white", p, bevel=0.0035)
    fit.screws(kit, p, [(OX + 0.433, y, TOP + 0.009) for y in (-0.19, -0.40)], face="right", r=0.005, out=0.002)


def _valves(kit, root):
    p = kit.part(root, "valves", (0.7, -0.5, 0.0))
    brass = kit.colour_mat("brass", "#C9A453", 0.3, 1.0)
    x = OX + 0.427
    for z, r in ((OZ + 0.22, 0.0155), (OZ + 0.13, 0.013)):
        kit.box((0.032, 0.032, 0.036), (x + 0.002, -0.26, z - 0.018), brass, p, bevel=0.004)
        kit.cylinder(r * 1.25, 0.022, (x + 0.031, -0.26, z), brass, p, axis="X", sides=6, bevel=0.002)
        kit.cylinder(0.0085, 0.03, (x + 0.002, -0.29, z), brass, p, axis="Y", bevel=0.002)
        kit.cylinder(0.012, 0.014, (x + 0.002, -0.308, z), brass, p, axis="Y", sides=6, bevel=0.002)
        kit.cylinder(r * 0.6, 0.05, (x + 0.06, -0.26, z), "copper", p, axis="X")
    a = OX + 0.36
    kit.cylinder(0.011, 0.02, (a, -0.022, 1.19), "plastic_black", p, sides=20)
    kit.tube([(a, -0.022, 1.185), (a, -0.022, 1.12), (OX + 0.50, -0.03, 1.06), (OX + 0.50, -0.05, 0.90), (OX + 0.50, -0.20, 0.86), (OX + 0.435, -0.20, 0.86)], 0.0075, "cable_gold", p, bend=0.07)
    kit.cylinder(0.013, 0.02, (OX + 0.436, -0.20, 0.86), "plastic_black", p, axis="X", sides=20)


def build(kit):
    root = kit.group("aircon")
    for make in (_wall, _indoor_body, _indoor_front, _trunking, _coil, _base, _fan, _casing, _top, _valves):
        make(kit, root)
    return root
