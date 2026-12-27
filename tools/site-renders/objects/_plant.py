"""Refrigeration and electrical pieces shared by display_fridge, chiller, control_panel
and chest_freezer: panes, finned coils, fans, compressors, stock, repeated small parts.
"""
import math

import bpy
from mathutils import Euler


def pane(kit, name="pane", tint="#F6FAFA", clear=0.97):
    """Sheet glass. Real refraction (kit's 'glass') blocks lamps and renders solid on a
    see-through background, which would hide everything behind a door in the layers."""
    if name in kit._mats:
        return kit._mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    see, shine = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeBsdfGlossy")
    fres = nt.nodes.new("ShaderNodeFresnel")
    r, g, b, _ = kit.rgb(tint)
    see.inputs["Color"].default_value = (r * clear, g * clear, b * clear, 1)
    shine.inputs["Roughness"].default_value = 0.03
    # The Fresnel node inverts the index on back faces, which would trap light inside the sheet.
    geo, ior = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMapRange")
    ior.inputs["To Min"].default_value, ior.inputs["To Max"].default_value = 1.5, 1 / 1.5
    nt.links.new(geo.outputs["Backfacing"], ior.inputs["Value"])
    nt.links.new(ior.outputs["Result"], fres.inputs["IOR"])
    # Reflections are held back: in a part exported alone they turn into a grey haze.
    less = nt.nodes.new("ShaderNodeMath")
    less.operation, less.inputs[1].default_value = "MULTIPLY", 0.55
    nt.links.new(fres.outputs["Fac"], less.inputs[0])
    nt.links.new(less.outputs[0], mix.inputs[0])
    nt.links.new(see.outputs[0], mix.inputs[1])
    nt.links.new(shine.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    kit._mats[name] = m
    return m


def lightbox(kit, name, colour="#F3F6FC", middle=0.95, edge=0.5):
    """A sign face lit from behind by a tube: brighter along the middle than at the edges."""
    m = kit.glow(name, colour, middle)
    nt = m.node_tree
    nt.nodes["Principled BSDF"].inputs["Base Color"].default_value = kit.rgb("#9AA0A8")
    at, xyz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    away, level = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMapRange")
    away.operation = "PINGPONG"  # 0 at the bottom and top edges, 0.5 along the middle
    away.inputs[1].default_value = 0.5
    level.interpolation_type = "SMOOTHSTEP"
    level.inputs["From Max"].default_value = 0.5
    level.inputs["To Min"].default_value, level.inputs["To Max"].default_value = edge, middle
    nt.links.new(at.outputs["Generated"], xyz.inputs[0])
    nt.links.new(xyz.outputs["Z"], away.inputs[0])
    nt.links.new(away.outputs[0], level.inputs["Value"])
    nt.links.new(level.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    return m


def inside_light(kit, parent, loc, size, power):
    """An unseen soft lamp facing the back. A part photographed on its own has lost the
    lamps of the part next to it, so anything that sits in a lit cabinet carries one."""
    lamp = bpy.data.lights.new("inside", "AREA")
    lamp.shape, lamp.size, lamp.size_y = "RECTANGLE", *size
    lamp.energy, lamp.color = power, (0.94, 0.97, 1.0)
    o = bpy.data.objects.new("inside", lamp)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, Euler((math.radians(90), 0, 0)), parent
    o.visible_camera = o.visible_glossy = False
    return o


def clone(o, loc, parent=None, rot=None):
    """Another copy of a shape, sharing its mesh."""
    c = o.copy()
    bpy.context.scene.collection.objects.link(c)
    c.location = loc
    if parent is not None:
        c.parent = parent
    if rot is not None:
        c.rotation_euler = Euler([math.radians(a) for a in rot])
    return c


def boxes(kit, items, m, parent, name="boxes", loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    """Many boxes as one mesh. Each item is (centre x, centre y, bottom z, w, d, h)."""
    v, f = [], []
    for x, y, z, w, d, h in items:
        n = len(v)
        v += [(x + a * w / 2, y + b * d / 2, z + c * h) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f += [tuple(n + i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return kit.add(kit.mesh(name, v, f), name, m, parent, loc, rot, bevel, 2)


def ring(kit, R, r, z, m, parent, sides=64):
    """A round wire hoop lying flat at height z."""
    p = [(R + r * math.cos(a * math.pi / 4), z + r * math.sin(a * math.pi / 4)) for a in range(9)]
    return kit.lathe(p, m=m, parent=parent, sides=sides, name="ring")


def screws(kit, spots, parent, axis="Y", r=0.005, m="steel"):
    """Domed screw heads. The axis points at the viewer: Y is a front face, X the right side, Z a top."""
    first = None
    for s in spots:
        if first is None:
            first = kit.lathe([(r, 0), (r, r * 0.35), (r * 0.7, r * 0.6), (0, r * 0.65)], s, m, parent, axis, 14, "screw")
        else:
            clone(first, s)


def fan(kit, parent, loc, radius, rot=(0, 0, 0), blades=5, rings=9, wire=0.0016, dome=0.02, m="plastic_black", guard="steel_dark", ribs=6, depth=0.05):
    """An axial fan seen down its own Z axis: twisted blades, hub, wire guard."""
    g = kit.group("fan", loc, rot, parent)
    hub = radius * 0.27
    kit.lathe([(hub, -depth * 0.8), (hub, -depth * 0.15), (hub * 0.86, 0), (0, depth * 0.06)], m=m, parent=g, sides=40, name="hub")
    v, f, nr, nc = [], [], 7, 6
    for b in range(blades):
        n0 = len(v)
        for i in range(nr):
            t = i / (nr - 1)
            r = hub * 0.96 + (radius * 0.95 - hub * 0.96) * t
            chord = math.radians(360 / blades) * (0.62 + 0.12 * math.sin(math.pi * t))
            pitch = depth * (0.95 - 0.4 * t)
            sweep = 0.32 * t * t
            for j in range(nc):
                s = j / (nc - 1)
                a = 2 * math.pi * b / blades + sweep + chord * (s - 0.5)
                v.append((r * math.cos(a), r * math.sin(a), -depth * 0.55 + pitch * (s - 0.5) + depth * 0.16 * math.sin(math.pi * s)))
        f += [(n0 + i * nc + j, n0 + (i + 1) * nc + j, n0 + (i + 1) * nc + j + 1, n0 + i * nc + j + 1) for i in range(nr - 1) for j in range(nc - 1)]
    o = kit.add(kit.mesh("blades", v, f), "blades", m, g)
    s = o.modifiers.new("thick", "SOLIDIFY")
    s.thickness = max(0.0015, radius * 0.012)
    if guard:
        lift = lambda r: 0.012 + dome * (1 - (r / radius) ** 2)  # noqa: E731
        for i in range(rings):
            r = radius * (0.2 + 0.82 * i / (rings - 1))
            ring(kit, r, wire, lift(min(r, radius)), guard, g)
        for i in range(ribs):
            a = 2 * math.pi * (i + 0.5) / ribs
            pts = [(r * math.cos(a), r * math.sin(a), lift(r) - 2 * wire) for r in (radius * k for k in (0.2, 0.45, 0.7, 0.88, 1.0))]
            kit.tube(pts, wire * 1.35, guard, g, bend=0.01, name="rib")
        kit.cylinder(radius * 0.2, 0.004, (0, 0, lift(0)), guard, g, sides=32)
    return g


def coil(kit, parent, w, t, h, loc=(0, 0, 0), rot=(0, 0, 0), pitch=0.007, rows=None, bends=0, fin="galvanised"):
    """A finned coil: thin upright plates on copper tubes, sheet-metal ends, return bends
    on the right end. Stands on its loc, `w` along X, `t` deep, `h` high."""
    g = kit.group("coil", loc, rot, parent)
    n = int((w - 0.03) / pitch)
    boxes(kit, [(-w / 2 + 0.015 + (i + 0.5) * pitch, 0, 0.012, pitch * 0.2, t, h - 0.024) for i in range(n)], fin, g, "fins")
    rows = rows or max(2, int(h / 0.05))
    dz = h / rows
    for i in range(rows):
        for y in (-t * 0.25, t * 0.25):
            kit.cylinder(0.0055, w + 0.012, (0, y, (i + 0.5) * dz), "copper", g, "X", 0, 10)
    kit.box((w - 0.03, t * 0.2, h - 0.03), (0, 0, 0.015), "plastic_black", g, bevel=0, name="core")
    for s in (-1, 1):
        kit.box((0.003, t + 0.014, h), (s * (w / 2 - 0.004), 0, 0), "galvanised", g, bevel=0.001)
    for z in (0, h - 0.003):
        kit.box((w, t + 0.014, 0.003), (0, 0, z), "galvanised", g, bevel=0.001)
    if bends:
        x = w / 2
        for i in range(rows):
            z, y = (i + 0.5) * dz, t * 0.25
            kit.tube([(x, -y, z), (x + bends, -y, z), (x + bends, y, z), (x, y, z)], 0.0055, "copper", g, bend=t * 0.25)
            if i + 1 < rows and i % 2 == 0:
                kit.tube([(x, -y, z), (x + bends * 0.6, -y, z), (x + bends * 0.6, -y, z + dz), (x, -y, z + dz)], 0.0055, "copper", g, bend=dz * 0.45)
    return g


def compressor(kit, parent, loc, r, h, m="plastic_black", box="plastic_grey"):
    """A welded hermetic compressor on its feet, terminal box at the front."""
    g = kit.group("compressor", loc, parent=parent)
    b = h * 0.09
    kit.lathe(
        [(0, b), (r * 0.7, b), (r * 0.93, b + h * 0.05), (r, b + h * 0.13), (r, b + h * 0.6), (r * 1.045, b + h * 0.605), (r * 1.045, b + h * 0.635), (r * 0.985, b + h * 0.64), (r * 0.97, b + h * 0.74), (r * 0.82, b + h * 0.85), (r * 0.5, b + h * 0.905), (0, b + h * 0.92)],
        m=m, parent=g, sides=56, name="pot",
    )
    kit.box((r * 2.35, r * 1.5, h * 0.025), (0, 0, b * 0.75), m, g, bevel=0.004)
    for x in (-1, 1):
        for y in (-1, 1):
            p = (x * r * 1.02, y * r * 0.6)
            kit.cylinder(r * 0.13, b * 0.8, (*p, b * 0.4), "rubber", g, sides=20)
            kit.cylinder(r * 0.06, b * 0.5, (*p, b * 1.2), "steel", g, sides=6, bevel=0)
    kit.box((r * 0.75, r * 0.3, h * 0.24), (r * 0.12, -r * 1.05, b + h * 0.22), box, g, bevel=0.006)
    screws(kit, [(r * 0.12, -r * 1.2, b + h * 0.43), (r * 0.12, -r * 1.2, b + h * 0.25)], g, r=0.004)
    return g


def warning(kit, parent, loc, size, rot=(90, 0, 0)):
    """A plain warning triangle with a lightning bolt, on a flat face."""
    g = kit.group("warning", loc, rot, parent)
    s = size / 2
    kit.prism([(-s, -s * 0.85), (s, -s * 0.85), (0, s * 0.9)], 0.0008, (0, 0, 0), "plastic_black", g, "XY", bevel=0)
    k = 0.8
    kit.prism([(-s * k, -s * 0.85 * k), (s * k, -s * 0.85 * k), (0, s * 0.86 * k)], 0.0004, (0, -s * 0.03, 0.0008), "paint_gold", g, "XY", bevel=0)
    bolt = [(0.08, 0.38), (-0.2, -0.12), (-0.02, -0.08), (-0.1, -0.6), (0.2, 0.0), (0.02, -0.04)]
    kit.prism([(a * s, b * s) for a, b in bolt], 0.0003, (0, 0, 0.0012), "plastic_black", g, "XY", bevel=0)


def plate(kit, parent, loc, w, h, rot=(90, 0, 0), lines=5):
    """A rating plate: bare metal with rows of print too small to read."""
    g = kit.group("plate", loc, rot, parent)
    kit.box((w, h, 0.0012), (0, 0, 0), "steel", g, bevel=0.0004)
    kit.box((w * 0.9, h * 0.16, 0.0003), (0, h * 0.34, 0.0012), "paint_slate", g, bevel=0)
    rows = [(-w * 0.06 * (i % 3), h * (0.16 - 0.13 * i), 0.0012, w * (0.86 - 0.12 * (i % 3)), h * 0.03, 0.0002) for i in range(lines)]
    boxes(kit, rows, "plastic_black", g)


# ---------------------------------------------------------------- shop stock
def stock(kit, parent):
    """Plain groceries. Returns name -> (pieces, width, depth, height); lay them out with fill()."""
    far = (0, 0, -50)  # the patterns themselves sit out of sight; only clones are kept
    c = {
        "milk": kit.colour_mat("st_milk", "#F3F2EC", 0.4),
        "amber": kit.colour_mat("st_amber", "#D9932B", 0.12, coat=0.6),
        "pale": kit.colour_mat("st_pale", "#A9C4D3", 0.1, coat=0.7),
        "blue": kit.colour_mat("st_blue", "#4C6E8C", 0.35, coat=0.3),
        "green": kit.colour_mat("st_green", "#5F7F6B", 0.3, coat=0.4),
        "dark": kit.colour_mat("st_dark", "#2F3547", 0.3, coat=0.4),
        "cream": kit.colour_mat("st_cream", "#E6DCC4", 0.5),
        "lid": kit.colour_mat("st_lid", "#F8F8F6", 0.4),
    }
    tin = kit.mat("steel")

    def bottle(body, cap, r=0.033, h=0.235, band=None):
        out = [
            kit.lathe([(0, 0), (r * 0.85, 0), (r, 0.007), (r, h * 0.6), (r * 0.97, h * 0.65), (r * 0.84, h * 0.71), (r * 0.6, h * 0.77), (r * 0.44, h * 0.82), (r * 0.4, h * 0.86), (r * 0.4, h * 0.94)], far, body, parent, sides=28, name="bottle"),
            kit.lathe([(r * 0.44, h * 0.9), (r * 0.52, h * 0.9), (r * 0.52, h * 0.99), (r * 0.46, h), (0, h)], far, cap, parent, sides=20, name="cap"),
        ]
        if band:
            out.append(kit.lathe([(r * 1.012, h * 0.2), (r * 1.012, h * 0.5)], far, band, parent, sides=28, name="band"))
        return out, 2 * r, 2 * r, h

    def can(body, r=0.033, h=0.122):
        return [
            kit.lathe([(r * 0.8, 0), (r * 0.98, 0.006), (r, 0.012), (r, h - 0.014), (r * 0.84, h - 0.003)], far, body, parent, sides=28, name="can"),
            kit.lathe([(r * 0.84, h - 0.003), (r * 0.86, h), (r * 0.8, h), (r * 0.78, h - 0.005), (0, h - 0.005)], far, tin, parent, sides=28, name="rim"),
        ], 2 * r, 2 * r, h

    def tub(body, lid, r=0.05, h=0.1):
        return [
            kit.lathe([(0, 0), (r * 0.82, 0), (r * 0.84, 0.003), (r * 0.97, h * 0.88)], far, body, parent, sides=32, name="tub"),
            kit.lathe([(r * 1.02, h * 0.86), (r * 1.02, h * 0.96), (r * 0.97, h), (r * 0.9, h), (r * 0.88, h * 0.975), (0, h * 0.975)], far, lid, parent, sides=32, name="lid"),
        ], 2.06 * r, 2.06 * r, h

    def carton(body, top, w=0.068, h=0.2):
        s = w / 2
        return [
            kit.box((w, w, h * 0.78), far, body, parent, bevel=0.002),
            kit.prism([(-s, h * 0.78), (s, h * 0.78), (0.002, h * 0.95), (0.002, h), (-0.002, h), (-0.002, h * 0.95)], w, (0, -s, -50), top, parent, "YZ", bevel=0.001),
        ], w, w, h

    items = {
        "water": bottle(c["pale"], c["lid"]), "juice": bottle(c["amber"], c["lid"], band=c["lid"]),
        "milk": bottle(c["milk"], c["blue"], r=0.038, h=0.225), "cola": bottle(c["dark"], c["dark"], band=c["cream"]),
        "herb": bottle(c["green"], c["lid"], r=0.03, h=0.22), "can_steel": can(tin), "can_blue": can(c["blue"]),
        "can_green": can(c["green"]), "can_gold": can(c["amber"]), "tub_white": tub(c["lid"], c["blue"]),
        "tub_cream": tub(c["cream"], c["lid"], 0.055, 0.085), "carton": carton(c["lid"], c["blue"]), "carton_cream": carton(c["cream"], c["green"], h=0.19),
    }
    for pieces, *_ in items.values():
        for o in pieces:
            o.hide_render = True
    return items


def put(item, loc, parent, turn=0.0):
    for o in item[0]:
        c = clone(o, loc, parent, (0, 0, turn))
        c.location.y += o.location.y if o.name.startswith("prism") else 0
        c.hide_render = False


def fill(item, parent, x0, y0, z, across, deep, rng, gap=0.004, layers=1, short=0):
    """Rows of one product from the front edge back. `short` leaves some front places empty."""
    _, w, d, h = item
    for i in range(across):
        start = rng.choice([0, 0, 1]) if short else 0
        for j in range(start, deep):
            for k in range(layers):
                x, y = x0 + (i + 0.5) * (w + gap), y0 + (j + 0.5) * (d + gap)
                put(item, (x + rng.uniform(-1, 1) * 0.0015, y + rng.uniform(-1, 1) * 0.003, z + k * h), parent)
    return x0 + across * (w + gap)
