"""Small modelling + baking kit. Every prop is built from bmesh primitives that
carry vertex colours, so one material bakes a whole set into one atlas."""
import bpy, bmesh, math, random, os
from mathutils import Matrix, Vector, Euler

TAU = math.tau


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def rrect(w, d, r, seg=6):
    """Rounded rectangle outline, plus a flag telling whether a point is on a corner."""
    pts = []
    r = max(r, 0.001)
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
        for i in range(seg + 1):
            a = (a0 + i / seg) * math.pi / 2
            pts.append((cx * (w / 2 - r) + r * math.cos(a), cy * (d / 2 - r) + r * math.sin(a)))
    return pts


class Group:
    """One exported node. Geometry is authored in world space; origin is the pivot."""

    all = []

    def __init__(self, name, origin=(0, 0, 0), density=1.0):
        self.name, self.origin, self.density = name, Vector(origin), density
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.float_color.new("Col")
        self.xf = Matrix.Identity(4)
        Group.all.append(self)

    def at(self, loc=(0, 0, 0), rz=0, s=1):
        """Set a local frame for the primitives that follow."""
        self.xf = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Scale(s, 4)
        return self

    def add(self, tmp, col, m=None, emit=0.0):
        m = self.xf @ (m or Matrix.Identity(4))
        flip = m.to_3x3().determinant() < 0
        vm = {v: self.bm.verts.new(m @ v.co) for v in tmp.verts}
        fn = col if callable(col) else None
        c = None if fn else lin(col)
        for f in tmp.faces:
            vs = [vm[v] for v in f.verts]
            if flip:
                vs.reverse()
            try:
                nf = self.bm.faces.new(vs)
            except ValueError:
                continue
            nf.smooth = True
            for l in nf.loops:
                k = fn(l.vert.co) if fn else c
                l[self.col] = (*k, 1.0 - emit)
        tmp.free()

    def box(self, size, loc=(0, 0, 0), col="#ffffff", bev=0.02, rot=(0, 0, 0), seg=2, emit=0, base=True):
        """loc is the centre of the bottom face when base=True, else the centre."""
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1)
        bmesh.ops.scale(t, vec=size, verts=t.verts)
        if bev:
            bmesh.ops.bevel(t, geom=t.edges[:], offset=min(bev, min(size) * 0.45), segments=seg, profile=0.5, affect="EDGES")
        z = Matrix.Translation((0, 0, size[2] / 2)) if base else Matrix.Identity(4)
        self.add(t, col, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ z, emit)

    def lathe(self, prof, loc=(0, 0, 0), col="#ffffff", seg=20, rot=(0, 0, 0), emit=0, scale=(1, 1, 1)):
        t = bmesh.new()
        rings = []
        for r, z in prof:
            if r < 1e-4:
                rings.append([t.verts.new((0, 0, z))])
            else:
                rings.append([t.verts.new((r * math.cos(TAU * i / seg), r * math.sin(TAU * i / seg), z)) for i in range(seg)])
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    t.faces.new((a[0], b[j], b[i]))
                elif len(b) == 1:
                    t.faces.new((a[i], a[j], b[0]))
                else:
                    t.faces.new((a[i], a[j], b[j], b[i]))
        if len(rings[0]) > 1:
            t.faces.new(rings[0][::-1])
        if len(rings[-1]) > 1:
            t.faces.new(rings[-1])
        self.add(t, col, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1)), emit)

    def cyl(self, r, h, loc=(0, 0, 0), col="#ffffff", r2=None, seg=20, bev=0.015, rot=(0, 0, 0), emit=0):
        r2 = r if r2 is None else r2
        b = min(bev, h * 0.4, max(r, r2) * 0.5)
        p = [(max(r - b, 0), 0), (r, b)] if r > b else [(r, 0)]
        p += [(r2, h - b), (max(r2 - b, 0), h)] if r2 > b else [(r2, h)]
        self.lathe(p, loc, col, seg, rot, emit)

    def ball(self, r, loc=(0, 0, 0), col="#ffffff", scale=(1, 1, 1), seg=14, rot=(0, 0, 0), emit=0, lump=0):
        t = bmesh.new()
        if lump:
            bmesh.ops.create_icosphere(t, subdivisions=3, radius=r)
            rnd = random.Random(int(loc[0] * 977 + loc[1] * 331 + r * 1000))
            seeds = [(Vector([rnd.uniform(-1, 1) for _ in range(3)]).normalized(), rnd.uniform(-lump, lump)) for _ in range(9)]
            for v in t.verts:
                n = v.co.normalized()
                v.co *= 1 + sum(k * max(0, n.dot(s)) ** 5 for s, k in seeds)
        else:
            bmesh.ops.create_uvsphere(t, u_segments=seg, v_segments=max(6, seg // 2 + 1), radius=r)
        self.add(t, col, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1)), emit)

    def prism(self, poly, depth, loc=(0, 0, 0), col="#ffffff", bev=0.012, rot=(0, 0, 0), emit=0, holes=()):
        """2D outline in the XZ plane, extruded towards -Y by depth."""
        t = bmesh.new()
        front = [t.verts.new((x, -depth, z)) for x, z in poly]
        back = [t.verts.new((x, 0, z)) for x, z in poly]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]]))
        if area < 0:
            front.reverse(); back.reverse()
        ff = t.faces.new(front)
        t.faces.new(back[::-1])
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            t.faces.new((front[j], front[i], back[i], back[j]))
        if bev:
            bmesh.ops.bevel(t, geom=list(ff.edges), offset=bev, segments=2, profile=0.5, affect="EDGES")
        bmesh.ops.triangulate(t, faces=[f for f in t.faces if len(f.verts) > 4])
        self.add(t, col, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), emit)

    def tube(self, pts, r, col="#ffffff", seg=8, emit=0, closed=False, side=None):
        t = bmesh.new()
        pts = [Vector(p) for p in pts]
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            a = pts[i - 1] if (i or closed) else p
            b = pts[(i + 1) % n] if (i < n - 1 or closed) else p
            d = (b - a).normalized()
            up = Vector(side) if side else Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
            s = d.cross(up).normalized()
            u = s.cross(d)
            rr = r(i / (n - 1)) if callable(r) else r
            rings.append([t.verts.new(p + (s * math.cos(TAU * k / seg) + u * math.sin(TAU * k / seg)) * rr) for k in range(seg)])
        for i in range(n if closed else n - 1):
            a, b = rings[i], rings[(i + 1) % n]
            for k in range(seg):
                j = (k + 1) % seg
                t.faces.new((a[k], a[j], b[j], b[k]))
        if not closed:
            t.faces.new(rings[0][::-1]); t.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(t, faces=t.faces[:])
        self.add(t, col, None, emit)

    def loft(self, w, d, r, prof, loc=(0, 0, 0), col="#ffffff", cap=(True, True), corner=None, seg=6):
        """Rounded-rectangle loft through (inset, z) steps. corner=(colour, zmin, zmax) paints corner caps."""
        base = lin(col) if isinstance(col, str) else col
        t = bmesh.new()
        cl = t.loops.layers.float_color.new("c")
        rings = []
        for ins, z in prof:
            rings.append([t.verts.new((x, y, z)) for x, y in rrect(w - 2 * ins, d - 2 * ins, r - ins, seg)])
        n = len(rings[0])
        cc = lin(corner[0]) if corner else None
        faces = []
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                f = t.faces.new((a[i], a[j], b[j], b[i]))
                iscorner = i % (seg + 1) != seg
                z = (a[i].co.z + b[i].co.z) / 2
                k = cc if (corner and iscorner and corner[1] <= z <= corner[2]) else base
                for l in f.loops:
                    l[cl] = (*k, 1)
        for ok, ring in ((cap[0], rings[0][::-1]), (cap[1], rings[-1])):
            if ok:
                f = t.faces.new(ring)
                for l in f.loops:
                    l[cl] = (*base, 1)
        m = self.xf @ Matrix.Translation(loc)
        vm = {v: self.bm.verts.new(m @ v.co) for v in t.verts}
        for f in t.faces:
            nf = self.bm.faces.new([vm[v] for v in f.verts])
            nf.smooth = True
            for l, o in zip(nf.loops, f.loops):
                l[self.col] = o[cl]
        t.free()

    def surf(self, fn, u, v, col, emit=0):
        """Grid surface: fn(i/u, j/v) -> point."""
        t = bmesh.new()
        g = [[t.verts.new(fn(i / u, j / v)) for j in range(v + 1)] for i in range(u + 1)]
        for i in range(u):
            for j in range(v):
                t.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        self.add(t, col, None, emit)

    def text(self, s, size, loc, col, rot=(math.pi / 2, 0, 0), depth=0.01, font=None):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, "CENTER", "CENTER"
        cu.resolution_u = 3
        if font:
            cu.font = bpy.data.fonts.load(font)
        o = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(o)
        me = o.to_mesh()
        t = bmesh.new(); t.from_mesh(me)
        self.add(t, col, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4())
        bpy.data.objects.remove(o)

    def build(self, mat):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.translate(self.bm, vec=-self.origin, verts=self.bm.verts)
        self.bm.to_mesh(me); self.bm.free()
        me.set_sharp_from_angle(angle=math.radians(38))
        me.materials.append(mat)
        o = bpy.data.objects.new(self.name, me)
        o.location = self.origin
        o["density"] = self.density
        bpy.context.scene.collection.objects.link(o)
        return o


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Group.all = []
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU"
    s.view_settings.view_transform = "Standard"
    s.cycles.max_bounces = 6
    s.cycles.sample_clamp_indirect = 3
    return s


def clay(name, size=2048):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.75
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 7; noise.inputs["Detail"].default_value = 5
    geo = N.new("ShaderNodeNewGeometry")
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    rng = N.new("ShaderNodeMapRange"); rng.inputs["To Min"].default_value = 0.86; rng.inputs["To Max"].default_value = 1.12
    L.new(noise.outputs[0], rng.inputs["Value"])
    mul = N.new("ShaderNodeVectorMath"); mul.operation = "SCALE"
    L.new(a.outputs["Color"], mul.inputs[0]); L.new(rng.outputs["Result"], mul.inputs["Scale"])
    L.new(mul.outputs[0], bsdf.inputs["Base Color"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    L.new(a.outputs["Alpha"], inv.inputs[1])
    L.new(a.outputs["Color"], bsdf.inputs["Emission Color"]); L.new(inv.outputs[0], bsdf.inputs["Emission Strength"])
    img = bpy.data.images.new(name, size, size, float_buffer=True)
    t = N.new("ShaderNodeTexImage"); t.image = img
    N.active = t
    return m, img


def sun(rot, strength, col, angle=0.12):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = strength; d.color = lin(col); d.angle = angle
    o = bpy.data.objects.new("sun", d); o.rotation_euler = [math.radians(x) for x in rot]
    bpy.context.scene.collection.objects.link(o)
    return o


def area(loc, target, size, power, col, kind="AREA"):
    d = bpy.data.lights.new("area", kind); d.energy = power; d.color = lin(col)
    if kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new("area", d); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def sky(col, strength):
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value = (*lin(col), 1); b.inputs[1].default_value = strength
    bpy.context.scene.world = w
    return b


def cull(objs, tilts=(0,)):
    """Drop faces no camera on the site can see (always in front, never below)."""
    views = [Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in (-0.95, -0.6, -0.3, 0, 0.3, 0.6, 0.95) for e in (0.0, 0.3, 0.7, 1.1)]
    for o in objs:
        rots = [Matrix.Rotation(t, 3, "X") for t in tilts] if o.name.startswith("lid") else [Matrix.Identity(3)]
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        bad = [f for f in bm.faces if all((r @ f.normal).dot(v) < 0.02 for r in rots for v in views)]
        bmesh.ops.delete(bm, geom=bad, context="FACES")
        bm.to_mesh(o.data); bm.free()


def unwrap(objs):
    vl = bpy.context.view_layer
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.select_set(True)
    vl.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0.2, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objs:
        k = o["density"]
        uv = o.data.uv_layers.active.data
        for l in uv:
            l.uv = l.uv * k
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=0.0012, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(objs, samples, clear):
    """Bake through one joined copy: a single BVH build instead of one per prop."""
    s = bpy.context.scene
    s.cycles.samples = samples
    bm = bmesh.new()
    dg = bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update()
    for o in objs:
        me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new("joined"); bm.to_mesh(me); bm.free()
    me.materials.append(objs[0].data.materials[0])
    j = bpy.data.objects.new("joined", me); s.collection.objects.link(j)
    was = [o.hide_render for o in objs]
    for o in objs:
        o.hide_render = True
    bpy.ops.object.select_all(action="DESELECT")
    j.select_set(True); bpy.context.view_layer.objects.active = j
    b = s.render.bake
    b.use_pass_glossy = False; b.use_pass_transmission = False
    bpy.ops.object.bake(type="COMBINED", use_clear=clear, pass_filter={"EMIT", "DIRECT", "INDIRECT", "COLOR", "DIFFUSE"}, margin=6)
    bpy.data.objects.remove(j)
    for o, h in zip(objs, was):
        o.hide_render = h


def save(img, path):
    """Linear float buffer -> sRGB PNG."""
    s = bpy.context.scene
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    img.save_render(path, scene=s)


def export(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        while o.data.materials:
            o.data.materials.pop()
        for n in [a.name for a in o.data.color_attributes]:
            o.data.color_attributes.remove(o.data.color_attributes[n])
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_normals=False, export_materials="NONE", export_animations=False, export_yup=True)


def preview(path, loc, target, lens=40, res=(1200, 800), samples=48):
    s = bpy.context.scene
    c = bpy.data.cameras.new("c"); c.lens = lens
    o = bpy.data.objects.new("c", c); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(o); s.camera = o
    s.render.resolution_x, s.render.resolution_y = res
    s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
