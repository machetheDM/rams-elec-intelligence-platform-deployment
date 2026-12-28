"""A generic smartphone standing up, with a call coming in and one gold button to answer it."""
import math

from objects._shapes import rounded

W, H, D = 0.074, 0.156, 0.0082


def _handset(kit, parent, loc, size, m, turn):
    """The usual telephone receiver sign: a thick arc with two square ends."""
    r, t = size * 0.62, size * 0.17
    arc = [math.radians(a) for a in range(208, 333, 6)]
    outer = [(math.cos(a) * (r + t / 2), math.sin(a) * (r + t / 2)) for a in arc]
    inner = [(math.cos(a) * (r - t / 2), math.sin(a) * (r - t / 2)) for a in reversed(arc)]
    g = kit.group("handset", loc, (0, turn, 0), parent)
    lift = r * 0.72
    kit.prism([(x, z + lift) for x, z in outer + inner], 0.0002, (0, 0, 0), m, g, bevel=0, name="handset")
    for s in (-1, 1):
        x, z = math.cos(math.radians(270 + s * 55)) * r, math.sin(math.radians(270 + s * 55)) * r + lift
        end = kit.group("end", (x, 0, z), (0, -s * 50, 0), g)
        kit.prism(rounded(size * 0.36, size * 0.29, size * 0.07, 0, size * 0.03), 0.0002, (0, 0, 0), m, end, bevel=0, name="handset")


def _matt(m, reflect):
    """Keep the bright sky and ground out of the glass, which would turn a dark screen grey."""
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = reflect
    return m


def _wallpaper(kit):
    """A lit screen, lighter towards the top. All its colour is its own light."""
    m = _matt(kit.glow("screen", "#020203", 1.0), 0.04)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    where, split, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = kit.rgb("#0E111B"), kit.rgb("#323D5E")
    nt.links.new(where.outputs["Generated"], split.inputs[0])
    nt.links.new(split.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Emission Color"])
    return m


def build(kit):
    root = kit.group("phone")
    turn = (-7, 0, 14)

    def part(name, explode):
        return kit.group(name + "_at", (0, 0, 0.0006), turn, kit.part(root, name, explode))

    g = part("body", (0, 0.07, 0))
    kit.prism(rounded(W, H, 0.0115, 0, H / 2, 14), D, (0, -D / 2, 0), "steel_dark", g, bevel=0.0021, name="frame", segments=5)
    for z in (0.018, H - 0.018):  # the aerial joints
        kit.box((0.0003, D * 0.62, 0.0009), (W / 2, 0, z), "plastic_black", g, 0, base=False, name="joint")
    kit.prism(rounded(0.0024, 0.013, 0.0011, 0, 0.103), 0.0008, (W / 2 - 0.0002, 0, 0), "steel_dark", g, "YZ", 0.0003, name="key")

    bezel = _matt(kit.colour_mat("bezel", "#07080B", 0.12), 0.12)
    g = part("screen", (0, -0.08, 0))
    y = -D / 2
    kit.prism(rounded(W - 0.0024, H - 0.0024, 0.0104, 0, H / 2, 14), 0.0009, (0, y - 0.0009, 0), bezel, g, bevel=0.0004, name="glass")
    y -= 0.0011
    kit.prism(rounded(W - 0.0062, H - 0.0062, 0.0086, 0, H / 2, 14), 0.0002, (0, y, 0), _wallpaper(kit), g, bevel=0, name="picture")
    kit.prism(rounded(0.0155, 0.0043, 0.0021, 0, H - 0.0085), 0.0002, (0, y - 0.0002, 0), bezel, g, bevel=0, name="camera")
    white, soft, dim = kit.glow("lit_white", "#F2F4F8", 0.75), kit.glow("lit_soft", "#8D97AB", 0.7), kit.glow("lit_dim", "#333D58", 0.9)
    for r, m in ((0.0205, kit.glow("lit_ring", "#252D44", 0.9)), (0.0165, dim)):
        y -= 0.0002
        kit.cylinder(r, 0.0002, (0, y, 0.105), m, g, "Y", 0, 64, name="caller")
    kit.cylinder(0.0052, 0.0002, (0, y - 0.0003, 0.1092), white, g, "Y", 0, 48, name="caller")
    kit.prism([(math.cos(math.radians(a)) * 0.0095, 0.0935 + math.sin(math.radians(a)) * 0.0085) for a in range(0, 181, 10)], 0.0002, (0, y - 0.0004, 0), white, g, bevel=0, name="caller")
    kit.text("Incoming call", 0.0068, (0, y, 0.0755), white, g, depth=0.0001, bold=False)
    kit.prism(rounded(0.026, 0.0026, 0.0013, 0, 0.0675), 0.0002, (0, y, 0), soft, g, bevel=0, name="line")
    kit.prism(rounded(0.0038, 0.0026, 0.0012, 0.026, H - 0.0085), 0.0002, (0, y, 0), soft, g, bevel=0, name="battery")
    kit.prism(rounded(0.0085, 0.0022, 0.0010, -0.0245, H - 0.0085), 0.0002, (0, y, 0), soft, g, bevel=0, name="clock")
    kit.prism(rounded(0.024, 0.0011, 0.0005, 0, 0.0078), 0.0002, (0, y, 0), soft, g, bevel=0, name="home bar")
    kit.cylinder(0.0088, 0.0004, (-0.0165, y, 0.030), dim, g, "Y", 0.0001, 64, name="decline")
    _handset(kit, g, (-0.0165, y - 0.0004, 0.0287), 0.0085, white, 0)

    g = part("answer_button", (0, -0.13, 0))
    kit.cylinder(0.0100, 0.0008, (0.0165, y - 0.0003, 0.030), kit.glow("lit_gold", kit.GOLD, 0.75), g, "Y", 0.0003, 64, name="answer")
    _handset(kit, g, (0.0153, y - 0.0009, 0.0288), 0.0098, "plastic_black", 45)
    return root
