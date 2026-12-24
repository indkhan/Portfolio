"""Suitcase dioramas. blender -b -P blender/cases.py -- <case> <out dir> [preview]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

W, D, H, R = 4.3, 2.9, 0.8, 0.38
HINGE = (0, D / 2 - 0.02, H)
G0 = 0.6  # ground level inside the case
CEIL = 1.12
OPEN = math.radians(-102)
STEP = 6.4  # belt module length


def suitcase(col, trim, lining, empty=False):
    s = Group("shell", density=0.62)
    prof = [(0.16, 0.0), (0.05, 0.03), (0.0, 0.12), (0, 0.24), (0, 0.36), (0.018, 0.375), (0.018, 0.405), (0, 0.42), (0, 0.6), (0, 0.76), (0.02, H), (0.11, H), (0.13, 0.78), (0.13, 0.3)]
    s.loft(W, D, R, prof[:10], col=col, cap=(True, False), corner=(trim, 0.0, 0.25))
    s.loft(W, D, R, prof[9:12], col="#d9c7a0", cap=(False, False))
    if empty:
        s.loft(W, D, R, [(0.11, H), (0.14, 0.77), (0.17, 0.2), (0.25, 0.12)], col=lining, cap=(False, True))
    else:
        s.loft(W, D, R, [(0.11, H), (0.13, 0.78), (0.13, 0.5)], col=lining, cap=(False, True))
    lid = Group("lid", HINGE, density=0.62)
    lid.loft(W, D, R, [(0, H + 0.005), (0, 0.9), (0.018, 0.915), (0.018, 0.945), (0, 0.96), (0, 1.12), (0.05, 1.2), (0.17, 1.235)], col=col, cap=(False, True), corner=(trim, 1.1, 1.3))
    li = Group("lidin", HINGE, density=0.9)
    li.loft(W, D, R, [(0.17, CEIL), (0.13, 1.09), (0.13, 0.83), (0.11, H + 0.005), (0.0, H + 0.005)], col="#d9c7a0" if not empty else lining, cap=(False, False))
    # straps, buckles, handle
    for x in (-1.25, 1.25):
        s.box((0.24, 0.035, 0.72), (x, -D / 2 - 0.004, 0.05), trim, 0.012)
        s.box((0.24, 0.035, 0.72), (x, D / 2 + 0.004, 0.05), trim, 0.012)
        lid.box((0.24, 0.035, 0.36), (x, -D / 2 - 0.004, H + 0.02), trim, 0.012)
        lid.box((0.24, D + 0.02, 0.03), (x, 0, 1.222), trim, 0.012)
        s.box((0.34, 0.05, 0.2), (x, -D / 2 - 0.02, 0.56), "#c9a45a", 0.02)
        s.box((0.2, 0.06, 0.09), (x, -D / 2 - 0.025, 0.615), trim, 0.01)
        lid.box((0.16, 0.05, 0.12), (x, -D / 2 - 0.02, H + 0.03), "#c9a45a", 0.02)
    pts = [(-0.42, -D / 2, 0.45), (-0.42, -D / 2 - 0.12, 0.45), (-0.36, -D / 2 - 0.2, 0.45)] + [(-0.3 + 0.6 * i / 6, -D / 2 - 0.215, 0.45) for i in range(7)] + [(0.36, -D / 2 - 0.2, 0.45), (0.42, -D / 2 - 0.12, 0.45), (0.42, -D / 2, 0.45)]
    s.tube(pts, 0.05, trim, 10)
    for x in (-0.42, 0.42):
        s.box((0.16, 0.05, 0.16), (x, -D / 2 - 0.02, 0.37), "#c9a45a", 0.02)
    # belt module
    b = Group("belt", density=0.42)
    n = 8
    for i in range(n):
        x = -STEP / 2 + (i + 0.5) * STEP / n
        b.box((STEP / n + 0.05, 3.9, 0.05), (x, 0, -0.06), "#23262b", 0.018, rot=(0, math.radians(1.6), 0))
    b.box((STEP, 0.16, 0.2), (0, -2.0, -0.17), "#c3c9cf", 0)
    b.box((STEP, 0.16, 0.2), (0, 2.0, -0.17), "#c3c9cf", 0)
    b.box((STEP, 4.1, 0.6), (0, 0, -0.78), "#eef0f1", 0)
    b.box((STEP, 3.7, 0.2), (0, 0, -0.98), "#3a4047", 0)
    return s, lid, li


def lidart(li, stops):
    """Paint the lid interior as a sky; v runs from hinge (0) to the front edge (1)."""
    w, d, r = W - 0.34, D - 0.34, R - 0.17
    cs = [(p, lin(c)) for p, c in stops]

    def sky_col(co):
        v = (HINGE[1] - co.y - 0.15) / d
        for (a, ca), (b, cb) in zip(cs, cs[1:]):
            if v <= b:
                return mix(ca, cb, max(0, min(1, (v - a) / (b - a))))
        return cs[-1][1]

    def fn(u, v):
        y = d / 2 * math.cos(math.pi * v)  # rows bunch up around the rounded corners
        e = max(0, abs(y) - (d / 2 - r))
        hw = w / 2 - r + math.sqrt(max(0, r * r - e * e))
        return ((u - 0.5) * 2 * hw, y, CEIL)

    li.surf(fn, 6, 34, sky_col)
    li.loft(W, D, R, [(0.165, CEIL + 0.004), (0.17, CEIL + 0.003)], col=cs[-1][1], cap=(False, True))


def L(u, v, h=0.0):
    """Lid coordinates: u across, v up from the hinge, h towards the viewer."""
    return (u, HINGE[1] - 0.15 - v, CEIL - h)


def lid_disc(li, u, v, r, col, h=0.03, emit=0.0):
    li.cyl(r, h, L(u, v, h), col, seg=36, emit=emit)


def lid_cloud(li, u, v, s, col, h=0.06):
    for dx, dy, r in ((-0.3, 0, 0.13), (-0.12, 0.06, 0.19), (0.12, 0.03, 0.16), (0.3, 0, 0.11)):
        li.ball(r * s, L(u + dx * s, v + dy * s, h * 0.3), col, (1, 1, 0.45), 14)
    li.box((0.72 * s, 0.14 * s, h), L(u, v - 0.06 * s, h), col, 0.03)


def smooth01(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def arch(w, h, pointed=False, n=8):
    """Outline of an arched opening, foot at z=0."""
    r = w / 2
    pts = [(-r, 0), (r, 0)]
    if pointed:
        s = h - r * 1.25
        for i in range(n + 1):
            t = i / n
            pts.append((r * math.cos(t * math.pi / 2) ** 0.75 if t < 1 else 0, s + r * 1.25 * math.sin(t * math.pi / 2) ** 1.15))
        pts += [(-x, z) for x, z in reversed(pts[2:-1])]
    else:
        s = h - r
        pts += [(r * math.cos(math.pi * i / (2 * n)), s + r * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)]
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1])) > 1e-4:
            out.append(p)
    if abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    return out


ONION = [(0.86, 0), (0.98, 0.16), (1.0, 0.36), (0.93, 0.58), (0.76, 0.8), (0.5, 1.0), (0.24, 1.16), (0.08, 1.3), (0.03, 1.42)]


def onion(g, r, loc, col, gold="#d9a441", seg=24):
    g.lathe([(a * r, z * r) for a, z in ONION] + [(0, 1.44 * r)], loc, col, seg)
    x, y, z = loc
    g.cyl(0.05 * r, 0.45 * r, (x, y, z + 1.38 * r), gold, seg=8, bev=0)
    g.ball(0.09 * r, (x, y, z + 1.6 * r), gold, seg=8)


def palm(g, x, y, z, h, s=1.0, seed=0, lean=0.18):
    rnd = random.Random(seed)
    a = rnd.uniform(0, TAU)
    lx, ly = math.cos(a) * lean, math.sin(a) * lean
    pts = [(x + lx * (t / 7) ** 2, y + ly * (t / 7) ** 2, z + h * t / 7) for t in range(8)]
    g.tube(pts, lambda t: (0.055 - 0.022 * t) * s, "#8a6242", 8)
    tx, ty, tz = pts[-1]
    for i in range(9):
        b = TAU * i / 9 + rnd.uniform(-0.15, 0.15)
        ln, dr = (0.5 + rnd.uniform(-0.05, 0.08)) * s, rnd.uniform(0.24, 0.42) * s
        c = rnd.choice(["#3f8a4b", "#4c9b52", "#357a45"])
        ux, uy = math.cos(b), math.sin(b)

        def leaf(u, v, ux=ux, uy=uy, ln=ln, dr=dr):
            w = (0.085 * s) * math.sin(math.pi * min(1, u * 0.92 + 0.08)) ** 0.7
            k = (v - 0.5) * 2
            p = u * ln
            return (tx + ux * p - uy * k * w, ty + uy * p + ux * k * w, tz + 0.16 * s * math.sin(u * math.pi * 0.8) - dr * u * u - abs(k) * w * 0.55)

        g.surf(leaf, 7, 2, c)
        g.surf(lambda u, v: (lambda q: (q[0], q[1], q[2] - 0.006))(leaf(u, 1 - v)), 7, 2, "#2f6d3c")
    for i in range(4):
        b = TAU * i / 4
        g.ball(0.035 * s, (tx + math.cos(b) * 0.05 * s, ty + math.sin(b) * 0.05 * s, tz - 0.03 * s), "#c98a3a", seg=8)


def tree(g, x, y, z, s, cols, seed=1):
    rnd = random.Random(seed)
    g.cyl(0.05 * s, 0.4 * s, (x, y, z), "#7a5236", 0.035 * s, 8, 0)
    for i in range(6):
        a = TAU * i / 5
        o = 0 if i == 5 else 0.2 * s
        g.ball(rnd.uniform(0.17, 0.23) * s, (x + math.cos(a) * o, y + math.sin(a) * o, z + (0.46 + rnd.uniform(-0.03, 0.05) + (0.16 if i == 5 else 0)) * s), rnd.choice(cols), lump=0.14)


def ground(col, edge=None, name="ground"):
    g = Group(name, density=0.8)
    g.loft(W, D, R, [(0.135, 0.5), (0.135, G0 - 0.03), (0.165, G0)], col=col, cap=(False, True))
    return g


def pop(name, x, y, z=G0, **k):
    return Group("pop_" + name, (x, y, z), **k)


# ---------------------------------------------------------------- Mughalsarai
def rails(g, y, sleeper="#7a5a45"):
    g.box((3.94, 0.36, 0.03), (0, y, G0), "#b79c80", 0.01)
    for i in range(32):
        g.box((0.05, 0.28, 0.018), (-1.9 + i * 0.1226, y, G0 + 0.03), sleeper, 0.004)
    for k in (-0.08, 0.08):
        g.box((3.94, 0.018, 0.022), (0, y + k, G0 + 0.046), "#a4adb5", 0)


def mughalsarai():
    s, lid, li = suitcase("#e8952f", "#7a3420", "#f4d9b0")
    lidart(li, [(0, "#fff0c9"), (0.3, "#ffdf9e"), (0.65, "#ffc08a"), (1, "#f59a7c")])
    lid_disc(li, -0.75, 1.3, 0.5, "#fff8dc", 0.04, 0.4)
    lid_cloud(li, 1.05, 1.75, 0.9, "#fff1dc"); lid_cloud(li, 0.1, 2.0, 0.55, "#ffe2c0"); lid_cloud(li, -1.5, 1.95, 0.5, "#ffe2c0")
    # marigold garlands on the rim
    for k in range(3):
        x0 = -1.65 + 1.1 * k
        for i in range(17):
            t = i / 16
            u, v = x0 + 1.1 * t, 2.42 - 0.36 * math.sin(math.pi * t)
            li.ball(0.052, L(u, v, 0.12), ["#ff9f1c", "#ffc233"][i % 2], (1, 1, 0.8), 8)
    g = ground("#d9a070")
    rails(g, -0.98); rails(g, -0.52)
    g.box((3.7, 0.46, 0.12), (0, -0.05, G0), "#d8c3a5", 0.015)  # platform
    g.box((3.7, 0.05, 0.125), (0, -0.25, G0), "#ffd04a", 0.006)
    # station building: long, arcaded, clock in the middle
    b = pop("station", 0.1, 0.72)
    b.at((0.1, 0.72, G0))
    brick, cream = "#c9583f", "#fff0d6"
    b.box((2.3, 0.5, 0.62), (0, 0, 0), brick, 0.015)
    b.box((2.38, 0.58, 0.06), (0, 0, 0.6), cream, 0.012); b.box((2.38, 0.56, 0.04), (0, 0, 0.0), cream, 0.01)
    for i in range(10):
        x = -1.02 + i * 0.2267
        if abs(x) < 0.3:
            continue
        b.prism(arch(0.17, 0.42), 0.02, (x, -0.245, 0.04), cream, 0.005); b.prism(arch(0.12, 0.36), 0.02, (x, -0.257, 0.04), "#5b3a34", 0.003)
    for x in (-1.0, 1.0):
        b.box((0.34, 0.54, 0.86), (x, 0, 0), brick, 0.015); b.box((0.4, 0.6, 0.05), (x, 0, 0.84), cream, 0.012)
        b.prism(arch(0.15, 0.3), 0.02, (x, -0.268, 0.46), cream, 0.005); b.prism(arch(0.1, 0.24), 0.02, (x, -0.28, 0.47), "#5b3a34", 0.003)
        onion(b, 0.14, (x, 0, 0.88), cream, seg=20)
    b.box((0.56, 0.58, 1.06), (0, 0, 0), brick, 0.015); b.box((0.62, 0.64, 0.06), (0, 0, 1.03), cream, 0.015)
    b.prism(arch(0.34, 0.56), 0.02, (0, -0.288, 0.03), cream, 0.006); b.prism(arch(0.26, 0.48), 0.02, (0, -0.3, 0.03), "#5b3a34", 0.004)
    b.cyl(0.13, 0.025, (0, -0.285, 0.82), cream, seg=28, rot=(math.pi / 2, 0, 0)); b.cyl(0.108, 0.03, (0, -0.288, 0.82), "#ffffff", seg=28, rot=(math.pi / 2, 0, 0))
    b.box((0.012, 0.01, 0.085), (0, -0.322, 0.82), "#2b2b2b", 0); b.box((0.06, 0.01, 0.012), (0.028, -0.322, 0.815), "#2b2b2b", 0)
    b.cyl(0.2, 0.1, (0, 0, 1.09), cream, seg=20); onion(b, 0.2, (0, 0, 1.17), cream, seg=26)
    # platform roof
    r = pop("canopy", 0.9, -0.05)
    for x in (0.35, 0.9, 1.45):
        r.cyl(0.02, 0.5, (x, 0.0, G0 + 0.12), "#2e6f8e", seg=10, bev=0)
        for k in (-1, 1):
            r.tube([(x, 0.0, G0 + 0.5), (x, k * 0.1, G0 + 0.58)], 0.011, "#2e6f8e", 6)
    for k in (-1, 1):
        r.box((1.5, 0.22, 0.025), (0.9, k * 0.1, G0 + 0.635), "#3d8fb3" if k < 0 else "#357fa0", 0.006, rot=(k * 0.22, 0, 0))
        for i in range(12):
            r.box((0.012, 0.22, 0.03), (0.22 + i * 0.1236, k * 0.1, G0 + 0.637), "#2e6f8e", 0, rot=(k * 0.22, 0, 0))
    r.box((0.36, 0.1, 0.05), (0.62, 0.03, G0 + 0.2), "#8a5a3a", 0.01); r.box((0.36, 0.02, 0.1), (0.62, 0.07, G0 + 0.25), "#8a5a3a", 0.006)
    # the yellow board every Indian station has
    n = pop("board", -0.95, -0.02)
    for x in (-1.35, -0.55):
        n.cyl(0.022, 0.62, (x, -0.02, G0 + 0.12), "#3a3a3a", seg=10, bev=0)
    n.box((0.98, 0.04, 0.4), (-0.95, -0.03, G0 + 0.38), "#ffd21f", 0.012)
    n.text("मुग़लसराय", 0.17, (-0.95, -0.052, G0 + 0.665), "#1b1b1b", depth=0.004, font="C:/Windows/Fonts/NirmalaB.ttf" if os.path.exists("C:/Windows/Fonts/NirmalaB.ttf") else "C:/Windows/Fonts/Nirmala.ttc")
    n.text("MUGHAL SARAI", 0.125, (-0.95, -0.052, G0 + 0.475), "#1b1b1b", depth=0.004, font="C:/Windows/Fonts/arialbd.ttf")
    # footbridge over the tracks
    f = pop("bridge", 1.68, -0.5)
    for y in (0.02, -1.18):
        for x in (1.56, 1.8):
            f.box((0.035, 0.035, 0.84), (x, y, G0), "#6d7d86", 0)
    f.box((0.3, 1.32, 0.035), (1.68, -0.58, G0 + 0.8), "#8fa1ab", 0.006)
    for x in (1.54, 1.82):
        f.box((0.018, 1.32, 0.02), (x, -0.58, G0 + 0.98), "#d8502e", 0)
        for i in range(9):
            f.box((0.014, 0.014, 0.16), (x, -1.22 + i * 0.16, G0 + 0.83), "#d8502e", 0)
    # signal, water tower, trees, houses
    q = pop("signal", -1.72, -0.27)
    q.cyl(0.018, 0.95, (-1.72, -0.27, G0), "#e9e4d8", seg=8, bev=0); q.box((0.1, 0.06, 0.22), (-1.72, -0.28, G0 + 0.78), "#26282d", 0.015)
    q.ball(0.03, (-1.72, -0.315, G0 + 0.94), "#ff4a3a", seg=10); q.ball(0.03, (-1.72, -0.315, G0 + 0.85), "#4dff9a", seg=10, emit=0.9)
    w = pop("tank", -1.6, 0.85)
    for x in (-0.14, 0.14):
        for y in (-0.14, 0.14):
            w.tube([(-1.6 + x * 1.3, 0.85 + y * 1.3, G0), (-1.6 + x, 0.85 + y, G0 + 0.8)], 0.02, "#d8c3a5", 6)
    w.cyl(0.27, 0.36, (-1.6, 0.85, G0 + 0.8), "#eadbc2", seg=24, bev=0.03); w.lathe([(0.3, 0), (0, 0.13)], (-1.6, 0.85, G0 + 1.16), "#c9583f", 24)
    for i, (x, y, k) in enumerate([(-1.12, 1.0, 0.95), (1.62, 0.98, 1.0), (-1.82, 0.32, 0.6)]):
        p = pop(f"tree{i}", x, y)
        tree(p, x, y, G0, k, ["#4c8f45", "#5ea24e", "#3e7c40"], i + 2)
    p = pop("palm", 1.72, 0.45); palm(p, 1.72, 0.45, G0, 0.85, 0.85, 3)
    # express and a waiting goods train
    t = Group("anim_express", (0, -0.98, G0 + 0.06), density=1.2)
    for k, cx in enumerate((-0.92, 0.0, 0.92)):
        t.at((cx, -0.98, G0 + 0.06))
        loco = k == 2
        body = "#f0673e" if loco else "#2c62b8"
        t.box((0.86, 0.25, 0.3), (0, 0, 0.055), body, 0.03 if not loco else 0.045, seg=3)
        t.box((0.8, 0.21, 0.035), (0, 0, 0.35), "#c9ced3" if not loco else "#8d959c", 0.014)
        t.box((0.865, 0.256, 0.045), (0, 0, 0.14 if loco else 0.17), "#fff0d6" if loco else "#a9cdf0", 0.004)
        if loco:
            t.box((0.16, 0.256, 0.09), (0.3, 0, 0.23), "#22303a", 0.004); t.box((0.02, 0.19, 0.09), (0.425, 0, 0.23), "#22303a", 0.006)
            for y in (-0.08, 0.08):
                t.ball(0.02, (0.432, y, 0.12), "#fff8dc", seg=8, emit=0.7)
            t.tube([(-0.1, 0, 0.38), (0.0, 0, 0.47), (-0.1, 0, 0.55)], 0.008, "#3a3f45", 6); t.box((0.02, 0.2, 0.012), (-0.1, 0, 0.55), "#3a3f45", 0)
        else:
            for i in range(7):
                t.box((0.066, 0.264, 0.075), (-0.3 + i * 0.1, 0, 0.235), "#ffe3a3" if (i + k) % 3 else "#1d2a3d", 0, emit=0.35 if (i + k) % 3 else 0)
            for dx in (-0.385, 0.385):
                t.box((0.05, 0.262, 0.22), (dx, 0, 0.09), "#1d3f7a", 0.004)
        for dx in (-0.28, -0.15, 0.15, 0.28):
            for y in (-0.08, 0.08):
                t.cyl(0.042, 0.02, (dx, y + 0.01, 0.036), "#33363b", seg=12, rot=(math.pi / 2, 0, 0))
        t.box((0.7, 0.18, 0.05), (0, 0, 0.02), "#3a3f45", 0.01)
        if k:
            t.box((0.08, 0.14, 0.2), (-0.46, 0, 0.1), "#2c2f34", 0.01)
    # a kite for the neighbours' roof
    k = Group("anim_kite0", (0.95, 0.35, 2.45), density=1.2)
    k.at((0.95, 0.35, 2.45), 0.1)
    for a_, b_, cc in (((0, 0.22), (-0.187, 0.02), "#2aa7a0"), ((-0.187, 0.02), (0, -0.22), "#fff3d6"), ((0, -0.22), (0.187, 0.02), "#2aa7a0"), ((0.187, 0.02), (0, 0.22), "#fff3d6")):
        k.prism([(0, 0.02), a_, b_], 0.012, (0, 0, 0), cc, 0)
    k.tube([(0.02 * math.sin(j * 1.3), 0.0, -0.22 - j * 0.05) for j in range(9)], 0.006, "#7a3420", 5)
    return dict(sun=((50, 6, 30), 2.9, "#ffe0b0"), sky=("#ffe2cc", 0.8), bg="#ffc79c")


# ---------------------------------------------------------------- Delhi
def delhi():
    s, lid, li = suitcase("#d9527c", "#4a2036", "#f7d3cf")
    lidart(li, [(0, "#ffd9a0"), (0.35, "#ffb27a"), (0.7, "#f4868a"), (1, "#c8639a")])
    lid_disc(li, 0.95, 1.15, 0.52, "#fff0c4", 0.04, 0.35)
    lid_cloud(li, -1.15, 1.75, 0.9, "#ffd6cf"); lid_cloud(li, 0.35, 2.15, 0.65, "#f7b9c2"); lid_cloud(li, 1.4, 1.95, 0.5, "#ffd6cf")
    g = ground("#cf8a56")
    g.box((3.6, 0.62, 0.02), (0, -0.72, G0), "#e9c49a", 0.008)
    g.box((3.9, 0.05, 0.05), (0, -0.4, G0), "#f3ddc0", 0.01)
    for i in range(9):
        g.box((0.2, 0.035, 0.006), (-1.6 + i * 0.4, -0.72, G0 + 0.02), "#fff7e6", 0)
    g.box((1.75, 0.5, 0.025), (-0.72, -0.1, G0), "#6ea35a", 0.01)
    g.box((0.34, 0.5, 0.032), (-0.72, -0.1, G0), "#7fd0d6", 0.01)
    # Red Fort's gate
    m = pop("fort", -0.62, 0.72)
    m.at((-0.62, 0.72, G0))
    red, red2, white = "#c0523c", "#d9775a", "#fbf3e8"
    m.box((1.7, 0.34, 0.5), (0, 0.06, 0), red, 0.02)
    for i in range(13):
        m.prism(arch(0.09, 0.12, True, 5), 0.05, (-0.78 + i * 0.13, -0.08, 0.49), red2, 0)
    m.box((0.66, 0.44, 0.86), (0, 0, 0), red, 0.02)
    m.prism([(-0.23, 0), (0.23, 0), (0.23, 0.72), (-0.23, 0.72)], 0.03, (0, -0.215, 0.05), red2, 0.008)
    m.prism(arch(0.3, 0.6, True), 0.02, (0, -0.24, 0.05), "#8f3527", 0.004)
    m.prism(arch(0.17, 0.38, True), 0.02, (0, -0.255, 0.05), "#4d211b", 0.003)
    for x in (-0.42, 0.42):
        m.cyl(0.14, 0.98, (x, -0.1, 0), red, 0.125, 8, 0.005)
        for z in (0.3, 0.6, 0.94):
            m.cyl(0.15, 0.03, (x, -0.1, z), red2, seg=8)
        for k in range(6):
            q = TAU * k / 6
            m.cyl(0.012, 0.14, (x + 0.09 * math.cos(q), -0.1 + 0.09 * math.sin(q), 0.97), red2, seg=6, bev=0)
        m.cyl(0.13, 0.025, (x, -0.1, 1.11), red2, seg=12)
        onion(m, 0.105, (x, -0.1, 1.13), white, seg=16)
    for i in range(7):
        m.box((0.05, 0.05, 0.1), (-0.27 + i * 0.09, -0.12, 0.86), red2, 0.004)
        onion(m, 0.036, (-0.27 + i * 0.09, -0.12, 0.96), white, seg=10)
    m.cyl(0.01, 0.62, (0, 0.05, 0.86), "#e9e4d8", seg=6, bev=0)
    for i, c in enumerate(("#1f8a4c", "#ffffff", "#ff9a2e")):
        m.box((0.26, 0.012, 0.055), (0.14, 0.05, 1.3 + i * 0.055), c, 0)
    m.cyl(0.018, 0.004, (0.14, 0.036, 1.382), "#2b3f9e", seg=12, bev=0, rot=(math.pi / 2, 0, 0))
    # Qutub Minar
    q = pop("qutub", -1.62, 0.78)
    q.at((-1.62, 0.78, G0))
    z, r = 0.06, 0.2
    q.cyl(0.27, 0.06, (0, 0, 0), "#d9a27c", seg=16)
    for i, h in enumerate((0.72, 0.42, 0.32, 0.26, 0.2)):
        r2 = r * 0.8
        q.cyl(r, h, (0, 0, z), ["#c96f4f", "#d07f5c"][i % 2] if i < 3 else "#ead9c2", r2, 18, 0)
        for k in range(12):
            t = TAU * k / 12
            q.tube([(r * math.cos(t), r * math.sin(t), z), (r2 * math.cos(t), r2 * math.sin(t), z + h)], 0.022 * r / 0.2, ["#b85f42", "#c4704f"][i % 2] if i < 3 else "#dcc7ab", 6)
        z += h
        q.cyl(r2 + 0.05, 0.035, (0, 0, z - 0.01), "#f0d5b8", r2 + 0.065, 18); z += 0.02; r = r2 * 0.92
    q.ball(0.05, (0, 0, z), "#ead9c2", (1, 1, 0.8), 10)
    # stacked colourful houses
    rnd = random.Random(4)
    cols = ["#ef6f8e", "#38b6ab", "#ffd057", "#5a8fe0", "#f58549"]
    for k, (x, y, w, h) in enumerate([(0.62, 0.72, 0.5, 1.18), (1.12, 0.78, 0.48, 0.86), (1.62, 0.66, 0.5, 1.34), (1.0, 0.2, 0.52, 0.62), (1.56, 0.12, 0.5, 0.8)]):
        b = pop(f"house{k}", x, y)
        b.at((x, y, G0))
        b.box((w, 0.5, h), (0, 0, 0), cols[k], 0.03)
        b.box((w + 0.05, 0.55, 0.05), (0, 0, h), "#fff1dc", 0.015)
        b.box((w - 0.06, 0.42, 0.03), (0, 0, h + 0.03), "#c98662", 0.01)
        fl = max(1, int(h / 0.32))
        for f in range(fl):
            z = 0.07 + f * 0.33
            for wx in (-0.12, 0.12):
                if f == 0 and wx < 0:
                    b.prism(arch(0.15, 0.25), 0.015, (wx, -0.25, 0.0), "#6b3f2e", 0.004)
                    continue
                b.box((0.15, 0.03, 0.18), (wx, -0.255, z), "#fff6e5", 0.008)
                b.box((0.1, 0.03, 0.13), (wx, -0.263, z + 0.025), rnd.choice(["#35566b", "#2f6f73", "#7b4a3b"]), 0.004)
            if f:
                b.box((w - 0.06, 0.13, 0.025), (0, -0.3, z - 0.06), "#fff1dc", 0.008)
                for i in range(7):
                    b.cyl(0.007, 0.09, (-w / 2 + 0.05 + i * (w - 0.1) / 6, -0.355, z - 0.04), "#fff1dc", seg=6, bev=0)
                b.box((w - 0.06, 0.02, 0.018), (0, -0.355, z + 0.045), "#fff1dc", 0.004)
        if k in (0, 2, 4):
            b.cyl(0.08, 0.14, (0.1, 0.08, h + 0.08), "#2d2f36", seg=14)
            b.cyl(0.05, 0.03, (0.1, 0.08, h + 0.22), "#2d2f36", seg=12)
        if k == 3:
            for i, c in enumerate(["#ffffff", "#ef476f", "#ffd166", "#06a6a0"]):
                b.box((0.08, 0.008, 0.11), (-0.18 + i * 0.115, -0.05, h + 0.15), c, 0)
            b.box((0.5, 0.008, 0.008), (0, -0.05, h + 0.26), "#5a4a42", 0)
            for x2 in (-0.24, 0.24):
                b.cyl(0.01, 0.24, (x2, -0.05, h + 0.04), "#5a4a42", seg=6, bev=0)
        for i, c in enumerate(["#ef476f", "#ffffff"] * 3):
            if k in (1, 4):
                b.box((w / 6, 0.17, 0.014), (-w / 2 + w / 12 + i * w / 6, -0.33, 0.29), c, 0.003, rot=(0.45, 0, 0))
    # tea stall
    t = pop("chai", -1.62, -0.25)
    t.at((-1.6, -0.22, G0), 0.25)
    t.box((0.44, 0.24, 0.24), (0, 0, 0.06), "#2e8f86", 0.02)
    t.box((0.5, 0.3, 0.03), (0, 0, 0.3), "#8a5a3a", 0.01)
    for x in (-0.15, 0.15):
        t.cyl(0.07, 0.025, (x, -0.135, 0.07), "#33302e", seg=14, rot=(math.pi / 2, 0, 0))
    t.cyl(0.055, 0.08, (-0.1, 0, 0.33), "#b9bfc4", 0.045, 14); t.ball(0.045, (-0.1, 0, 0.41), "#b9bfc4", (1, 1, 0.5), 12)
    for i in range(3):
        t.cyl(0.018, 0.04, (0.06 + i * 0.06, -0.03, 0.33), "#c97a3d", 0.022, 8, 0)
    t.cyl(0.012, 0.62, (0, 0.05, 0.3), "#7a5236", seg=8, bev=0)
    for i in range(12):
        a0, a1 = TAU * i / 12, TAU * (i + 1) / 12
        c = ["#ef476f", "#fff6e5"][i % 2]
        t.surf(lambda u, v, a0=a0, a1=a1: ((u * 0.4) * math.cos(a0 + (a1 - a0) * v), 0.05 + (u * 0.4) * math.sin(a0 + (a1 - a0) * v), 0.95 - 0.2 * u ** 1.6), 4, 2, c)
        t.surf(lambda u, v, a0=a0, a1=a1: ((u * 0.4) * math.cos(a1 - (a1 - a0) * v), 0.05 + (u * 0.4) * math.sin(a1 - (a1 - a0) * v), 0.945 - 0.2 * u ** 1.6), 4, 2, "#c93b5d")
    # trees
    for i, (x, y, k) in enumerate([(0.24, 0.22, 0.7), (-1.18, 0.2, 0.55)]):
        p = pop(f"tree{i}", x, y)
        tree(p, x, y, G0, k, ["#4c8f45", "#5ea24e", "#3e7c40"], i + 2)
    # auto-rickshaw
    r = Group("anim_rickshaw", (0.3, -0.72, G0 + 0.02))
    r.at((0.3, -0.72, G0 + 0.02))
    r.box((0.56, 0.3, 0.17), (0, 0, 0.07), "#ffc928", 0.04)
    r.box((0.2, 0.26, 0.14), (0.29, 0, 0.07), "#ffc928", 0.05)
    r.box((0.54, 0.32, 0.06), (-0.03, 0, 0.48), "#2f7d4f", 0.03)
    r.box((0.05, 0.3, 0.28), (-0.27, 0, 0.22), "#2f7d4f", 0.015)
    r.box((0.16, 0.26, 0.1), (-0.17, 0, 0.22), "#4a2b22", 0.03)
    for y in (-0.14, 0.14):
        r.box((0.02, 0.02, 0.3), (0.21, y, 0.2), "#2b2b2b", 0, rot=(0, -0.18, 0))
    r.box((0.012, 0.26, 0.22), (0.225, 0, 0.26), "#bfe3e6", 0, rot=(0, -0.18, 0))
    r.ball(0.035, (0.39, 0, 0.17), "#fff6d8", seg=10, emit=0.4)
    for x, y in ((-0.18, -0.15), (-0.18, 0.15), (0.28, 0)):
        r.cyl(0.085, 0.05, (x, y + 0.025, 0.075), "#25262a", seg=18, rot=(math.pi / 2, 0, 0))
        r.cyl(0.035, 0.056, (x, y + 0.028, 0.075), "#c8ccd0", seg=12, rot=(math.pi / 2, 0, 0))
    r.ball(0.055, (0.08, 0, 0.36), "#7a4a35", seg=10); r.cyl(0.07, 0.14, (0.07, 0, 0.2), "#5a8fe0", 0.04, 10)
    # kites
    for i, (x, y, z, c, c2) in enumerate([(-1.05, 0.1, 2.5, "#ef476f", "#ffd166"), (0.35, 0.35, 2.75, "#2aa7a0", "#fff3d6"), (1.35, -0.05, 2.45, "#5a5fe0", "#ff9f1c")]):
        k = Group(f"anim_kite{i}", (x, y, z), density=1.2)
        k.at((x, y, z), 0.15 * (i - 1))
        q = 0.22
        for a, b2, cc in (((0, q), (-q * 0.85, 0.02), c), ((-q * 0.85, 0.02), (0, -q), c2), ((0, -q), (q * 0.85, 0.02), c), ((q * 0.85, 0.02), (0, q), c2)):
            k.prism([(0, 0.02), a, b2], 0.012, (0, 0, 0), cc, 0)
        k.tube([(0.02 * math.sin(j * 1.3), 0.0, -q - j * 0.05) for j in range(9)], 0.006, "#7a3420", 5)
        for j in (2, 5, 8):
            k.box((0.07, 0.008, 0.035), (0.02 * math.sin(j * 1.3), 0, -q - j * 0.05), c2, 0)
    return dict(sun=((48, 8, 28), 3.0, "#ffd9ac"), sky=("#ffd2c4", 0.75), bg="#ffc79c")


# ---------------------------------------------------------------- Tripoli
def tripoli():
    s, lid, li = suitcase("#2f9aa5", "#f1e7d4", "#dff1ee")
    lidart(li, [(0, "#e8f7f2"), (0.3, "#a9e0e6"), (0.75, "#5bbcd8"), (1, "#3a98c9")])
    lid_disc(li, -1.1, 1.85, 0.34, "#fffbe0", 0.04, 0.4)
    lid_cloud(li, 0.9, 1.9, 0.9, "#ffffff"); lid_cloud(li, 0.1, 2.2, 0.5, "#f2fbff"); lid_cloud(li, 1.5, 1.35, 0.45, "#f2fbff")
    g = ground("#efd3a0")
    # sea along the front

    def sea(u, v):
        x = -1.93 + 3.86 * u
        shore = -0.28 + 0.13 * math.sin(x * 1.9 + 0.6) + 0.05 * math.sin(x * 4.3)
        y = -1.29 + (shore + 1.29) * v
        e = max(0, abs(x) - 1.68); lim = -1.29 + 0.25 - math.sqrt(max(0, 0.0625 - e * e))
        y = max(y, lim)
        return (x, y, G0 + 0.035 + 0.018 * math.sin(x * 5 + y * 9) * (1 - v) - 0.03 * v ** 8)

    deep, shal = lin("#1f8fb3"), lin("#7fe0d6")
    g.surf(sea, 60, 16, lambda c: mix(deep, shal, max(0, min(1, (c.y + 1.25) / 1.0))) if c.y < -0.42 - 0 * c.x else mix(shal, lin("#ffffff"), 0.35))
    rnd = random.Random(3)
    for i in range(16):
        g.ball(rnd.uniform(0.03, 0.08), (rnd.uniform(-1.8, 1.8), rnd.uniform(-0.14, 0.1), G0), rnd.choice(["#d9b47c", "#e6c48f", "#c9a06a"]), (1, 1, 0.6), lump=0.2)
    stone, st2 = "#e9c48e", "#d6a970"
    # triumphal arch
    a = pop("arch", -1.15, 0.55)
    a.at((-1.15, 0.55, G0))
    out = [(-0.55, 0), (-0.55, 1.02), (0.55, 1.02), (0.55, 0), (0.24, 0)]
    inner = [(0.24 * math.cos(math.pi * i / 12), 0.5 + 0.24 * math.sin(math.pi * i / 12)) for i in range(13)]
    a.prism(out + inner + [(-0.24, 0)], 0.44, (0, 0.22, 0.06), stone, 0.015)
    a.box((1.24, 0.58, 0.06), (0, 0, 0), st2, 0.015)
    a.box((1.2, 0.54, 0.06), (0, 0, 1.08), "#f3d6a6", 0.015)
    a.box((1.02, 0.42, 0.24), (0, 0, 1.14), stone, 0.02)
    a.box((1.1, 0.5, 0.05), (0, 0, 1.38), "#f3d6a6", 0.015)
    a.prism([(-0.36, 0), (0.36, 0), (0, 0.17)], 0.05, (0, -0.21, 1.15), "#f3d6a6", 0.01)
    for x in (-0.44, 0.44):
        for y in (-0.27, 0.27):
            a.cyl(0.055, 0.86, (x, y, 0.1), "#f6dcb0", 0.047, 14)
            a.box((0.16, 0.14, 0.06), (x, y, 0.05), st2, 0.01); a.box((0.16, 0.14, 0.07), (x, y, 0.98), "#f3d6a6", 0.02)
    # broken colonnade
    for i, (x, y, h) in enumerate([(-0.36, 0.85, 1.0), (-0.1, 0.85, 1.0), (0.16, 0.85, 0.62), (-1.82, 0.05, 0.42)]):
        c = pop(f"col{i}", x, y)
        c.box((0.2, 0.2, 0.06), (x, y, G0), st2, 0.012)
        c.cyl(0.068, h, (x, y, G0 + 0.06), "#f6dcb0", 0.058, 16)
        for z in range(1, int(h / 0.25)):
            c.cyl(0.071, 0.012, (x, y, G0 + 0.06 + z * 0.25), st2, seg=16, bev=0)
        if h > 0.9:
            c.cyl(0.06, 0.07, (x, y, G0 + 0.06 + h), "#f3d6a6", 0.1, 14); c.box((0.2, 0.2, 0.04), (x, y, G0 + 0.13 + h), "#f3d6a6", 0.01)
        if i == 0:
            c.box((0.48, 0.18, 0.1), (x + 0.13, y, G0 + 0.17 + h), stone, 0.015)
    c = pop("fallen", -0.45, 0.2)
    c.cyl(0.065, 0.4, (-0.5, 0.2, G0 + 0.065), "#f6dcb0", 0.058, 14, rot=(0, math.pi / 2, 0.5))
    c.box((0.17, 0.17, 0.09), (0.02, 0.28, G0), stone, 0.015, rot=(0, 0, 0.6))
    # white houses
    w, blue = "#fdf9f0", "#2b7fb8"
    for k, (x, y, sx, sy, h, dome) in enumerate([(0.72, 0.72, 0.6, 0.6, 0.62, 1), (1.62, 0.8, 0.5, 0.5, 0.52, 1), (0.95, 0.14, 0.5, 0.4, 0.42, 0), (1.62, 0.18, 0.52, 0.46, 0.66, 0)]):
        b = pop(f"home{k}", x, y)
        b.at((x, y, G0))
        b.box((sx, sy, h), (0, 0, 0), w, 0.05)
        if dome:
            b.cyl(sx * 0.36, 0.06, (0, 0, h), w, seg=22); b.lathe([(sx * 0.33 * math.cos(t * math.pi / 16), sx * 0.33 * math.sin(t * math.pi / 16)) for t in range(9)], (0, 0, h + 0.05), "#f7efe0", 24)
        else:
            b.box((sx - 0.02, 0.04, 0.09), (0, -sy / 2 + 0.03, h), w, 0.015); b.box((0.04, sy - 0.02, 0.09), (-sx / 2 + 0.03, 0, h), w, 0.015); b.box((0.04, sy - 0.02, 0.09), (sx / 2 - 0.03, 0, h), w, 0.015)
            b.box((sx - 0.1, sy - 0.1, 0.01), (0, 0, h), "#e6d4b6", 0)
        b.prism(arch(0.15, 0.3), 0.02, (-sx * 0.18, -sy / 2 + 0.002, 0), blue, 0.005)
        b.prism(arch(0.1, 0.17), 0.02, (sx * 0.2, -sy / 2 + 0.002, h * 0.45), blue, 0.004)
        b.box((0.16, 0.05, 0.018), (sx * 0.2, -sy / 2 - 0.01, h * 0.45 - 0.02), "#e6d4b6", 0.004)
        if k == 3:
            for i in range(5):
                b.box((0.12, 0.09, 0.09 * (i + 1)), (-sx / 2 - 0.06, -0.16 + i * 0.085, 0), w, 0.01)
        if k == 2:
            for i in range(9):
                b.ball(0.05, (sx / 2 - 0.02 - (i % 3) * 0.05, -sy / 2 - 0.02, 0.12 + i * 0.035), ["#e0437a", "#f06a9b"][i % 2], seg=8)
    m = pop("minaret", 1.16, 0.95)
    m.at((1.16, 0.95, G0))
    m.box((0.28, 0.28, 1.25), (0, 0, 0), w, 0.025)
    for z in (0.85, 0.6):
        m.prism(arch(0.09, 0.18), 0.02, (0, -0.138, z), blue, 0.004)
    m.box((0.36, 0.36, 0.05), (0, 0, 1.25), "#e6d4b6", 0.015); m.cyl(0.1, 0.24, (0, 0, 1.3), w, seg=8)
    m.lathe([(0.12, 0), (0.02, 0.24), (0, 0.25)], (0, 0, 1.53), "#2f9a72", 8); m.ball(0.022, (0, 0, 1.8), "#d9a441", seg=8)
    for i, (x, y, h, k) in enumerate([(-1.78, 0.95, 1.05, 1.0), (0.38, 0.2, 0.95, 0.95), (1.86, -0.12, 0.62, 0.72), (-0.72, -0.02, 0.7, 0.75)]):
        p = pop(f"palm{i}", x, y)
        palm(p, x, y, G0, h, k, i + 5)
    # fishing boat
    b = Group("anim_boat", (0.35, -0.86, G0 + 0.05))
    b.at((0.35, -0.86, G0 + 0.02), 0.12)

    def hull(z0, k):
        return lambda u, v: ((u - 0.5) * 0.92 * (0.82 + 0.18 * v), (math.sin(math.pi * u) ** 0.6 if 0 < u < 1 else 0) * 0.17 * (0.55 + 0.45 * v) * k, z0 + v * 0.15 + 0.08 * (2 * u - 1) ** 2 * v)

    for k in (1, -1):
        b.surf(hull(0, k) if k < 0 else (lambda u, v: hull(0, 1)(1 - u, v)), 16, 3, lambda c: lin("#1d6fa5") if c.z > G0 + 0.09 else lin("#e4572e"))
        b.surf((lambda u, v: hull(0.004, 0.93)(u, v * 0.99)) if k > 0 else (lambda u, v: hull(0.004, -0.93)(1 - u, v * 0.99)), 16, 3, "#f4e3c1")
    b.surf(lambda u, v: ((u - 0.5) * 0.84, (v - 0.5) * 0.28 * (math.sin(math.pi * u) ** 0.6 if 0 < u < 1 else 0), 0.075), 14, 2, "#c98f55")
    b.box((0.05, 0.27, 0.02), (-0.14, 0, 0.13), "#8a5a3a", 0.004); b.box((0.05, 0.27, 0.02), (0.2, 0, 0.13), "#8a5a3a", 0.004)
    b.cyl(0.013, 0.82, (0.05, 0, 0.06), "#8a5a3a", seg=8, bev=0)
    sail = lambda u, v: (0.05 - 0.42 * u * (1 - v) + 0.02 * v, -0.07 * math.sin(math.pi * u) * math.sin(math.pi * v * 0.9 + 0.2), 0.2 + 0.66 * v + 0.05 * u * (1 - v))
    b.surf(lambda u, v: sail(1 - u, v), 8, 10, "#fffaf0"); b.surf(lambda u, v: (lambda q: (q[0], q[1] + 0.006, q[2]))(sail(u, v)), 8, 10, "#efe4d0")
    for i, (x, y, z) in enumerate([(-0.3, -0.35, 2.3), (0.15, -0.1, 2.5)]):
        q = Group(f"anim_gull{i}", (x, y, z), density=1.3)
        q.at((x, y, z), 0.4 + i)
        q.ball(0.045, (0, 0, 0), "#ffffff", (1.9, 0.8, 0.8), 10); q.cyl(0.012, 0.04, (0.085, 0, 0.004), "#f5a524", 0.002, 6, 0, rot=(0, math.pi / 2, 0))
        for k in (1, -1):
            for top in (True, False):
                fl = (k > 0) == top
                q.surf(lambda u, v, k=k, fl=fl, z=0.02 if top else 0.014: (0.03 - 0.07 * (v if fl else 1 - v) - 0.05 * u, k * (0.02 + 0.24 * u), z + 0.09 * math.sin(u * 2.4)), 6, 1, "#ffffff" if top else "#cfd8dd")
    return dict(sun=((42, -6, -30), 3.1, "#fff3dc"), sky=("#d5efff", 0.8), bg="#a8dfe6")


# ---------------------------------------------------------------- Jazan
def slab(g, cx, cy, r, z, h, top, side, seed, n=40, sq=1.0):
    """A terrace: wobbly outline, stone edge, planted top."""
    rnd = random.Random(seed)
    ph = [(rnd.uniform(0, TAU), rnd.uniform(0.045, 0.1)) for _ in range(4)]
    pts = []
    for i in range(n):
        a = TAU * i / n
        k = r * (1 + sum(m * math.sin((j + 2) * a + p) for j, (p, m) in enumerate(ph)))
        pts.append((max(-1.9, min(1.9, cx + k * math.cos(a))), min(1.2, cy + k * sq * math.sin(a))))
    t = bmesh.new()
    lo = [t.verts.new((x, y, z)) for x, y in pts]; hi = [t.verts.new((x, y, z + h)) for x, y in pts]
    for i in range(n):
        j = (i + 1) % n
        if (lo[i].co - lo[j].co).length > 1e-4:
            t.faces.new((lo[i], lo[j], hi[j], hi[i]))
    g.add(t, side)
    t = bmesh.new()
    c = t.verts.new((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, z + h + 0.004)); hi = [t.verts.new((x, y, z + h)) for x, y in pts]
    for i in range(n):
        j = (i + 1) % n
        if (hi[i].co - hi[j].co).length > 1e-4:
            t.faces.new((hi[i], hi[j], c))
    g.add(t, top)


def tower(g, x, y, z, h, r, seed):
    """Fayfa's round stone houses with white-trimmed windows."""
    st = ["#b98a62", "#a97a55", "#c69a70"][seed % 3]
    g.cyl(r, h, (x, y, z), st, r * 0.86, 18, 0.01)
    for i in range(int(h / 0.11)):
        g.cyl(r * (1 - 0.14 * i * 0.11 / h) + 0.004, 0.012, (x, y, z + 0.05 + i * 0.11), "#9a6d4b", seg=18, bev=0)
    g.cyl(r * 0.92, 0.04, (x, y, z + h - 0.01), "#fff4e2", seg=18)
    for lv in range(int(h / 0.24)):
        for a in (-2.15, -1.57, -0.99):
            rr = r * (1 - 0.14 * (0.12 + lv * 0.24) / h) - 0.002
            lit = (seed + lv + int(a * 10)) % 3 != 0
            q = (x + rr * math.cos(a), y + rr * math.sin(a), z + 0.1 + lv * 0.24)
            g.box((0.075, 0.03, 0.1), q, "#fff4e2", 0.004, rot=(0, 0, a + math.pi / 2)); g.box((0.045, 0.036, 0.07), (q[0], q[1], q[2] + 0.015), "#ffd277" if lit else "#4a3a4f", 0, rot=(0, 0, a + math.pi / 2), emit=0.55 if lit else 0)


def jazan():
    s, lid, li = suitcase("#a63f4e", "#3a2430", "#f0cdb8")
    lidart(li, [(0, "#ffc58a"), (0.25, "#f78d7c"), (0.55, "#a8558f"), (0.85, "#4d3a86"), (1, "#2f2a68")])
    rnd = random.Random(8)
    for i in range(26):
        li.ball(rnd.uniform(0.012, 0.022), L(rnd.uniform(-1.8, 1.8), rnd.uniform(1.55, 2.5), 0.012), "#fff6dd", seg=6, emit=0.7)
    pol = lambda cx, cy, r, a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))

    def crescent(u, v):
        p, q = pol(0, 0, 0.3, 89.7 + 248 * u), pol(0.12, 0.08, 0.25, 118 + 191 * u)
        return L(-1.15 + p[0] + (q[0] - p[0]) * v, 2.02 + p[1] + (q[1] - p[1]) * v, 0.03)

    li.surf(crescent, 28, 2, "#fff1c9", emit=0.5)
    for i in range(7):  # the Sarawat range, far off
        u = -1.5 + i * 0.5
        li.prism([(-0.42, 0), (0.42, 0), (0.05, 0.42 + 0.2 * math.sin(i * 2.4)), (-0.12, 0.3 + 0.2 * math.sin(i * 2.4))], 0.02 + 0.004 * (i % 2), L(u, 0.02, 0), ["#8d4f86", "#a05a88"][i % 2], 0, rot=(math.pi / 2, 0, 0))
    g = ground("#eebb80")

    def sea(u, v):
        x = -1.93 + 3.86 * u
        sh = -0.62 + 0.55 * smooth01((x + 0.9) / 1.7) + 0.05 * math.sin(x * 4.1)
        y = -1.29 + (sh + 1.29) * v
        e = max(0, abs(x) - 1.68)
        y = max(y, -1.04 - math.sqrt(max(0, 0.0625 - e * e)))
        return (x, y, G0 + 0.035 + 0.016 * math.sin(x * 5 + y * 9) * (1 - v) - 0.03 * v ** 8)

    deep, shal = lin("#1b6f9c"), lin("#5fd3cf")

    def seacol(c):
        sh = -0.62 + 0.55 * smooth01((c.x + 0.9) / 1.7) + 0.05 * math.sin(c.x * 4.1)
        d = (sh - c.y)
        return mix(shal, lin("#ffffff"), 0.4) if d < 0.045 else mix(shal, deep, max(0, min(1, (d - 0.05) / 0.75)))

    g.surf(sea, 70, 18, seacol)
    # terraced mountain with its tower houses
    m = Group("pop_mountain", (-0.75, 0.6, G0), density=0.9)
    greens = ["#5f9a4c", "#6eab55", "#58914a", "#7cb85e"]
    TH = 0.135
    lv = [(-0.78, 0.5, 1.1, 0.62), (-0.86, 0.6, 0.98, 0.6), (-0.8, 0.64, 0.84, 0.62), (-0.94, 0.72, 0.74, 0.62), (-1.02, 0.78, 0.62, 0.62), (-0.98, 0.82, 0.5, 0.62), (-1.1, 0.88, 0.39, 0.64), (-1.16, 0.9, 0.27, 0.7), (-1.14, 0.93, 0.15, 0.8)]
    zz = [G0 + TH * i for i in range(10)]
    for i, (x, y, r, q) in enumerate(lv):
        slab(m, x, y, r, zz[i], TH, greens[i % 4], ["#a9835d", "#b8926a"][i % 2], i + 3, sq=q)
    rnd2 = random.Random(5)
    for i, (x, y, r, q) in enumerate(lv[:-1]):  # coffee shrubs along the terrace edges
        x2, y2, r2, q2 = lv[i + 1]
        for k in range(max(3, 15 - 2 * i)):
            a = -math.pi * (0.04 + 0.92 * k / max(2, 14 - 2 * i))
            rr = (r + r2) / 2 * rnd2.uniform(0.97, 1.02)
            px, py = (x + x2) / 2 + rr * math.cos(a), (y + y2) / 2 + rr * (q + q2) / 2 * math.sin(a)
            if -1.88 < px < 1.88:
                m.ball(rnd2.uniform(0.034, 0.05), (px, py, zz[i + 1] + 0.025), rnd2.choice(["#2f7040", "#3a8048", "#46914f"]), seg=8)
    for i, (x, y, l_, h, r) in enumerate([(-0.86, 0.78, 6, 0.44, 0.12), (-0.42, 0.62, 4, 0.5, 0.12), (-1.42, 0.52, 4, 0.42, 0.115), (-0.92, 0.3, 3, 0.36, 0.105), (-0.02, 0.5, 2, 0.4, 0.11)]):
        t = pop(f"tower{i}", x, y, zz[l_])
        tower(t, x, y, zz[l_] - 0.01, h, r, i)
    # mosque and the town on the coast
    w = "#fdf6ea"
    q = pop("mosque", 0.78, 0.72)
    q.at((0.78, 0.72, G0))
    q.box((0.72, 0.52, 0.42), (0, 0, 0), w, 0.02); q.box((0.76, 0.56, 0.04), (0, 0, 0.41), "#ead7bb", 0.01)
    q.cyl(0.22, 0.08, (0, 0, 0.44), w, seg=24); onion(q, 0.225, (0, 0, 0.5), "#2f9a85", seg=28)
    for x in (-0.24, 0, 0.24):
        q.prism(arch(0.15, 0.31, True), 0.02, (x, -0.255, 0.01), "#ead7bb", 0.005); q.prism(arch(0.1, 0.25, True), 0.02, (x, -0.266, 0.01), "#ffd98e", 0.003, emit=0.35)
    n = pop("minaret", 1.27, 0.82)
    n.at((1.27, 0.82, G0))
    n.box((0.2, 0.2, 0.55), (0, 0, 0), w, 0.015); n.cyl(0.09, 0.5, (0, 0, 0.55), w, seg=8, bev=0.004); n.cyl(0.14, 0.04, (0, 0, 0.54), "#ead7bb", seg=8); n.cyl(0.13, 0.04, (0, 0, 1.0), "#ead7bb", seg=12)
    n.cyl(0.06, 0.2, (0, 0, 1.04), w, seg=10); onion(n, 0.075, (0, 0, 1.22), "#2f9a85", seg=14)
    for i, (x, y, sx, h, c) in enumerate([(1.68, 0.86, 0.42, 0.62, "#f3d9b4"), (1.66, 0.36, 0.42, 0.44, "#fdf6ea"), (0.32, 0.92, 0.34, 0.5, "#e9b98f")]):
        b = pop(f"home{i}", x, y)
        b.at((x, y, G0))
        b.box((sx, 0.38, h), (0, 0, 0), c, 0.02); b.box((sx + 0.03, 0.41, 0.045), (0, 0, h - 0.01), "#fff4e2", 0.01)
        for r in range(max(1, int(h / 0.24))):
            for xx in (-sx * 0.24, sx * 0.24):
                on = (r + i + (xx > 0)) % 2 == 0
                b.box((0.09, 0.02, 0.11), (xx, -0.186, 0.12 + r * 0.23), "#ffd277" if on else "#4a3a4f", 0.003, emit=0.6 if on else 0)
        if i == 1:  # the house with the laptop on
            b.tube([(0.1, 0.05, h + 0.02), (0.1, 0.05, h + 0.12)], 0.01, "#8d959c", 6); b.lathe([(0.0, 0), (0.07, 0.02), (0.1, 0.055)], (0.1, 0.05, h + 0.12), "#eceff1", 16, rot=(0.7, 0, 0.4))
    for i, (x, y, h, k) in enumerate([(0.36, 0.32, 0.72, 0.85), (1.22, 0.28, 0.6, 0.75), (1.88, 0.08, 0.72, 0.8), (-1.72, -0.32, 0.62, 0.75)]):
        p = pop(f"palm{i}", x, y)
        palm(p, x, y, G0, h, k, i + 21)
    for i, (x, y, k) in enumerate([(-0.42, -0.2, 0.62), (-1.0, -0.22, 0.55)]):  # mango trees
        p = pop(f"mango{i}", x, y)
        tree(p, x, y, G0, k, ["#3c7f46", "#4a9150", "#34703f"], i + 7)
        for j in range(8):
            a = TAU * j / 8
            p.ball(0.022, (x + 0.33 * k * math.cos(a), y + 0.33 * k * math.sin(a), G0 + (0.42 + 0.1 * (j % 2)) * k), "#ffae2b", (0.8, 0.8, 1.2), 6)
    # dhow
    b = Group("anim_boat", (0.6, -0.75, G0 + 0.05))
    b.at((0.6, -0.75, G0 + 0.02), -0.1, 1.05)
    hull = lambda k: lambda u, v: ((u - 0.5) * 0.92 * (0.78 + 0.22 * v), (math.sin(math.pi * u) ** 0.6 if 0 < u < 1 else 0) * 0.17 * (0.5 + 0.5 * v) * k, v * 0.15 + (0.06 + 0.1 * u) * (2 * u - 1) ** 2 * v)
    H = lambda f, k: (f if k < 0 else (lambda u, v: f(1 - u, v)))
    for k in (1, -1):
        b.surf(H(hull(k), k), 16, 3, "#8a5432"); b.surf(H((lambda kk: lambda u, v: hull(kk * 0.93)(u, v * 0.99))(k), -k), 16, 3, "#c98f55")
    b.surf(lambda u, v: ((u - 0.5) * 0.84, (v - 0.5) * 0.28 * (math.sin(math.pi * u) ** 0.6 if 0 < u < 1 else 0), 0.075), 14, 2, "#d9a066")
    b.cyl(0.013, 0.72, (0.02, 0, 0.06), "#5a3a28", seg=8, bev=0); b.tube([(-0.38, 0, 0.28), (0.02, 0, 0.72), (0.2, 0, 0.98)], 0.01, "#5a3a28", 6)
    sail = lambda u, v: (lambda px, pz: (px, -0.09 * math.sin(math.pi * u) * math.sin(math.pi * v), pz))((-0.38 + 0.58 * v) * (1 - u) + 0.3 * u, (0.28 + 0.7 * v) * (1 - u) + 0.22 * u)
    b.surf(sail, 8, 10, "#fff3dc"); b.surf(lambda u, v: (lambda q_: (q_[0], q_[1] + 0.006, q_[2]))(sail(1 - u, v)), 8, 10, "#e9d6b8")
    fur = None
    # camels
    for i, (x, y, rz, kk, z) in enumerate([(-1.2, -0.62, 0.12, 0.8, 0.02)]):
        c = Group(f"anim_camel{i}", (x, y, G0 + z))
        c.at((x, y, G0 + z - 0.01), rz, kk)
        fur = "#d9a066" if i == 0 else "#c98d56"
        c.ball(0.15, (0, 0, 0.42), fur, (1.6, 0.85, 0.85), 16); c.ball(0.1, (-0.01, 0, 0.54), fur, (1.1, 0.8, 1.05), 14)
        for lx in (-0.15, 0.15):
            for ly in (-0.065, 0.065):
                c.cyl(0.022, 0.38, (lx, ly, 0), fur, 0.034, 8, 0.004); c.ball(0.03, (lx + 0.01, ly, 0.015), "#8a5a38", (1.2, 1, 0.5), 8)
        c.tube([(0.19, 0, 0.42), (0.29, 0, 0.42), (0.34, 0, 0.5), (0.355, 0, 0.62), (0.37, 0, 0.7)], lambda t: 0.062 - 0.026 * t, fur, 10)
        c.ball(0.052, (0.41, 0, 0.72), fur, (1.6, 0.85, 0.85), 12)
        for ly in (-0.03, 0.03):
            c.ball(0.016, (0.37, ly, 0.765), fur, seg=6); c.ball(0.008, (0.425, ly * 1.35, 0.735), "#2b1d18", seg=6)
        c.tube([(-0.23, 0, 0.45), (-0.27, 0, 0.36), (-0.265, 0, 0.27)], 0.011, "#8a5a38", 6)
        c.box((0.24, 0.27, 0.03), (-0.01, 0, 0.52), "#b3263f", 0.012); c.box((0.2, 0.285, 0.13), (-0.01, 0, 0.42), "#e0a52f" if i else "#1f8a83", 0.012)
        c.box((0.14, 0.18, 0.06), (-0.01, 0, 0.61), "#7a2033", 0.02)
    return dict(sun=((56, 6, 34), 2.7, "#ffb98a"), sky=("#d3a9d6", 0.8), bg="#f0a58f")


# ---------------------------------------------------------------- Saarbruecken
def saarbruecken():
    s, lid, li = suitcase("#2f5d50", "#c98b4f", "#d8e6da")
    lidart(li, [(0, "#eef3ea"), (0.35, "#cfe0e6"), (1, "#8fb2cc")])
    lid_cloud(li, -1.15, 1.95, 1.05, "#ffffff"); lid_cloud(li, 0.3, 2.2, 0.75, "#f1f6f8"); lid_cloud(li, 1.3, 1.85, 0.95, "#ffffff"); lid_cloud(li, -0.3, 1.5, 0.5, "#f1f6f8")
    for i in range(9):  # forested hills
        li.ball(0.42, L(-1.75 + i * 0.44, 0.35 + 0.12 * math.sin(i * 1.7), 0), ["#5f8f6b", "#6f9f77", "#55835f"][i % 3], (1, 1, 0.2), 16)
    g = ground("#7fae62")

    def river(u, v):
        x = -1.99 + 3.98 * u
        yc = -0.3 + 0.12 * math.sin(x * 1.3)
        w = 0.24
        return (x, yc - w + 2 * w * v, G0 + 0.012 + 0.006 * math.sin(x * 16 + v * 5))

    d1, d2 = lin("#3f8aa6"), lin("#79bccb")
    g.surf(river, 60, 6, lambda c: mix(d1, d2, 0.5 + 0.5 * math.sin(c.x * 7 + c.y * 11)))
    for k in (-1, 1):
        g.tube([(x / 10, -0.3 + 0.12 * math.sin(x / 10 * 1.3) + k * 0.25, G0) for x in range(-19, 20)], 0.028, "#cbbf9f", 6)
    # rail line
    g.box((3.94, 0.36, 0.03), (0, -0.92, G0), "#b3a88f", 0.01)
    for i in range(32):
        g.box((0.05, 0.27, 0.018), (-1.9 + i * 0.1226, -0.92, G0 + 0.03), "#6b5140", 0.004)
    for y in (-1.0, -0.84):
        g.box((3.94, 0.018, 0.022), (0, y, G0 + 0.046), "#9aa3aa", 0)
    g.box((3.2, 0.3, 0.012), (0.2, 0.18, G0), "#d8cdb4", 0.004)
    # stone bridge
    b = pop("bridge", 0.45, -0.24)
    b.at((0.45, -0.235, G0), math.pi / 2)
    top = [(0.5 - i * 0.1, 0.2 - 0.12 * ((0.5 - i * 0.1) / 0.5) ** 2) for i in range(11)]
    low = [(-0.5, 0)] + [(-0.21 + 0.19 * (1 - math.cos(math.pi * i / 8)) / 2 * 1.0, 0.11 * math.sin(math.pi * i / 8)) for i in range(9)] + [(0.02 + 0.19 * (1 - math.cos(math.pi * i / 8)) / 2, 0.11 * math.sin(math.pi * i / 8)) for i in range(9)] + [(0.5, 0)]
    b.prism(low + top, 0.3, (0, 0.15, 0.0), "#c98f6d", 0.008)
    for y in (-0.135, 0.135):
        b.tube([(x, y, z + 0.035) for x, z in top], 0.022, "#e0b08e", 6)
    # church
    c = pop("church", -0.05, 0.86)
    c.at((-0.05, 0.86, G0))
    cream, red = "#f6e9cf", "#b5533c"
    c.box((0.5, 0.42, 0.62), (0.22, 0.02, 0), cream, 0.02)
    c.prism([(-0.27, 0), (0.27, 0), (0, 0.3)], 0.56, (0.24, 0, 0.6), "#5d6f7a", 0.01, rot=(0, 0, math.pi / 2)) if False else None
    c.at((0.17, 0.88, G0), math.pi / 2); c.prism([(-0.25, 0), (0.25, 0), (0, 0.3)], 0.56, (0, 0.28, 0.6), "#53656f", 0.01)
    c.at((-0.05, 0.86, G0))
    c.box((0.32, 0.34, 1.02), (-0.12, 0, 0), cream, 0.02)
    c.box((0.37, 0.39, 0.045), (-0.12, 0, 0.66), "#d9b48c", 0.012); c.box((0.37, 0.39, 0.05), (-0.12, 0, 1.01), "#d9b48c", 0.012)
    c.lathe([(0.21, 0), (0.19, 0.1), (0.1, 0.24), (0.075, 0.34), (0.095, 0.4), (0.03, 0.62), (0, 0.98)], (-0.12, 0, 1.05), "#4f8f84", 8)
    c.ball(0.025, (-0.12, 0, 2.05), "#e0b040", seg=8); c.box((0.012, 0.012, 0.1), (-0.12, 0, 2.06), "#e0b040", 0); c.box((0.05, 0.012, 0.012), (-0.12, 0, 2.11), "#e0b040", 0)
    c.prism(arch(0.15, 0.3), 0.02, (-0.12, -0.165, 0), "#7a4a33", 0.005); c.prism(arch(0.1, 0.2), 0.02, (-0.12, -0.165, 0.76), "#5a6b78", 0.004)
    c.cyl(0.062, 0.02, (-0.12, -0.16, 0.54), "#fffaf0", seg=20, rot=(math.pi / 2, 0, 0)); c.box((0.008, 0.01, 0.045), (-0.12, -0.185, 0.54), "#2b2b2b", 0); c.box((0.032, 0.01, 0.008), (-0.104, -0.185, 0.538), "#2b2b2b", 0)
    for x in (0.12, 0.27, 0.4):
        c.prism(arch(0.075, 0.3), 0.02, (x, -0.185, 0.18), "#7fb0c4", 0.004)
    # half-timbered houses
    beam = "#6d4630"
    for k, (x, y, w, h, wall, roof, rz) in enumerate([(-1.62, 0.78, 0.5, 0.56, "#fff4de", "#c2553a", 0), (-1.08, 0.86, 0.48, 0.7, "#f6d58e", "#a9452f", 0), (-0.6, 0.8, 0.42, 0.52, "#f2b8a0", "#c2553a", 0), (0.82, 0.84, 0.48, 0.62, "#cfe3d2", "#b84c34", 0), (1.36, 0.8, 0.5, 0.74, "#fff4de", "#a9452f", 0), (1.78, 0.42, 0.34, 0.5, "#f6d58e", "#c2553a", 0)]):
        q = pop(f"haus{k}", x, y)
        q.at((x, y, G0), rz)
        q.box((w, 0.46, h), (0, 0, 0), wall, 0.01)
        rh = w * 0.72
        q.prism([(-w / 2, 0), (w / 2, 0), (0, rh)], 0.46, (0, 0.23, h), wall, 0)
        for sgn in (-1, 1):
            ln = math.hypot(w / 2 + 0.05, rh * (w / 2 + 0.05) / (w / 2))
            ang = math.atan2(rh, w / 2)
            q.box((ln, 0.56, 0.045), (sgn * (w / 4 + 0.012), 0, h + rh / 2 + 0.0), roof, 0.01, rot=(0, sgn * ang, 0), base=False)
            for i in range(1, 6):
                t = i / 6
                q.box((0.014, 0.565, 0.055), (sgn * (w / 2 + 0.05) * t, 0, h + rh * (1 - t * (w / 2 + 0.05) / (w / 2)) + 0.004), "#8f3a27", 0, rot=(0, sgn * ang, 0), base=False)
        yb = -0.232
        for z in (0.0, h * 0.48, h - 0.02):
            q.box((w, 0.018, 0.032), (0, yb, z), beam, 0.004)
        for xx in (-w / 2 + 0.018, 0, w / 2 - 0.018):
            q.box((0.032, 0.018, h), (xx, yb, 0), beam, 0.004)
        q.box((0.026, 0.018, rh * 0.8), (0, yb, h), beam, 0.004); q.box((w * 0.5, 0.018, 0.026), (0, yb, h + rh * 0.42), beam, 0.004)
        for sgn in (-1, 1):
            q.box((0.024, 0.016, h * 0.42), (sgn * w * 0.25, yb, h * 0.52), beam, 0, rot=(0, sgn * 0.62, 0))
            q.box((0.1, 0.03, 0.12), (sgn * w * 0.25, yb, h * 0.62), "#fffaf0", 0.004); q.box((0.074, 0.034, 0.092), (sgn * w * 0.25, yb - 0.004, h * 0.62 + 0.014), "#ffd98a" if (k + sgn) % 3 else "#6d93a8", 0, emit=0.35 if (k + sgn) % 3 else 0)
            q.box((0.12, 0.05, 0.03), (sgn * w * 0.25, yb - 0.02, h * 0.62 - 0.03), "#8a5a3a", 0.006)
            for i in range(4):
                q.ball(0.018, (sgn * w * 0.25 - 0.045 + i * 0.03, yb - 0.03, h * 0.62 + 0.004), ["#e4476a", "#ffffff"][i % 2], seg=6)
        q.box((0.12, 0.026, 0.22), (-w * 0.25, yb, 0.0), "#2f5d50" if k % 2 else "#7a3a2a", 0.006)
        q.box((0.12, 0.03, 0.12), (w * 0.24, yb, 0.08), "#a9cbd8", 0.004)
        q.box((0.07, 0.09, 0.2), (w * 0.22, 0.1, h + rh * 0.55), "#a86a50", 0.008)
    # firs
    for i, (x, y, k) in enumerate([(-1.82, 0.3, 0.75), (-1.45, 0.38, 0.95), (1.1, 0.36, 0.7), (-0.75, 0.32, 0.62), (0.42, 0.42, 0.6), (-1.3, -0.62, 0.62), (1.6, -0.6, 0.72), (-0.35, -0.64, 0.5), (1.82, 1.02, 1.1), (-1.86, 1.02, 1.15), (0.48, 1.08, 1.0), (1.05, -0.62, 0.45)]):
        f = pop(f"fir{i}", x, y)
        f.cyl(0.03 * k, 0.16 * k, (x, y, G0), "#6b4a35", seg=8, bev=0)
        for j in range(4):
            f.lathe([(0.03 * k, 0.02 * k), ((0.25 - 0.05 * j) * k, -0.03 * k), ((0.24 - 0.05 * j) * k, 0.0), (0.02 * k, 0.32 * k)] if j < 3 else [((0.25 - 0.05 * j) * k, 0), (0, 0.32 * k)], (x, y, G0 + (0.16 + j * 0.2) * k), ["#2f6b4a", "#3a7a55", "#2a5f44"][(i + j) % 3], 11)
    # red regional train, two coaches
    t = Group("anim_train", (0, -0.92, G0 + 0.06), density=1.2)
    for c0x in (-0.46, 0.46):
        t.at((c0x, -0.92, G0 + 0.06))
        t.box((0.88, 0.25, 0.3), (0, 0, 0.055), "#d4202c", 0.05, seg=3)
        t.box((0.8, 0.2, 0.03), (0, 0, 0.35), "#c7ccd1", 0.012)
        t.box((0.88, 0.256, 0.03), (0, 0, 0.09), "#f4f4f2", 0.004)
        for y in (-0.122, 0.122):
            t.box((0.76, 0.014, 0.1), (0, y, 0.2), "#1f2a33", 0.004)
            for i in range(6):
                t.box((0.1, 0.018, 0.076), (-0.3 + i * 0.12, y, 0.212), "#ffe3a3", 0, emit=0.45)
            for dx in (-0.24, 0.24):
                t.box((0.09, 0.018, 0.22), (dx, y, 0.08), "#f4f4f2", 0.004); t.box((0.06, 0.022, 0.09), (dx, y, 0.19), "#1f2a33", 0)
        for dx in (-0.28, -0.14, 0.14, 0.28):
            for y in (-0.08, 0.08):
                t.cyl(0.042, 0.02, (dx, y + 0.01, 0.036), "#33363b", seg=12, rot=(math.pi / 2, 0, 0))
        t.box((0.7, 0.18, 0.05), (0, 0, 0.02), "#3a3f45", 0.01)
    t.at((0, -0.92, G0 + 0.06))
    t.box((0.08, 0.14, 0.2), (0, 0, 0.1), "#2c2f34", 0.01)
    for sgn in (-1, 1):
        t.box((0.02, 0.19, 0.12), (sgn * 0.898, 0, 0.2), "#1f2a33", 0.01)
        for y in (-0.07, 0.07):
            t.ball(0.018, (sgn * 0.898, y, 0.12), "#fff8dc", seg=8, emit=0.7)
    return dict(sun=((46, 4, 32), 2.5, "#fff0d8"), sky=("#dce9f5", 0.9), bg="#bfd8cf")


# ---------------------------------------------------------------- the empty one
def empty():
    s, lid, li = suitcase("#f1ead9", "#3d5af1", "#3d5af1", True)
    lidart(li, [(0, "#4b67f5"), (1, "#3d5af1")])
    for i in range(-3, 4):  # quilting
        for sg in (1, -1):
            pts = []
            for j in range(21):
                v = 0.06 + 2.42 * j / 20
                u = i * 0.62 + sg * (v - 1.25) * 0.5
                if abs(u) < 1.86:
                    pts.append(L(u, v, 0.0))
            if len(pts) > 2:
                li.tube(pts, 0.012, "#2f47cf", 5)
    for x in (-1.0, 1.0):
        s.box((0.12, 2.5, 0.02), (x, 0, 0.13), "#f1ead9", 0.006, rot=(0, 0, 0.0))
    s.box((0.26, 0.2, 0.05), (-1.0, 0, 0.13), "#c9a45a", 0.012); s.box((0.26, 0.2, 0.05), (1.0, 0, 0.13), "#c9a45a", 0.012)
    p = Group("anim_plane", (0, -0.1, 0.62), density=1.5)
    p.at((0, -0.1, 0.62), 0.5)
    for k in (1, -1):
        A, B, C, E = Vector((0.62, 0, 0.02)), Vector((-0.5, k * 0.44, 0.12)), Vector((-0.42, k * 0.06, 0.06)), Vector((-0.46, 0, -0.18))
        for tri, c in (((A, B, C), "#ffffff"), ((A, C, E), "#e3e8f5")):
            for o in (tri, tri[::-1]):
                t = bmesh.new(); t.faces.new([t.verts.new(v + Vector((0, 0, 0.003 if (o is tri) == (k > 0) else 0))) for v in o]); p.add(t, c)
    return dict(sun=((44, 6, 25), 2.7, "#fff4e2"), sky=("#dfe6ff", 0.85), bg="#dfe4ff")


def blank():
    """A bare stretch of belt for either side of the line-up."""
    suitcase("#ffffff", "#ffffff", "#ffffff")
    Group.all = [g for g in Group.all if g.name == "belt"]
    return dict(sun=((46, 4, 30), 2.8, "#fff8f0"), sky=("#ffffff", 0.85), bg="#ffffff")


CASES = dict(blank=blank, mughalsarai=mughalsarai, tripoli=tripoli, delhi=delhi, jazan=jazan, saarbruecken=saarbruecken, empty=empty)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :]
    name, out = argv[0], argv[1]
    mode = argv[2] if len(argv) > 2 else "bake"
    os.makedirs(out, exist_ok=True)
    reset()
    env = CASES[name]()
    mat, img = clay(name, 2048)
    objs = {g.name: g.build(mat) for g in Group.all}
    for k in ("lid", "lidin"):
        if k in objs:
            objs[k].rotation_euler.x = OPEN
    key = sun(*env["sun"])
    amb = sky(*env["sky"])
    area((-3.5, -5, 5), (0, 0, 1), 4, 160, "#ffffff")
    if mode == "preview":
        bpy.context.scene.world.node_tree.nodes  # noqa
        preview(os.path.join(out, name + ".png"), (1.0, -8.6, 4.3), (0, 0, 1.25), 46)
        sys.exit()
    L_ = list(objs.values())
    if name == "blank":
        cull(L_); unwrap(L_)
        bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.86, 0.9, 1, 1)
        key.data.color = (1, 0.97, 0.93)
        bake(L_, 220, True)
        save(img, os.path.join(out, name + ".png")); export(L_, os.path.join(out, name + ".glb"))
        sys.exit()
    import time; T = time.time()
    cull([o for o in L_ if not o.name.startswith('anim_')], (0, -0.6, -1.2, OPEN))
    unwrap(L_); print('unwrap', time.time() - T)
    bpy.context.view_layer.update()
    n = 24 if mode == "draft" else 220
    # things that move must not leave their shadow behind
    moving = [o for o in L_ if o.name.startswith("anim_")]
    for o in moving:
        o.hide_render = True
    bake([o for o in L_ if o.name not in ("lid", "belt") and o not in moving], n, True)
    for o in moving:
        o.hide_render = False
    if moving:
        bake(moving, n, False)
    # belts tile across countries, so they all share one neutral light
    key.data.color, key.data.energy = (1, 0.97, 0.93), 2.8
    key.rotation_euler = [math.radians(x) for x in (46, 4, 30)]
    amb.inputs[0].default_value, amb.inputs[1].default_value = (0.86, 0.9, 1, 1), 0.85
    bake([objs["belt"]], n, False)
    key.data.color, key.data.energy = lin(env["sun"][2]), env["sun"][1]
    amb.inputs[0].default_value, amb.inputs[1].default_value = (*lin(env["sky"][0]), 1), env["sky"][1]
    # the lid's outside is only ever seen shut, so light it shut
    for o in L_:
        if o.name.startswith(("pop_", "anim_")):
            o.hide_render = True
    for k in ("lid", "lidin"):
        objs[k].rotation_euler.x = 0
    bpy.context.view_layer.update()
    bake([objs["lid"]], n, False)
    save(img, os.path.join(out, name + ".png"))
    export(L_, os.path.join(out, name + ".glb"))
    print("DONE", name, sum(len(o.data.polygons) for o in L_))
