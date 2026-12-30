"""Sheets of paper stood up like a picture on a desk, for quote and certificate."""


def sheet(kit, parent, w, h, loc=(0, 0, 0), curl=0.0, name="page"):
    """One sheet of paper, front on -Y, standing on `loc`; only its lower right corner lifts, by `curl`."""
    nx, nz = 24, 30
    v = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, t = i / nx, j / nz
            lift = curl * max(0, u + (0.8 - t) * 0.5 - 1.15) ** 2 / 0.0625
            v.append(((u - 0.5) * w, -lift, t * h))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    return kit.add(kit.mesh(name, v, f), name, "paper", parent, loc)


def bar(kit, parent, x, z, w, h=0.0032, y=0.0, m="steel"):
    """A grey bar standing in for a printed line; x is its left end."""
    ink = {"steel": kit.colour_mat("ink_soft", "#B4BAC5", 0.8), "dark": kit.colour_mat("ink_dark", "#5A6275", 0.8)}[m]
    kit.box((w, 0.0002, h), (x + w / 2, y, z), ink, parent, 0, base=False, name="line")
