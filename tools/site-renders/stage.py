"""Runs inside Blender. Builds one object module and photographs it.

    blender -b --factory-startup -P stage.py -- OBJECT OUT.png [WIDTH] [SAMPLES] [key=value ...]

layers=1 renders every kit.part() on its own instead, for the scroll scenes (shoot.py
does both, one after the other).
layers=drive is for a vehicle, which drives in along +X instead of being put together (drive.py).
ground=yard or ground=floor stands the object on real ground (nature.py).

Use shoot.py instead of calling this directly: it queues renders so that only one
runs at a time.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
opts = dict(a.split("=", 1) for a in args if "=" in a)
plain = [a for a in args if "=" not in a]
name, out = plain[0], os.path.abspath(plain[1])
width = int(plain[2]) if len(plain) > 2 else 480
samples = int(plain[3]) if len(plain) > 3 else 24
key, fill = float(opts.pop("key", 1)), float(opts.pop("fill", 1))  # less of both is evening
setting = opts.pop("ground", "")
layers = opts.pop("layers", "")
room = float(opts.pop("shadow_room", 0.0))
if "turn" in opts:  # look at a different side while modelling; final pictures never use it
    kit.VIEW.z += __import__("math").radians(float(opts.pop("turn")))
kit.reset()
root = importlib.import_module(f"objects.{name}").build(kit, **opts)
if setting:
    import nature

    nature.ground(kit, root, setting)
# The parts get a scene that never had the shadow floor: hiding the floor turns the sun
# off (Blender 5.2), and every part then comes out darker than the finished picture.
kit.studio(shadow=not layers, key=key, fill=fill)
kit.frame(root, width, shadow_room=room)
if "only" in root:  # one piece of a scene, seen exactly where it stands in the whole
    for child in root.children:
        if child.name != root["only"]:
            for o in kit.descendants(child):
                o.hide_render = True

if layers == "drive":
    import drive

    drive.shoot(kit, root, out[:-4], samples)
elif not layers:
    kit.shoot(out, samples)
else:
    # One picture per part, all from the same camera, plus how far each one moves.
    # shoot.py trims them and writes the list the page reads.
    import json

    parts = sorted((c for c in root.children if "part" in c), key=lambda c: c["part"])
    stem, info = out[:-4], []
    pieces = {p.name: [o for o in kit.descendants(p) if o.type != "EMPTY" and not o.hide_render] for p in parts}
    for p in parts:
        for key, group in pieces.items():
            for o in group:
                o.hide_render = key != p.name
        kit.shoot(f"{stem}.{p.name}.png", samples)
        info.append({"name": p.name, "move": kit.project(p["explode"], p.matrix_world.translation)})
    with open(f"{stem}.parts.json", "w", encoding="utf-8") as f:
        json.dump(info, f)
print("SHOT", out)
