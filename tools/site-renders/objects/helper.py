"""The website's chat helper: the house in the company's logo, small and round, with a face.

The two windows are its eyes. They are left empty on purpose: the page draws the pupils and
moves them with the visitor's mouse (frontend/src/content/helper.json says where they are).

    shoot.py helper helper.png 360 64 key=1 fill=0.45               by day
    shoot.py helper helper_lit.png 360 64 key=0.8 fill=0.36 lit=1   the power is on: it is writing a reply

A picture of a face is looked at straight on, so this one sets its own camera angle. Every
render has a Blender of its own, so no other object is affected. The page never takes it
apart, so it has no kit.part() pieces.
"""
import math

import bpy
from mathutils import Vector

LEVEL = -1.0  # seen a little from the right and above, a level house looks as if it leans
# Roofline of the logo, left to right, as (x, z), squeezed to a square: small gable, large
# gable, chimney on the right.
ROOF = [(-0.5, 0.60), (-0.235, 0.83), (-0.085, 0.70), (0.165, 0.945), (0.5, 0.60)]
DEPTH = 0.42
EYES, EYE_Z, EYE_R = (-0.193, 0.193), 0.40, 0.114


def outline(inset, drop):
    """The front wall: sides leaning out a little, then up under the roof."""
    top = [(max(-0.5 + inset, min(0.5 - inset, x)), z - drop) for x, z in ROOF]
    return [(-0.41, 0.03)] + top + [(0.41, 0.03)]


def barrel(kit, parent, low, high, y, radius, m):
    """One line of round clay tiles from the gutter up to the ridge, each lapping the one below."""
    up = Vector((high[0] - low[0], 0, high[1] - low[1]))
    n = round(up.length / 0.088)
    step, turn = up.length / n, math.degrees(math.atan2(up.x, up.z))
    for i in range(n):
        at = Vector((low[0], y, low[1])) + up.normalized() * (step * (i + 0.5))
        kit.cylinder(radius, step * 1.32, at, m, parent, rot=(0, turn, 0), radius2=radius * 0.74, bevel=0.011, sides=32, name="tile")


def roof(kit, g):
    red = kit.colour_mat("toy_red", "#C81E2C", 0.42, coat=0.25)
    for a, b in zip(ROOF, ROOF[1:]):
        low, high = (a, b) if a[1] < b[1] else (b, a)
        a, b = ((x * 0.97, z) for x, z in (a, b))
        kit.prism([a, b, (b[0], b[1] - 0.045), (a[0], a[1] - 0.045)], DEPTH + 0.05, (0, -0.02, 0), red, g, bevel=0.006, name="boards")
        for i in range(6):
            barrel(kit, g, low, high, -0.035 + i * 0.086, 0.05 if i == 0 else 0.042, red)
    for x, z in (ROOF[1], ROOF[3]):
        for i in range(5):
            kit.cylinder(0.054, 0.12, (x, -0.055 + i * 0.098, z + 0.012), red, g, "Y", 0.014, 40, 0.06, name="ridge")


def window(kit, g, x, pane, lit):
    ring = [(EYE_R + 0.012 + math.cos(a) * 0.016, 0.012 + math.sin(a) * 0.026) for a in (2 * math.pi * i / 24 for i in range(25))]
    kit.lathe(ring, (x, 0, EYE_Z), "paint_slate", g, "Y", 96, "frame")
    dome = [(EYE_R * 1.03 * math.sin(t), 0.002 + 0.042 * math.cos(t)) for t in (math.pi / 2 * i / 16 for i in range(17))]
    if lit:
        lamp = bpy.data.lights.new("spill", "POINT")
        lamp.energy, lamp.shadow_soft_size, lamp.color = 1.3, 0.05, (1, 0.66, 0.22)
        lamp.use_shadow = False  # or the frame throws a dark ring where the glow should be strongest
        o = bpy.data.objects.new("spill", lamp)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.parent = (x, -0.115, EYE_Z), g
    kit.lathe(dome, (x, 0, EYE_Z), pane, g, "Y", 96, "pane")


def lamplight(kit):
    """A window with a lamp behind it: nearly white in the middle, gold at the edge."""
    m = kit.glow("pane_lit", "#0A0602", 1.1)
    nt = m.node_tree
    where, far, ramp = (nt.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeValToRGB"))
    far.operation = "LENGTH"
    a, b = ramp.color_ramp.elements
    a.position, b.position = 0.0, EYE_R
    a.color, b.color = kit.rgb("#FFF6C4"), kit.rgb("#FFCB38")
    nt.links.new(where.outputs["Object"], far.inputs[0])
    nt.links.new(far.outputs["Value"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    return m


def curve(half, top, deep, steps=32):
    """The lower half of an oval, left to right."""
    return [(-half * math.cos(math.pi * i / steps), top - deep * math.sin(math.pi * i / steps)) for i in range(steps + 1)]


def mouth(kit, g):
    """A half-round doorway with a gold step under it: an open smile."""
    half, top, deep, r = 0.082, 0.212, 0.082, 0.012
    corners = [(s * (half - r) + r * math.cos(a), top + r * math.sin(a)) for s, a0 in ((1, 0), (-1, 90)) for a in (math.radians(a0 + 15 * i) for i in range(7))]
    kit.prism(curve(half, top, deep) + corners, 0.02, (0, -0.004, 0), "paint_slate", g, bevel=0.002, name="doorway")
    lip = curve(half + 0.016, top - 0.008, deep + 0.024) + curve(half - 0.003, top - 0.008, deep - 0.014)[::-1]
    kit.prism(lip, 0.06, (0, -0.045, 0), "paint_gold", g, bevel=0.007, name="step")


def build(kit, lit="0"):
    kit.VIEW.x, kit.VIEW.z = math.radians(79), math.radians(5)
    # Far above the shadow floor, so no shadow lands in the picture and gets cut off by its edge.
    house = kit.group("helper", (0, 0, 60), (0, LEVEL, 0))

    kit.prism(outline(0.05, 0.02), DEPTH, (0, 0, 0), "plaster", house, bevel=0.05, name="wall", segments=8)
    roof(kit, house)
    cx, cy = 0.375, 0.17
    red = kit.colour_mat("chimney_red", "#B81B28", 0.55)
    size, course = 0.13, 0.041
    kit.box((size - 0.008, size - 0.008, 0.28), (cx, cy, 0.62), red, house, 0.006, name="mortar")
    for i in range(5):
        x = cx - size / 2
        for part in ((0.5, 0.5), (0.25, 0.5, 0.25))[i % 2]:
            kit.box((size * part - 0.004, size, course - 0.005), (x + size * part / 2, cy, 0.70 + i * course), red, house, 0.006, name="brick")
            x += size * part
    kit.box((0.165, 0.165, 0.05), (cx, cy, 0.905), red, house, 0.012, name="chimney cap")
    pane = lamplight(kit) if lit == "1" else kit.glow("pane", "#E2EDF5", 0.1)
    glass = pane.node_tree.nodes["Principled BSDF"]
    glass.inputs["Roughness"].default_value, glass.inputs["Coat Weight"].default_value = 0.1, 0.5
    for x in EYES:
        window(kit, house, x, pane, lit == "1")
    mouth(kit, house)
    return house
