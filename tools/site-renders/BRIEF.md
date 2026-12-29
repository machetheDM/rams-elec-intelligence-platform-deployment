# Modelling brief: the website's rendered objects

You are modelling real equipment for the website of an electrical and refrigeration
contractor in South Africa. The pictures must look like photographs of real things, at
first glance, to a customer who owns a cold room. Several people are modelling at the
same time; everything has to look like one photo shoot.

## How it works
- One Python file per object in `objects/`, with `def build(kit, **options)` returning the
  root Empty. Read `kit.py` first: it has the shapes, materials, camera and light.
- Metres, real sizes. Stands on z = 0, centred near the origin. **The front faces -Y.** The
  camera sees the front, the right side (+X) and the top, from about 28 degrees above. It
  never sees the back or the left side, so do not model them beyond a plain face.
- **Build it in parts.** Use `kit.part(root, name, explode=(dx, dy, dz))` for each piece the
  web page will move: as a visitor scrolls, the object puts itself together. Create them in
  painting order, furthest from the camera first (far = +Y, -X, low; near = -Y, +X, high),
  so a nearer part never has to be drawn behind an earlier one. 6 to 11 parts. `explode` is
  the direction the piece would really come off, 0.3 to 1.2 of the object's own size. No two
  parts may overlap in space. Everything belongs to a part.
- **A vehicle is not put together, it drives in** along +X (`drive.py`, `layers=drive`). One of its
  parts is called `wheels`, and in it every wheel on the near side is a group that turns about its own
  axle and says its `radius` (metres) and after how many degrees it `repeats` itself. See `bakkie.py`.
- Preview (it queues; only one render runs at a time on this small laptop):

      export BLENDER=/path/to/blender.exe
      py -3.14 tools/site-renders/shoot.py NAME OUTSIDE_THE_REPO/NAME.png 480 16

  Look at it on a light and on a dark ground (`#F4F5F7`, `#12131B`): the site has both.
  **Never above 640 wide or 24 samples**: final pictures are made later. Give Bash a timeout
  of 600000, because a render may wait in the queue. `layers=1` exports the parts; do it once
  at the end to check them, at 480 wide.

## What makes it look real
- Real proportions, from what you know of the actual equipment. Get the silhouette right first.
- Thin things are thin: sheet metal folds, gaps between panels, door gaskets, hinges, screws,
  louvres with depth, fan blades with twist behind a wire guard, feet, handles, cable glands.
- Soft edges everywhere (`bevel`), because nothing real has a razor edge.
- Several materials meeting: painted steel, bare metal, rubber, copper, plastic, glass.
- A few small signs of a real object: a rating plate, a warning triangle, a drain pipe. Not dirt.

## Colours
Use `kit.mat()` names. Gold (`paint_gold`) is the one accent: use it on one or two things per
object. Mostly whites, steels and charcoal. `RED` is for one indicator light or emergency stop
at most. Copper and wood are natural materials and are fine.

## Rules
- **No brand names, logos, model numbers, or copies of a specific make's design.** No numbers
  that make a claim (no temperatures, ratings, prices). Generic words like "MAIN" are fine.
- Write only your own files in `objects/`, and pictures outside the repository. Do not
  edit `kit.py`, `stage.py`, `shoot.py`, the website, or anything else. If the kit lacks
  something, write a helper in your own file and mention it in your report.
- Do not commit, push, install or download anything.
- Python comments only where a choice is not obvious. No unused code.

## How to finish
Render, LOOK at the picture, name the three things that most give it away as computer-made,
fix them, and repeat at least three times. Then check: every part is in a `kit.part`, painting
order is right, the layers export works.

Report back in under 200 words: the file(s), the part names in painting order and a sensible
order to assemble them in, the path of the last picture of each object, and honestly what
still looks weakest.
