"""The four objects in the work section, each acting out what the work changed.
blender -b -P blender/fixes.py -- <name> <outdir> [seconds ...]
Every clip starts and ends finished: it comes undone, then puts itself right."""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from kit import *

FPS, SECONDS, SIZE = 30, 2.0, 720
INK, CREAM, CORAL = "#232c45", "#fff3dc", "#ee5f4f"
AMBER, TEAL, YELLOW, LILAC = "#f29a2e", "#1f8f9b", "#ffc24a", "#a891ea"


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def spring(x, over=1.6):
    x = min(1, max(0, x)) - 1
    return 1 + (over + 1) * x**3 + over * x**2


def undone(t, out=0.1, back=0.9, dur=0.45, over=1.6):
    """0 while finished, 1 while undone."""
    if t < back:
        return ease((t - out) / 0.45)
    return 1 - spring((t - back) / dur, over)


def hop(t, at, h, dur=0.3):
    x = (t - at) / dur
    return h * 4 * x * (1 - x) if 0 < x < 1 else 0


def slab(g, w, h, r, d, x=0, y=0, z=0, col="#ffffff", rot=(0, 0, 0), bev=0.02, seg=6):
    """Rounded plate facing the camera, centred on x and z."""
    g.prism(rrect(w, h, r, seg), d, (x, y, z), col, bev, rot)


def tick(s):
    """Outline of a check mark about 2s wide."""
    p = [(-1, 0.05), (-0.62, 0.42), (-0.25, 0.05), (0.62, 0.92), (1, 0.54), (-0.25, -0.71)]
    return [(x * s, z * s) for x, z in p]


def hold(name, objs, tilt=0, turn=0, loc=(0, 0, 0)):
    """Lean finished objects back as one thing."""
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.rotation_euler, e.location = (math.radians(tilt), 0, math.radians(turn)), loc
    return e


def put(o, d=(0, 0, 0), rot=(0, 0, 0), s=1):
    o.location = Vector(o["home"]) + Vector(d)
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = (max(s, 1e-4),) * 3


def leadlane(build):
    C = (0, 0, 1.42)
    w = Group("watch", (0, 0, 0))
    face = (math.pi / 2, 0, 0)
    w.lathe([(0, -0.24), (0.9, -0.24), (1.1, -0.17), (1.2, -0.02), (1.2, 0.1), (1.13, 0.2), (1.02, 0.24), (0.97, 0.2), (0.96, 0.12), (0, 0.12)], C, AMBER, 72, face)
    w.lathe([(0, 0), (0.955, 0), (0.955, 0.02), (0, 0.02)], (0, -0.12, 1.42), CREAM, 72, face)
    for i in range(12):
        a, big = TAU * i / 12, i % 3 == 0
        w.box((0.085 if big else 0.05, 0.03, 0.2 if big else 0.11), (0.8 * math.sin(a), -0.15, 1.42 + 0.8 * math.cos(a)), INK, 0.01, (0, a, 0), base=False)
    w.cyl(0.15, 0.2, (0, 0, 2.58), "#c9761c", seg=28)
    w.cyl(0.25, 0.24, (0, 0, 2.76), CORAL, seg=36, bev=0.06)
    for s in (-1, 1):
        a = s * 0.72
        w.cyl(0.13, 0.26, (1.16 * math.sin(a), 0, 1.42 + 1.16 * math.cos(a)), "#c9761c", seg=24, bev=0.04, rot=(0, a, 0))
    h = Group("hand", (0, -0.2, 1.42))
    h.prism([(-0.055, -0.24), (0.055, -0.24), (0.035, 0.7), (0, 0.76), (-0.035, 0.7)], 0.04, (0, -0.2, 1.42), INK, 0.01)
    h.cyl(0.12, 0.07, (0, -0.2, 1.42), INK, seg=28, rot=face)
    p = Group("phone", (0.95, -1.15, 0))
    p.at((0.78, -1.3, 0.0), math.radians(17))
    arc = [(x, 0, 0.36 + 0.24 * (1 - (x / 0.75) ** 2)) for x in [-0.74 + 1.48 * i / 28 for i in range(29)]]
    p.tube(arc, 0.165, INK, 24)
    for s in (-1, 1):
        p.lathe([(0, 0), (0.24, 0), (0.33, 0.05), (0.34, 0.16), (0.27, 0.32), (0.14, 0.42), (0, 0.44)], (s * 0.78, 0, 0.02), INK, 32)
        p.lathe([(0.345, 0.1), (0.36, 0.13), (0.345, 0.16)], (s * 0.78, 0, 0.02), CORAL, 32)
    p.at()
    cord = []
    for i in range(241):
        k = i / 240
        cx, cy = -0.22 - 1.25 * k, -1.52 + 0.28 * math.sin(k * 3.4) + 0.12 * k
        a = k * TAU * 15
        cord.append((cx + 0.03 * math.sin(a), cy + 0.085 * math.cos(a), 0.11 + 0.085 * math.sin(a)))
    p.tube(cord, 0.027, INK, 8)
    o = build()
    e = hold("lean", [o["watch"], o["hand"]], -10, -14, (-0.12, 0.35, 0.02))
    mat = bpy.data.materials.new("wedge"); mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin("#f7a08f"), 1); b.inputs["Roughness"].default_value = 0.7
    me = bpy.data.meshes.new("wedge"); me.materials.append(mat)
    wedge = bpy.data.objects.new("wedge", me); bpy.context.scene.collection.objects.link(wedge)
    wedge.parent = e

    def pose(t):
        a = 14 + 316 * undone(t, back=1.0, dur=0.42, over=0.55)
        put(o["hand"], rot=(0, a, 0))
        n = 90
        arc = [(0.66 * math.sin(math.radians(a * i / n)), -0.145, 1.42 + 0.66 * math.cos(math.radians(a * i / n))) for i in range(n + 1)]
        me.clear_geometry()
        me.from_pydata([(0, -0.145, 1.42)] + arc, [], [(0, i + 1, i + 2) for i in range(n)])
        me.materials.append(mat) if not me.materials else None
        shake = math.sin(t * 95) * 1.1 if 0.55 < t < 1.0 else 0
        e.rotation_euler[1] = math.radians(shake + 3 * hop(t, 1.3, 1, 0.35))
        e.location[2] = 0.02 + hop(t, 1.3, 0.06, 0.32)
        ring = math.sin(t * 80) * 1.5 if 0.45 < t < 1.0 else 0
        put(o["phone"], (0, 0, 0), (0, 0, ring))
    return pose


def personalclientcare(build):
    W, H = 1.42, 2.3
    r = Group("receipt", (0, 0, 0))
    curl = lambda z: -0.26 * max(0, (0.75 - z) / 0.75) ** 2

    def paper(u, v, y=0):
        x = (u - 0.5) * W
        zig = 0.085 * abs(((u * 9) % 1) * 2 - 1)
        z = zig * (1 - v) + v * H
        return (x, curl(z) + y, z)
    r.surf(lambda u, v: paper(u, v, -0.012), 72, 40, CREAM)
    r.surf(lambda u, v: paper(1 - u, v, 0.012), 72, 40, "#efe0c4")

    def strip(x, z, w, h, col):
        r.box((w, 0.02, h), (x, curl(z) - 0.02, z), col, 0.008, base=False)
    # a tiny camera: this one was photographed
    slab(r, 0.52, 0.36, 0.08, 0.05, -0.36, -0.01, 1.78, INK)
    r.box((0.18, 0.05, 0.08), (-0.36, -0.035, 1.985), INK, 0.015, base=False)
    r.cyl(0.125, 0.05, (-0.36, -0.05, 1.78), CREAM, seg=28, rot=(math.pi / 2, 0, 0))
    r.cyl(0.07, 0.04, (-0.36, -0.09, 1.78), INK, seg=24, rot=(math.pi / 2, 0, 0))
    for i, k in enumerate((0.72, 0.5, 0.62)):
        z = 1.38 - i * 0.2
        strip(-0.54 + k / 2, z, k, 0.065, "#c9b99b"); strip(0.45, z, 0.2, 0.065, "#c9b99b")
    strip(0, 0.7, 1.12, 0.16, CORAL)
    b = Group("slip", (0, 0, 0))
    slab(b, 2.5, 1.62, 0.14, 0.09, 0.48, 0.16, 1.0, TEAL, bev=0.03)
    slab(b, 2.3, 1.42, 0.09, 0.02, 0.48, 0.07, 1.0, "#d5efef", bev=0.006)
    b.prism([(-0.28, 0), (0.28, 0), (0, 0.2)], 0.05, (1.3, 0.05, 1.4), TEAL)
    for x in (-0.18, 0, 0.18):
        b.box((0.075, 0.05, 0.2), (1.3 + x, 0.03, 1.17), TEAL, 0.01)
    b.box((0.54, 0.05, 0.07), (1.3, 0.03, 1.08), TEAL, 0.01)
    b.box((0.62, 0.03, 0.065), (1.25, 0.045, 0.9), "#7dbcc1", 0.01, base=False)
    b.box((0.62, 0.03, 0.16), (1.25, 0.045, 0.7), CORAL, 0.01, base=False)
    # paperclip over the shared top edge
    c = Group("clip", (0.36, 0, 2.3))
    path = [(0.45, -0.1, 1.72)]

    def bend(cx, cz, rad, a0, a1, y0, y1, n=18):
        for i in range(n + 1):
            k = i / n; a = math.radians(a0 + (a1 - a0) * k)
            path.append((0.36 + cx + rad * math.cos(a), y0 + (y1 - y0) * k, 1.72 + cz + rad * math.sin(a)))
    bend(-0.04, 0.42, 0.13, 0, 180, -0.1, -0.1)
    bend(0.02, -0.42, 0.19, 180, 360, -0.1, -0.1)
    bend(-0.03, 0.62, 0.24, 0, 180, -0.1, 0.09)
    path.append((0.09, 0.09, 1.5))
    c.tube(path, 0.04, "#e2382f", 16, side=(0, 1, 0))
    o = build()
    e = hold("lean", list(o.values()), -8, -8, (-0.36, 0.2, 0.05))

    def pose(t):
        u = undone(t, out=0.22, back=0.85, dur=0.42, over=1.1)
        put(o["receipt"], (-0.42 * u, -0.1 * u, 0.1 * u), (0, -10 * u, 0))
        put(o["slip"], (0.4 * u, 0.12 * u, 0.06 * u), (0, 8 * u, 0))
        k = undone(t, out=0.08, back=1.22, dur=0.34, over=1.0)
        put(o["clip"], (0.1 * k, -0.05 * k, 0.46 * k), (0, 24 * k, 0))
        e.location[2] = 0.05 - hop(t, 1.42, 0.03, 0.25)
    return pose


def cyvalent(build):
    b = Group("back", (0, 0.2, 0))
    tab = [(-1.4, 0.0), (1.4, 0.0), (1.4, 1.86), (1.3, 1.96), (0.0, 1.96), (-0.14, 2.2), (-0.24, 2.26), (-1.24, 2.26), (-1.4, 2.12)]
    b.prism(tab, 0.09, (0, 0.24, 0.02), "#17707b", 0.03)
    f = Group("front", (0, -0.2, 0.02))
    f.prism([(x, z + 0.84) for x, z in rrect(2.86, 1.64, 0.16)], 0.1, (0, -0.2, 0.02), TEAL, 0.035)
    slab(f, 0.95, 0.3, 0.06, 0.03, -0.72, -0.29, 1.28, CREAM, bev=0.008)
    f.box((0.62, 0.02, 0.06), (-0.72, -0.325, 1.28), "#8fb9bb", 0.008, base=False)
    base = Group("spine", (0, 0, 0))
    base.box((2.8, 0.42, 0.07), (0, 0.0, 0.0), "#17707b", 0.03)
    for i, (x, y, z, tint) in enumerate(((-0.12, 0.12, 0.38, "#f6e6c8"), (0.1, 0.03, 0.24, CREAM), (-0.02, -0.06, 0.1, "#ffffff"))):
        g = Group(f"sheet{i}", (x, y, 1))
        slab(g, 2.3, 2.1, 0.06, 0.03, x, y, z + 1.1, tint, bev=0.006)
        top = z + 2.15
        g.box((0.16, 0.02, 0.16), (x - 0.86, y - 0.035, top - 0.2), (CORAL, YELLOW, TEAL)[i], 0.01, base=False)
        g.box((1.2, 0.02, 0.065), (x - 0.08, y - 0.035, top - 0.2), "#c3b79f", 0.008, base=False)
        for j in range(1, 4):
            g.box((0.16, 0.02, 0.16), (x - 0.86, y - 0.035, top - 0.2 - 0.32 * j), "#dcd0b8", 0.01, base=False)
            g.box((1.45 - 0.2 * j, 0.02, 0.065), (x + 0.02 - 0.1 * j, y - 0.035, top - 0.2 - 0.32 * j), "#d5cab3", 0.008, base=False)
    c = Group("check", (0.82, -0.32, 0.72))
    c.cyl(0.52, 0.15, (0.82, -0.32, 0.72), YELLOW, seg=56, bev=0.05, rot=(math.pi / 2, 0, 0))
    c.prism(tick(0.3), 0.07, (0.82, -0.46, 0.68), INK, 0.015)
    o = build()
    hold("lean", list(o.values()), -7, 13, (0, 0.2, 0.02))
    o["check"].parent = o["front"]
    o["check"].matrix_parent_inverse = Matrix.Translation(-Vector(o["front"]["home"]))

    def pose(t):
        u = undone(t, out=0.15, back=1.2, dur=0.4, over=1.3)
        put(o["front"], rot=(20 * u, 0, 0))
        for i in range(3):
            k = undone(t, out=0.2 + 0.05 * (2 - i), back=0.82 + 0.1 * i, dur=0.36, over=0.7)
            put(o[f"sheet{i}"], (0.16 * (i - 1) * k, 0, 0.5 * k), (0, (-9, 7, -3)[i] * k, 0))
        s = 1 - undone(t, out=0.05, back=1.45, dur=0.36, over=2.6)
        put(o["check"], (0, -0.1 * (1 - s), 0), (0, -60 * (1 - s), 0), s)
    return pose


def monkeymind(build):
    cal = Group("calendar", (0, 0, 0))
    slab(cal, 2.0, 1.9, 0.14, 0.12, 0, 0.06, 1.0, "#ffffff", bev=0.03)
    cal.prism([(x, z + 1.72) for x, z in rrect(2.0, 0.52, 0.14)], 0.16, (0, 0.07, 0), CORAL, 0.03)
    cal.box((1.7, 0.7, 0.07), (0, 0.32, 0.0), "#d8cbb6", 0.03)
    for x in (-0.55, 0.55):
        cal.tube([(x, -0.12 + 0.2 - 0.16 * math.cos(a), 1.95 + 0.17 * math.sin(a)) for a in [TAU * i / 24 for i in range(24)]], 0.045, INK, 10, closed=True)
    for i in range(5):
        for j in range(3):
            if (i, j) != (3, 1):
                slab(cal, 0.25, 0.25, 0.06, 0.03, -0.68 + 0.34 * i, -0.05, 1.2 - 0.36 * j, "#efe4d0", bev=0.008)
    d = Group("day", (0.34, -0.06, 0.84))
    slab(d, 0.5, 0.5, 0.12, 0.09, 0.34, -0.05, 0.84, TEAL, bev=0.025)
    d.prism(tick(0.155), 0.05, (0.34, -0.13, 0.82), "#ffffff", 0.01)
    spec = [  # home, width, colour, tail side, leaves towards
        ((-1.42, -0.5, 2.05), 1.25, YELLOW, 1, (-0.42, 0, 0.32), "dots"),
        ((1.4, -0.4, 2.3), 1.35, LILAC, -1, (0.42, 0, 0.3), "lines"),
        ((-1.5, -0.75, 0.75), 1.05, "#35a9a4", 1, (-0.44, 0, -0.12), "lines"),
        ((1.5, -0.8, 0.85), 1.15, "#ff8a6b", -1, (0.42, 0, -0.1), "dots"),
    ]
    for n, (h, w, col, side, _, mark) in enumerate(spec):
        x, y, z = h
        g = Group(f"bubble{n}", h)
        g.prism([(side * a, b) for a, b in ((0.02, -0.2), (w / 2 - 0.12, -0.14), (w / 2 + 0.1, -0.66))], 0.2, (x, y + 0.02, z), col, 0.03)
        slab(g, w, 0.82, 0.34, 0.26, x, y + 0.05, z, col, bev=0.07, seg=16)
        if mark == "dots":
            for i in (-1, 0, 1):
                g.ball(0.085, (x + i * 0.27, y - 0.22, z), "#ffffff", (1, 0.5, 1))
        else:
            for i, k in enumerate((0.62, 0.42)):
                slab(g, w * k, 0.1, 0.05, 0.04, x - w * (0.62 - k) / 2, y - 0.2, z + 0.12 - 0.24 * i, "#ffffff", bev=0.012)
    o = build()

    def pose(t):
        for n, (_, _, _, side, away, _) in enumerate(spec):
            k = undone(t, out=0.1 + 0.05 * n, back=0.8 + 0.09 * n, dur=0.48, over=1.9)
            bob = 0.035 * math.sin(t / SECONDS * TAU + n * 1.7) - 0.035 * math.sin(n * 1.7)
            put(o[f"bubble{n}"], (away[0] * k, 0, away[2] * k + bob), (0, -side * 13 * k, 0), 1 - 0.12 * k)
        s = 1 - undone(t, out=0.05, back=1.42, dur=0.38, over=2.6)
        put(o["day"], s=s)
        put(o["calendar"], (0, 0, hop(t, 1.18, 0.14, 0.3)))
        o["day"].location[2] += hop(t, 1.18, 0.14, 0.3)
    return pose


SCENES = dict(leadlane=leadlane, personalclientcare=personalclientcare, cyvalent=cyvalent, monkeymind=monkeymind)
VIEW = dict(leadlane=(0.98, 4.4), personalclientcare=(1.38, 4.15), cyvalent=(1.4, 4.1), monkeymind=(1.3, 5.7))

if __name__ == "__main__":
    name, out, *at = sys.argv[sys.argv.index("--") + 1 :]
    s = reset()
    mat, _ = clay("clay", 8)
    next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 0.48

    def build():
        r = {}
        for g in Group.all:
            o = g.build(mat); o["home"] = tuple(g.origin); r[g.name] = o
        return r

    pose = SCENES[name](build)
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.is_shadow_catcher = True
    sky("#fff4e6", 0.75)
    area((-4.5, -5, 7.5), (0, 0, 0.8), 3.2, 620, "#fff0d8")
    area((5, -4, 3), (0, 0, 1), 4, 110, "#dfe6ff")
    z, span = VIEW[name]
    cam = bpy.data.cameras.new("c"); cam.lens = 85; cam.sensor_width = 36
    co = bpy.data.objects.new("c", cam); s.collection.objects.link(co); s.camera = co
    dist = span * 85 / 36
    co.location = (0, -dist * math.cos(0.3), z + dist * math.sin(0.3))
    co.rotation_euler = (math.pi / 2 - 0.3, 0, 0)
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.render.film_transparent = True
    s.render.use_persistent_data = True
    s.cycles.samples = 64; s.cycles.use_denoising = True
    s.cycles.denoiser = "OPTIX"
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    frames = [round(float(a) * FPS) for a in at] or range(round(FPS * SECONDS))
    for f in frames:
        pose(f / FPS)
        s.render.filepath = os.path.join(out, name, f"{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    print("DONE", name)
