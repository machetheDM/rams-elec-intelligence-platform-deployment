"""An open electrical distribution board on a piece of plastered wall.

cover=0 leaves the inner plate and the door off, so the wiring can be seen.
"""
from objects._shapes import bake, rounded, screw, stamp, wall, warning

W, H, D = 0.45, 0.60, 0.086  # the steel box; the inner plate closes its front
AT = (-0.172, 0, 0.17)  # where the box hangs on the wall
MOD = 0.018  # one breaker
ROW_A, ROW_B, ROW_C = 0.50, 0.345, 0.19  # centre heights of the three rows
BACK = -0.025  # where a breaker meets its rail
HALF = 0.0415


def at(i):
    """The middle of breaker position i, 0 to 15."""
    return -8 * MOD + MOD * (i + 0.5)


def _earth_mat(kit):
    """Green insulation with the yellow stripe along it."""
    m = kit.colour_mat("wire_earth", "#1F8A3B", 0.4)
    nt = m.node_tree
    if "stripe" not in nt.nodes:
        uv, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
        ramp.name = "stripe"
        wave = nt.nodes.new("ShaderNodeMath")
        wave.operation, wave.inputs[1].default_value = "PINGPONG", 0.25
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].color = kit.rgb("#1F8A3B")
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.16, kit.rgb("#E9C91F")
        nt.links.new(uv.outputs["UV"], sep.inputs[0])
        nt.links.new(sep.outputs["Y"], wave.inputs[0])
        nt.links.new(wave.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def _device(kit, poles, handle="plastic_black", body="plastic_white", test=False, lever=True):
    """A moulded breaker, `poles` wide, back on y = 0, centred on x and z."""
    g = kit.group("device")
    w = poles * MOD - 0.0005
    step, nose, n = -0.044, -0.069, 0.0225
    side = [(0, -HALF), (step + 0.002, -HALF), (step, -HALF + 0.002), (step, -n - 0.004), (step - 0.004, -n), (nose + 0.002, -n), (nose, -n + 0.002)]
    shell = kit.prism(side + [(y, -z) for y, z in reversed(side)], w, (-w / 2, 0, 0), body, g, "YZ", 0.0007, name="shell", segments=2)
    cuts = []
    for p in range(poles):
        x = (p - (poles - 1) / 2) * MOD
        for s in (-1, 1):
            cuts.append(kit.box((0.0105, 0.012, 0.010), (x, -0.035, s * HALF), None, g, 0, base=False))
            cuts.append(kit.cylinder(0.0042, 0.012, (x, step, s * 0.0325), None, g, "Y", 0, 24))
            kit.box((0.0098, 0.0112, 0.0012), (x, -0.035, s * (HALF - 0.0044)), "steel_dark", g, 0, base=False)
            kit.cylinder(0.0036, 0.002, (x, step + 0.0042, s * 0.0325), "steel", g, "Y", 0.0005, 20)
            for turn in (0, 90):
                kit.box((0.0055, 0.0006, 0.0009), (x, step + 0.0030, s * 0.0325), "plastic_black", g, 0, (0, 35 + turn, 0), base=False)
        if p:  # the joint between moulded poles
            cuts.append(kit.box((0.0007, 0.0016, 0.1), (x - MOD / 2, nose, 0), None, g, 0, base=False))
            cuts.append(kit.box((0.0007, 0.0016, 0.1), (x - MOD / 2, step, 0), None, g, 0, base=False))
    if lever:
        slot = w * 0.62 if poles > 1 else 0.0105
        cuts.append(kit.box((slot, 0.014, 0.025), (0, nose, 0.001), None, g, 0, base=False))
        kit.box((slot, 0.001, 0.025), (0, nose + 0.0062, 0.001), "plastic_black", g, 0, base=False)
        tip = slot - 0.0012
        kit.prism([(nose + 0.006, -0.008), (nose - 0.001, -0.006), (nose - 0.0095, 0.0045), (nose - 0.0105, 0.0085), (nose - 0.008, 0.0105), (nose - 0.001, 0.0095), (nose + 0.006, 0.0105)],
                  tip, (-tip / 2, 0, 0), handle, g, "YZ", 0.0009, name="toggle", segments=2)
        kit.box((min(w * 0.6, 0.011), 0.0003, 0.0022), (0, nose - 0.0001, 0.0178), "plastic_grey", g, 0, base=False)
        kit.box((min(w * 0.6, 0.011), 0.0003, 0.0012), (0, nose - 0.0001, -0.0172), "plastic_grey", g, 0, base=False)
    else:
        for p in range(poles):
            x = (p - (poles - 1) / 2) * MOD
            kit.box((0.012, 0.004, 0.028), (x, nose + 0.001, 0), "plastic_grey", g, 0.001, base=False)
            kit.box((0.005, 0.0004, 0.005), (x, nose - 0.0012, 0.006), kit.colour_mat("flag_ok", "#3E9B57"), g, 0, base=False)
    if test:
        kit.box((0.0095, 0.004, 0.0075), (w * 0.4, nose - 0.0005, 0.006), "paint_slate", g, 0.0012, base=False)
    for c in cuts:
        kit.cut(shell, c)
    return bake(kit, g)


def _comb(kit, parent, z, count):
    """The copper comb that feeds a row, with one tooth into every breaker."""
    y = BACK - 0.035
    kit.box((count * MOD - 0.004, 0.0065, 0.0095), (at(0) - MOD / 2 + count * MOD / 2, y + 0.0012, z + HALF + 0.0085), "plastic_grey", parent, 0.0008, name="comb")
    kit.box((count * MOD + 0.004, 0.0024, 0.0045), (at(0) - MOD / 2 + count * MOD / 2, y + 0.0012, z + HALF + 0.0172), "copper", parent, 0.0005, name="comb")
    for i in range(count):
        kit.box((0.0048, 0.0022, 0.011), (at(i), y + 0.0012, z + HALF - 0.002), "copper", parent, 0.0004, name="tooth")


def _bar(kit, parent, z, m, foot):
    """A terminal bar: a run of screws along a solid metal strip, on two insulated feet."""
    n, x0 = 16, -0.115
    length = n * 0.0155
    kit.box((length, 0.011, 0.012), (x0 + length / 2, -0.045, z), m, parent, 0.001, base=False, name="bar")
    for x in (x0 - 0.006, x0 + length + 0.006):
        kit.box((0.012, 0.045, 0.02), (x, -0.0305, z), foot, parent, 0.002, base=False, name="foot")
        screw(kit, parent, (x, -0.054, z), 0.0036)
    for i in range(n):
        screw(kit, parent, (x0 + 0.0155 * (i + 0.5), -0.0513, z), 0.0042, "steel", 20 + 37 * i)


def _tie(kit, parent, loc, size):
    kit.box(size, loc, "plastic_white", parent, 0.0012, base=False, name="tie")
    kit.box((0.006, 0.005, 0.0055), (loc[0], loc[1] - size[1] / 2 - 0.001, loc[2]), "plastic_white", parent, 0.001, base=False, name="tie")


def _wires(kit, g):
    brown, black, grey = kit.colour_mat("wire_brown", "#70401F", 0.38), kit.mat("plastic_black"), kit.colour_mat("wire_grey", "#9AA1AB", 0.4)
    blue, earth = kit.colour_mat("wire_blue", "#2A62B4", 0.38), _earth_mat(kit)
    phases, r, step = (brown, black, grey), 0.00165, 0.0037

    # the wiring is painted over the breakers, so a wire starts where the camera
    # first sees it below the front edge, not up inside the terminal
    hidden = 0.0048

    def out(points, m, radius=r, bend=0.007):
        kit.tube(points, radius, m, g, bend, "wire")

    def to_conduit(x, y, last):
        """The last stretch: up the side and into the pipe in the roof of the box."""
        px = 0.166 if x < 0.182 else 0.197
        return [(x, y, 0.545), (px + (x - px) * 0.55, -0.045 + (y + 0.0615) * 0.8, 0.572), (px + (x - px) * 0.55, -0.045 + (y + 0.0615) * 0.8, last)]

    # one wire from every breaker, combed two deep so that none crosses another
    for row, count, x0 in ((ROW_B, 16, 0.1545), (ROW_C, 13, 0.1845)):
        top = row - HALF - 0.012
        for i in range(count):
            k = (count - 1 - i) // 2
            y = -0.058 if i % 2 else -0.0655
            z, x = top - k * step, x0 + k * step
            out([(at(i), -0.063, row - HALF - hidden), (at(i), y, z), (x, y, z), *to_conduit(x, y, 0.597)], phases[i % 3])
        for x in (0.108, 0.03):
            span = len([1 for k in range((count + 1) // 2) if at(count - 1 - 2 * k) < x]) * step
            z = top - ((count + 1) // 2 - 0.5) * step + span / 2
            _tie(kit, g, (x, -0.0618, z), (0.003, 0.0125, span + 0.002))
        for z in (0.27, 0.42) if row == ROW_B else (0.15, 0.31, 0.46):
            wide = (count + 1) // 2 * step
            _tie(kit, g, (x0 + wide / 2 - step / 2, -0.0618, z + (0.04 if row == ROW_B else 0)), (wide + 0.002, 0.0125, 0.003))
    # neutrals and earths, from the bars, behind the live wires
    for z0, m, x0 in ((0.072, blue, 0.158), (0.034, earth, 0.172)):
        for i in range(7):
            k, x = (6 - i) // 2, -0.115 + 0.0155 * (6.5 + i)
            y, z = (-0.045, -0.049)[i % 2], z0 + 0.012 + ((6 - i) // 2) * 0.0036
            gx = x0 + k * 0.0036
            out([(x, -0.045, z0 + 0.004), (x, y, z), (gx, y, z), (gx, y, 0.55), (gx * 0.4 + 0.11, -0.036, 0.572), (gx * 0.4 + 0.11, -0.036, 0.597)], m)
    # main switch to earth leakage, underneath both
    for i, m in enumerate((brown, black, grey, blue)):
        z = ROW_A - HALF - 0.010 - (3 - i) * 0.0062
        y = -0.063
        out([(at(i), y, ROW_A - HALF - hidden), (at(i), y, z - 0.012), (at(7 - i), y, z - 0.012), (at(7 - i), y, ROW_A - HALF - hidden)], m, 0.0026, 0.009)
    # earth leakage to the comb of the upper row, then on to the lower one
    for i, m in enumerate((brown, black, grey)):
        z = ROW_A + HALF + 0.010 + (2 - i) * 0.0058
        x = 0.076 + (2 - i) * 0.0065
        out([(at(4 + i), -0.060, ROW_A + HALF - 0.002), (at(4 + i), -0.060, z), (x, -0.060, z), (x, -0.060, ROW_B + HALF + 0.021)], m, 0.0026, 0.009)
        x = 0.1478 + i * 0.0045
        out([(0.14, -0.0555, ROW_B + HALF + 0.024), (x, -0.052, ROW_B + HALF + 0.024 - i * 0.002), (x, -0.052, ROW_C + HALF + 0.024 + i * 0.002), (0.14, -0.0555, ROW_C + HALF + 0.024)], m, 0.0021, 0.006)
    out([(at(7), -0.060, ROW_A + HALF - 0.002), (at(7), -0.052, ROW_A + HALF + 0.006), (0.152, -0.040, ROW_A + HALF + 0.008), (0.152, -0.036, 0.072), (0.134, -0.045, 0.072)], blue, 0.0026, 0.009)


def _cable(kit, g):
    """The gold supply cable: along the floor, up the wall, through its gland, and out into five cores."""
    x, y = -0.187, -0.05
    floor = 0.0112 - AT[2]
    slack = [(0.595, -0.150), (0.53, -0.148), (0.44, -0.156), (0.34, -0.178), (0.23, -0.196), (0.12, -0.190), (0.02, -0.160), (-0.07, -0.118), (-0.135, -0.082)]
    kit.tube([*[(a, b, floor) for a, b in slack], (-0.172, y - 0.006, floor + 0.008), (x, y, floor + 0.045), (x, y, -0.03)], 0.011, "cable_gold", g, 0.06, "supply")
    kit.cylinder(0.0118, 0.022, (0.592, -0.150, floor), "rubber", g, "X", 0.002, name="end cap")
    kit.lathe([(0.0112, -0.052), (0.0150, -0.050), (0.0165, -0.040), (0.0165, -0.032)], (x, y, 0), "plastic_black", g, name="gland")
    kit.cylinder(0.0185, 0.013, (x, y, -0.0255), "plastic_black", g, bevel=0.0012, sides=6, name="gland")
    kit.cylinder(0.0145, 0.004, (x, y, -0.0170), "plastic_black", g, bevel=0.0005, name="gland")
    kit.cylinder(0.0195, 0.013, (x, y, -0.0082), "plastic_black", g, bevel=0.0012, sides=6, name="gland")
    kit.tube([(x, y, 0.002), (x, y, 0.034)], 0.011, "cable_gold", g, name="supply")
    kit.box((0.034, 0.036, 0.014), (x, -0.0185, -0.075), "plastic_white", g, 0.002, base=False, name="saddle")
    kit.lathe([(0.0115, -0.007), (0.0145, -0.0062), (0.0145, 0.0062), (0.0115, 0.007)], (x, y, -0.075), "plastic_white", g, name="saddle")
    cores = (kit.colour_mat("wire_brown", "#70401F", 0.38), kit.mat("plastic_black"), kit.colour_mat("wire_grey", "#9AA1AB", 0.4), kit.colour_mat("wire_blue", "#2A62B4", 0.38))
    for i, m in enumerate(cores):
        side = -0.2095 + i * 0.0083
        start = (x + (-0.005, -0.002, 0.003, 0.005)[i], y + (0.002, -0.005, -0.004, 0.003)[i], 0.032)
        z = ROW_A + HALF + 0.012 + (3 - i) * 0.0082
        kit.tube([start, (side, -0.060, 0.075), (side, -0.060, z), (at(i), -0.060, z), (at(i), -0.060, ROW_A + HALF - 0.002)], 0.0033, m, g, 0.014, "core")
    kit.tube([(x, y + 0.006, 0.032), (x + 0.004, y, 0.05), (-0.150, -0.048, 0.056), (-0.150, -0.045, 0.034), (-0.128, -0.045, 0.034)], 0.0028, _earth_mat(kit), g, 0.009, "core")
    for z in (0.12, 0.27, 0.42):
        _tie(kit, g, (-0.197, -0.060, z), (0.0335, 0.0082, 0.0032))


def _door(kit, p, hinge):
    """The door, drawn closed and then swung round on its hinges."""
    g = kit.group("door", hinge, (0, 0, 157), p)
    w, h, d, t = W, H, 0.024, 0.0014
    m = "paint_slate"
    kit.box((w, t, h), (-w / 2, -d + t / 2, 0), m, g, 0.0006, name="leaf")
    for x in (-t / 2, -w + t / 2):
        kit.box((t, d, h), (x, -d / 2, 0), m, g, 0.0006, name="return")
        kit.box((0.013, t, h), (x + (-0.006 if x > -0.1 else 0.006), -t / 2, 0), m, g, 0.0006, name="lip")
    for z in (0, h - t):
        kit.box((w, d, t), (-w / 2, -d / 2, z), m, g, 0.0006, name="return")
    for z in (0, h - 0.013):
        kit.box((w - 0.027, t, 0.013), (-w / 2, -t / 2, z), m, g, 0.0006, name="lip")
    for x in (-0.021, -w + 0.021):
        kit.box((0.008, 0.006, h - 0.034), (x, -d + 0.0046, 0.017), "rubber", g, 0.002, name="seal")
    for z in (0.017, h - 0.025):
        kit.box((w - 0.052, 0.006, 0.008), (-w / 2, -d + 0.0046, z), "rubber", g, 0.002, name="seal")
    # the circuit list in its clear pocket: seen from behind, so it is built facing +Y
    card = kit.group("card", (-w / 2, -d + t, 0.285), (0, 0, 180), g)
    kit.prism(rounded(0.225, 0.25, 0.006), 0.0016, (0, -0.0016, 0), "plastic_grey", card, bevel=0.0004, name="pocket")
    kit.box((0.205, 0.0006, 0.232), (0, -0.0022, 0), "paper", card, 0, base=False)
    kit.box((0.09, 0.0004, 0.0075), (-0.049, -0.0027, 0.101), "paint_slate", card, 0, base=False)
    for i in range(13):
        z = 0.080 - i * 0.0145
        kit.box((0.19, 0.0003, 0.0005), (0, -0.0026, z - 0.0072), "plastic_grey", card, 0, base=False)
        kit.box((0.010, 0.0003, 0.0042), (-0.088, -0.0026, z), "paint_slate", card, 0, base=False)
        kit.box(((0.075, 0.095, 0.06, 0.088, 0.07)[i % 5], 0.0003, 0.0042), (-0.072 + (0.075, 0.095, 0.06, 0.088, 0.07)[i % 5] / 2, -0.0026, z), "steel", card, 0, base=False)
        kit.box((0.022, 0.0003, 0.0042), (0.075, -0.0026, z), "steel", card, 0, base=False)
    # catch, stiffener and bonding stud
    kit.cylinder(0.011, 0.016, (-w + 0.033, -d + 0.009, h / 2), "steel", g, "Y", 0.001, name="lock")
    kit.box((0.034, 0.003, 0.014), (-w + 0.024, -d + 0.0185, h / 2), "steel", g, 0.001, base=False, name="cam")
    kit.cylinder(0.0045, 0.004, (-w + 0.033, -d + 0.021, h / 2), "steel_dark", g, "Y", 0.0006, 6, name="nut")
    kit.box((w - 0.09, 0.010, 0.020), (-w / 2, -d + 0.006, 0.065), m, g, 0.002, name="stiffener")
    kit.cylinder(0.0055, 0.006, (-0.045, -d + 0.005, 0.036), "steel", g, "Y", 0.0008, 6, name="stud")
    kit.tube([(-0.045, -d + 0.010, 0.036), (-0.030, -d + 0.02, 0.044), (-0.010, 0.012, 0.050), (0.0, 0.018, 0.062)], 0.0024, _earth_mat(kit), g, 0.012, "bond")
    for z in (0.09, h - 0.09):
        kit.cylinder(0.0055, 0.05, (hinge[0] + 0.005, hinge[1] - 0.004, z + hinge[2]), "steel", p, bevel=0.0008, sides=24, name="hinge")


def _plate(kit, g):
    y, t = -D - 0.0022, 0.0018
    sheet = kit.prism(rounded(W - 0.010, H - 0.010, 0.004, 0, H / 2), t, (0, y - t / 2, 0), kit.colour_mat("cover_grey", "#C6CBD3", 0.42), g, bevel=0.0005, name="plate", segments=2)
    field = kit.prism(rounded(W - 0.078, H - 0.052, 0.008, 0, H / 2), 0.0016, (0, y - t / 2 - 0.0015, 0), kit.colour_mat("cover_grey", "#C6CBD3", 0.42), g, bevel=0.0013, name="pressed field")
    corner = y
    y -= 0.0015
    for z, n in ((ROW_A, 11), (ROW_B, 16), (ROW_C, 16)):
        w = n * MOD + 0.002
        x = at(0) - MOD / 2 + n * MOD / 2
        hole = kit.box((w, 0.02, 0.047), (x, y, z), None, g, 0, base=False)
        kit.cut(sheet, hole)
        kit.cut(field, hole)
        strip = 16 * MOD if n == 16 else w
        kit.box((strip, 0.0012, 0.0125), (x, y - 0.0014, z - 0.0365), "plastic_grey", g, 0.0004, base=False, name="label holder")
        kit.box((strip - 0.003, 0.0004, 0.0095), (x, y - 0.0021, z - 0.0365), "paper", g, 0, base=False, name="label")
        for i in range(1, n):
            if z != ROW_A or i in (4, 8):
                kit.box((0.0006, 0.0003, 0.0095), (at(i) - MOD / 2, y - 0.0024, z - 0.0365), "plastic_grey", g, 0, base=False)
        for i in range(n if z != ROW_A else 0):
            if z == ROW_B or i < 13:
                kit.box((0.0095, 0.0003, 0.0022), (at(i), y - 0.0024, z - 0.0365), "steel", g, 0, base=False)
    kit.text("MAIN", 0.0075, (at(1.5), y - 0.0023, ROW_A - 0.0365), "paint_slate", g, depth=0.0001)
    # blanks clipped into the three empty places of the lower row
    for i in (13, 14, 15):
        kit.box((MOD - 0.0006, 0.004, 0.0455), (at(i), y - 0.0008, ROW_C), "plastic_white", g, 0.0008, base=False, name="blank")
        for s in (-1, 1):
            kit.box((0.012, 0.0006, 0.0012), (at(i), y - 0.0029, ROW_C + s * 0.017), "plastic_grey", g, 0, base=False)
    warning(kit, g, (0.106, y - 0.0015, ROW_A - 0.018), 0.05)
    for x in (-1, 1):
        for z in (0.022, H - 0.022):
            kit.cylinder(0.0075, 0.0012, (x * (W / 2 - 0.022), corner - 0.0014, z), "steel", g, "Y", 0.0003, name="washer")
            kit.cylinder(0.0055, 0.0065, (x * (W / 2 - 0.022), corner - 0.0048, z), "steel", g, "Y", 0.0012, 28, name="thumbscrew")


def build(kit, cover="1"):
    root = kit.group("board")

    def part(name, explode):
        p = kit.part(root, name, explode)
        return kit.group(name + "_at", AT, parent=p)

    top = 0.0014
    p = kit.part(root, "wall", (0, 0.45, 0))
    tall = wall(kit, p, 0.83, 11)
    for x in (0.166, 0.197):  # the pipes that carry the finished circuits away
        z0 = AT[2] + H + 0.026
        end = tall + 0.03
        kit.lathe([(0.0125, z0), (0.0125, end - 0.0004), (0.0121, end), (0.0110, end), (0.0107, end - 0.0004), (0.0107, end - 0.08)], (AT[0] + x, -0.045, 0), "plastic_white", p, name="conduit")
    kit.box((0.066, 0.032, 0.016), (AT[0] + 0.1815, -0.016, tall - 0.06), "plastic_white", p, 0.002, base=False, name="saddle")
    for x in (0.166, 0.197):
        kit.lathe([(0.0125, -0.008), (0.0152, -0.007), (0.0152, 0.007), (0.0125, 0.008)], (AT[0] + x, -0.045, tall - 0.06), "plastic_white", p, name="saddle")

    g = part("back_box", (0, -0.35, 0))
    kit.box((W, top, H), (0, -0.0012, 0), "paint_slate", g, 0.0005, name="back")
    kit.box((top, D - 0.002, H), (-W / 2 + top / 2, -D / 2, 0), "paint_slate", g, 0.0005, name="left")
    floor = kit.box((W - 0.004, D - 0.002, top), (0, -D / 2, 0), "paint_slate", g, 0.0004, name="floor")
    kit.cut(floor, kit.cylinder(0.0155, 0.02, (-0.187, -0.05, 0), None, g, bevel=0))
    for x in (-0.11, -0.05, 0.01, 0.07, 0.13):
        kit.cylinder(0.0145, 0.0008, (x, -0.05, top), "steel_dark", g, bevel=0.0003, name="knock-out")
        kit.cylinder(0.0135, 0.0010, (x, -0.05, top + 0.0002), "paint_slate", g, bevel=0.0003, name="knock-out")
    kit.box((W - 0.03, 0.0016, H - 0.03), (0, -0.0095, 0.015), "panel_white", g, 0.0006, name="gear plate")
    for x in (-1, 1):
        for z in (0.03, H - 0.03):
            screw(kit, g, (x * (W / 2 - 0.028), -0.0112, z), 0.0055)

    g = part("rails", (0, -0.5, -0.1))
    for z in (ROW_A, ROW_B, ROW_C):
        hat = [(-0.0105, -0.0125), (-0.0235, -0.0125), (-0.0235, -0.0175), (-0.0247, -0.0175), (-0.0247, -0.0113), (-0.0117, -0.0113)]
        kit.prism([(y, z + h) for y, h in hat] + [(y, z - h) for y, h in reversed(hat)], 0.294, (-0.147, 0, 0), "galvanised", g, "YZ", 0.0003, name="rail", segments=1)
        for i in range(9):
            kit.prism(rounded(0.016, 0.006, 0.0029, -0.12 + i * 0.03, z), 0.0004, (0, -0.0121, 0), "plastic_black", g, bevel=0, name="slot")
    _bar(kit, g, 0.072, "copper", kit.colour_mat("foot_blue", "#2A62B4", 0.45))
    _bar(kit, g, 0.034, "copper", kit.colour_mat("foot_green", "#1F8A3B", 0.45))

    single = _device(kit, 1)
    g = part("main_switch", (-0.15, -0.6, 0.35))
    stamp(_device(kit, 4, "paint_gold"), g, (at(1.5), BACK, ROW_A))
    stamp(_device(kit, 4, "plastic_black", test=True), g, (at(5.5), BACK, ROW_A))
    stamp(_device(kit, 3, lever=False), g, (at(9), BACK, ROW_A))

    triple = _device(kit, 3)
    g = part("breakers_upper", (0, -0.65, 0.1))
    for i in (1, 4):
        stamp(triple, g, (at(i), BACK, ROW_B))
    for i in range(6, 16):
        stamp(single, g, (at(i), BACK, ROW_B))
    _comb(kit, g, ROW_B, 16)

    g = part("breakers_lower", (0.1, -0.7, -0.15))
    stamp(_device(kit, 2), g, (at(0.5), BACK, ROW_C))
    for i in range(2, 13):
        stamp(single, g, (at(i), BACK, ROW_C))
    _comb(kit, g, ROW_C, 13)

    _cable(kit, part("supply_cable", (-0.25, -0.45, -0.25)))
    _wires(kit, part("wiring", (0.25, -0.8, 0)))

    g = part("surround", (0.1, -0.9, 0.2))
    kit.box((top, D - 0.002, H), (W / 2 - top / 2, -D / 2, 0), "paint_slate", g, 0.0005, name="right")
    roof = kit.box((W, D - 0.002, top), (0, -D / 2, H - top), "paint_slate", g, 0.0005, name="roof")
    for x in (0.166, 0.197):
        kit.cut(roof, kit.cylinder(0.0115, 0.02, (x, -0.045, H), None, g, bevel=0))
        kit.lathe([(0.0125, 0.026), (0.0148, 0.0255), (0.0148, 0.008), (0.0175, 0.0075), (0.0175, 0.0), (0.0115, 0.0)], (x, -0.045, H), "plastic_white", g, name="adaptor")
    for x in (-0.15, -0.09, -0.03, 0.03, 0.09):
        kit.cylinder(0.0145, 0.0008, (x, -0.045, H), "steel_dark", g, bevel=0.0003, name="knock-out")
        kit.cylinder(0.0136, 0.0010, (x, -0.045, H + 0.0002), "paint_slate", g, bevel=0.0003, name="knock-out")
    for z in (0.12, 0.30, 0.48):
        kit.cylinder(0.0145, 0.0008, (W / 2, -0.045, z), "steel_dark", g, "X", 0.0003, name="knock-out")
        kit.cylinder(0.0136, 0.0010, (W / 2 + 0.0002, -0.045, z), "paint_slate", g, "X", 0.0003, name="knock-out")
    for x in (-1, 1):
        kit.box((0.012, top, H - 0.004), (x * (W / 2 - 0.0075), -D, 0.002), "paint_slate", g, 0.0004, name="lip")
    for z in (0.002, H - 0.014):
        kit.box((W - 0.0275, top, 0.012), (0, -D, z), "paint_slate", g, 0.0004, name="lip")

    if cover == "1":
        _plate(kit, part("cover_plate", (0.15, -1.1, 0.05)))
        _door(kit, part("door", (0.6, -0.9, 0)), (W / 2 + 0.003, -D - 0.004, 0))
    return root
