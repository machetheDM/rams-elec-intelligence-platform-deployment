"""A clipboard with a quote on it, stood up like a picture on a desk. Bars stand in for the lines; no figures."""
import math

from objects._easel import bar, sheet
from objects._shapes import rounded

W, H, T = 0.235, 0.325, 0.0032
PW, PH, FOOT = 0.205, 0.284, 0.012


def build(kit):
    root = kit.group("quote")

    def part(name, explode):
        return kit.group(name + "_at", (0, 0, 0.0008), (-16, 0, 12), kit.part(root, name, explode))

    g = part("board", (0, 0.2, 0))
    kit.prism(rounded(W, H, 0.012, 0, H / 2), T, (0, 0, 0), "wood", g, bevel=0.0009, name="board")
    strut = kit.group("strut", (0, T, H * 0.72), (34, 0, 0), g)
    kit.box((0.06, 0.003, H * 0.70), (0, 0.002, -H * 0.70), "wood", strut, 0.001, name="strut")

    g = part("page", (0, -0.16, 0.05))
    for k, (dx, dz) in enumerate(((0.0016, -0.0010), (-0.0010, 0.0006), (0, 0))):
        sheet(kit, g, PW, PH, (dx, -0.0006 - k * 0.0005, FOOT + dz), 0.0012 + k * 0.0022)
    y, left, right = -0.00172, -PW / 2 + 0.016, PW / 2 - 0.016
    flat = kit.group("print", (0, 0, FOOT), parent=g)
    kit.text("Quote", 0.026, (left - 0.001, y, 0.232), "paint_slate", flat, depth=0.0001, align="LEFT")
    kit.box((0.034, 0.0002, 0.0034), (left + 0.017, y, 0.2125), "paint_gold", flat, 0, base=False, name="rule")
    for i, n in enumerate((0.052, 0.044, 0.048)):
        bar(kit, flat, right - 0.052, 0.240 - i * 0.0085, n, 0.0030, y)
    for i, n in enumerate((0.070, 0.058)):
        bar(kit, flat, left, 0.196 - i * 0.0085, n, 0.0030, y)
    kit.box((right - left, 0.0002, 0.0115), (0, y, 0.166), kit.colour_mat("ink_band", "#E3E6EB", 0.8), flat, 0, base=False, name="band")
    bar(kit, flat, left + 0.004, 0.166, 0.040, 0.0034, y - 0.0002, "dark")
    bar(kit, flat, right - 0.030, 0.166, 0.026, 0.0034, y - 0.0002, "dark")
    for i, n in enumerate((0.092, 0.074, 0.101, 0.066, 0.085)):
        z = 0.1485 - i * 0.0155
        bar(kit, flat, left + 0.004, z, n, 0.0034, y)
        bar(kit, flat, right - 0.026, z, 0.022, 0.0034, y)
        kit.box((right - left, 0.0002, 0.0004), (0, y, z - 0.0078), kit.colour_mat("ink_band", "#E3E6EB", 0.8), flat, 0, base=False, name="rule")
    bar(kit, flat, right - 0.078, 0.064, 0.030, 0.0042, y, "dark")
    bar(kit, flat, right - 0.034, 0.064, 0.030, 0.0042, y, "dark")
    for i, n in enumerate((0.115, 0.098, 0.060)):
        bar(kit, flat, left, 0.040 - i * 0.0075, n, 0.0026, y)

    g = part("clip", (0, -0.2, 0.14))
    z = H - 0.030

    def bent(points, width, name):
        """A strip of sheet steel bent along (y, z) points."""
        t = 0.0012
        kit.prism([(y, z + h) for y, h in points] + [(y + t, z + h - 0.0004) for y, h in reversed(points)], width, (-width / 2, 0, 0), "steel", g, "YZ", 0.0004, name=name, segments=2)

    # the base plate riveted to the board, the sprung jaw arched over it, and the thumb lever
    kit.prism(rounded(0.100, 0.026, 0.004, 0, z + 0.013), 0.0011, (0, -0.0032, 0), "steel", g, bevel=0.0004, name="base")
    jaw = [(math.radians(a), 0.0105) for a in range(-60, 181, 15)]
    bent([(-0.0032, -0.004), (-0.0046, -0.0055), (-0.0066, -0.0045), *[(-0.0065 - math.cos(a) * r * 0.55, 0.009 + math.sin(a) * r) for a, r in jaw if a > -0.6 and a < 1.7]], 0.122, "jaw")
    bent([(-0.0110, 0.0155), (-0.0128, 0.024), (-0.0125, 0.036), (-0.0105, 0.047), (-0.0110, 0.052), (-0.0135, 0.0555)], 0.050, "lever")
    kit.cylinder(0.0034, 0.104, (0, -0.0068, z + 0.0150), "steel_dark", g, "X", 0.0006, name="pivot")
    for x in (-0.0455, 0.0455):
        kit.cylinder(0.0036, 0.0022, (x, -0.0136, z + 0.010), "steel", g, "Y", 0.0009, name="rivet")

    g = part("pen", (0.14, -0.2, 0))
    pen = kit.group("pen", (W / 2 - 0.0035, -0.0095, 0.112), parent=g)
    kit.lathe([(0, -0.0040), (0.0008, -0.0032), (0.0012, 0.0), (0.0032, 0.012), (0.0046, 0.016), (0.0048, 0.034)], (0, 0, 0), "steel", pen, name="tip")
    kit.cylinder(0.0050, 0.026, (0, 0, 0.047), "rubber", pen, bevel=0.0006, name="grip")
    kit.cylinder(0.0050, 0.066, (0, 0, 0.093), "paint_gold", pen, bevel=0.0004, name="barrel")
    kit.cylinder(0.0052, 0.004, (0, 0, 0.128), "steel", pen, bevel=0.0005, name="ring")
    kit.lathe([(0.0049, 0.130), (0.0046, 0.136), (0.0026, 0.1375), (0.0026, 0.144), (0.0018, 0.1455), (0, 0.1456)], (0, 0, 0), "steel", pen, name="button")
    kit.box((0.0032, 0.0011, 0.040), (0.0, -0.0072, 0.092), "steel", pen, 0.0005, name="pocket clip")
    kit.box((0.0032, 0.0045, 0.0030), (0.0, -0.0055, 0.129), "steel", pen, 0.0005, name="pocket clip")
    # the woven loop on the edge of the clipboard that holds the pen
    kit.lathe([(0.0053, -0.008), (0.0064, -0.0075), (0.0064, 0.0075), (0.0053, 0.008)], (0, 0, 0.074), "rubber", pen, name="loop")
    return root
