"""A framed page titled Certificate of Compliance. Bars for the lines, a plain gold seal; no names, no numbers."""
import math

from objects._easel import bar, sheet

PW, PH = 0.297, 0.210
RIM = 0.017


def _seal(kit, g, x, y, z):
    foil = kit.colour_mat("foil", "#DC9E1E", 0.3, 0.85)
    ribbon = kit.mat("paint_gold")
    for s in (-1, 1):
        tail = kit.group("tail", (x + s * 0.007, y + 0.0004, z), (0, -s * 13, 0), g)
        kit.prism([(-0.0065, -0.012), (0.0065, -0.012), (0.0065, -0.043), (0, -0.037), (-0.0065, -0.043)], 0.0005, (0, 0, 0), ribbon, tail, bevel=0.0002, name="ribbon")
    n = 28
    edge = []
    for i in range(n * 6):
        a = 2 * math.pi * i / (n * 6)
        r = 0.0222 + 0.0011 * math.cos(n * a)
        edge.append((x + math.cos(a) * r, z + math.sin(a) * r))
    kit.prism(edge, 0.0010, (0, y - 0.0002, 0), foil, g, bevel=0.0003, name="seal")
    kit.lathe([(0.0195, 0), (0.0192, 0.0007), (0.0180, 0.0009), (0.0172, 0.0003), (0.0162, 0.0003), (0.0157, 0.0008), (0.0150, 0.0008), (0.0146, 0.0003), (0, 0.0003)], (x, y - 0.0001, z), foil, g, "Y", name="emboss")
    for i in range(36):
        a = 2 * math.pi * i / 36
        kit.cylinder(0.00055, 0.0007, (x + math.cos(a) * 0.0167, y - 0.0005, z + math.sin(a) * 0.0167), foil, g, "Y", 0.0002, 10, name="bead")
    bolt = [(0.0022, 0.0098), (-0.0062, -0.0014), (-0.0008, -0.0014), (-0.0026, -0.0098), (0.0062, 0.0020), (0.0008, 0.0020)]
    kit.prism([(x + a, z + b) for a, b in bolt], 0.0012, (0, y - 0.0016, 0), foil, g, bevel=0.0004, name="bolt")


def build(kit):
    root = kit.group("certificate")
    W, H = PW + 2 * RIM + 0.004, PH + 2 * RIM + 0.004
    inside = RIM + 0.002

    def part(name, explode):
        return kit.group(name + "_at", (0, 0, 0.0032), (-15, 0, 12), kit.part(root, name, explode))

    g = part("back", (0, 0.2, 0))
    kit.box((W - 0.012, 0.003, H - 0.012), (0, 0.004, 0.006), "cardboard", g, 0.0006, name="back")
    strut = kit.group("strut", (0, 0.0055, H * 0.70), (32, 0, 0), g)
    kit.box((0.07, 0.003, H * 0.70), (0, 0.002, -H * 0.70), "cardboard", strut, 0.001, name="strut")

    g = part("page", (0, -0.12, 0))
    sheet(kit, g, PW, PH, (0, 0.0016, inside), 0.0002)
    flat = kit.group("print", (0, 0.0010, inside), parent=g)
    gold = kit.mat("paint_gold")
    for inset, t in ((0.009, 0.0011), (0.0118, 0.0004)):
        a, b = PW / 2 - inset, PH / 2 - inset
        for s in (-1, 1):
            kit.box((2 * a + t, 0.0002, t), (0, 0, PH / 2 + s * b), gold, flat, 0, base=False, name="border")
            kit.box((t, 0.0002, 2 * b), (s * a, 0, PH / 2), gold, flat, 0, base=False, name="border")
    kit.text("Certificate of Compliance", 0.0185, (0, 0, 0.166), "paint_slate", flat, depth=0.0001)
    kit.box((0.040, 0.0002, 0.0014), (0, 0, 0.1505), gold, flat, 0, base=False, name="rule")
    for z, w, m in ((0.136, 0.150, "steel"), (0.127, 0.118, "steel"), (0.108, 0.105, "dark"), (0.091, 0.196, "steel"), (0.0825, 0.148, "steel"), (0.074, 0.126, "steel")):
        bar(kit, flat, -w / 2, z, w, 0.0044 if m == "dark" else 0.0030, 0, m)
    for x in (-0.118, -0.058):
        kit.box((0.048, 0.0002, 0.0005), (x + 0.024, 0, 0.036), kit.colour_mat("ink_dark", "#5A6275", 0.8), flat, 0, base=False, name="rule")
        bar(kit, flat, x, 0.0305, 0.028, 0.0024)

    g = part("frame", (0, -0.2, 0))
    prof = [(0, 0.006), (0, -0.0075), (0.003, -0.0095), (RIM - 0.005, -0.0080), (RIM, -0.0040), (RIM, 0.0002)]
    for s, (length, turn) in enumerate(((W, 0), (H, 90), (W, 180), (H, 270))):
        # four mitred lengths of moulding round the picture
        a = math.radians(turn)
        v = []
        for end in (-1, 1):
            for r, y in prof:
                along, up = end * (length / 2 - r), -((H if s % 2 == 0 else W) / 2 - r)
                v.append((along * math.cos(a) - up * math.sin(a), y, H / 2 + along * math.sin(a) + up * math.cos(a)))
        n = len(prof)
        f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        kit.add(kit.mesh("moulding", v, f), "moulding", "paint_slate", g, bevel=0.0007)

    g = part("seal", (0.05, -0.26, 0.04))
    _seal(kit, g, PW / 2 - 0.046, 0.0002, inside + 0.059)
    return root
