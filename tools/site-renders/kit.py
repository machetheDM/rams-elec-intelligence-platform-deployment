"""Shared kit for the website's rendered pictures: one camera, one light, one set
of materials, so objects modelled separately still look like one photo shoot.

Conventions
- Metres, Z up. An object stands on z = 0 and its FRONT FACES -Y. The camera looks
  from the front right and above, so the front (-Y), the right side (+X) and the top
  are what is seen; the back and the left side never are.
- Light falls from the top left of the picture.
- Every object module defines build(kit, **options) and returns the Empty that all
  its parts are parented to, standing at the world origin.
- Colours are the site's own: gold #FFC529, charcoal #12131B/#222736/#2E3346, steel
  #A5AEBE, and the logo's red #E31B38 (roofs, and one warning light at most).
"""
import math

import bpy
from mathutils import Euler, Vector

GOLD, INK, NAVY, SLATE, STEEL, RED = "#FFC529", "#12131B", "#222736", "#2E3346", "#A5AEBE", "#E31B38"


def rgb(hex_colour):
    """sRGB hex to the linear RGBA Blender wants."""
    h = hex_colour.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


# ---------------------------------------------------------------- materials
_mats = {}

# name: colour, roughness, metallic, extra
_SPEC = {
    "paint_white": ("#EDEEF0", 0.32, 0.0, {"coat": 0.35, "bump": 0.015, "scale": 900}),
    "panel_white": ("#E8EAED", 0.42, 0.0, {"bump": 0.02, "scale": 60}),
    "plaster": ("#DDD9D2", 0.88, 0.0, {"bump": 0.12, "scale": 90}),
    "paint_gold": (GOLD, 0.34, 0.0, {"coat": 0.3, "bump": 0.015, "scale": 900}),
    "paint_slate": (SLATE, 0.45, 0.0, {"bump": 0.03, "scale": 700}),
    "paint_red": (RED, 0.5, 0.0, {"bump": 0.03, "scale": 200}),
    "roof_red": ("#A8202B", 0.82, 0.0, {"bump": 0.16, "scale": 45, "vary": 0.2}),
    "steel": ("#B9C0CB", 0.32, 1.0, {"bump": 0.02, "scale": 300}),
    "steel_dark": ("#5B6374", 0.4, 1.0, {"bump": 0.02, "scale": 300}),
    "galvanised": ("#A9B1BD", 0.48, 0.9, {"bump": 0.04, "scale": 25, "vary": 0.1}),
    "copper": ("#C67B4E", 0.28, 1.0, {}),
    "rubber": ("#17181C", 0.78, 0.0, {"bump": 0.05, "scale": 400}),
    "plastic_black": ("#1C1E25", 0.42, 0.0, {"bump": 0.02, "scale": 800}),
    "plastic_white": ("#ECEDEE", 0.38, 0.0, {}),
    "plastic_grey": ("#8D95A3", 0.45, 0.0, {}),
    "concrete": ("#9CA0A6", 0.92, 0.0, {"bump": 0.2, "scale": 35, "vary": 0.12}),
    "wood": ("#A9794B", 0.55, 0.0, {"bump": 0.06, "scale": 20, "vary": 0.18}),
    "cardboard": ("#B48A5C", 0.85, 0.0, {"bump": 0.05, "scale": 80, "vary": 0.06}),
    "paper": ("#F4F3EF", 0.85, 0.0, {}),
    "cable_gold": ("#FFBE1A", 0.4, 0.0, {"coat": 0.2}),
    "chrome": ("#E6E8EC", 0.08, 1.0, {}),
}


def mat(name):
    """A named material from the list above (or 'glass', 'glass_dark')."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if name in ("glass", "glass_dark"):
        b.inputs["Base Color"].default_value = rgb("#FFFFFF" if name == "glass" else "#39414F")
        b.inputs["Roughness"].default_value = 0.02
        b.inputs["IOR"].default_value = 1.45
        b.inputs["Transmission Weight"].default_value = 1.0 if name == "glass" else 0.6
        _mats[name] = m
        return m
    colour, rough, metal, extra = _SPEC[name]
    b.inputs["Base Color"].default_value = rgb(colour)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = extra.get("coat", 0.0)
    b.inputs["Coat Roughness"].default_value = 0.12
    if "bump" in extra or "vary" in extra:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = extra.get("scale", 50)
        noise.inputs["Detail"].default_value = 4
        nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
        if "bump" in extra:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = extra["bump"]
            bump.inputs["Distance"].default_value = 0.004
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        if "vary" in extra:
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Color"].default_value = rgb(colour)
            rng = nt.nodes.new("ShaderNodeMapRange")
            rng.inputs["To Min"].default_value = 1 - extra["vary"] * 1.6
            rng.inputs["To Max"].default_value = 1 + extra["vary"] * 1.6
            slow = nt.nodes.new("ShaderNodeTexNoise")
            slow.inputs["Scale"].default_value = 3.0
            nt.links.new(geo.outputs["Position"], slow.inputs["Vector"])
            nt.links.new(slow.outputs["Fac"], rng.inputs["Value"])
            nt.links.new(rng.outputs["Result"], hsv.inputs["Value"])
            nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    _mats[name] = m
    return m


def colour_mat(name, hex_colour, roughness=0.45, metallic=0.0, coat=0.0):
    """A one-off material. Prefer mat(); use this only for small details."""
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb(hex_colour)
        b.inputs["Roughness"].default_value = roughness
        b.inputs["Metallic"].default_value = metallic
        b.inputs["Coat Weight"].default_value = coat
        _mats[name] = m
    return _mats[name]


def glow(name, hex_colour, strength):
    """A light-giving surface: lamps, screens, indicator lights."""
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb(hex_colour)
        b.inputs["Emission Color"].default_value = rgb(hex_colour)
        b.inputs["Emission Strength"].default_value = strength
        _mats[name] = m
    return _mats[name]


def _as_mat(m):
    return mat(m) if isinstance(m, str) else m


# ---------------------------------------------------------------- shapes
def group(name="object", loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler = loc, Euler([math.radians(a) for a in rot])
    e.parent = parent
    return e


def add(mesh, name, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, segments=3, smooth=True, subsurf=0):
    """Put a mesh in the scene with a material, soft edges and smooth shading."""
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, Euler([math.radians(a) for a in rot]), parent
    if m is not None:
        o.data.materials.append(_as_mat(m))
    if subsurf:
        s = o.modifiers.new("subsurf", "SUBSURF")
        s.levels = s.render_levels = subsurf
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, segments, "ANGLE", math.radians(35)
        b.harden_normals = True
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
        if not subsurf:
            mesh.set_sharp_from_angle(angle=math.radians(40))
    return o


def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    return me


def box(size, loc=(0, 0, 0), m="paint_white", parent=None, bevel=0.006, rot=(0, 0, 0), name="box", base=True, segments=3):
    """A box. `loc` is the centre of its BOTTOM face (base=True) or its centre."""
    w, d, h = (s / 2 for s in size)
    z0, z1 = (0, size[2]) if base else (-h, h)
    v = [(x, y, z) for z in (z0, z1) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add(mesh(name, v, f), name, m, parent, loc, rot, min(bevel, 0.45 * min(size)), segments)


def cylinder(radius, height, loc=(0, 0, 0), m="steel", parent=None, axis="Z", bevel=0.003, sides=48, radius2=None, name="cylinder", rot=None):
    """A cylinder or cone, centred on `loc`, along X, Y or Z."""
    r2 = radius if radius2 is None else radius2
    v, f = [], []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        v += [(math.cos(a) * radius, math.sin(a) * radius, -height / 2), (math.cos(a) * r2, math.sin(a) * r2, height / 2)]
    for i in range(sides):
        j = (i + 1) % sides
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f += [tuple(2 * i for i in reversed(range(sides))), tuple(2 * i + 1 for i in range(sides))]
    r = rot if rot is not None else {"Z": (0, 0, 0), "X": (0, 90, 0), "Y": (90, 0, 0)}[axis]
    return add(mesh(name, v, f), name, m, parent, loc, r, bevel, 2)


def lathe(profile, loc=(0, 0, 0), m="steel", parent=None, axis="Z", sides=64, name="lathe"):
    """Spin a list of (radius, height) points round an axis: tyres, rims, shades."""
    v = [(math.cos(2 * math.pi * i / sides) * r, math.sin(2 * math.pi * i / sides) * r, h) for i in range(sides) for r, h in profile]
    n = len(profile)
    f = [(i * n + k, ((i + 1) % sides) * n + k, ((i + 1) % sides) * n + k + 1, i * n + k + 1) for i in range(sides) for k in range(n - 1)]
    r = {"Z": (0, 0, 0), "X": (0, 90, 0), "Y": (90, 0, 0)}[axis]
    return add(mesh(name, v, f), name, m, parent, loc, r)


def prism(outline, depth, loc=(0, 0, 0), m="paint_white", parent=None, plane="XZ", bevel=0.006, name="prism", rot=(0, 0, 0), segments=3):
    """Push a flat outline out by `depth`. plane 'XZ' runs back along +Y, 'YZ' along +X, 'XY' up."""
    lift = {"XZ": lambda a, b, t: (a, t, b), "YZ": lambda a, b, t: (t, a, b), "XY": lambda a, b, t: (a, b, t)}[plane]
    n = len(outline)
    v = [lift(a, b, 0) for a, b in outline] + [lift(a, b, depth) for a, b in outline]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = mesh(name, v, f)
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return add(me, name, m, parent, loc, rot, bevel, segments)


def tube(pts, radius=0.012, m="cable_gold", parent=None, bend=0.06, name="tube", closed=False):
    """A round pipe or cable through the points, with rounded corners."""
    P = [Vector(p) for p in pts]
    path = []
    for i, p in enumerate(P):
        if not closed and i in (0, len(P) - 1):
            path.append(p)
            continue
        a, c = P[i - 1], P[(i + 1) % len(P)]
        r = min(bend, (a - p).length * 0.45, (c - p).length * 0.45)
        s, e = p + (a - p).normalized() * r, p + (c - p).normalized() * r
        path += [s.lerp(p, t).lerp(p.lerp(e, t), t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 6, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(path) - 1)
    for q, p in zip(sp.points, path):
        q.co = (*p, 1)
    sp.use_cyclic_u = closed
    sp.use_smooth = True
    o = bpy.data.objects.new(name, cu)
    cu.materials.append(_as_mat(m))
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def text(body, size, loc, m="plastic_black", parent=None, rot=(90, 0, 0), depth=0.001, align="CENTER", bold=True):
    """Lettering. rot (90,0,0) reads on a front (-Y) face, (90,0,90) on a right (+X) face."""
    cu = bpy.data.curves.new("text", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, depth, align, "CENTER"
    o = bpy.data.objects.new("text", cu)
    cu.materials.append(_as_mat(m))
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, Euler([math.radians(a) for a in rot]), parent
    return o


def cut(target, cutter):
    """Take one shape out of another."""
    b = target.modifiers.new("cut", "BOOLEAN")
    b.object, b.operation, b.solver = cutter, "DIFFERENCE", "EXACT"
    target.modifiers.move(len(target.modifiers) - 1, 0)
    cutter.hide_render = cutter.hide_viewport = True
    return target


def descendants(root):
    out = [root]
    for c in root.children:
        out += descendants(c)
    return out


def part(root, name, explode=(0, 0, 0)):
    """A piece of an object that the page can move on its own.

    Call it in the order the pieces should be PAINTED, furthest from the camera
    first. `explode` is how far, in metres, the piece stands from its place when the
    object is apart. Everything the piece is made of is parented to what this returns.
    """
    g = group(name, parent=root)
    g["part"], g["explode"] = len([c for c in root.children if "part" in c]), explode
    return g


# ---------------------------------------------------------------- the shoot
VIEW = Euler((math.radians(62), 0, math.radians(40)))  # camera tilt and turn, for every picture


def studio(shadow=True, key=1.0, fill=1.0):
    """The light: a large soft key from the top left, a sky for reflections, a floor that only catches shadow."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    import os

    folder = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world")
    hdr = os.path.join(folder, "courtyard.exr")  # real daylight, not a photo studio
    if os.path.exists(hdr):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr)
        mp = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.inputs["Rotation"].default_value[2] = math.radians(150)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        # The courtyard's brick walls tint everything pink; keep their light, not their colour.
        grey = nt.nodes.new("ShaderNodeHueSaturation")
        grey.inputs["Saturation"].default_value = 0.3
        nt.links.new(env.outputs["Color"], grey.inputs["Color"])
        nt.links.new(grey.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.95 * fill
    sun = bpy.data.lights.new("key", "SUN")
    sun.energy, sun.angle, sun.color = 2.7 * key, math.radians(20), (1.0, 0.975, 0.945)
    k = bpy.data.objects.new("key", sun)
    sc.collection.objects.link(k)
    k.rotation_euler = Vector((0.75, 0.95, -1.45)).to_track_quat("-Z", "Y").to_euler()
    if shadow:
        floor()


def floor():
    """A floor that is not seen, only the shadows on it."""
    box((400, 400, 0.02), (0, 0, -0.0301), "concrete", bevel=0, name="floor").is_shadow_catcher = True


def frame(root, width, margin=1.04, shadow_room=0.0, aspect=None):
    """Aim the camera at everything under `root` and size the picture to fit it."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in descendants(root):
        if "reach" in o:  # ground: only as far as it can still be seen
            cx, cy, a, b = o["reach"]
            pts += [Vector((cx + math.cos(i / 4) * a, cy + math.sin(i / 4) * b, 0)) for i in range(26)]
        elif o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render:
            e = o.evaluated_get(dg)
            me = e.to_mesh()  # real corners: the stored box of a text or curve is wrong here
            step = max(1, len(me.vertices) // 400)
            pts += [e.matrix_world @ v.co for v in list(me.vertices)[::step]]
            e.to_mesh_clear()
    if shadow_room:
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        pts += [Vector((hi[0] + shadow_room, y, 0)) for y in (lo[1], hi[1])] + [Vector((lo[0], hi[1], 0))]
    cam = bpy.data.cameras.new("camera")
    c = bpy.data.objects.new("camera", cam)
    sc.collection.objects.link(c)
    sc.camera = c
    c.rotation_euler = VIEW
    R = VIEW.to_matrix()
    inv = R.transposed()
    q = [inv @ p for p in pts]
    size = max(max(p[i] for p in q) - min(p[i] for p in q) for i in (0, 1))
    dist = size * 5.5  # a long lens: real depth, little distortion
    mid = Vector([(max(p[i] for p in q) + min(p[i] for p in q)) / 2 for i in range(3)])
    for _ in range(8):  # settle the centre and the size under perspective
        P = [((p.x - mid.x) / (mid.z + dist - p.z), (p.y - mid.y) / (mid.z + dist - p.z)) for p in q]
        x0, x1 = min(a for a, _ in P), max(a for a, _ in P)
        y0, y1 = min(b for _, b in P), max(b for _, b in P)
        mid.x += (x0 + x1) / 2 * dist
        mid.y += (y0 + y1) / 2 * dist
    wspan, hspan = (x1 - x0) * margin, (y1 - y0) * margin
    if aspect:
        wspan, hspan = max(wspan, hspan * aspect), max(hspan, wspan / aspect)
    sc.render.resolution_x, sc.render.resolution_y = width, max(2, round(width * hspan / wspan))
    cam.sensor_fit, cam.sensor_width = "HORIZONTAL", 36
    cam.lens = 36 / wspan
    cam.clip_end = 5000
    c.location = R @ Vector((mid.x, mid.y, mid.z + dist))
    return c


def project(offset, at=(0, 0, 0)):
    """Where a move of `offset` metres lands on the picture, as fractions of its width."""
    from bpy_extras.object_utils import world_to_camera_view as see

    sc = bpy.context.scene
    a, b = see(sc, sc.camera, Vector(at)), see(sc, sc.camera, Vector(at) + Vector(offset))
    tall = sc.render.resolution_y / sc.render.resolution_x
    return round(b.x - a.x, 4), round(-(b.y - a.y) * tall, 4)


def shoot(path, samples=96, threads=0):
    """Render to a PNG with a see-through background."""
    sc = bpy.context.scene
    r, cy = sc.render, sc.cycles
    r.engine = "CYCLES"
    cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = "CPU", samples, True, 0.03
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 7, 3, 3, 6
    cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 6, False, False
    if threads:
        r.threads_mode, r.threads = "FIXED", threads
    r.film_transparent = True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    # Tried beside a film-style transform on 27 December 2026: that one looked softer but
    # turned the company's gold to beige. This keeps it.
    sc.view_settings.view_transform, sc.view_settings.exposure = "Khronos PBR Neutral", 0.05
    r.filepath = path
    bpy.ops.render.render(write_still=True)
