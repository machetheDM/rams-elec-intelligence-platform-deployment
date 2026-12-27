"""Helpers shared by board, phone, quote, certificate and light_on."""
import math

import bpy
from mathutils import Matrix


def rounded(w, h, r, cx=0.0, cz=0.0, steps=8):
    """Outline of a rectangle with round corners, for kit.prism."""
    pts = []
    for sx, sz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            pts.append((cx + sx * (w / 2 - r) + math.cos(a) * r, cz + sz * (h / 2 - r) + math.sin(a) * r))
    return pts


def _blockwork(kit, tone):
    """Cement brick: gritty and pitted, a little different from one brick to the next."""
    name = f"brick_{tone}"
    m = kit.colour_mat(name, ("#A39C92", "#968F86", "#ADA79D")[tone], 0.95)
    nt = m.node_tree
    if "grit" not in nt.nodes:
        geo, grit, bump = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump")
        grit.name = "grit"
        grit.inputs["Scale"].default_value, grit.inputs["Detail"].default_value, grit.inputs["Roughness"].default_value = 140, 6, 0.7
        bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.7, 0.003
        shade = nt.nodes.new("ShaderNodeHueSaturation")
        shade.inputs["Color"].default_value = kit.rgb(("#A39C92", "#968F86", "#ADA79D")[tone])
        spread = nt.nodes.new("ShaderNodeMapRange")
        spread.inputs["From Min"].default_value, spread.inputs["From Max"].default_value = 0.3, 0.7
        spread.inputs["To Min"].default_value, spread.inputs["To Max"].default_value = 0.6, 1.25
        nt.links.new(geo.outputs["Position"], grit.inputs["Vector"])
        nt.links.new(grit.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(grit.outputs["Fac"], spread.inputs["Value"])
        nt.links.new(spread.outputs["Result"], shade.inputs["Value"])
        nt.links.new(shade.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
        nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def wall(kit, parent, w, courses, d=0.11, skirting=True):
    """A cut-out of wall, front face on y = 0: blockwork with a coat of plaster. Returns its height."""
    pitch, joint, skin = 0.085, 0.010, 0.013
    h = courses * pitch
    kit.box((w - 0.0024, d - skin - 0.003, h - joint - 0.0015), (0, skin + (d - skin) / 2, 0), kit.colour_mat("mortar", "#C4C0B8", 0.95), parent, 0.001, name="mortar")
    for c in range(courses):
        z = c * pitch
        if c < courses - 1:
            kit.box((0.2, d - skin, pitch - joint), (w / 2 - 0.1, skin + (d - skin) / 2, z), _blockwork(kit, c * 2 % 3), parent, 0.0025, name="block")
            continue
        x, first = -w / 2, 0.14
        while x < w / 2 - 0.001:
            length = min(first, w / 2 - x)
            kit.box((length - (joint if x + length < w / 2 - 0.001 else 0), d - skin, pitch - joint),
                    (x + length / 2 - (joint / 2 if x + length < w / 2 - 0.001 else 0), skin + (d - skin) / 2, z), _blockwork(kit, round(x * 40) % 3), parent, 0.0025, name="block")
            x, first = x + length, 0.225
    kit.box((w, skin, h - joint + 0.001), (0, skin / 2, 0), "plaster", parent, 0.0025, name="skin")
    if skirting:
        kit.prism([(0, 0), (-0.014, 0), (-0.014, 0.062), (-0.009, 0.07), (0, 0.07)], w - 0.002, (-w / 2, 0, 0), "paint_white", parent, "YZ", 0.0015, name="skirting")
    return h - joint


def screw(kit, parent, loc, r=0.0035, m="steel", turn=25):
    """A slotted pan head seen on a front face."""
    x, y, z = loc
    kit.cylinder(r, 0.0024, (x, y, z), m, parent, "Y", 0.0008, 20, name="screw")
    kit.box((r * 1.5, 0.0006, r * 0.28), (x, y - 0.00125, z), "plastic_black", parent, 0, (0, turn, 0), "slot", base=False)


def warning(kit, parent, loc, size=0.03):
    """A small electrical warning triangle on a front face."""
    x, y, z = loc
    s = size
    tri = [(-s / 2, 0), (s / 2, 0), (0, s * 0.87)]
    mid = (0, s * 0.29)
    kit.prism(tri, 0.0005, (x, y, z), "plastic_black", parent, bevel=0, name="warning")
    kit.prism([(mid[0] + (a - mid[0]) * 0.8, mid[1] + (b - mid[1]) * 0.8) for a, b in tri], 0.0005, (x, y - 0.0004, z), "paint_gold", parent, bevel=0, name="warning")
    bolt = [(0.06, 0.62), (-0.1, 0.32), (0.0, 0.33), (-0.05, 0.08), (0.11, 0.4), (0.01, 0.39)]
    kit.prism([(a * s, b * s) for a, b in bolt], 0.0005, (x, y - 0.0008, z), "plastic_black", parent, bevel=0, name="bolt")


def bake(kit, g):
    """Finish everything under `g` into plain meshes that stamp() can repeat cheaply."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    things = [o for o in kit.descendants(g) if o.type != "EMPTY"]
    out = [
        (bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg), o.matrix_world.copy())
        for o in things
        if not o.hide_render
    ]
    for o in things + [g]:
        bpy.data.objects.remove(o)
    return out


def stamp(baked, parent, loc):
    for me, m in baked:
        o = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent
        o.matrix_basis = Matrix.Translation(loc) @ m
