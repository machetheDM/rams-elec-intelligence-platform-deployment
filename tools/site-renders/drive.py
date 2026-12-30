"""The pictures of a vehicle that drives into the page (layers=drive, see stage.py).

All are taken from the same camera as its finished picture. What is left out of one is only
hidden from the camera: it still throws its shadow and its light on the rest, so the layers
laid on each other look like the finished picture, and nobody sees the one take over.

The object needs a part called "wheels", and in it a group for each wheel that goes round,
with its "radius" in metres and the degrees after which it "repeats" itself (bakkie.py).
"""
import json
import math

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

TURNS = 12  # pictures of a wheel, until its spokes stand as they stood


def shoot(kit, root, stem, samples):
    sc = bpy.context.scene
    parts = sorted((c for c in root.children if "part" in c), key=lambda c: c["part"])
    things = {p.name: [o for o in kit.descendants(p) if o.type != "EMPTY" and not o.hide_render] for p in parts}
    vehicle = [name for name in things if name != "ground"]
    wheels = vehicle.index("wheels")

    def there(names):
        for name, group in things.items():
            for o in group:
                o.hide_render = name not in names

    def seen(names):
        for name, group in things.items():
            for o in group:
                o.visible_camera = name in names

    seen(vehicle[:wheels])
    kit.shoot(f"{stem}.under.png", samples)
    seen(vehicle[wheels + 1 :])
    kit.shoot(f"{stem}.over.png", samples)

    # The wheels, at every angle. Picture i: how they stand that many steps BEFORE the vehicle has arrived.
    hubs = [o for p in parts if p.name == "wheels" for o in kit.descendants(p) if "radius" in o]
    hubs.sort(key=lambda o: o.matrix_world.translation.x)
    radius, repeats = hubs[0]["radius"], hubs[0]["repeats"]
    middle = sum((h.matrix_world.translation for h in hubs), Vector()) / len(hubs)
    turned = sc.camera.matrix_world.to_3x3()
    right, up, away = (turned @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    depth = (sc.camera.matrix_world.translation - middle).dot(away)
    span = depth * sc.camera.data.sensor_width / sc.camera.data.lens  # metres across the picture, where it stands
    W, H = sc.render.resolution_x, sc.render.resolution_y
    boxes = []
    for h in hubs:  # a square round each, as fractions of the picture
        at, r = world_to_camera_view(sc, sc.camera, h.matrix_world.translation), radius * 1.12 / span
        boxes.append([at.x - r, 1 - at.y - r * W / H, 2 * r, 2 * r * W / H])
    seen(["wheels"])
    sc.render.use_border = True  # the rest of the picture is empty
    sc.render.border_min_x, sc.render.border_max_x = min(b[0] for b in boxes), max(b[0] + b[2] for b in boxes)
    sc.render.border_min_y, sc.render.border_max_y = 1 - max(b[1] + b[3] for b in boxes), 1 - min(b[1] for b in boxes)
    for i in range(TURNS):
        for h in hubs:
            h.rotation_euler.y = -math.radians(repeats / TURNS * i)
        kit.shoot(f"{stem}.wheel{i}.png", samples)
    for h in hubs:
        h.rotation_euler.y = 0
    sc.render.use_border = False

    # Last, on the floor that only catches shadow, because taking that floor away turns the sun off: the shadow
    # of the vehicle, and the ground without it. Without the shadow of its own edge the ground is too light there.
    kit.floor()
    there(vehicle)
    seen([])
    kit.shoot(f"{stem}.shadow.png", samples)
    there(["ground"])
    seen(["ground"])
    kit.shoot(f"{stem}.ground.png", samples)

    with open(f"{stem}.drive.json", "w", encoding="utf-8") as f:
        json.dump({
            "width": W,
            "height": H,
            # one metre along its way (+X), and how much smaller it looks for each metre further away
            "metre": [round(right.x / span, 5), round(-up.x / span, 5)],
            "shrink": round(away.x / depth, 5),
            "wheels": {"turns": TURNS, "step": round(math.radians(repeats / TURNS) * radius, 5), "boxes": boxes},
        }, f)
