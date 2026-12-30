"""The technician's bakkie: a white extended-cab pickup, loaded, with a ladder on the rack.

Its length runs along X with the nose at +X, so the camera sees the nose and the
right-hand flank (the driver's side here). The body is one curved solid described by
formulas (see _solid.py): W is the flank, H the bonnet and bed rail, N the nose and
`house` the cabin above the waist.

The body panel on the near side is separate from the bed, and the far wheels sit on
the chassis, so that the parts can be painted one over the other.
"""
import math

import bpy
import numpy as np

from ._solid import poly, smax, smin, solid, step

FRONT, REAR, HUB = 1.65, -1.5, 0.372  # axle positions and height
WELL = 0.437  # wheel arch radius
CAB_BACK = -0.548
BED = (-2.575, -0.572)
WAIST = 1.135


# ---------------------------------------------------------------- the body's formulas
def W(x, z):
    """Half width of the flank: a hollow side between two pressed creases."""
    crease = 1.0 - 0.012 * x
    low = 0.53
    t = np.clip((z - low) / (crease - low), 0, 1)
    up, down = np.maximum(z - crease, 0), np.maximum(low - z, 0)
    w = 0.890 - 0.030 * 4 * t * (1 - t) - up * 0.42 - 1.0 * up * up - down * 0.30 - 0.6 * down * down
    w = w - 0.05 * (np.maximum(x - 1.75, 0) / 0.8) ** 2 - 0.03 * (np.maximum(-x - 1.9, 0) / 0.7) ** 2
    for c in (FRONT, REAR):
        r = np.hypot(x - c, z - HUB)
        w = w + 0.024 * step(r, 0.545, 0.475)
    return w


def H(x, a):
    s = np.maximum(x - 1.2, 0) / 1.25
    h = WAIST - 0.05 * s - 0.066 * s**3 - 0.042 * (a / 0.8) ** 2 * step(x, 0.95, 1.45)
    ridge = 0.47 - 0.10 * s
    return h + 0.022 * step(a, ridge + 0.030, ridge - 0.012) * step(x, 1.15, 1.3) * (1 - np.minimum(s, 1) ** 4)


def N(a, z):
    x = 2.565 - 0.065 * (a / 0.8) ** 2 - 0.15 * (a / 0.8) ** 4
    x = x - np.maximum(z - 0.70, 0) * 0.20 + 0.028 * step(z, 0.725, 0.685)
    return x - np.maximum(0.52 - z, 0) * 0.45


def hull(x, a, z):
    """Everything below the waist, as if it were solid."""
    d = smax(a - W(x, z), z - H(x, a), np.where(x < CAB_BACK, 0.035, 0.075))
    d = smax(d, (x - N(a, z)) * 0.85, 0.16)
    d = smax(d, BED[0] - x, 0.05)
    floor = 0.37 + 0.10 * np.maximum(-1.9 - x, 0) - 0.03 * step(x, 1.9, 2.1)
    return smax(d, floor - z, 0.03)


def screen_x(a, z):
    t = np.clip((z - 1.12) / 0.57, 0, 1)
    return 1.17 - 0.115 * (a / 0.7) ** 2 - (z - 1.12) * 1.26 + 0.12 * t * (1 - t)


def house(x, a, z):
    """The cabin's outer skin above the waist."""
    t = (z - 1.1) / 0.62
    side = (a - (0.805 - 0.13 * t - 0.055 * t * np.abs(t) - 0.02 * np.maximum(x, 0))) * 0.96
    front = (x - screen_x(a, z)) * 0.62
    roof = z - (1.748 - 0.030 * (a / 0.65) ** 2 - 0.05 * ((x + 0.08) / 0.5) ** 2)
    back = (CAB_BACK + 0.03 + 0.10 * np.maximum(z - 1.12, 0)) - x
    d = smax(side, front, 0.06)
    d = smax(d, roof, 0.085)
    d = smax(d, back, 0.05)
    return np.maximum(d, 1.05 - z)


# outlines, seen from the side (x, z) or from the front (y, z)
DOOR = [(1.035, 0.455), (1.055, 0.95), (1.015, 1.135), (0.425, 1.652), (-0.125, 1.662), (-0.165, 1.12), (-0.165, 0.80), (-0.135, 0.455)]
WINDOW = [(0.905, 1.168), (0.395, 1.612), (-0.105, 1.620), (-0.128, 1.168)]
QUARTER = [(-0.225, 1.168), (-0.205, 1.618), (-0.345, 1.604), (-0.452, 1.168)]
SCREEN = [(-0.715, 1.165), (0.715, 1.165), (0.572, 1.655), (-0.572, 1.655)]
GRILLE = [(-0.50, 0.925), (-0.445, 0.755), (0.445, 0.755), (0.50, 0.925)]
INTAKE = [(-0.47, 0.585), (-0.40, 0.465), (0.40, 0.465), (0.47, 0.585)]
FOG = [(0.555, 0.585), (0.545, 0.475), (0.74, 0.475), (0.735, 0.60)]
LAMP = [(0.545, 0.790), (0.565, 0.925), (0.90, 0.958), (1.24, 0.992), (1.13, 0.895), (0.90, 0.815)]


def lamp(x, a, z):
    return poly(a + (2.5 - x) * 0.7, z, LAMP, 0.02)


def windows(x, y, a, z):
    return poly(x, z, WINDOW, 0.035), poly(x, z, QUARTER, 0.03), np.maximum(poly(y, z, SCREEN, 0.05), 0.2 - x)


def side_panes(x, a, z):
    return np.maximum(np.minimum(poly(x, z, WINDOW, 0.035), poly(x, z, QUARTER, 0.03)), 0.4 - a)


def nose_openings(x, y, a, z):
    """Holes in the nose: grille, lower intake, fog lamps, headlamps."""
    ahead = 1.95 - x
    return (
        np.maximum(poly(y, z, GRILLE, 0.02), ahead),
        np.maximum(poly(y, z, INTAKE, 0.02), ahead),
        np.maximum(poly(a, z, FOG, 0.02), ahead),
        np.maximum(lamp(x, a, z), ahead),
    )


def bed_box(x, a, z):
    """The inside of the load bed, with its wheel tubs and ribbed floor."""
    ribs = 0.007 * step(np.abs((a + 0.05) % 0.10 - 0.05), 0.030, 0.020)
    d = np.maximum(np.maximum(x + 0.622, -2.505 - x), a - 0.745)
    d = smax(d, 0.735 + ribs - z, 0.012)
    tub = np.maximum(np.hypot(x - REAR, z - HUB) - 0.475, 0.565 - a)
    return smax(d, -tub, 0.03)


def shell(x, y, z):
    """The whole painted body, hollowed out and with every opening cut."""
    a = np.abs(y)
    b, g = hull(x, a, z), house(x, a, z)
    holes = np.minimum(np.minimum(*windows(x, y, a, z)[:2]), 9)
    cabin = np.maximum(g, -(g + 0.035))
    cabin = np.maximum(cabin, -np.maximum(holes, 0.4 - a))
    cabin = np.maximum(cabin, -windows(x, y, a, z)[2])
    rear_pane = np.maximum(poly(y, z, [(-0.55, 1.2), (0.55, 1.2), (0.48, 1.58), (-0.48, 1.58)], 0.05), x + 0.3)
    cabin = np.maximum(cabin, -rear_pane)
    room = np.maximum(np.maximum(a - 0.74, np.maximum(-0.49 - x, x - 0.98)), 0.62 - z)
    b = np.maximum(b, -room)
    grille, intake, fog, lamps = nose_openings(x, y, a, z)
    skin = -b
    pocket = np.maximum(grille, skin - 0.085)
    pocket = np.minimum(pocket, np.maximum(intake, skin - 0.07))
    pocket = np.minimum(pocket, np.maximum(fog, skin - 0.05))
    pocket = np.minimum(pocket, np.maximum(lamps, skin - 0.085))
    b = np.maximum(b, -pocket)
    cup = np.sqrt(((x + 0.03) / 0.085) ** 2 + ((z - 0.955) / 0.036) ** 2 + ((a - 0.893) / 0.028) ** 2)
    b = smax(b, (1 - cup) * 0.026, 0.006)
    d = smin(b, cabin, 0.012)
    d = np.maximum(d, -np.maximum(bed_box(x, a, z), x - CAB_BACK))
    d = np.maximum(d, -(np.abs(x + 0.56) - 0.012))
    d = smax(d, WELL - np.hypot(x - FRONT, z - HUB), 0.012)
    d = smax(d, -np.maximum(np.hypot(x - REAR, z - HUB) - WELL, 0.60 - a), 0.012)
    under = np.maximum(np.maximum(a - 0.80, z - 0.56), np.maximum(-0.5 - x, x - 1.25))
    return np.maximum(d, -under)


NEAR = -0.7455  # the near side of the bed is its own panel, outside this line


def body_f(x, y, z):
    return np.maximum(shell(x, y, z), -np.maximum(x + 0.56, NEAR - y))


def bed_f(x, y, z):
    return np.maximum(shell(x, y, z), np.maximum(x + 0.56, NEAR - y))


# ---------------------------------------------------------------- what the paint draws
def m_door(x, y, z):
    d = poly(x, z, DOOR, 0.035)
    return np.where(np.abs(y) > 0.45, d, np.copysign(1, d))


def m_hood(x, y, z):
    a = np.abs(y)
    d = np.maximum(np.maximum(a - 0.715 + 0.05 * np.maximum(x - 1.9, 0), 0.962 - z), 1.215 - 0.06 * a * a - x)
    return np.where(x > 1.1, d, 1)


def m_bumper(x, y, z):
    d = z - 0.708
    return np.where(x > 1.9, d, np.copysign(1, d))


def m_flap(x, y, z):
    d = poly(x, z, [(-0.93, 0.925), (-0.93, 1.05), (-0.79, 1.05), (-0.79, 0.925)], 0.02)
    return np.where(y < -0.8, d, 1)


def m_dark(x, y, z):
    """Negative where the surface is black plastic, liner or shadowed inside."""
    a = np.abs(y)
    b, g = hull(x, a, z), house(x, a, z)
    d = np.where(x < -0.56, 1.119 - z, 1)  # the cap along the bed rail
    d = np.minimum(d, np.where((x > -0.55) & (x < 1.22), z - 0.432, 1))
    d = np.minimum(d, np.where(x > 1.9, z - 0.425, 1))
    d = np.minimum(d, np.maximum(np.maximum(0.95 - x, x - 1.19 + 0.06 * a * a), np.maximum(1.0 - z, a - 0.745)))
    inside = np.where(z > WAIST - 0.02, np.maximum(g + 0.02, 1.12 - z), b + 0.008)
    d = np.minimum(d, np.where(x > CAB_BACK, inside, 1))
    for c in (FRONT, REAR):  # the inside of the wheel arches
        d = np.minimum(d, np.maximum(np.hypot(x - c, z - HUB) - WELL - 0.004, a - 0.885))
    lining = np.where((x < -0.6) & (z > 0.70), np.maximum(a - 0.752, -2.512 - x), 1)
    return np.minimum(d, lining)


def m_roof(x, y, z):
    d = np.abs(y) - 0.565 + 0.02 * np.maximum(x, 0)
    return np.where((z > 1.62) & (x < 0.36), d, np.copysign(1, d))


MARKS = {"door": m_door, "roof": m_roof, "hood": m_hood, "bumper": m_bumper, "flap": m_flap, "dark": m_dark}


def paint(kit):
    """The kit's white paint, plus the gold stripe, the gaps between panels and the black trim."""
    m = kit.mat("paint_white").copy()
    m.name = "bakkie_paint"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]

    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, p, q=0.0):
        n = node("ShaderNodeMath", operation=op)
        for i, s in enumerate((p, q)):
            if isinstance(s, (int, float)):
                n.inputs[i].default_value = s
            else:
                nt.links.new(s, n.inputs[i])
        return n.outputs[0]

    def ramp(s, lo, hi, to=(0.0, 1.0)):
        n = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (lo, hi, *to)):
            n.inputs[k].default_value = v
        nt.links.new(s, n.inputs["Value"])
        return n.outputs[0]

    def mark(key):
        return node("ShaderNodeAttribute", attribute_name=key).outputs["Fac"]

    def blend(fac, c1, c2):
        n = node("ShaderNodeMix", data_type="RGBA")
        nt.links.new(fac, n.inputs["Factor"])
        for s, c in ((n.inputs[6], c1), (n.inputs[7], c2)):
            if isinstance(c, str):
                s.default_value = kit.rgb(c)
            else:
                nt.links.new(c, s)
        return n.outputs[2]

    near = None
    for key in ("door", "roof", "hood", "bumper", "flap"):
        d = math_("ABSOLUTE", mark(key))
        near = d if near is None else math_("MINIMUM", near, d)
    gap = ramp(near, 0.0020, 0.0034, (1.0, 0.0))
    dark = ramp(mark("dark"), -0.001, 0.001, (1.0, 0.0))
    sep = node("ShaderNodeSeparateXYZ")
    nt.links.new(node("ShaderNodeTexCoord").outputs["Object"], sep.inputs[0])
    z, x = sep.outputs["Z"], sep.outputs["X"]
    band = math_("MULTIPLY", ramp(z, 0.8495, 0.8505), ramp(z, 0.8795, 0.8805, (1.0, 0.0)))
    side = math_("MULTIPLY", ramp(math_("ABSOLUTE", sep.outputs["Y"]), 0.80, 0.802), ramp(x, 1.98, 1.985, (1.0, 0.0)))
    # a little under the kit's white and gold, or the daylight bleaches a panel this large
    col = blend(math_("MULTIPLY", band, side), "#C3C7CD", "#F2AE10")
    col = blend(dark, col, "#1B1D23")
    nt.links.new(blend(gap, col, "#08090B"), b.inputs["Base Color"])
    black = math_("MAXIMUM", dark, gap)
    nt.links.new(ramp(black, 0.0, 1.0, (0.27, 0.55)), b.inputs["Roughness"])
    nt.links.new(ramp(black, 0.0, 1.0, (0.3, 0.0)), b.inputs["Coat Weight"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.05
    lip = node("ShaderNodeBump")
    lip.inputs["Distance"].default_value = 0.004
    lip.inputs["Strength"].default_value = 0.7
    nt.links.new(ramp(near, 0.001, 0.008), lip.inputs["Height"])
    nt.links.new(lip.outputs["Normal"], b.inputs["Normal"])
    return m


def pane(name, tint):
    """Thin glass: it mirrors at a glancing angle and darkens what is behind it.
    It does not bend light, so the part can be laid over the cabin as its own picture."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])

    def node(kind, *links):
        n = nt.nodes.new("ShaderNode" + kind)
        for socket, src in links:
            nt.links.new(src, n.inputs[socket])
        return n

    see, shine = node("BsdfTransparent"), node("BsdfGlossy")
    see.inputs["Color"].default_value = (*tint, 1)
    shine.inputs["Roughness"].default_value = 0.0
    fres = node("Fresnel")
    fres.inputs["IOR"].default_value = 1.5
    mix = node("MixShader", (0, fres.outputs[0]), (1, see.outputs[0]), (2, shine.outputs[0]))
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


# ---------------------------------------------------------------- wheels
def tyre_mesh():
    """A road tyre with cut tread blocks, shoulder lugs and rings on the sidewall."""
    keys = [(0.098, 0.226), (0.112, 0.232), (0.1205, 0.252), (0.1275, 0.285), (0.1285, 0.312), (0.1235, 0.340), (0.113, 0.3605), (0.100, 0.3715), (0.07, 0.3765), (0.035, 0.3785), (0.0, 0.379)]
    half = []
    for i in range(len(keys) - 1):
        p = [np.array(keys[min(max(j, 0), len(keys) - 1)]) for j in range(i - 1, i + 3)]
        for t in np.linspace(0, 1, 7)[:-1]:
            half.append(0.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t**3))
    prof = np.array(half + [np.array(keys[-1])] + [h * (-1, 1) for h in reversed(half)])
    n, k = 720, len(prof)
    th = np.arange(n)[:, None] * 2 * math.pi / n
    w, r = prof[None, :, 0], prof[None, :, 1]
    pitch = th * 60 / (2 * math.pi)
    tread = step(np.abs(w), 0.118, 0.106)
    ring = np.maximum(step(np.abs(np.abs(w) - 0.030), 0.0055, 0.0035), step(np.abs(np.abs(w) - 0.072), 0.0045, 0.0030))
    skew = np.where(np.abs(w) < 0.030, w * 9, np.abs(w) * 7 + 0.35)
    saw = np.abs((pitch + skew) % 1 - 0.5)
    slot = step(saw, 0.10, 0.06) * np.where(np.abs(w) > 0.072, 1, 0.75)
    depth = 0.0085 * np.maximum(ring * (np.abs(w) < 0.09), slot) * tread
    lug = 0.0035 * step(np.abs(r - 0.349), 0.012, 0.008) * step(saw, 0.16, 0.2) * (np.abs(w) > 0.115)
    lines = 0.0013 * sum(step(np.abs(r - c), 0.003, 0.0012) for c in (0.243, 0.262, 0.326)) * (np.abs(w) > 0.10)
    rr = r - depth
    ww = w + np.sign(w) * (lug + lines)
    v = np.stack([np.cos(th) * rr, np.broadcast_to(ww, rr.shape), np.sin(th) * rr], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(k - 1), indexing="ij")
    i2 = (i + 1) % n
    f = np.stack([i * k + j, i * k + j + 1, i2 * k + j + 1, i2 * k + j], -1).reshape(-1, 4)
    return v, f


def rim_f(x, y, z):
    """Six split spokes dished into the barrel. The outside faces -Y."""
    r, th = np.hypot(x, z), np.arctan2(z, x)
    s = 2 * math.pi / 6
    t = np.abs((th + s / 2) % s - s / 2)
    across, along = r * np.sin(t), r * np.cos(t)
    split = np.abs(across - (0.012 + 0.16 * np.maximum(along - 0.06, 0))) - (0.017 - 0.02 * np.maximum(along - 0.1, 0))
    d = smin(split, r - 0.078, 0.035)
    d = smin(d, 0.213 - r, 0.03)
    d = np.maximum(d, r - 0.2275)
    out = -y
    face = 0.098 - 0.030 * step(r, 0.205, 0.10) + 0.010 * step(r, 0.075, 0.03)
    d = smax(d, out - face - 0.010 * step(r, 0.211, 0.218), 0.010)
    d = smax(d, face - 0.034 - out, 0.010)
    lt = np.abs((th) % s - s / 2)
    lug = np.hypot(r * np.cos(lt) - 0.052, r * np.sin(lt)) - 0.0125
    return smax(d, -np.maximum(lug, 0.045 - out), 0.004)


def wheel(kit, parent, x, side, tyre, rim, far=False):
    g = kit.group("wheel", (x, side * 0.758, HUB), (0, 0, 0 if side < 0 else 180), parent)
    turns = kit.group("turns", parent=g)  # what goes round when it drives; the brakes do not
    t = bpy.data.objects.new("tyre", tyre)
    bpy.context.scene.collection.objects.link(t)
    t.parent = turns
    r = bpy.data.objects.new("rim", rim)
    bpy.context.scene.collection.objects.link(r)
    r.parent, r.rotation_euler = turns, (0, 0.35 + x, 0)
    kit.lathe([(0.2, -0.10), (0.222, -0.10), (0.222, 0.10), (0.205, 0.092), (0.2, 0.06), (0.2, -0.10)], parent=g, axis="Y", m="steel_dark", name="barrel")
    kit.cylinder(0.05, 0.10, (0, 0.0, 0), "steel_dark", g, "Y")
    kit.cylinder(0.155, 0.022, (0, -0.01, 0), "steel", g, "Y", name="disc")
    kit.cylinder(0.19, 0.01, (0, 0.05, 0), "plastic_black", g, "Y")
    if far:
        return
    kit.prism([(-0.075, 0.09), (0.075, 0.09), (0.09, 0.15), (0.05, 0.175), (-0.05, 0.175), (-0.09, 0.15)], 0.06, (0, -0.045, 0), "steel_dark", g, rot=(0, 70, 0), bevel=0.008, name="caliper")
    kit.cylinder(0.031, 0.014, (0, -0.083, 0), "steel", g, "Y", 0.003, name="cap")
    for i in range(6):
        a = math.radians(60 * i + 30) - 0.35 - x
        kit.cylinder(0.0085, 0.02, (0.052 * math.cos(a), -0.066, 0.052 * math.sin(a)), "chrome", turns, "Y", 0.002, 6)
    # for stage.py, layers=drive: the hub's height, and after how many degrees it looks the same again
    turns["radius"], turns["repeats"] = HUB, 60


# ---------------------------------------------------------------- the parts
def chassis(kit, p, tyre, rim):
    for y in (-0.45, 0.45):
        kit.box((4.5, 0.09, 0.14), (-0.1, y, 0.40), "plastic_black", p, 0.01)
    kit.box((1.5, 1.1, 0.05), (0.35, 0, 0.44), "plastic_black", p, 0.01)
    kit.cylinder(0.045, 1.4, (REAR, 0, HUB), "steel_dark", p, "Y")
    kit.cylinder(0.035, 1.4, (FRONT, 0, HUB), "steel_dark", p, "Y")
    kit.box((0.95, 0.5, 0.2), (-0.5, 0.05, 0.33), "plastic_black", p, 0.04)
    for x in (FRONT, REAR):
        for s in (-1, 1):  # the black liner behind each wheel
            arc = [(math.cos(t) * (WELL - 0.004), math.sin(t) * (WELL - 0.004)) for t in np.linspace(-0.05, math.pi + 0.05, 40)]
            kit.prism(arc, 0.012, (x, s * 0.52, HUB), "plastic_black", p, bevel=0)
            y0, y1 = sorted((s * 0.52, s * 0.80))
            v = [(a, y, b) for a, b in arc for y in (y0, y1)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)]
            kit.add(kit.mesh("liner", v, f), "liner", "plastic_black", p, (x, 0, HUB))
        wheel(kit, p, x, 1, tyre, rim, far=True)
    for x in (FRONT, REAR):
        kit.box((0.012, 0.25, 0.22), (x - 0.455, -0.765, 0.20), "rubber", p, 0.004, (0, 4, 0), name="mud flap")
    kit.box((0.09, 1.5, 0.13), (-2.66, 0, 0.47), "plastic_black", p, 0.02, name="rear step")


def cabin(kit, p):
    """What shows through the glass: dashboard, wheel, two seats. Right-hand drive."""
    kit.box((0.36, 1.36, 0.14), (0.84, 0, 0.955), "plastic_grey", p, 0.05, name="dash")
    kit.box((0.16, 0.36, 0.05), (0.74, -0.37, 1.085), "plastic_black", p, 0.022, name="binnacle")
    rim = [(0.19 * math.cos(t), 0.19 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    g = kit.group("steering", (0.55, -0.37, 1.04), (0, -62, 0), p)
    kit.tube(rim, 0.015, "plastic_black", g, closed=True)
    kit.box((0.36, 0.05, 0.02), (0, 0, -0.01), "plastic_black", g, 0.008)
    kit.cylinder(0.06, 0.04, (0, 0, 0), "plastic_black", g, bevel=0.012)
    for y in (-0.37, 0.37):
        s = kit.group("seat", (0.02, y, 0.62), (0, 0, 0), p)
        kit.box((0.50, 0.50, 0.18), (0.10, 0, 0.0), "plastic_grey", s, 0.06)
        kit.box((0.14, 0.48, 0.62), (-0.17, 0, 0.14), "plastic_grey", s, 0.06, (0, -14, 0))
        kit.box((0.09, 0.27, 0.17), (-0.35, 0, 0.78), "plastic_grey", s, 0.04, (0, -10, 0))
        for q in (-0.05, 0.05):
            kit.cylinder(0.006, 0.12, (-0.33, y * 0 + q, 0.76), "steel", s)


def face(kit, p, h):
    """Grille, lamps and plate. They sit inside the body, so they move with it."""
    clear = pane("lens", (0.93, 0.95, 0.96))
    black = "plastic_black"
    fine = h * 0.7

    def nose(i):
        return lambda x, y, z: nose_openings(x, y, np.abs(y), z)[i]

    def b(x, y, z):
        return hull(x, np.abs(y), z)

    def slats(pitch, z0, thick, cut):
        def f(x, y, z):
            e, s = cut(x, y, z), b(x, y, z)
            bar = np.abs((z - z0 + pitch / 2) % pitch - pitch / 2) - thick
            bars = smax(np.maximum(bar, e - 0.004), np.abs(s + 0.035) - 0.020, 0.008)
            rim = smax(np.maximum(e, -0.014 - e), np.abs(s + 0.022) - 0.024, 0.006)
            return np.minimum(bars, rim)

        return f

    solid(kit, slats(0.040, 0.840, 0.0085, nose(0)), (2.36, -0.53, 0.73), (2.60, 0.53, 0.95), fine, "steel_dark", p, "grille")
    solid(kit, slats(0.032, 0.525, 0.006, nose(1)), (2.36, -0.50, 0.44), (2.62, 0.50, 0.61), fine, black, p, "intake")
    for cut, lo, hi in ((nose(0), (2.30, -0.53, 0.73), (2.56, 0.53, 0.95)), (nose(1), (2.30, -0.5, 0.44), (2.6, 0.5, 0.61))):
        solid(kit, lambda x, y, z: b(x, y, z) + 0.075, lo, hi, 0.012, "rubber", p, "backing", keep=cut)

    lo, hi = (1.95, -0.92, 0.76), (2.58, -0.50, 1.02)
    for s in (1, -1):
        cut = nose(3)
        box = (lo, hi) if s > 0 else ((lo[0], 0.50, lo[2]), (hi[0], 0.92, hi[2]))
        solid(kit, lambda x, y, z: b(x, y, z) + 0.003, *box, 0.010, clear, p, "lens", keep=cut)
        solid(kit, lambda x, y, z: b(x, y, z) + 0.066, *box, 0.010, kit.colour_mat("lamp_silver", "#D8DDE4", 0.24, 0.75), p, "reflector", keep=cut)

        def bezel(x, y, z):
            e, d = cut(x, y, z), b(x, y, z)
            ring = np.maximum(np.maximum(e, -0.007 - e), np.abs(d + 0.042) - 0.036)
            shelf = np.maximum(np.maximum(np.abs(z - 0.895 - 0.10 * (np.abs(y) - 0.70)) - 0.006, e), np.abs(d + 0.045) - 0.025)
            return smin(ring, shelf, 0.006)

        solid(kit, bezel, *box, fine, black, p, "bezel")

        def daylight(x, y, z):  # the light strip along the lower edge
            e, d = cut(x, y, z), b(x, y, z)
            low = z - 0.845 - 0.45 * np.maximum(np.abs(y) - 0.72, 0)
            return smax(np.abs(e + 0.016) - 0.0055, np.maximum(np.abs(d + 0.022) - 0.006, low), 0.003)

        solid(kit, daylight, *box, 0.004, kit.glow("daylight_strip", "#F4F8FF", 0.9), p, "daylight strip")
        for y, x, r in ((0.622, 2.372, 0.033), (0.722, 2.290, 0.031)):
            c = (x, -s * y, 0.853)
            kit.lathe([(r * 0.93, 0.0), (r * 1.25, 0.004), (r * 1.18, 0.022), (r * 0.98, 0.026), (r * 0.93, 0.0)], c, "steel", p, "X", 40)
            kit.lathe([(r * math.cos(t), 0.006 + 0.018 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)], c, "chrome", p, "X", 40, "projector")
        fx, fy = 2.41, -s * 0.645
        kit.cylinder(0.040, 0.03, (fx, fy, 0.532), "steel", p, "X", 0.004)
        kit.cylinder(0.034, 0.008, (fx + 0.017, fy, 0.532), "chrome", p, "X", 0.003)

    # blank number plate on the bumper
    face = float(N(0.13, 0.65)) + 0.004
    kit.box((0.012, 0.50, 0.108), (face, 0, 0.592), black, p, 0.004)
    kit.box((0.006, 0.484, 0.092), (face + 0.007, 0, 0.600), "paper", p, 0.002)

    # tail lamp wrapping onto the flank
    def tail(x, y, z):
        d = poly(x, z, [(-2.70, 0.86), (-2.70, 1.085), (-2.505, 1.085), (-2.525, 0.86)], 0.015)
        return smax(np.maximum(d, y + 0.80), np.abs(b(x, y, z) - 0.001) - 0.006, 0.004)

    solid(kit, tail, (-2.62, -0.92, 0.84), (-2.48, -0.78, 1.10), 0.005, kit.colour_mat("tail_lens", "#8E1524", 0.12, 0, 0.6), p, "tail lamp")


def trim(kit, p, h, glass):
    """Glass, mirrors, wipers, handle and aerial: everything laid on the body from outside."""
    black = "plastic_black"

    def screen_edge(x, y, z):
        return windows(x, y, np.abs(y), z)[2]

    def near_panes(x, y, z):
        return np.maximum(side_panes(x, np.abs(y), z), y)

    for name, cut, lo, hi in (
        ("side", near_panes, (-0.50, -0.86, 1.13), (0.98, -0.55, 1.66)),
        ("screen", screen_edge, (0.25, -0.76, 1.13), (1.20, 0.76, 1.70)),
    ):
        solid(kit, lambda x, y, z: house(x, np.abs(y), z) + 0.007, lo, hi, 0.012, glass, p, name + " glass", keep=lambda x, y, z, c=cut: c(x, y, z) + 0.006)

        def seal(x, y, z, c=cut):
            e, g = c(x, y, z), house(x, np.abs(y), z)
            return smax(np.abs(e + 0.007) - 0.012, np.abs(g + 0.004) - 0.008, 0.005)  # laps over the edge of the opening

        solid(kit, seal, lo, hi, h * 0.55, "rubber", p, name + " seal")

    # driver's door handle, mirror and its mount
    def handle(x, y, z):
        u = (x + 0.03) / 0.115
        bow = -0.903 + 0.016 * u * u
        d = np.maximum(np.abs(x + 0.03) - 0.112, np.abs(z - 0.957) - 0.0125)
        return smax(d, np.abs(y - bow) - 0.008, 0.008)

    solid(kit, handle, (-0.16, -0.925, 0.93), (0.10, -0.86, 0.985), 0.004, black, p, "handle")
    for s in (-1, 1):

        def shade(x, y, z, s=s):
            u, v, w = (x - 0.80) / 0.075, (y - s * 1.015) / 0.128, (z - 1.265) / 0.098
            d = (np.abs(u) ** 2.6 + np.abs(v) ** 4.5 + np.abs(w) ** 4.2) ** (1 / 3.8) - 1
            return smax(d * 0.08, 0.765 - x, 0.012)

        solid(kit, shade, (0.70, s * 1.015 - 0.15, 1.14), (0.90, s * 1.015 + 0.15, 1.39), 0.007, black, p, "mirror")
        kit.box((0.085, 0.20, 0.026), (0.806, s * 1.01, 1.158), black, p, 0.012, name="mirror base")
        kit.box((0.012, 0.215, 0.155), (0.762, s * 1.015, 1.188), black, p, 0.005)
        kit.box((0.07, 0.17, 0.028), (0.80, s * 0.89, 1.158), black, p, 0.012, (s * -8, 0, 0), name="mirror arm")
    kit.tube([(1.30, 0.70, 1.08), (1.16, 0.715, 1.62)], 0.0028, black, p, name="aerial")
    # wipers
    for y0, y1, z1 in ((-0.60, -0.02, 1.235), (0.08, 0.60, 1.235)):
        pts = [(float(screen_x(abs(y), z)) + 0.022, y, z) for y, z in ((y0 + (y1 - y0) * t, 1.178 + (z1 - 1.178) * t) for t in np.linspace(0, 1, 9))]
        kit.tube(pts, 0.007, black, p, 0.02)
        q = pts[4]
        kit.tube([(1.10, y1 - 0.06, 1.14), (q[0] + 0.022, (y1 + q[1]) / 2, 1.185), (q[0] + 0.012, q[1], q[2] + 0.004)], 0.008, black, p, 0.03)


def condenser(kit, p, loc):
    """The air conditioner's outdoor unit in its case, fan side towards the camera."""
    g = kit.group("condenser", loc, parent=p)
    w, d, h = 0.80, 0.30, 0.56
    y = -d / 2
    cx, cz, R = -0.10, h / 2 + 0.005, 0.225
    kit.box((w, d, h), (0, 0, 0.03), "panel_white", g, 0.014)
    kit.box((w + 0.012, d + 0.012, 0.022), (0, 0, h + 0.02), "panel_white", g, 0.008)
    kit.lathe([(R + 0.016, 0.0), (R + 0.012, 0.010), (R, 0.012), (R - 0.004, 0.002)], (cx, y, cz + 0.03), "panel_white", g, "Y")
    kit.cylinder(R, 0.004, (cx, y - 0.0005, cz + 0.03), "rubber", g, "Y", 0)
    f = kit.group("fan", (cx, y - 0.004, cz + 0.03), parent=g)
    for i in range(3):
        a0 = i * 2 * math.pi / 3
        v = [(r * math.cos(a0 + 0.3 * r / R + s * 1.5), -0.003 - 0.005 * s, r * math.sin(a0 + 0.3 * r / R + s * 1.5)) for r in np.linspace(0.04, R - 0.02, 8) for s in np.linspace(0, 1, 9)]
        fs = [(9 * i_ + j, 9 * i_ + j + 1, 9 * i_ + j + 10, 9 * i_ + j + 9) for i_ in range(7) for j in range(8)]
        kit.add(kit.mesh("blade", v, fs), "blade", "plastic_grey", f)
    kit.cylinder(0.05, 0.016, (0, -0.006, 0), "plastic_grey", f, "Y", 0.004)
    for r in np.arange(0.05, R + 0.01, 0.0195):
        kit.tube([(r * math.cos(t), -0.018 + 0.010 * (r / R) ** 2, r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)[:-1]], 0.0017, "plastic_white", f, closed=True)
    for t in np.linspace(0, math.pi, 7)[:-1]:
        c, s = math.cos(t) * R, math.sin(t) * R
        kit.tube([(-c, -0.008, -s), (0, -0.020, 0), (c, -0.008, s)], 0.0024, "plastic_white", f, 0.05)
    kit.box((0.004, 0.003, h - 0.02), (w / 2 - 0.165, y, 0.04), "plastic_black", g, 0)
    kit.box((0.09, 0.002, 0.055), (w / 2 - 0.08, y - 0.001, 0.42), "paper", g, 0)
    kit.prism([(-0.022, 0), (0.022, 0), (0, 0.038)], 0.002, (w / 2 - 0.08, y - 0.002, 0.33), "paint_gold", g, bevel=0.0005)
    for i in range(12):  # louvres on the right end
        kit.box((0.010, d - 0.10, 0.012), (w / 2 + 0.002, 0.01, 0.12 + i * 0.030), "panel_white", g, 0.003, (0, 35, 0))
        kit.box((0.002, d - 0.10, 0.012), (w / 2, 0.01, 0.106 + i * 0.030), "rubber", g, 0)
    for x in (-0.28, 0.28):
        kit.box((0.05, d + 0.05, 0.03), (x, 0, 0), "galvanised", g, 0.004)
    kit.tube([(-0.35, y - 0.012, 0), (-0.35, y - 0.012, h + 0.052), (-0.35, -y + 0.012, h + 0.052), (-0.35, -y + 0.012, 0)], 0.006, "plastic_black", g, 0.01, "strap")


def load(kit, p):
    z = 0.744
    condenser(kit, p, (-1.42, -0.02, z))
    # tool chest
    c = kit.group("chest", (-2.18, -0.10, z), parent=p)
    kit.box((0.50, 0.62, 0.30), (0, 0, 0), "paint_slate", c, 0.012)
    kit.box((0.52, 0.64, 0.085), (0, 0, 0.306), "paint_slate", c, 0.014)
    kit.box((0.505, 0.625, 0.008), (0, 0, 0.299), "rubber", c, 0)
    for x in (-0.15, 0.15):
        kit.box((0.05, 0.014, 0.075), (x, -0.322, 0.265), "chrome", c, 0.004)
        kit.box((0.034, 0.010, 0.03), (x, -0.332, 0.272), "steel_dark", c, 0.003)
    kit.tube([(0.262, -0.09, 0.19), (0.292, -0.09, 0.19), (0.292, 0.09, 0.19), (0.262, 0.09, 0.19)], 0.008, "steel", c, 0.015)
    for y in (-0.2, 0.0, 0.2):
        kit.box((0.46, 0.03, 0.006), (0, y, 0.390), "paint_slate", c, 0.003)
    # coil of cable on the chest
    g = kit.group("coil", (-2.18, -0.10, z + 0.397), parent=p)
    rng = np.random.default_rng(4)
    pts = []
    for i in range(11 * 40):
        t = 2 * math.pi * i / 40
        turn = i / 40
        lay = (0.150, 0.166, 0.182, 0.198)
        k = turn % 4
        r = np.interp(k, range(5), (*lay, 0.150))
        pts.append((r * math.cos(t) + 0.004 * math.sin(3 * t + turn), r * math.sin(t), 0.010 + 0.0165 * (turn // 4) + 0.004 * math.sin(2 * t + turn)))
    kit.tube(pts + [(0.24, 0.02, 0.01), (0.27, -0.08, 0.008)], 0.0085, "cable_gold", g, 0.008)
    for a in rng.uniform(0, 6.28, 1).repeat(3) + np.array([0, 2.1, 4.2]):
        q = kit.group("tie", (0.174 * math.cos(a), 0.174 * math.sin(a), 0.027), (0, 0, math.degrees(a)), g)
        kit.tube([(-0.038, 0, -0.026), (0.038, 0, -0.026), (0.038, 0, 0.030), (-0.038, 0, 0.030)], 0.004, "plastic_black", q, 0.02, closed=True)
    # gas cylinder, strapped upright in the front corner of the bed
    x, y = -0.84, -0.585
    prof = [(0, 0), (0.075, 0), (0.087, 0.012), (0.087, 0.60), (0.083, 0.645), (0.068, 0.685), (0.045, 0.708), (0.030, 0.718), (0.030, 0.750), (0, 0.750)]
    kit.lathe(prof[:4], (x, y, z), "paint_slate", p, name="gas")
    kit.lathe(prof[3:], (x, y, z), "paint_gold", p, name="gas shoulder")
    kit.cylinder(0.016, 0.06, (x, y, z + 0.78), "copper", p)
    kit.cylinder(0.011, 0.05, (x + 0.03, y, z + 0.785), "copper", p, "X")
    kit.cylinder(0.030, 0.018, (x, y, z + 0.822), "plastic_black", p, bevel=0.005, sides=10)
    for h in (0.22, 0.50):
        kit.lathe([(0.0875, h - 0.018), (0.0905, h - 0.016), (0.0905, h + 0.016), (0.0875, h + 0.018)], (x, y, z), "rubber", p)
        kit.box((0.03, 0.012, 0.04), (x, y - 0.091, z + h - 0.02), "steel", p, 0.003)


POST = (-0.74, -2.36)


def far_posts(kit, p):
    for x in POST:
        kit.box((0.10, 0.075, 0.010), (x, 0.80, 1.135), "plastic_black", p, 0.003)
        kit.box((0.045, 0.045, 0.70), (x, 0.80, 1.14), "plastic_black", p, 0.006)


def rack(kit, p):
    black = "plastic_black"
    top = 1.84
    for x in POST:
        kit.box((0.10, 0.075, 0.010), (x, -0.80, 1.135), black, p, 0.003)
        for q in (-0.036, 0.036):
            kit.cylinder(0.008, 0.008, (x + q, -0.80, 1.149), "steel", p, sides=6, bevel=0.001)
        kit.box((0.045, 0.045, 0.70), (x, -0.80, 1.14), black, p, 0.006)
        kit.box((0.045, 1.70, 0.045), (x, 0, top), black, p, 0.006)
    for y in (-0.80, 0.80):
        kit.box((1.665, 0.035, 0.035), (-1.55, y, top + 0.005), black, p, 0.006)
    # a two-section aluminium ladder lying on the bars
    for k, (x0, x1, half, z) in enumerate(((-2.62, 0.42, 0.215, top + 0.046), (-2.50, 0.54, 0.178, top + 0.110))):
        g = kit.group("ladder", (0, -0.12, z), parent=p)
        for s in (-1, 1):
            chan = [(0, 0), (0, 0.060), (-s * 0.024, 0.060), (-s * 0.024, 0.0565), (-s * 0.003, 0.0565), (-s * 0.003, 0.0035), (-s * 0.024, 0.0035), (-s * 0.024, 0)]
            kit.prism(chan, x1 - x0, (x0, s * half, 0), "steel", g, "YZ", 0.0008, "stile")
            for x in (x0, x1):
                kit.box((0.05, 0.034, 0.066), (x, s * (half - 0.012), -0.003), "rubber", g, 0.006)
        n = int((x1 - x0 - 0.2) / 0.28)
        for i in range(n + 1):
            x = x0 + 0.14 + i * 0.28
            kit.cylinder(0.0145, 2 * half - 0.004, (x, 0, 0.030), "galvanised", g, "Y", 0.001, 20)
            for q in range(3):
                kit.box((0.003, 2 * half - 0.06, 0.003), (x - 0.006 + q * 0.006, 0, 0.0435), "galvanised", g, 0)
    for x in POST:  # straps round ladder and bar
        kit.tube([(x, -0.36, top - 0.004), (x, -0.36, top + 0.02), (x, -0.335, top + 0.176), (x, 0.095, top + 0.176), (x, 0.12, top + 0.02), (x, 0.12, top - 0.004)], 0.007, "paint_gold", p, 0.02, closed=True)


def build(kit, voxel="0.008", **_):
    h = float(voxel)
    root = kit.group("bakkie")
    hold = kit.group("patterns")
    tv, tf = tyre_mesh()
    tv[:, 2] = np.maximum(tv[:, 2], -HUB)  # the weight flattens it where it stands
    tyre = kit.add(kit.mesh("tyre", tv, tf.tolist()), "tyre pattern", "rubber", hold)
    rim = solid(kit, rim_f, (-0.235, -0.13, -0.235), (0.235, -0.02, 0.235), 0.0045, "steel", hold, "rim pattern")
    tyre.hide_render = rim.hide_render = True

    under = kit.part(root, "chassis", (0, 0, -1.6))
    bed = kit.part(root, "bed", (-2.0, 0, 0.3))
    cargo = kit.part(root, "load", (-1.6, 0, 2.2))
    wheels = kit.part(root, "wheels", (0, -1.8, -0.5))
    body = kit.part(root, "body", (0.4, 0, 1.6))
    bits = kit.part(root, "trim", (1.6, -1.4, 1.0))
    top = kit.part(root, "ladder", (0, 0, 3.0))

    white = paint(kit)
    tint = pane("tint", (0.62, 0.66, 0.68))
    chassis(kit, under, tyre.data, rim.data)
    solid(kit, bed_f, (-2.62, -0.77, 0.34), (-0.54, 0.96, 1.18), h, white, bed, "bed", marks=MARKS)
    far_posts(kit, bed)
    load(kit, cargo)
    for x in (REAR, FRONT):
        wheel(kit, wheels, x, -1, tyre.data, rim.data)
    solid(kit, body_f, (-2.62, -0.96, 0.32), (2.64, 0.96, 1.78), h, white, body, "shell", marks=MARKS)
    cabin(kit, body)
    face(kit, body, h)
    solid(kit, lambda x, y, z: house(x, np.abs(y), z) + 0.012, (-0.50, 0.55, 1.13), (0.98, 0.86, 1.66), 0.012, tint, body, "far glass", keep=lambda x, y, z: side_panes(x, y, z) - 0.008)
    trim(kit, bits, h, tint)
    rack(kit, top)
    return root
