"""Catering-kitchen pieces shared by oven.py and ice_machine.py: brushed stainless steel,
lofted sheet-metal shapes and baking trays.
"""
import math

import bpy
from mathutils import Vector

from objects import _fittings as fit


def brushed(kit, name="brushed", colour="#CFCDC9", rough=0.3, streak=0.015, wave=0.05):
    """Stainless sheet with a level grain. The reflection is drawn out along the grain, the
    sheet is never quite flat, and hands have left it duller in some places than others."""
    if name in kit._mats:
        return kit._mats[name]
    m = kit.colour_mat(name, colour, rough, 1.0)
    nt = m.node_tree
    n, link, b = nt.nodes, nt.links.new, nt.nodes["Principled BSDF"]

    def maths(op, *args, kind="ShaderNodeVectorMath"):
        node = n.new(kind)
        node.operation = op
        for i, a in enumerate(args):
            if hasattr(a, "is_output"):
                link(a, node.inputs[i])
            else:
                node.inputs[i].default_value = a
        return node.outputs[0]

    def noise(vector, scale, detail):
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        link(vector, t.inputs["Vector"])
        return t.outputs["Fac"]

    def bump(height, strength, distance, under=None):
        t = n.new("ShaderNodeBump")
        t.inputs["Strength"].default_value, t.inputs["Distance"].default_value = strength, distance
        link(height, t.inputs["Height"])
        if under:
            link(under, t.inputs["Normal"])
        return t.outputs["Normal"]

    def spread(value, lo, hi, a, b_):
        t = n.new("ShaderNodeMapRange")
        for key, v in (("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b_)):
            t.inputs[key].default_value = v
        link(value, t.inputs["Value"])
        return t.outputs["Result"]

    geo = n.new("ShaderNodeNewGeometry")
    pos, flat = geo.outputs["Position"], geo.outputs["True Normal"]
    # The grain runs level: along X on the front and the top, along Y on the side.
    along = maths("ADD", maths("CROSS_PRODUCT", flat, (0, 0, 1)), (0.02, 0, 0))
    link(maths("NORMALIZE", along), b.inputs["Tangent"])
    b.inputs["Anisotropic"].default_value = 0.65
    upright = maths("MULTIPLY", pos, (2.5, 2.5, 520))
    lying = maths("MULTIPLY", pos, (2.5, 520, 2.5))
    split = n.new("ShaderNodeSeparateXYZ")
    link(flat, split.inputs[0])
    pick = n.new("ShaderNodeMix")
    pick.data_type = "VECTOR"
    link(maths("ABSOLUTE", split.outputs["Z"], kind="ShaderNodeMath"), pick.inputs["Factor"])
    link(upright, pick.inputs[4])
    link(lying, pick.inputs[5])
    grain = noise(pick.outputs[1], 1.0, 3)
    sheet = bump(noise(pos, 3.2, 1), wave, 0.02)
    link(bump(grain, streak, 0.002, sheet), b.inputs["Normal"])
    smudge = spread(noise(pos, 9.0, 7), 0.42, 0.7, rough - 0.02, rough + 0.065)
    link(maths("ADD", smudge, spread(grain, 0.3, 0.7, -streak * 1.2, streak * 1.2), kind="ShaderNodeMath"), b.inputs["Roughness"])
    return m


def loft(kit, loops, m, parent, name="loft", loc=(0, 0, 0), rot=(0, 0, 0), thick=0.0, cap=True, bevel=0.0):
    """A skin over a row of outlines with the same number of points. `cap` closes the last one."""
    k = len(loops[0])
    v = [p for loop in loops for p in loop]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(loops) - 1) for j in range(k)]
    if cap:
        f.append(tuple((len(loops) - 1) * k + j for j in range(k)))
    o = kit.add(kit.mesh(name, v, f), name, m, parent, loc, rot, bevel, 2)
    if thick:
        s = o.modifiers.new("thick", "SOLIDIFY")
        s.thickness, s.offset = thick, 0
    return o


def tray(kit, parent, w, d, h, loc, m="tray"):
    """A baking tray: rolled rim, sides that lean out, flat bottom. Stands on its loc."""
    m = brushed(kit, "tray", "#A9A8A6", 0.42, 0.03, 0.12) if m == "tray" else m
    loops = []
    for inset, z in ((-0.001, h - 0.004), (0, h), (0.006, h), (0.0075, h - 0.002), (0.013, 0.004), (0.017, 0.001), (0.03, 0.0005)):
        loops.append([(x, y, z) for x, y in fit.rrect(w - 2 * inset, d - 2 * inset, max(0.012, 0.024 - inset))])
    return loft(kit, loops, m, parent, "tray", loc, thick=0.001)


def foot(kit, parent, x, y, top, r=0.02):
    """An adjustable foot under a leg that ends at height `top`."""
    kit.cylinder(r * 0.45, top, (x, y, top / 2 + 0.004), "steel", parent, sides=20)
    kit.lathe([(0, 0), (r * 1.15, 0), (r * 1.2, 0.004), (r * 1.05, 0.014), (r * 0.6, 0.02), (0, 0.02)], (x, y, 0), "plastic_black", parent, sides=28)
    kit.cylinder(r * 0.8, 0.009, (x, y, top - 0.0045), "steel", parent, sides=6, bevel=0.001)


def knob(kit, parent, loc, r=0.024):
    """A turning control facing -Y, with a gold pointer."""
    g = kit.group("knob", loc, (90, 0, 0), parent)
    kit.lathe([(r * 1.35, 0), (r * 1.35, 0.002), (r * 1.25, 0.003), (0, 0.003)], m="steel", parent=g)
    edge = [((r * (1 + 0.035 * math.cos(18 * a))) * math.cos(a), (r * (1 + 0.035 * math.cos(18 * a))) * math.sin(a)) for a in (2 * math.pi * i / 144 for i in range(144))]
    kit.prism(edge, 0.021, (0, 0, 0.003), "plastic_black", g, "XY", 0.003)
    turned = kit.group("pointer", (0, 0, 0.024), (0, 0, -38), g)
    kit.box((0.0032, r * 0.75, 0.0008), (0, r * 0.5, -0.0002), "paint_gold", turned, bevel=0.0003)


def crust(kit):
    """Baked bread: pale where the rolls touched, brown on top, uneven all over."""
    if "crust" in kit._mats:
        return kit._mats["crust"]
    m = kit.colour_mat("crust", "#C98B45", 0.6)
    nt = m.node_tree
    n, link, b = nt.nodes, nt.links.new, nt.nodes["Principled BSDF"]
    at, xyz = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    geo, blotch, fine = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexNoise")
    blotch.inputs["Scale"].default_value, blotch.inputs["Detail"].default_value = 26, 5
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 260, 4
    who = n.new("ShaderNodeObjectInfo")
    link(at.outputs["Generated"], xyz.inputs[0])
    link(geo.outputs["Position"], blotch.inputs["Vector"])
    link(geo.outputs["Position"], fine.inputs["Vector"])
    total = xyz.outputs["Z"]
    for source, by, less in ((blotch.outputs["Fac"], 1.1, 0.55), (who.outputs["Random"], 0.34, 0.17)):
        t = n.new("ShaderNodeMath")
        t.operation = "MULTIPLY_ADD"
        t.inputs[1].default_value = by
        link(source, t.inputs[0])
        shift = n.new("ShaderNodeMath")
        shift.operation = "SUBTRACT"
        shift.inputs[1].default_value = less
        link(total, shift.inputs[0])
        link(shift.outputs[0], t.inputs[2])
        total = t.outputs[0]
    ramp = n.new("ShaderNodeValToRGB")
    stops = ((0.12, "#EBD3A4"), (0.42, "#DDB273"), (0.68, "#C68B49"), (0.9, "#A96A32"), (1.0, "#8F5426"))
    for i, (p, c) in enumerate(stops):
        e = ramp.color_ramp.elements[i] if i < 2 else ramp.color_ramp.elements.new(p)
        e.position, e.color = p, kit.rgb(c)
    link(total, ramp.inputs[0])
    link(ramp.outputs[0], b.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.002
    link(fine.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.12, 0.45
    return m


def wool(kit):
    """Mineral wool: matt, matted fibres."""
    if "wool" in kit._mats:
        return kit._mats["wool"]
    m = kit.colour_mat("wool", "#CDB98A", 0.95)
    nt = m.node_tree
    n, link, b = nt.nodes, nt.links.new, nt.nodes["Principled BSDF"]
    geo, stretch, fibre = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
    stretch.inputs["Scale"].default_value = (30, 30, 110)
    fibre.inputs["Scale"].default_value, fibre.inputs["Detail"].default_value, fibre.inputs["Distortion"].default_value = 1.0, 7, 1.2
    link(geo.outputs["Position"], stretch.inputs["Vector"])
    link(stretch.outputs[0], fibre.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.3, kit.rgb("#A58F5F")
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.65, kit.rgb("#DCCBA2")
    link(fibre.outputs["Fac"], ramp.inputs[0])
    link(ramp.outputs[0], b.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, 0.006
    link(fibre.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def reflector(kit, height):
    """A photographer's white card behind and above the object, seen only in reflections.
    The sky picture is brown in that direction, and turned level steel tops to brass."""
    # One is what a level top reflects, the other what the sloping side louvres reflect.
    for away, wide, hi, lo in ((Vector((-0.567, 0.676, 0.469)), 4, 0.78, 0.22), (Vector((0.61, 0.676, 0.41)), 1.6, 0.4, 0.25)):
        m = kit.glow(f"card_{wide}", "#EEF1F4", hi)
        n, link = m.node_tree.nodes, m.node_tree.links.new
        at, xyz, fade = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMapRange")
        fade.inputs["To Min"].default_value, fade.inputs["To Max"].default_value = hi, lo
        link(at.outputs["Generated"], xyz.inputs[0])
        link(xyz.outputs["X"], fade.inputs["Value"])
        link(fade.outputs["Result"], n["Principled BSDF"].inputs["Emission Strength"])
        v = [(x * wide, y, 0) for x, y in ((-1, -2.6), (1, -2.6), (1, 3), (-1, 3))]
        o = kit.add(kit.mesh("card", v, [(0, 1, 2, 3)]), "card", m, None, Vector((0, 0, height)) + away * 5)
        o.rotation_euler = away.to_track_quat("Z", "Y").to_euler()
        o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    # The shaded floor beside the object is warm, and looked like rust in the side panel.
    low = kit.add(kit.mesh("card", [(0.5, -0.35, 0), (4, -0.35, 0), (4, 5, 0), (0.5, 5, 0)], [(0, 1, 2, 3)]), "card", kit.glow("card_low", "#DDE1E8", 0.24), None, (0, 0, 0.001))
    low.visible_camera = low.visible_diffuse = low.visible_shadow = low.visible_transmission = False


def tint(kit):
    """Clear glass without a reflection."""
    if "tint" not in kit._mats:
        m = kit._mats["tint"] = bpy.data.materials.new("tint")
        m.use_nodes = True
        see = m.node_tree.nodes.new("ShaderNodeBsdfTransparent")
        see.inputs["Color"].default_value = (0.95, 0.96, 0.96, 1)
        m.node_tree.links.new(see.outputs[0], m.node_tree.nodes["Material Output"].inputs["Surface"])
    return kit._mats["tint"]


def copies(kit, protos, spots, parent):
    """Repeat a few finished shapes many times. spots: (which, loc, rot in degrees, size)."""
    for which, loc, rot, size in spots:
        c = protos[which].copy()
        bpy.context.scene.collection.objects.link(c)
        c.hide_render = False
        c.parent, c.location = parent, loc
        c.rotation_euler = [math.radians(a) for a in rot]
        c.scale = size if isinstance(size, tuple) else (size,) * 3
