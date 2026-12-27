"""Curved bodies for bakkie.py, described by a formula instead of by boxes.

A shape is a function f(x, y, z) that is negative inside and about the distance to
the surface in metres. `solid` turns one into a mesh, then slides every point onto
the exact surface and takes its shading direction from the formula, so panels
reflect like pressed steel and creases stay crisp.
"""
import bpy
import numpy as np
import openvdb


def smax(a, b, k):
    """Where two shapes overlap, with the edge between them rounded by about k."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k * 0.25


def smin(a, b, k):
    return -smax(-a, -b, k)


def step(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def poly(p, q, pts, r=0.0):
    """Signed distance to a flat outline, its corners rounded by r."""
    if r:
        n = len(pts)
        # pull each side in by r, so that growing the outline again by r restores its size
        sides = []
        area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        for i in range(n):
            a, b = np.array(pts[i], float), np.array(pts[(i + 1) % n], float)
            e = (b - a) / np.linalg.norm(b - a)
            nrm = np.array((-e[1], e[0])) * np.sign(area)
            sides.append((a + nrm * r, e))
        pts = []
        for i in range(n):
            (a, e), (b, g) = sides[i - 1], sides[i]
            t = np.linalg.solve(np.array((e, -g)).T, b - a)[0]
            pts.append(a + e * t)
    a, b = np.roll(pts, 1, axis=0), np.asarray(pts, float)
    (ax, ay), (bx, by) = a.T, b.T
    ex, ey = bx - ax, by - ay
    p, q = np.broadcast_arrays(p, q)
    q = q[..., None]
    wx, wy = p[..., None] - ax, q - ay
    t = np.minimum(np.maximum((wx * ex + wy * ey) / (ex * ex + ey * ey), 0), 1)
    d = np.sqrt(((wx - ex * t) ** 2 + (wy - ey * t) ** 2).min(-1))
    crossed = ((q >= ay) != (q >= by)) & ((ex * wy > ey * wx) == (by > ay))
    return np.where(crossed.sum(-1) % 2, -d, d) - r


def _gradient(f, v, e=0.0012):
    g = np.empty_like(v)
    for i in range(3):
        a, b = v.copy(), v.copy()
        a[:, i] += e
        b[:, i] -= e
        g[:, i] = (f(*a.T) - f(*b.T)) / (2 * e)
    return g


def _surface(f, lo, hi, h):
    """Points and quads of the surface f = 0 inside a box, on a grid of size h."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    shape = [len(a) for a in ax]
    field = np.empty(shape, np.float32)
    # Most of the box is far from any surface: try the middle of each block first, and
    # only fill the block in when the surface could pass through it.
    n, reach = 14, 14 * h * 0.87 * 1.7
    starts = [np.arange(0, k, n) for k in shape]
    mid = f(*(a[np.minimum(s + n // 2, len(a) - 1)].reshape(r) for a, s, r in zip(ax, starts, ((-1, 1, 1), (1, -1, 1), (1, 1, -1)))))
    for (i, j, k), m in np.ndenumerate(np.broadcast_to(mid, [len(s) for s in starts])):
        x, y, z = (slice(q * n, q * n + n) for q in (i, j, k))
        if abs(m) > reach + 3 * h:
            field[x, y, z] = np.sign(m) * 3 * h
        else:
            field[x, y, z] = np.clip(f(ax[0][x, None, None], ax[1][None, y, None], ax[2][None, None, z]), -3 * h, 3 * h)
    grid = openvdb.FloatGrid(3 * h)
    grid.copyFromArray(field)
    v, q = grid.convertToQuads(0.0)
    v = v.astype(float) * h + np.array([a[0] for a in ax])
    for _ in range(2):
        g = _gradient(f, v)
        move = -f(*v.T)[:, None] * g / np.maximum((g * g).sum(1), 0.2)[:, None]
        v += np.clip(move, -0.5 * h, 0.5 * h)
    g = _gradient(f, v)
    n = g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
    q = q.astype(np.int64)
    face = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    back = (face * n[q].mean(1)).sum(1) < 0
    q[back] = q[back][:, ::-1]
    return v, n, q


def solid(kit, f, lo, hi, h, m, parent, name, keep=None, marks=None, loc=(0, 0, 0)):
    """Mesh a shape. `keep` trims it to where keep(x, y, z) < 0, for lenses and glass.
    `marks` are named formulas stored on the points, for the paint to draw lines with."""
    v, n, q = _surface(f, lo, hi, h)
    if keep is not None:
        real = np.abs(f(*v.T)) < 0.25 * h  # not the lid where the shape runs out of its box
        q = q[((keep(*v.T) < 0) & real)[q].all(1)]
        used = np.unique(q)
        back = np.zeros(len(v), np.int64)
        back[used] = np.arange(len(used))
        v, n, q = v[used], n[used], back[q]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(q.size)
    me.loops.foreach_set("vertex_index", q.astype(np.int32).ravel())
    me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    for key, fn in (marks or {}).items():
        a = me.attributes.new(key, "FLOAT", "POINT")
        a.data.foreach_set("value", np.broadcast_to(fn(*v.T), len(v)).astype(np.float32))
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool))
    me.normals_split_custom_set_from_vertices(n.astype(np.float32))
    o = kit.add(me, name, m, parent, loc, smooth=False)
    return o
