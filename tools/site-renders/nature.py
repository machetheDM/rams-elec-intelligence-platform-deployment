"""Real ground for the objects to stand on, so they sit in the page like a photograph.

    yard    worn concrete with grass, weeds and stones round its edge (outdoor equipment)
    floor   a plain screed floor (indoor equipment)

The patch fades out unevenly at its rim, so it melts into whatever colour the page
section has. It is a part of its own, painted first, and never moves.
"""
import math
import random

import bpy
from mathutils import Vector, noise


def _fade(material, half_w, half_d, middle, soft, ragged):
    """Make a material disappear towards the rim of an oval. `ragged` 0 is an even fade."""
    nt = material.node_tree
    out = nt.nodes["Material Output"]
    solid = out.inputs["Surface"].links[0].from_socket
    geo, move, wob, add, length, ramp, clear, mix = (
        nt.nodes.new(n)
        for n in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMath",
                  "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader")
    )
    move.inputs["Location"].default_value = (-middle[0] / half_w, -middle[1] / half_d, 0)
    move.inputs["Scale"].default_value = (1 / half_w, 1 / half_d, 0)
    length.operation = "LENGTH"
    wob.inputs["Scale"].default_value, wob.inputs["Detail"].default_value = 2.2, 6
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = ragged
    nt.links.new(geo.outputs["Position"], move.inputs["Vector"])
    nt.links.new(move.outputs["Vector"], length.inputs[0])
    nt.links.new(geo.outputs["Position"], wob.inputs["Vector"])
    nt.links.new(wob.outputs["Fac"], add.inputs[0])
    nt.links.new(length.outputs["Value"], add.inputs[2])
    ramp.interpolation_type = "SMOOTHSTEP"
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 1 + ragged / 2 - soft, 1 + ragged / 2
    nt.links.new(add.outputs[0], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(solid, mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def patchy(x, y, scale=0.9):
    """Between about -1 and 1: where things grow thickly and where they do not."""
    return noise.noise(Vector((x * scale, y * scale, 5))) * 1.6


def worn(name, light, dark, scale, bump):
    """Worn stone, soil or tar: big stains, fine grain and a few cracks."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.93
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    big, fine, ramp, dent = (nt.nodes.new(n) for n in ("ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeBump"))
    big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = scale, 9
    big.inputs["Roughness"].default_value = 0.68
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = scale * 40, 5
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = dark, light
    dent.inputs["Strength"].default_value, dent.inputs["Distance"].default_value = bump, 0.006
    for n in (big, fine):
        nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
    nt.links.new(big.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(fine.outputs["Fac"], dent.inputs["Height"])
    nt.links.new(dent.outputs["Normal"], b.inputs["Normal"])
    return m


def blades(kit, name, spots, height, colours, parent, rnd, per=26, lean=0.5):
    """Tufts of grass as one mesh: thin blades, each bent, in several dry greens."""
    v, f, slot = [], [], []
    for x, y, size in spots:
        for _ in range(per):
            a, r = rnd.uniform(0, 6.283), rnd.gauss(0, 0.055) * size
            bx, by = x + math.cos(a) * r, y + math.sin(a) * r
            h, w = height * size * rnd.uniform(0.45, 1.15), rnd.uniform(0.0022, 0.0045) * (0.6 + size * 0.6)
            t, tip = rnd.uniform(0, 6.283), rnd.uniform(0.1, lean) * h
            dx, dy, sx, sy = math.cos(t), math.sin(t), -math.sin(t) * w, math.cos(t) * w
            i, c = len(v), rnd.randrange(len(colours))
            for k, (up, out, wide) in enumerate(((0, 0, 1), (0.45, 0.22, 0.85), (0.8, 0.6, 0.5))):
                v += [(bx + dx * tip * out - sx * wide, by + dy * tip * out - sy * wide, h * up), (bx + dx * tip * out + sx * wide, by + dy * tip * out + sy * wide, h * up)]
            v.append((bx + dx * tip, by + dy * tip, h * 0.98))
            f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4), (i + 4, i + 5, i + 6)]
            slot += [c] * 3
    me = kit.mesh(name, v, f)
    o = kit.add(me, name, None, parent)
    for c in colours:
        me.materials.append(c)
    me.polygons.foreach_set("material_index", slot)
    return o


def _weed(kit, x, y, size, parent, rnd, leaf):
    """A small broad-leaved plant, the sort that grows out of a yard's edge."""
    v, f = [], []
    for n in range(rnd.randrange(16, 26)):
        a, lift, long = n * 2.4 + rnd.uniform(-0.3, 0.3), rnd.uniform(0.15, 1.05), size * rnd.uniform(0.6, 1.1)
        d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        i = len(v)
        for s, w in ((0.05, 0.03), (0.35, 0.16), (0.65, 0.18), (1, 0.01)):
            p = Vector((x, y, 0.004)) + d * long * s * math.cos(lift) + Vector((0, 0, long * (s * math.sin(lift) - 0.35 * s * s * (1 - lift * 0.5))))
            p.z = max(p.z, 0.004)
            v += [p - side * w * long, p + Vector((0, 0, -0.02 * long * (w > 0.1))), p + side * w * long]
        for k in range(3):
            j = i + 3 * k
            f += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4)]
    kit.add(kit.mesh("weed", v, f), "weed", leaf, parent)


def ground(kit, root, kind):
    """Lay a patch of ground under everything already built on `root`."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in kit.descendants(root) if o.type == "MESH" and not o.hide_render for c in o.bound_box]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    size = max(w, d)
    room = 0.42 * size if size < 4 else 0.24 * size
    hw, hd = w * 1.14 + room, d * 1.14 + room
    rnd = random.Random(7)
    p = kit.part(root, "ground")
    p["part"] = -1  # under everything
    if kind == "floor":
        m = worn("screed", kit.rgb("#A3A3A1"), kit.rgb("#969694"), 0.7, 0.1)
    else:
        m = worn("yard", kit.rgb("#B3AA9A"), kit.rgb("#857B6B"), 1.1, 0.55)
    # outdoors the ground breaks off unevenly under the grass; a floor just fades
    _fade(m, hw, hd, (cx, cy), *((0.85, 0.04) if kind == "floor" else (0.6, 0.26)))
    patch = kit.box((hw * 3, hd * 3, 0.004), (cx, cy, -0.0045), m, p, bevel=0, name="ground")
    patch["reach"] = (cx, cy, hw * 1.04, hd * 1.04)
    if kind == "floor":
        return p

    def rim(lo, hi):
        """A random place between two ovals, thicker in some stretches than others."""
        while True:
            a, r = rnd.uniform(0, 6.283), rnd.uniform(lo, hi)
            x, y = cx + math.cos(a) * r * hw, cy + math.sin(a) * r * hd
            inside = x0 - 0.05 < x < x1 + 0.05 and y0 - 0.05 < y < y1 + 0.05
            if not inside and noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 3))) > rnd.uniform(-0.55, 0.25):
                return x, y

    greens = [kit.colour_mat(f"grass{i}", c, 0.75) for i, c in enumerate(("#6F8240", "#87914F", "#55703A", "#A89F62", "#7A8047"))]
    unit = min(1.0, 0.35 + size * 0.28)
    thick = max(1.0, size / 1.6)  # a longer edge needs more grass
    blades(kit, "grass", [(*rim(0.6, 0.98), unit * rnd.uniform(0.4, 1)) for _ in range(round(330 * thick))], 0.17, greens, p, rnd)
    blades(kit, "stubble", [(*rim(0.45, 1.0), unit * rnd.uniform(0.3, 0.6)) for _ in range(round(420 * thick))], 0.06, greens[2:], p, rnd, per=14, lean=1.0)
    leaf = kit.colour_mat("weed", "#5C7440", 0.6)
    for _ in range(round(16 * thick)):
        _weed(kit, *rim(0.6, 0.92), 0.13 * unit * rnd.uniform(0.7, 1.4), p, rnd, leaf)
    stone = [kit.colour_mat(f"stone{i}", c, 0.95) for i, c in enumerate(("#9B9183", "#7F766A", "#B1A797"))]
    for _ in range(70):
        s = unit * rnd.uniform(0.006, 0.026)
        o = kit.cylinder(s, s * 0.9, (*rim(0.35, 1.0), s * 0.2), rnd.choice(stone), p, sides=7, radius2=s * 0.6, bevel=s * 0.2)
        o.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 6))
    return p
