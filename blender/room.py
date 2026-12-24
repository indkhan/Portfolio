"""The desk in Saarbruecken. Baked twice: lamp light, and white screen glow that
the site tints with whatever is playing on the monitor."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

out = sys.argv[sys.argv.index("--") + 1]
mode = sys.argv[sys.argv.index("--") + 2] if len(sys.argv) > sys.argv.index("--") + 2 else "bake"
os.makedirs(out, exist_ok=True)
s = reset()
FL = -2.1
WY = 1.25

w = Group("wall", density=0.55)
wall = "#46607f"
wx0, wx1, wz0, wz1 = -4.0, -2.25, 0.75, 2.75  # window hole
for a, b, c, d in ((-7, wx0, FL, 4.6), (wx1, 7, FL, 4.6), (wx0, wx1, FL, wz0), (wx0, wx1, wz1, 4.6)):
    w.box((b - a, 0.12, d - c), ((a + b) / 2, WY + 0.06, c), wall, 0)
w.box((14, 0.05, 0.2), (0, WY - 0.02, FL), "#e9e2d2", 0.015)
f = Group("floor", density=0.4)
rnd = random.Random(2)
for i in range(16):
    f.box((14, 0.33, 0.06), (0, WY - 0.17 - i * 0.335, FL - 0.06), rnd.choice(["#a8764c", "#9c6a42", "#b3825a"]), 0.008)
f.cyl(1.9, 0.03, (0, -1.6, FL), "#e8d9bd", seg=56, bev=0.012); f.cyl(1.55, 0.034, (0, -1.6, FL), "#c4523f", seg=56, bev=0.004); f.cyl(1.4, 0.038, (0, -1.6, FL), "#e8d9bd", seg=56, bev=0.004)

# window onto the roofs
g = Group("window")
fr = "#efe9dc"
cx, cz = (wx0 + wx1) / 2, (wz0 + wz1) / 2
for x in (wx0, cx, wx1):
    g.box((0.09, 0.14, wz1 - wz0 + 0.09), (x, WY + 0.02, wz0 - 0.045), fr, 0.015)
for z in (wz0, wz0 + 1.25, wz1):
    g.box((wx1 - wx0, 0.13, 0.08), (cx, WY + 0.02, z - 0.04), fr, 0.015)
g.box((wx1 - wx0 + 0.3, 0.32, 0.07), (cx, WY - 0.1, wz0 - 0.1), fr, 0.02)
c0, c1 = lin("#24306b"), lin("#0d1335")
g.surf(lambda u, v: (-4.6 + 3 * u, WY + 1.2, 0.2 + 3 * v), 2, 12, lambda c: mix(c0, c1, max(0, min(1, (c.z - 0.6) / 2.2))))
for i in range(22):
    g.ball(rnd.uniform(0.007, 0.014), (rnd.uniform(-4.5, -1.8), WY + 1.17, rnd.uniform(1.7, 2.9)), "#ffffff", seg=6, emit=1)
g.ball(0.17, (-3.55, WY + 1.12, 2.42), "#fff3cf", seg=20, emit=1)
for i in range(7):
    x = -4.45 + i * 0.42; h = 0.55 + 0.25 * abs(math.sin(i * 2.1))
    g.box((0.4, 0.2, h), (x, WY + 0.95, 0.4), ["#2b3563", "#343f70"][i % 2], 0)
    g.prism([(-0.23, 0), (0.23, 0), (0, 0.27)], 0.22, (x, WY + 1.05, 0.4 + h), "#1f2749", 0)
    for k in range(3):
        if (i + k) % 3:
            g.box((0.07, 0.02, 0.09), (x - 0.1 + 0.1 * k, WY + 0.84, 0.5 + h * 0.55), "#ffcf70", 0, emit=0.9)
# plant on the sill
g.cyl(0.11, 0.17, (-3.55, WY - 0.12, wz0 - 0.03), "#d9764f", 0.14, 18)
for i in range(9):
    a = TAU * i / 9; r = 0.05 + 0.04 * (i % 2)
    g.ball(0.05, (-3.55 + r * math.cos(a), WY - 0.12 + r * math.sin(a), wz0 + 0.3 + 0.07 * (i % 3)), ["#4f9d5b", "#66b06c"][i % 2], (0.55, 0.55, 2.4), 10, rot=(0.4 * math.sin(a), -0.4 * math.cos(a), 0))

# desk
d = Group("desk", density=0.9)
d.box((5.0, 1.75, 0.09), (0, 0.22, -0.09), "#c98d5a", 0.03)
for x in (-2.3, 2.3):
    for y in (-0.5, 0.95):
        d.cyl(0.05, 2.0, (x, y, FL), "#2f3338", 0.065, 14)
d.box((1.0, 1.4, 0.62), (1.7, 0.25, -0.72), "#efe9dc", 0.025)
for i in range(2):
    d.box((0.9, 0.03, 0.26), (1.7, -0.46, -0.69 + i * 0.29), "#f7f3ea", 0.015); d.cyl(0.035, 0.05, (1.7, -0.47, -0.56 + i * 0.29), "#c9a45a", seg=14, rot=(math.pi / 2, 0, 0))
d.box((2.35, 0.85, 0.012), (0.12, -0.2, 0), "#2c3a52", 0.006)

# monitor
m = Group("monitor")
SW, SH, SZ, SY = 2.72, 1.53, 0.46, 0.5
m.box((SW + 0.09, 0.09, SH + 0.09), (0, SY + 0.05, SZ - 0.045), "#17191d", 0.03, seg=3)
m.box((1.2, 0.12, 0.7), (0, SY + 0.13, SZ + 0.4), "#22252a", 0.05)
m.box((0.2, 0.08, 0.8), (0, SY + 0.17, 0.05), "#b9bec4", 0.02); m.cyl(0.42, 0.03, (0, SY + 0.05, 0), "#b9bec4", seg=40)
scr = Group("screen")
scr.surf(lambda u, v: ((u - 0.5) * SW, SY - 0.002, SZ + v * SH), 1, 1, "#000000")

# keyboard, mouse, mug, notebook
k = Group("keys", density=1.1)
k.at((0.02, -0.28, 0.012), 0)
k.box((1.12, 0.4, 0.045), (0, 0, 0), "#e9e4d8", 0.02)
for r in range(4):
    for c in range(13):
        acc = (r, c) in ((0, 0), (2, 12), (1, 12))
        k.box((0.068, 0.072, 0.032), (-0.49 + c * 0.0816, 0.13 - r * 0.085, 0.045), "#f0673e" if acc else ("#fbf8f0" if (c not in (0, 12)) else "#b8c4cf"), 0.012)
k.box((0.44, 0.0, 0.0), (0, 0, 0), "#fbf8f0", 0) if False else None
k.at((0.86, -0.28, 0.012), -0.1); k.ball(0.1, (0, 0, 0.02), "#fbf8f0", (0.72, 1.1, 0.5), 18); k.box((0.012, 0.05, 0.02), (0, 0.055, 0.062), "#f0673e", 0.004)
k.at((1.36, -0.22, 0))
k.lathe([(0.1, 0), (0.115, 0.02), (0.12, 0.22), (0.108, 0.22), (0.1, 0.05), (0, 0.045)], (0, 0, 0), "#3d5af1", 24); k.cyl(0.107, 0.005, (0, 0, 0.18), "#5a3421", seg=24, bev=0)
k.tube([(0.115 + 0.07 * math.sin(math.pi * i / 8), 0, 0.05 + 0.13 * i / 8) for i in range(9)], 0.016, "#3d5af1", 8)
k.at((-1.0, -0.3, 0.0), 0.16); k.box((0.42, 0.58, 0.035), (0, 0, 0), "#e0a52f", 0.01); k.box((0.4, 0.55, 0.012), (0.005, 0, 0.034), "#fffaf0", 0.004); k.cyl(0.012, 0.5, (0.05, -0.2, 0.06), "#d4202c", seg=8, rot=(math.pi / 2, 0, 0.9))

# laptop
l = Group("laptop", density=1.1)
l.at((-1.78, 0.32, 0), 0.42)
l.box((0.98, 0.66, 0.035), (0, 0, 0), "#8e959d", 0.014); l.box((0.84, 0.28, 0.006), (0, 0.1, 0.034), "#23262b", 0.002); l.box((0.26, 0.16, 0.004), (0, -0.2, 0.034), "#7c838b", 0.002)
t = 0.24
l.box((0.98, 0.03, 0.64), (0, 0.33, 0.03), "#8e959d", 0.012, rot=(-t, 0, 0))
def on(x, z, w2, h2, c, e):  # panel detail on the tilted lid
    l.box((w2, 0.006, h2), (x, 0.312 + (z) * math.sin(t), 0.03 + z * math.cos(t)), c, 0, rot=(-t, 0, 0), emit=e)
on(0, 0.03, 0.92, 0.57, "#101626", 0.6)
cols = ["#ff9f6b", "#7fd1c7", "#c3a6ff", "#e6edf7", "#ffd57a"]
for i in range(9):
    x = -0.4 + 0.05 * (i % 3)
    for j in range(rnd.randint(1, 3)):
        ln = rnd.uniform(0.08, 0.2)
        l.box((ln, 0.004, 0.02), (x + ln / 2, 0.306 + (0.53 - i * 0.055) * math.sin(t), 0.03 + (0.53 - i * 0.055) * math.cos(t)), cols[(i + j) % 5], 0, rot=(-t, 0, 0), emit=0.9); x += ln + 0.03

# lamp
p = Group("lamp")
p.cyl(0.2, 0.035, (1.95, 0.6, 0), "#f0673e", seg=32)
p.tube([(1.95, 0.6, 0.03), (2.1, 0.62, 0.75)], 0.022, "#c9a45a", 10); p.tube([(2.1, 0.62, 0.75), (1.78, 0.4, 1.32)], 0.022, "#c9a45a", 10)
p.ball(0.045, (2.1, 0.62, 0.75), "#f0673e", seg=12)
p.lathe([(0.05, 0.16), (0.09, 0.14), (0.24, -0.06), (0.225, -0.06), (0.08, 0.12), (0, 0.12)], (1.74, 0.36, 1.3), "#f0673e", 28, rot=(0.35, 0.3, 0)); p.ball(0.07, (1.735, 0.345, 1.3), "#ffe9b8", seg=12, emit=1)

# monkey, for MonkeyMind
q = Group("monkey", (2.12, -0.12, 0), density=1.2)
q.at((2.12, -0.1, 0), 0.15, 1.0)
fur, face = "#8a5636", "#f0c79a"
q.ball(0.15, (0, 0, 0.15), fur, (1, 0.9, 1.05), 18); q.ball(0.1, (0, -0.07, 0.14), face, (0.9, 0.75, 1), 16)
q.ball(0.15, (0, -0.01, 0.4), fur, (1.05, 0.95, 0.95), 20); q.ball(0.1, (0, -0.09, 0.36), face, (1.05, 0.7, 0.7), 16)
for sx in (-1, 1):
    q.ball(0.06, (sx * 0.055, -0.115, 0.43), face, (0.9, 0.5, 1), 12); q.ball(0.018, (sx * 0.05, -0.146, 0.43), "#1c1512", seg=8)
    q.ball(0.06, (sx * 0.16, 0, 0.42), fur, (0.8, 0.5, 1), 12); q.ball(0.038, (sx * 0.17, -0.02, 0.42), face, (0.8, 0.5, 1), 10)
    q.tube([(sx * 0.12, -0.02, 0.24), (sx * 0.2, -0.08, 0.17), (sx * 0.13, -0.16, 0.13)], 0.034, fur, 10); q.ball(0.042, (sx * 0.13, -0.165, 0.13), face, seg=10)
    q.tube([(sx * 0.07, -0.05, 0.06), (sx * 0.14, -0.2, 0.05)], 0.042, fur, 10); q.ball(0.052, (sx * 0.145, -0.22, 0.055), face, (0.9, 1, 1.1), 10)
q.tube([(0.06 * math.cos(a) , -0.158, 0.345 + 0.028 * math.sin(a)) for a in [math.pi + math.pi * i / 8 for i in range(9)]], 0.006, "#5a3421", 6)

# shelf with five trophies and books
h = Group("shelf", density=0.95)
sx0, sz = 3.05, 1.62
h.box((2.3, 0.42, 0.06), (sx0, WY - 0.22, sz), "#c98d5a", 0.015)
for x in (sx0 - 0.9, sx0 + 0.9):
    h.box((0.04, 0.3, 0.2), (x, WY - 0.16, sz - 0.2), "#2f3338", 0.01)
for i, (c, kk) in enumerate([("#f2b632", 1.15), ("#c3cad1", 1.0), ("#c3cad1", 0.95), ("#c77d45", 0.86), ("#c77d45", 0.8)]):
    x = sx0 - 0.92 + i * 0.33
    h.at((x, WY - 0.24, sz + 0.06), 0, kk)
    h.box((0.2, 0.2, 0.09), (0, 0, 0), "#33231c", 0.012); h.cyl(0.03, 0.12, (0, 0, 0.09), c, 0.022, 12)
    h.lathe([(0.03, 0), (0.08, 0.05), (0.115, 0.14), (0.125, 0.24), (0.112, 0.24), (0.09, 0.12), (0, 0.06)], (0, 0, 0.19), c, 24)
    for sg in (-1, 1):
        h.tube([(sg * (0.11 + 0.06 * math.sin(math.pi * j / 8)), 0, 0.26 + 0.13 * j / 8) for j in range(9)], 0.012, c, 8)
h.at()
bx = sx0 + 0.66
for wd, ht, c, rt in ((0.08, 0.42, "#e4572e", 0), (0.1, 0.36, "#f1ead9", 0), (0.07, 0.44, "#2f9aa5", 0), (0.09, 0.39, "#e8952f", 0.14)):
    h.box((wd, 0.28, ht), (bx, WY - 0.22, sz + 0.06), c, 0.008, rot=(0, -rt, 0)); bx += wd + 0.012

# photo frames; the site puts real pictures in them
fr2 = Group("frames")
photos = []
for i, (x, z, ww, hh) in enumerate([(2.35, 0.98, 0.62, 0.44), (3.1, 1.02, 0.5, 0.6), (3.78, 0.95, 0.6, 0.44)]):
    fr2.box((ww + 0.1, 0.035, hh + 0.1), (x, WY - 0.0, z - hh / 2 - 0.05), "#f7f3ea", 0.01)
    ph = Group(f"photo{i}")
    ph.surf(lambda u, v, x=x, z=z, ww=ww, hh=hh: (x + (u - 0.5) * ww, WY - 0.04, z + (v - 0.5) * hh), 1, 1, "#ffffff")

# the suitcases, stacked and unpacked
HS = [0.46, 0.44, 0.42, 0.4, 0.38]
for i, (c, tr, kk) in enumerate([("#2f5d50", "#c98b4f", 1.0), ("#a63f4e", "#3a2430", 0.96), ("#d9527c", "#4a2036", 0.92), ("#2f9aa5", "#f1e7d4", 0.88), ("#e8952f", "#7a3420", 0.84)]):
    u = Group(f"case{i}", density=0.8)
    z = FL + sum(HS[:i])
    u.at((-3.55 + 0.05 * math.sin(i * 2), 0.25, z), 0.06 * math.sin(i * 3 + 1))
    W2, D2 = 1.75 * kk, 1.15 * kk
    hh = HS[i]
    u.loft(W2, D2, 0.16, [(0.05, 0), (0, 0.05), (0, hh * 0.6), (0.01, hh * 0.61), (0.01, hh * 0.64), (0, hh * 0.65), (0, hh - 0.05), (0.05, hh)], col=c, corner=(tr, 0, 0.14))
    for x in (-0.5, 0.5):
        u.box((0.1, D2 + 0.015, hh + 0.012), (x * kk, 0, -0.004), tr, 0.01); u.box((0.15, 0.03, 0.1), (x * kk, -D2 / 2 - 0.012, hh * 0.58), "#c9a45a", 0.012)
    u.tube([(-0.17, -D2 / 2, hh * 0.45), (-0.16, -D2 / 2 - 0.08, hh * 0.45), (0.16, -D2 / 2 - 0.08, hh * 0.45), (0.17, -D2 / 2, hh * 0.45)], 0.022, tr, 8)
# chair back, just in frame
mat, lamp_img = clay("room", 2048)
objs = {g_.name: g_.build(mat) for g_ in Group.all}
glow_img = bpy.data.images.new("glow", 1024, 1024, float_buffer=True)
amb = sky("#5f77b8", 0.42)
warm = area((1.72, 0.32, 1.22), (1.5, -0.1, 0), 0.12, 34, "#ffbe78", "POINT")
fill = area((-2.5, -5.5, 4.5), (0, 0.5, 0.5), 5, 190, "#ffd9b8")
moon = area((-3.4, 2.1, 3.0), (-1.5, -1.0, -0.5), 0.6, 45, "#9db6ff")
if mode == "preview":
    preview(os.path.join(out, "room.png"), (0.9, -5.6, 1.9), (0.25, 0, 0.75), 34)
    sys.exit()
hidden = [o for n, o in objs.items() if n == "screen" or n.startswith("photo")]
main = [o for o in objs.values() if o not in hidden]
cull(main)
unwrap(main)
for o in hidden:
    uv = o.data.uv_layers.new(name="UVMap").data
    xs = [v.co.x for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
    for lp in o.data.loops:
        v = o.data.vertices[lp.vertex_index].co
        uv[lp.index].uv = ((v.x - min(xs)) / (max(xs) - min(xs)), (v.z - min(zs)) / (max(zs) - min(zs)))
n = 24 if mode == "draft" else 220
bake(main, n, True)
save(lamp_img, os.path.join(out, "room.png"))
# second pass: only the monitor, front light plus a bias light washing the wall
for o in (warm, fill, moon):
    o.hide_render = True
amb.inputs[1].default_value = 0
nt = mat.node_tree
next(x for x in nt.nodes if x.type == "TEX_IMAGE").image = glow_img
next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 0
for lk in list(nt.links):
    if lk.to_socket.name == "Emission Strength":
        nt.links.remove(lk)
fl = area((0, SY - 0.03, SZ + SH / 2), (0, -3, SZ + SH / 2 - 0.5), 1, 60, "#ffffff"); fl.data.shape = "RECTANGLE"; fl.data.size = SW; fl.data.size_y = SH
bk = area((0, SY + 0.2, SZ + SH / 2), (0, 3, SZ + SH / 2), 1, 42, "#ffffff"); bk.data.shape = "RECTANGLE"; bk.data.size = SW * 0.95; bk.data.size_y = SH * 0.9
bake(main, n, True)
save(glow_img, os.path.join(out, "glow.png"))
export(list(objs.values()), os.path.join(out, "room.glb"))
print("DONE room", sum(len(o.data.polygons) for o in objs.values()))
