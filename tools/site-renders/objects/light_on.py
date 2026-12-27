"""The job finished: a piece of plastered wall, a switch, and a wall lamp glowing. on=0 turns it off."""
import bpy

from objects._shapes import rounded, screw, wall

LAMP = (0.045, 0.60)
SWITCH = (-0.165, 0.32)


def build(kit, on="1"):
    root = kit.group("light_on")
    lit = on == "1"

    p = kit.part(root, "wall", (0, 0.35, 0))
    wall(kit, p, 0.62, 9, 0.1)
    x, z = LAMP
    if lit:  # belongs to the wall, so the wall alone still shows the glow
        light = bpy.data.lights.new("glow", "POINT")
        light.energy, light.color, light.shadow_soft_size = 2.2, (1.0, 0.66, 0.33), 0.05
        o = bpy.data.objects.new("glow", light)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.parent = (x, -0.115, z + 0.045), p

    p = kit.part(root, "switch", (-0.1, -0.35, 0))
    sx, sz = SWITCH
    kit.prism(rounded(0.076, 0.120, 0.007, sx, sz), 0.0075, (0, -0.0075, 0), "plastic_white", p, bevel=0.0026, name="plate", segments=4)
    kit.prism(rounded(0.034, 0.060, 0.003, sx, sz), 0.0006, (0, -0.0079, 0), "plastic_grey", p, bevel=0, name="gap")
    kit.prism([(-0.0072, sz - 0.0288), (-0.0128, sz - 0.0280), (-0.0100, sz), (-0.0080, sz + 0.0280), (-0.0072, sz + 0.0288)], 0.0318, (sx - 0.0159, 0, 0), "plastic_white", p, "YZ", 0.0012, name="rocker")
    for s in (-1, 1):
        screw(kit, p, (sx, -0.0083, sz + s * 0.0475), 0.0032, "steel", 30 * s)

    p = kit.part(root, "lamp", (0.12, -0.4, 0.1))
    kit.lathe([(0, 0.022), (0.018, 0.021), (0.043, 0.015), (0.050, 0.010), (0.052, 0.004), (0.052, 0)], (x, 0, z - 0.03), "paint_slate", p, "Y", name="rose")
    kit.tube([(x, -0.018, z - 0.03), (x, -0.115, z - 0.03), (x, -0.115, z - 0.008)], 0.0065, "paint_gold", p, 0.03, "arm")
    kit.lathe([(0, -0.016), (0.012, -0.015), (0.024, -0.008), (0.033, 0.006), (0.034, 0.012), (0.031, 0.012)], (x, -0.115, z), "paint_gold", p, name="cup")
    shade = [(0.030, 0.006), (0.040, 0.016), (0.052, 0.036), (0.0575, 0.060), (0.055, 0.084), (0.044, 0.105), (0.026, 0.117), (0.010, 0.121), (0, 0.1215)]
    globe = kit.lathe(shade, (x, -0.115, z), kit.glow("globe", "#FFD9A0", 1.5) if lit else "plastic_white", p, name="globe")
    globe.visible_shadow = False  # opal glass: the light inside gets out
    return root
