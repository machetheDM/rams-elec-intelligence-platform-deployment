"""Runs inside Blender. Builds one object module and photographs it.

    blender -b --factory-startup -P stage.py -- OBJECT OUT.png [WIDTH] [SAMPLES] [key=value ...]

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
room = float(opts.pop("shadow_room", 0.0))
if "turn" in opts:  # look at a different side while modelling; final pictures never use it
    kit.VIEW.z += __import__("math").radians(float(opts.pop("turn")))
kit.reset()
root = importlib.import_module(f"objects.{name}").build(kit, **opts)
kit.studio()
kit.frame(root, width, shadow_room=room)
kit.shoot(out, samples)
print("SHOT", out)
