"""The house in the company's logo, with its front wall off.

The roofline is the logo's own (frontend/public/brand/re-logo.svg): a small roof on the
left, a larger one with a chimney on the right. The cold room stands under the small roof
and the shop under the large one, as the R and the E do in the logo.

Uses the other objects in this folder, so finish those first.

    power=0   the lamp off and the house in evening light, before the power comes on
    front=1   only the front wall, carrying the logo (drawn over the page's first moment)
    bare=1    the building alone, quick to preview
"""
import importlib
import math

import bpy
from mathutils import Vector

W, D = 9.4, 3.7
EAVE = 2.95
# Outer roofline, left to right, as (x, z). Traced from the logo.
ROOF = [(-0.45, 2.75), (2.05, 4.75), (3.75, 3.35), (6.1, 5.75), (9.95, 2.6)]
WALL = 0.16


def ridge_height(x, drop=0.0):
    for (x0, z0), (x1, z1) in zip(ROOF, ROOF[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0) - drop
    return EAVE


def tile_mesh(kit):
    """One curved clay tile, 0.31 wide and 0.42 long, thick enough to cast a shadow line."""
    n, w, length, rise, thick = 8, 0.31, 0.42, 0.055, 0.016
    top, bottom = [], []
    for j, y in enumerate((0, length)):
        for i in range(n + 1):
            u = i / n
            z = rise * math.sin(math.pi * u) ** 0.8 + (0.02 if j == 0 else 0)
            top.append((u * w, y, z + thick))
            bottom.append((u * w, y, z))
    v, k, f = top + bottom, n + 1, []
    o = 2 * k
    for i in range(n):
        f += [(i, i + 1, k + i + 1, k + i), (o + i + 1, o + i, o + k + i, o + k + i + 1), (i + 1, i, o + i, o + i + 1)]
    f += [(0, k, o + k, o), (k - 1, o + k - 1, o + 2 * k - 1, 2 * k - 1)]
    me = kit.mesh("tile", v, f)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(kit.mat("roof_red"))
    return me


def slope(kit, tile, a, b, parent):
    """Cover one slope with tiles. Rows run from the gutter up to the ridge."""
    from mathutils import Matrix

    z0, z1 = a[1], b[1]
    low, high = (a, b) if z0 < z1 else (b, a)
    up = Vector((high[0] - low[0], 0, high[1] - low[1]))
    run = up.length
    up.normalize()
    along = Vector((0, 1, 0)) if low[0] > high[0] else Vector((0, -1, 0))
    out = along.cross(up)
    y0 = -0.22 if along.y > 0 else D + 0.12
    basis = Matrix((along, up, out)).transposed().to_4x4()
    cols, rows = math.ceil((D + 0.34) / 0.3), math.ceil(run / 0.33)
    for r in range(rows):
        for c in range(cols):
            o = bpy.data.objects.new("tile", tile)
            bpy.context.scene.collection.objects.link(o)
            wob = ((r * 37 + c * 53) % 11 - 5) / 5
            here = Vector((low[0], y0, low[1])) + along * (c * 0.3) + up * (r * 0.33) + out * (0.012 * r % 0.004 + 0.02)
            o.matrix_local = Matrix.Translation(here) @ basis @ Matrix.Rotation(math.radians(-3.2 + 0.4 * wob), 4, "X")
            o.parent = parent
    # half-round ridge caps
    for c in range(math.ceil((D + 0.34) / 0.36)):
        kit.cylinder(0.105, 0.38, (high[0], -0.05 + c * 0.36, high[1] + 0.01), "roof_red", parent, axis="Y", sides=20, bevel=0.004)


def outline(drop):
    """The front of the house as a flat shape, up to the underside of the roof."""
    top = [(x, ridge_height(x, drop)) for x in (0, 2.05, 3.75, 6.1, W)]
    return [(0, 0)] + top + [(W, 0)]


def logo_sign(kit, parent, width, x, z, y):
    """The company's real logo, from its own file, as thin raised shapes."""
    import os

    here = os.path.dirname(os.path.abspath(__file__))
    svg = os.path.join(here, "..", "..", "..", "frontend", "public", "brand", "re-logo.svg")
    before = set(bpy.data.objects)
    bpy.ops.preferences.addon_enable(module="io_curve_svg")
    bpy.ops.import_curve.svg(filepath=os.path.normpath(svg))
    new = [o for o in bpy.data.objects if o not in before]
    pts = [o.matrix_world @ p.co for o in new for s in o.data.splines for p in s.bezier_points]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0 = min(p.y for p in pts)
    k = width / (x1 - x0)
    holder = kit.group("logo", (x - x0 * k, y, z - y0 * k), (90, 0, 0), parent)
    holder.scale = (k, k, k)
    for i, o in enumerate(new):
        o.parent = holder
        o.data.extrude = 0.018 / k
        o.location.z += i * 0.01 / k  # the white R stands proud of the red behind it
        o.data.materials.clear()
        o.data.materials.append(kit.mat("paint_red" if i == 0 else "paint_white"))


def place(kit, module, loc, parent, turn=0, scale=1, without=(), **options):
    """Stand another object in the scene, leaving out the parts that make no sense here."""
    obj = importlib.import_module(f"objects.{module}").build(kit, **options)
    obj.location, obj.parent = loc, parent
    obj.rotation_euler[2] = math.radians(turn)
    obj.scale = (scale,) * 3
    for child in obj.children:
        if child.name.split(".")[0] in without:
            for o in kit.descendants(child):
                o.hide_render = True
    if without:  # what is left may have been standing on something that is gone
        bpy.context.view_layer.update()
        low = [(o.matrix_world @ Vector(c)).z for o in kit.descendants(obj) if o.type == "MESH" and not o.hide_render for c in o.bound_box]
        if module == "aircon":
            obj.location.z -= min(low)
    return obj


def build(kit, power="1", front="0", bare="0"):
    root = kit.group("house")
    # ground slab and floor
    kit.box((W + 1.1, D + 1.2, 0.16), (W / 2, D / 2 - 0.15, -0.16), "concrete", root, bevel=0.02)
    kit.box((W - 3.75, D, 0.012), (3.75 + (W - 3.75) / 2, D / 2, 0), "wood", root, bevel=0)
    for i in range(1, 19):  # board joints
        kit.box((W - 3.78, 0.005, 0.002), (3.75 + (W - 3.75) / 2, i * D / 19, 0.0121), "paint_slate", root, bevel=0)

    # walls: back, left side, partition, right side with a window
    kit.prism(outline(0.2), WALL, (0, D, 0), "plaster", root, bevel=0.004)
    kit.box((WALL, D, EAVE - 0.2), (WALL / 2, D / 2, 0), "plaster", root)
    kit.prism([(0, 0), (D, 0), (D, 3.1), (0, 3.1)], WALL, (3.75 - WALL / 2, 0, 0), "plaster", root, plane="YZ", bevel=0.004)
    right = kit.box((WALL, D, EAVE - 0.35), (W - WALL / 2, D / 2, 0), "plaster", root)
    kit.cut(right, kit.box((0.6, 1.25, 1.05), (W - WALL / 2, 1.75, 1.05), "plaster", root, bevel=0))
    win = kit.group("window", (W - 0.03, 1.75, 1.05), parent=root)
    for y in (-0.6, 0, 0.6):
        kit.box((0.07, 0.055, 1.05), (0, y, 0), "paint_white", win)
    for z in (0, 0.995):
        kit.box((0.07, 1.25, 0.055), (0, 0, z), "paint_white", win)
    kit.box((0.012, 1.2, 1.0), (0, 0, 0.025), "glass", win, bevel=0)
    kit.box((0.16, 1.42, 0.05), (0.06, 0, -0.05), "concrete", win, bevel=0.01)

    # roof: boards, tiles, fascia, gutter, chimney
    tile = tile_mesh(kit)
    for a, b in zip(ROOF, ROOF[1:]):
        t = 0.09
        kit.prism([a, b, (b[0], b[1] - t), (a[0], a[1] - t)], D + 0.3, (0, -0.2, 0), "wood", root, bevel=0.003)
        kit.prism([(a[0], a[1] + 0.05), (b[0], b[1] + 0.05), (b[0], b[1] - 0.17), (a[0], a[1] - 0.17)], 0.035, (0, -0.245, 0), "paint_red", root, bevel=0.004)
        slope(kit, tile, a, b, root)
    gx, gz = ROOF[-1]
    gutter = [(math.cos(math.pi + math.pi * i / 10) * 0.075, math.sin(math.pi + math.pi * i / 10) * 0.075) for i in range(11)]
    gutter += [(x * 0.88, z * 0.88) for x, z in reversed(gutter)]
    kit.prism(gutter, D + 0.34, (gx + 0.05, -0.22, gz - 0.01), "paint_white", root, bevel=0.001)
    kit.tube([(gx + 0.05, D - 0.1, gz - 0.07), (gx + 0.05, D - 0.1, gz - 0.25), (W + 0.06, D - 0.1, gz - 0.5), (W + 0.06, D - 0.1, 0.05)], 0.04, "paint_white", root)
    cx, cy = 8.15, 1.9
    chimney = kit.box((0.75, 0.75, 1.95), (cx, cy, 3.6), "paint_red", root, bevel=0.008)
    chimney.data.materials[0] = brick(kit)
    kit.box((0.9, 0.9, 0.09), (cx, cy, 5.55), "concrete", root, bevel=0.012)
    kit.cylinder(0.14, 0.36, (cx, cy, 5.8), "roof_red", root, radius2=0.11)

    # the lamp over the counter, and the counter
    lamp = kit.group("lamp", (6.35, 1.35, 2.35), parent=root)
    kit.tube([(0, 0, 0.18), (0, 0, 2.9)], 0.009, "plastic_black", lamp)
    kit.lathe([(0.03, 0.2), (0.05, 0.19), (0.075, 0.14), (0.24, 0.0), (0.235, 0.0), (0.07, 0.13), (0.03, 0.17)], (0, 0, 0), "paint_slate", lamp)
    bulb = kit.glow("bulb", "#FFD9A0", 60) if power == "1" else kit.mat("glass_dark")
    kit.lathe([(0, -0.03), (0.035, -0.02), (0.05, 0.02), (0.04, 0.06), (0.02, 0.1)], (0, 0, 0), bulb, lamp)
    if power == "1":
        for name, loc, watts, size in (("shop", (6.35, 1.3, 2.3), 260, 0.25), ("cold", (1.8, 1.2, 2.3), 120, 0.5)):
            light = bpy.data.lights.new(name, "POINT")
            light.energy, light.shadow_soft_size = watts, size
            light.color = (1, 0.8, 0.52) if name == "shop" else (0.86, 0.94, 1)
            o = bpy.data.objects.new(name, light)
            bpy.context.scene.collection.objects.link(o)
            o.location, o.parent = loc, root
    c = kit.group("counter", (6.7, 1.1, 0), parent=root)
    kit.box((2.1, 0.6, 0.86), (0, 0, 0.06), "paint_slate", c, bevel=0.008)
    kit.box((2.0, 0.5, 0.06), (0, 0.02, 0), "plastic_black", c)
    kit.box((2.3, 0.74, 0.05), (0, 0, 0.92), "wood", c, bevel=0.012)
    for x in (-0.68, 0, 0.68):
        kit.box((0.62, 0.012, 0.72), (x, -0.304, 0.12), "paint_slate", c, bevel=0.006)
    till = kit.group("till", (-0.55, 0.02, 0.97), (0, 0, -8), c)
    kit.box((0.36, 0.38, 0.09), (0, 0, 0), "plastic_black", till, bevel=0.008)
    kit.box((0.34, 0.03, 0.24), (0, 0.02, 0.12), "plastic_black", till, rot=(-14, 0, 0), bevel=0.01)

    if bare != "1":
        place(kit, "cold_room", (1.9, 1.75, 0.02), root, scale=0.98, without=("condensing_unit", "pipework", "controls"))
        place(kit, "board", (3.86, 1.35, 0.55), root, turn=90, scale=1.25, without=("wall", "supply_cable"))
        place(kit, "display_fridge", (5.15, 3.2, 0.012), root)
        place(kit, "generator", (11.2, 0.3, 0), root)
        place(kit, "aircon", (10.4, 2.9, 0), root, scale=1.25, without=("wall", "indoor_body", "indoor_front", "trunking"))
        place(kit, "bakkie", (2.4, -2.75, 0), root)
    if front == "1":  # the same scene and camera, with only this wall photographed (stage.py)
        wall = kit.group("front_wall_logo", parent=root)
        kit.prism(outline(0.2), WALL, (0, -0.02, 0), "plaster", wall, bevel=0.004)
        logo_sign(kit, wall, 4.0, 4.35, 0.75, -0.03)
        root["only"] = "front_wall_logo"
    return root


def brick(kit):
    """Red face brick, in the colour of the roof."""
    m = bpy.data.materials.new("brick")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexBrick")
    tex.inputs["Color1"].default_value, tex.inputs["Color2"].default_value = kit.rgb("#A8242F"), kit.rgb("#8C1C27")
    tex.inputs["Mortar"].default_value = kit.rgb("#C9C2B8")
    tex.inputs["Scale"].default_value, tex.inputs["Mortar Size"].default_value = 4.4, 0.014
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    split, join, sum_ = (nt.nodes.new(n) for n in ("ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeMath"))
    nt.links.new(geo.outputs["Position"], split.inputs[0])
    nt.links.new(split.outputs["X"], sum_.inputs[0])
    nt.links.new(split.outputs["Y"], sum_.inputs[1])
    nt.links.new(sum_.outputs[0], join.inputs[0])
    nt.links.new(split.outputs["Z"], join.inputs[1])
    nt.links.new(join.outputs[0], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    return m
