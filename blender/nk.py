"""Motor 3D do Norak (Blender/Cycles). Uso: blender -b -P nk.py -- spec.json

spec: {scene, p, dur, fps_r, w, h, samples, out, seed, tex_dir?, only_k?}
Gera PNGs f_0000.png... e track.json (posições 2D normalizadas de objetos rastreados).
"""
import bpy, bmesh, math, json, sys, os, random, time, traceback
from mathutils import Vector, Matrix, noise

SPEC = json.load(open(sys.argv[sys.argv.index("--") + 1]))
P = SPEC.get("p", {})
W, H = SPEC["w"], SPEC["h"]
FPSR = SPEC["fps_r"]
DUR = SPEC["dur"]
NF = max(1, int(round(DUR * FPSR)))
OUT = SPEC["out"]
RNG = random.Random(SPEC.get("seed", 1))
V = Vector
SC = None
TRACK = {}


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def iv(v, e):
    if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return lerp(v[0], v[1], e)
    return v


def vv(v, e):
    if isinstance(v, (list, tuple)) and len(v) == 2 and isinstance(v[0], (list, tuple)):
        return V(v[0]).lerp(V(v[1]), e)
    return V(v)


# ------------------------------------------------------------------ setup
def setup():
    global SC
    bpy.ops.wm.read_factory_settings(use_empty=True)
    SC = bpy.context.scene
    r = SC.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.image_settings.file_format = "PNG"
    r.use_persistent_data = True
    c = SC.cycles
    c.device = "CPU"
    c.samples = SPEC.get("samples", 32)
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 4, 2, 2
    c.transmission_bounces, c.volume_bounces, c.transparent_max_bounces = 2, 1, 8
    try:
        SC.view_settings.view_transform = "Standard"
        SC.view_settings.look = "None"
    except Exception:
        pass
    os.makedirs(OUT, exist_ok=True)


def world(color=(0, 0, 0), strength=1.0, stars=False, fog=0.0, fogcol=(0.2, 0.4, 0.5)):
    w = bpy.data.worlds.new("w")
    SC.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    surf = bg.outputs[0]
    if stars:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 260
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.0
        cr.color_ramp.elements[0].color = (1, 1, 1, 1)
        cr.color_ramp.elements[1].position = 0.07
        cr.color_ramp.elements[1].color = (0, 0, 0, 1)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 3.0
        ad = nt.nodes.new("ShaderNodeAddShader")
        L(tc.outputs["Generated"], vo.inputs["Vector"])
        L(vo.outputs["Distance"], cr.inputs["Fac"])
        L(cr.outputs["Color"], em.inputs["Color"])
        L(bg.outputs[0], ad.inputs[0])
        L(em.outputs[0], ad.inputs[1])
        surf = ad.outputs[0]
    L(surf, out.inputs["Surface"])
    if fog > 0:
        vs = nt.nodes.new("ShaderNodeVolumeScatter")
        vs.inputs["Color"].default_value = (*fogcol, 1)
        vs.inputs["Density"].default_value = fog
        L(vs.outputs[0], out.inputs["Volume"])


def sun(direction, energy=4.0, color=(1, 1, 1), angle=0.02):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy, d.color, d.angle = energy, color, angle
    o = bpy.data.objects.new("sun", d)
    SC.collection.objects.link(o)
    o.rotation_euler = V(direction).to_track_quat("-Z", "Y").to_euler()
    return o


def point(loc, energy, color=(1, 1, 1), radius=0.2):
    d = bpy.data.lights.new("pt", "POINT")
    d.energy, d.color, d.shadow_soft_size = energy, color, radius
    o = bpy.data.objects.new("pt", d)
    SC.collection.objects.link(o)
    o.location = loc
    return o


def area(loc, target, energy, size, color=(1, 1, 1)):
    d = bpy.data.lights.new("ar", "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new("ar", d)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# ------------------------------------------------------------------ materiais / malhas
_MC = {}
_MESH = {}


def mat(key, col=(0.5, 0.5, 0.5), rough=0.6, metal=0.0, emit=None, es=0.0, alpha=1.0, vcol=False, cache=True):
    if cache and key in _MC:
        return _MC[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    if cache:
        _MC[key] = m
    return m


def rock_mat(key, c1, c2, scale=3.0, bump=0.5):
    if key in _MC:
        return _MC[key]
    m = mat(key, c1, 0.85, cache=False)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = scale
    no.inputs["Detail"].default_value = 8
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c1, 1)
    cr.color_ramp.elements[1].color = (*c2, 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    L = nt.links.new
    L(tc.outputs["Object"], no.inputs["Vector"])
    L(no.outputs["Fac"], cr.inputs["Fac"])
    L(cr.outputs["Color"], b.inputs["Base Color"])
    L(no.outputs["Fac"], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    _MC[key] = m
    return m


def pmesh(kind):
    if kind in _MESH:
        return _MESH[kind]
    bm = bmesh.new()
    if kind == "sph":
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    elif kind == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=1.0, radius2=1.0, depth=1.0)
    elif kind == "cone":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=1.0, radius2=0.0, depth=1.0)
    elif kind == "box":
        bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(kind)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = kind != "box"
    _MESH[kind] = me
    return me


def ob(kind, m, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), name="o"):
    me = pmesh(kind).copy()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    o.location, o.scale, o.rotation_euler = loc, sc, rot
    return o


def seg(o, p0, p1, r, r2=None):
    d = p1 - p0
    L_ = d.length
    o.location = (p0 + p1) * 0.5
    if L_ > 1e-6:
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.scale = (r, r2 if r2 is not None else r, max(L_, 1e-4))


# ------------------------------------------------------------------ terreno
def terrain_funcs(kind, seed=3):
    s = seed * 10.13
    A = {"sea": 1.1, "grass": 2.2, "desert": 3.0, "snow": 2.0, "night": 1.6, "rock": 2.6}[kind]
    fr = {"sea": 0.05, "grass": 0.045, "desert": 0.04, "snow": 0.05, "night": 0.05, "rock": 0.06}[kind]

    def hf(x, y):
        d = math.hypot(x, y)
        flat = 0.22 + 0.78 * clamp(d / 22.0)
        return A * flat * noise.fractal(V((x * fr, y * fr, s)), 0.55, 2.0, 5)

    pal = {
        "sea": ((0.62, 0.5, 0.34), (0.86, 0.74, 0.5)),
        "grass": ((0.05, 0.22, 0.05), (0.22, 0.42, 0.08)),
        "desert": ((0.62, 0.3, 0.1), (0.9, 0.58, 0.26)),
        "snow": ((0.62, 0.72, 0.88), (0.95, 0.97, 1.0)),
        "night": ((0.015, 0.04, 0.05), (0.05, 0.1, 0.1)),
        "rock": ((0.12, 0.1, 0.09), (0.32, 0.27, 0.22)),
    }[kind]

    def cf(x, y, z):
        n = clamp(0.5 + 0.9 * noise.noise(V((x * 0.35, y * 0.35, s + 4))) + 0.4 * z / A)
        return tuple(lerp(pal[0][i], pal[1][i], n) for i in range(3))

    return hf, cf


def make_terrain(kind, size=90, n=170, seed=3):
    hf, cf = terrain_funcs(kind, seed)
    bm = bmesh.new()
    step, half = size / n, size / 2
    g = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            x, y = -half + i * step, -half + j * step
            row.append(bm.verts.new((x, y, hf(x, y))))
        g.append(row)
    for i in range(n):
        for j in range(n):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    me = bpy.data.meshes.new("terr")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for idx, v in enumerate(me.vertices):
        ca.data[idx].color = (*cf(v.co.x, v.co.y, v.co.z), 1)
    o = bpy.data.objects.new("terr", me)
    me.materials.append(mat("terr_" + kind, vcol=True, rough=0.92))
    SC.collection.objects.link(o)
    return hf, cf


def tufts(hf, n, radius, c0, c1, h=0.35, w=0.03):
    bm = bmesh.new()
    cols = []
    for i in range(n):
        a = RNG.random() * 6.2832
        r = radius * math.sqrt(RNG.random())
        x, y = r * math.cos(a), r * math.sin(a)
        z = hf(x, y)
        hh = h * RNG.uniform(0.6, 1.5)
        lx, ly = RNG.uniform(-0.12, 0.12), RNG.uniform(-0.12, 0.12)
        v0 = bm.verts.new((x - w, y, z))
        v1 = bm.verts.new((x + w, y, z))
        v2 = bm.verts.new((x + lx, y + ly, z + hh))
        bm.faces.new((v0, v1, v2))
        t = RNG.random()
        base = tuple(lerp(c0[k], c1[k], t) * 0.55 for k in range(3))
        tip = tuple(lerp(c0[k], c1[k], t) * 1.25 for k in range(3))
        cols += [base, base, tip]
    me = bpy.data.meshes.new("tufts")
    bm.to_mesh(me)
    bm.free()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for idx, c in enumerate(cols):
        ca.data[idx].color = (*c, 1)
    me.materials.append(mat("tuft", vcol=True, rough=0.8))
    o = bpy.data.objects.new("tufts", me)
    SC.collection.objects.link(o)


# ------------------------------------------------------------------ câmera
def make_camera(cs):
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    SC.collection.objects.link(co)
    SC.camera = co
    cam.lens = cs.get("lens", 35)
    cam.clip_end = 600
    cam.shift_x = cs.get("shiftx", 0.0)
    if cs.get("dof"):
        cam.dof.use_dof = True
        cam.dof.aperture_fstop = cs["dof"]
    return co


def cam_update(co, cs, k, resolve):
    e = ease(k) if cs.get("ease", True) else k
    mode = cs.get("mode", "orbit")
    if mode == "fixed":
        pos = vv(cs["pos"], e)
        look = vv(cs["look"], e)
    else:
        tg = cs.get("target", [0, 0, 0])
        c = resolve(tg) if isinstance(tg, str) else vv(tg, e)
        d, az, el = iv(cs.get("dist", 8), e), iv(cs.get("az", 0), e), iv(cs.get("el", 0.3), e)
        off = V(cs.get("off", [0, 0, 0]))
        c = c + off
        pos = c + V((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d
        look = c
    co.location = pos
    co.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
    if co.data.dof.use_dof:
        co.data.dof.focus_distance = max(0.1, (look - pos).length)


def project(co, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(SC, co, p)
    return [round(v.x, 4), round(1 - v.y, 4)]


# ------------------------------------------------------------------ caminhos e criaturas
def make_path(region, speed, seed, ground=None, z=0.0):
    r = random.Random(seed)
    cx, cy = region[0], region[1]
    ax, ay = region[2], region[3]
    w1 = speed / max(ax, 0.6) * r.uniform(0.7, 1.3)
    w2 = speed / max(ay, 0.6) * r.uniform(0.7, 1.3)
    p1, p2, p3 = r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)

    def xy(t):
        return (cx + ax * math.sin(w1 * t + p1) + 0.3 * ax * math.sin(2.3 * w1 * t + p3),
                cy + ay * math.sin(w2 * t + p2) + 0.3 * ay * math.cos(1.7 * w2 * t + p3))

    def f(t):
        x, y = xy(t)
        x2, y2 = xy(t + 0.05)
        zz = ground(x, y) if ground else z
        return V((x, y, zz)), math.atan2(y2 - y, x2 - x)
    return f


def ik2(h, f, l1, l2, pole):
    d = f - h
    dist = min(max(d.length, 1e-4), l1 + l2 - 1e-4)
    d = d.normalized()
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    hh = math.sqrt(max(l1 * l1 - a * a, 0.0))
    pd = pole - d * pole.dot(d)
    pd = pd.normalized() if pd.length > 1e-6 else V((0, 0, 1))
    return h + d * a + pd * hh


HEX = {
    "casco": dict(L=1.0, W=0.66, Hh=0.38, leg=0.85, col=(0.04, 0.12, 0.5), plates=True),
    "seis": dict(L=0.62, W=0.46, Hh=0.3, leg=0.6, col=(0.7, 0.14, 0.3), spikes=9),
    "saltador": dict(L=0.45, W=0.3, Hh=0.22, leg=0.8, col=(0.8, 0.28, 0.04)),
    "colosso": dict(L=2.8, W=1.5, Hh=1.05, leg=2.0, col=(0.16, 0.26, 0.1), tail=True, horn=True),
    "nevoa": dict(L=1.7, W=0.55, Hh=0.45, leg=1.5, col=(0.14, 0.05, 0.26), tail=True),
    "lanudo": dict(L=1.0, W=0.8, Hh=0.65, leg=0.85, col=(0.8, 0.84, 0.92), fur=True),
    "cantor": dict(L=0.8, W=0.5, Hh=0.36, leg=0.95, col=(0.02, 0.04, 0.08), glow=True),
}


class Hex:
    def __init__(self, kind, scale=1.0, eyes=1, glow_mat=None, tint=None, name="hx"):
        c = HEX[kind]
        self.kind, self.c = kind, c
        self.L, self.Wd, self.Hh, self.leg = (c[k] * scale for k in ("L", "W", "Hh", "leg"))
        self.lr = 0.045 * scale * (1.9 if kind == "colosso" else 1.0)
        col = tint or c["col"]
        mb = mat(f"hb_{kind}_{col}", col, 0.42)
        ml = mat(f"hl_{kind}_{col}", tuple(x * 0.6 for x in col), 0.5)
        self.parts = []
        L, Wd, Hh = self.L, self.Wd, self.Hh
        self.body = ob("sph", mb, sc=(L / 2, Wd / 2, Hh / 2))
        self.parts.append((self.body, V((0, 0, 0)), V((L / 2, Wd / 2, Hh / 2)), (0, 0)))
        hr = Wd * 0.42
        self._add("sph", mb, V((L * 0.52, 0, Hh * 0.12)), V((hr * 1.15, hr, hr * 0.9)))
        if eyes:
            mw = mat("eyew", (0.95, 0.95, 0.95), 0.2)
            mp = mat("eyep", (0.01, 0.01, 0.02), 0.1)
            for sd in (-1, 1):
                ex = V((L * 0.52 + hr * 0.7, sd * hr * 0.55, Hh * 0.12 + hr * 0.3))
                self._add("sph", mw, ex, V((hr * 0.3,) * 3))
                self._add("sph", mp, ex + V((hr * 0.2, 0, 0)), V((hr * 0.16,) * 3))
        if c.get("plates"):
            mpl = mat("plate", (0.7, 0.78, 0.95), 0.3, 0.4)
            for x in (-0.25, 0.0, 0.25):
                self._add("sph", mpl, V((x * L, 0, Hh * 0.36)), V((L * 0.2, Wd * 0.5, Hh * 0.2)))
        if c.get("spikes"):
            ms = mat("spike", (0.95, 0.75, 0.2), 0.4)
            for i in range(c["spikes"]):
                x = lerp(-0.4, 0.4, i / max(1, c["spikes"] - 1)) * L
                y = (-1 if i % 2 else 1) * Wd * 0.28
                self._add("cone", ms, V((x, y, Hh * 0.45)), V((0.05 * scale, 0.05 * scale, 0.26 * scale)))
        if c.get("tail"):
            self._add("cone", mb, V((-L * 0.62, 0, 0)), V((Wd * 0.3, Wd * 0.3, L * 0.55)), (0, -math.pi / 2))
        if c.get("horn"):
            self._add("cone", mat("horn", (0.85, 0.8, 0.65), 0.4), V((L * 0.62, 0, Hh * 0.55)), V((Wd * 0.1, Wd * 0.1, Wd * 0.5)))
        if c.get("fur"):
            mf = mat("fur", (0.95, 0.97, 1.0), 0.95)
            for i in range(26):
                a, b = RNG.uniform(0, 6.28), RNG.uniform(-0.2, 1.0)
                self._add("sph", mf, V((math.cos(a) * L * 0.4, math.sin(a) * Wd * 0.42, b * Hh * 0.45)), V((Wd * 0.28,) * 3))
        self.glows = []
        if c.get("glow") and glow_mat is not None:
            for i in range(9):
                x = lerp(-0.38, 0.38, i / 8) * L
                y = (-1 if i % 2 else 1) * Wd * 0.2
                self._add("sph", glow_mat, V((x, y, Hh * 0.46)), V((0.035 * scale,) * 3))
            self._add("sph", glow_mat, V((L * 0.52 + hr * 0.5, 0, Hh * 0.12 + hr * 0.75)), V((0.045 * scale,) * 3))
        # pernas
        self.legs = []
        for i in range(6):
            row, side = i // 2, (1 if i % 2 == 0 else -1)
            up, lo = ob("cyl", ml), ob("cyl", ml)
            kn, ft = ob("sph", mb), ob("sph", ml)
            self.legs.append((row, side, up, lo, kn, ft))

    def _add(self, kind, m, off, sc, tilt=(0, 0)):
        o = ob(kind, m)
        self.parts.append((o, off, sc, tilt))

    def pose(self, pos, yaw, t, speed=0.0, arms=0.0, ground=None):
        L, Wd, Hh, leg, lr = self.L, self.Wd, self.Hh, self.leg, self.lr
        R = Matrix.Rotation(yaw, 3, "Z")
        bob = 0.03 * L * math.sin(t * 5.0) if speed > 0.02 else 0.01 * L * math.sin(t * 1.5)
        base = V((pos.x, pos.y, pos.z + leg * 0.72 + Hh * 0.35 + bob))
        self.center = base.copy()
        for (o, off, sc, tilt) in self.parts:
            o.location = base + R @ off
            o.rotation_euler = (tilt[0], tilt[1], yaw)
            o.scale = sc
        stride = leg * 0.85
        freq = speed / stride if speed > 0.02 else 0.0
        for (row, side, up, lo, kn, ft) in self.legs:
            rx = (0.36, 0.0, -0.36)[row] * L
            hip = base + R @ V((rx, side * Wd * 0.32, -Hh * 0.15))
            rest = R @ V((rx * 1.15 + (0.1 * L if row == 0 else 0), side * (Wd * 0.5 + leg * 0.62), 0))
            fx, fy = pos.x + rest.x, pos.y + rest.y
            gz = ground(fx, fy) if ground else pos.z
            lift = 0.0
            xo = 0.0
            if freq > 0:
                ph = (t * freq + (0.0 if ((row % 2 == 0) == (side > 0)) else 0.5)) % 1.0
                if ph < 0.6:
                    xo = stride * (0.5 - ph / 0.6)
                else:
                    w = (ph - 0.6) / 0.4
                    xo = stride * (-0.5 + w)
                    lift = math.sin(math.pi * w) * leg * 0.35
            foot = V((fx, fy, gz)) + R @ V((xo, 0, 0)) + V((0, 0, lift))
            if row == 0 and arms > 0.01:
                wave = math.sin(t * 3.0 + side)
                tgt = hip + R @ V((0.25 * leg, side * 0.45 * leg, 0.95 * leg + 0.12 * wave))
                foot = foot.lerp(tgt, arms)
            pole = R @ V((0, side, 0)) + V((0, 0, 1.3))
            knee = ik2(hip, foot, leg * 0.62, leg * 0.62, pole)
            r = lr * (1.2 if (self.kind == "casco" and row == 0) else 1.0)
            seg(up, hip, knee, r)
            seg(lo, knee, foot, r * 0.85)
            kn.location, kn.scale = knee, (r * 1.15,) * 3
            ft.location, ft.scale = foot, (r * (1.9 if (self.kind == "casco" and row == 0) else 1.1),) * 3


class Ribbon:
    def __init__(self, n=10, scale=1.0, col=(0.8, 0.85, 0.95)):
        self.n, self.sc = n, scale
        m = mat(f"rib_{col}", col, 0.3, emit=tuple(c * 0.5 for c in col), es=0.35)
        self.segs = [ob("sph", m) for _ in range(n)]
        self.eye = ob("sph", mat("eyep", (0.01, 0.01, 0.02), 0.1))

    def pose(self, path, t, depth):
        pts = []
        for i in range(self.n):
            tt = t - i * 0.13
            p, yaw = path(tt)
            perp = V((-math.sin(yaw), math.cos(yaw), 0))
            wig = math.sin(t * 7 - i * 0.8) * 0.1 * self.sc * (i / self.n + 0.3)
            q = p + perp * wig + V((0, 0, depth + 0.1 * math.sin(tt * 1.3 + i * 0.2)))
            pts.append(q)
            r = self.sc * 0.11 * (1.0 - 0.75 * (i / self.n) ** 1.2)
            self.segs[i].location = q
            self.segs[i].scale = (r * 1.7, r, r)
            self.segs[i].rotation_euler = (0, 0, yaw)
        self.eye.location = pts[0] + V((0, 0, self.sc * 0.06))
        self.eye.scale = (self.sc * 0.03,) * 3
        self.center = pts[0]


class Fan:
    def __init__(self, base, scale=1.0, col=(0.9, 0.3, 0.5), glow=0.0):
        self.base, self.sc = base, scale
        m = mat(f"fan_{col}", col, 0.35, emit=col, es=0.15 + glow)
        ms = mat("fanstalk", tuple(c * 0.5 for c in col), 0.6)
        self.stalk = ob("cyl", ms)
        self.petals = [ob("cone", m) for _ in range(9)]
        self.ph = RNG.uniform(0, 6.28)

    def pose(self, t):
        top = self.base + V((0.04 * math.sin(t + self.ph), 0.04 * math.cos(t * 0.8 + self.ph), 0.7 * self.sc))
        seg(self.stalk, self.base, top, 0.05 * self.sc)
        for i, pt in enumerate(self.petals):
            a = lerp(-1.1, 1.1, i / 8)
            sway = 0.1 * math.sin(t * 1.5 + i + self.ph)
            tip = top + V((math.sin(a + sway) * 0.55 * self.sc, 0.02, math.cos(a + sway) * 0.55 * self.sc))
            seg(pt, top, tip, 0.06 * self.sc)
            pt.scale = (0.06 * self.sc, 0.02 * self.sc, pt.scale.z)


def weed_pose(o, base, h, t, ph):
    tip = base + V((0.25 * math.sin(t * 1.1 + ph), 0.2 * math.cos(t * 0.9 + ph), 1.0)).normalized() * h
    seg(o, base, tip, 0.05, 0.05)


# ------------------------------------------------------------------ props
def agulha(x, y, z, h):
    mt = mat("trunk", (0.12, 0.07, 0.04), 0.9)
    mg = mat("needle", (0.02, 0.16, 0.05), 0.8)
    mg2 = mat("needle2", (0.04, 0.24, 0.07), 0.8)
    tr = ob("cyl", mt, (x, y, z + h / 2), (0.22, 0.22, h))
    for i in range(6):
        f = i / 5
        rr = lerp(2.0, 0.5, f) * h / 8
        ob("cone", mg if i % 2 else mg2, (x, y, z + h * (0.3 + 0.13 * i)), (rr, rr, h * 0.28))


def fern_tree(x, y, z, h):
    mt = mat("trunk2", (0.2, 0.15, 0.08), 0.9)
    ml = mat("leaf", (0.05, 0.3, 0.06), 0.6)
    top = V((x, y, z + h))
    seg(ob("cyl", mt), V((x, y, z)), top, 0.2, 0.2)
    for i in range(8):
        a = i * 0.785 + RNG.uniform(-0.2, 0.2)
        tip = top + V((math.cos(a) * h * 0.55, math.sin(a) * h * 0.55, -h * 0.18))
        o = ob("cone", ml)
        seg(o, top, tip, 0.32, 0.04)


def rocks(hf, n, area, smin=0.3, smax=1.6, kind="rock"):
    m = rock_mat("rk_" + kind, (0.12, 0.1, 0.09), (0.4, 0.35, 0.3), 2.5, 0.8)
    out = []
    for i in range(n):
        x, y = RNG.uniform(-area, area), RNG.uniform(-area, area)
        s = RNG.uniform(smin, smax)
        out.append(ob("sph", m, (x, y, hf(x, y) + s * 0.25), (s, s * RNG.uniform(0.6, 1.1), s * RNG.uniform(0.5, 0.8)), (0, 0, RNG.uniform(0, 6))))
    return out


# ------------------------------------------------------------------ cenas
def actors_from(specs, ground, region, glow_mats=None, kind_scene="land"):
    acts = []
    for ci, c in enumerate(specs):
        n = c.get("n", 1)
        for j in range(n):
            kind = c["kind"]
            sd = 100 + ci * 977 + j * 31 + SPEC.get("seed", 1)
            reg = c.get("region", region)
            sp = c.get("speed", 0.5)
            sc = c.get("scale", 1.0) * RNG.uniform(0.88, 1.12)
            name = c.get("name") if j == 0 else None
            if kind in HEX:
                gm = glow_mats[(ci + j) % len(glow_mats)] if glow_mats else None
                a = Hex(kind, sc, c.get("eyes", 1), gm, c.get("tint"))
                if "at" in c:
                    at = c["at"][j % len(c["at"])]
                    path = (lambda t, at=at: (V((at[0], at[1], ground(at[0], at[1]))), at[2] + 0.1 * math.sin(t * 0.3 + at[0])))
                    sp = 0.0
                else:
                    path = make_path(reg, sp, sd, ground)
                acts.append(dict(a=a, path=path, sp=sp, name=name, hex=True, arms=c.get("arms", 0.0), kind=kind))
            elif kind == "fita":
                a = Ribbon(10, sc, tuple(c.get("tint", (0.8, 0.85, 0.95))))
                path = make_path(reg, sp, sd, None, 0.0)
                acts.append(dict(a=a, path=path, sp=sp, name=name, hex=False, depth=c.get("depth", 1.4) + RNG.uniform(0, 1.2), kind=kind))
            elif kind == "leque":
                x, y = RNG.uniform(-reg[2], reg[2]) + reg[0], RNG.uniform(-reg[3], reg[3]) + reg[1]
                a = Fan(V((x, y, ground(x, y))), sc, tuple(c.get("tint", (0.9, 0.3, 0.5))), c.get("glow", 0.0))
                acts.append(dict(a=a, path=None, sp=0, name=name, hex=False, kind=kind))
    return acts


def act_update(acts, t, ground):
    for q in acts:
        a = q["a"]
        if q["kind"] == "fita":
            a.pose(q["path"], t, q["depth"])
        elif q["kind"] == "leque":
            a.pose(t)
        else:
            p, yaw = q["path"](t)
            a.pose(p, yaw, t, q["sp"], q.get("arms", 0.0), ground)


def scene_terrain(kind):
    """seabed / land / night: terreno + props + criaturas + câmera"""
    night = kind in ("night",)
    fog = P.get("fog", 0.0)
    sea = kind == "sea"
    hf, cf = make_terrain(kind, 90, 150, SPEC.get("seed", 3))
    if sea:
        world((0.01, 0.06, 0.1), 0.6, fog=P.get("fog", 0.05), fogcol=(0.1, 0.45, 0.55))
        sun((0.3, 0.2, -1), 5.0, (0.7, 0.95, 1.0), 0.06)
    elif night:
        world((0.002, 0.005, 0.012), 1.0, stars=True, fog=P.get("fog", 0.004), fogcol=(0.05, 0.1, 0.2))
        sun((-0.4, 0.3, -0.5), 0.35, (0.5, 0.65, 1.0), 0.05)
    else:
        day = {"grass": (0.35, 0.55, 0.85), "desert": (0.7, 0.5, 0.35), "snow": (0.6, 0.7, 0.85), "rock": (0.3, 0.3, 0.35)}[kind]
        world(tuple(c * 0.8 for c in day), 1.0, fog=P.get("fog", 0.006), fogcol=tuple(min(1, c * 1.1) for c in day))
        sun((-0.5, 0.35, -0.55), 4.5, (1.0, 0.84, 0.66), 0.03)
    if kind == "grass":
        tufts(hf, P.get("tufts", 14000), 26, (0.05, 0.3, 0.05), (0.3, 0.5, 0.1))
    nt = P.get("trees", 0)
    tk = P.get("treekind", "agulha")
    for i in range(nt):
        x, y = RNG.uniform(-30, 30), RNG.uniform(-30, 30)
        if math.hypot(x, y) < P.get("clear", 5):
            continue
        (agulha if tk == "agulha" else fern_tree)(x, y, hf(x, y), RNG.uniform(5, 10))
    rk = rocks(hf, P.get("rocks", 10), 26)
    glow_mats = None
    if night or P.get("glow"):
        glow_mats = [mat(f"glow{i}", (0.1, 0.5, 1.0), 0.3, emit=(0.15, 0.65, 1.0), es=10.0, cache=False) for i in range(4)]
    region = P.get("region", [0, 0, 8, 8])
    acts = actors_from(P.get("creatures", []), hf, region, glow_mats)
    # estrelas cadentes de circulo de pedra
    stones = []
    if P.get("circle"):
        ms = rock_mat("stone", (0.1, 0.1, 0.11), (0.3, 0.3, 0.32), 1.5, 0.6)
        n = P.get("stones", 9)
        R = P.get("circle_r", 6.0)
        for i in range(n):
            a = i / n * 6.2832
            x, y = R * math.cos(a), R * math.sin(a)
            h = RNG.uniform(2.2, 3.2)
            stones.append(ob("box", ms, (x, y, hf(x, y) + h / 2 - 0.1), (0.7, 0.45, h), (RNG.uniform(-0.04, 0.04), RNG.uniform(-0.04, 0.04), a + 1.5708)))
        for i in range(0, n - 1, 3):
            a0, a1 = i / n * 6.2832, (i + 1) / n * 6.2832
            am = (a0 + a1) / 2
            x, y = R * math.cos(am), R * math.sin(am)
            ob("box", ms, (x, y, hf(x, y) + 3.1), (2.5, 0.5, 0.4), (0, 0, am + 1.5708))
    if P.get("moon"):
        mm = mat("moonglow", (0.8, 0.8, 0.9), 0.6, emit=(0.8, 0.85, 1.0), es=3.0)
        ob("sph", mm, (-90, 120, 70), (6, 6, 6))
        if P.get("sky_ring"):
            rm = mat("skyring", (0.8, 0.75, 0.65), 0.7, emit=(0.8, 0.75, 0.65), es=1.5, alpha=0.55)
            ob("cyl", rm, (-30, 150, 90), (120, 120, 0.4), (1.0, 0.1, 0.6))
    weed = []
    if sea:
        mw = mat("weed", (0.05, 0.4, 0.2), 0.6, emit=(0.02, 0.2, 0.1), es=0.4)
        for i in range(P.get("weed", 40)):
            x, y = RNG.uniform(-22, 22), RNG.uniform(-22, 22)
            weed.append((ob("cone", mw), V((x, y, hf(x, y))), RNG.uniform(1.2, 3.2), RNG.uniform(0, 6)))
    flakes = []
    if P.get("flakes"):
        mf = mat("flake", (1, 1, 1), 0.5, emit=(1, 1, 1), es=1.0)
        for i in range(P["flakes"]):
            flakes.append((ob("sph", mf, sc=(0.03, 0.03, 0.03)), RNG.uniform(-14, 14), RNG.uniform(-14, 14), RNG.uniform(0, 12), RNG.uniform(0.6, 1.6)))
    flies = []
    if P.get("flies"):
        mfl = mat("fly", (0.8, 1, 0.5), 0.5, emit=(0.7, 1.0, 0.5), es=12.0)
        for i in range(P["flies"]):
            flies.append((ob("sph", mfl, sc=(0.035, 0.035, 0.035)), RNG.uniform(-12, 12), RNG.uniform(-12, 12), RNG.uniform(0.3, 3), RNG.uniform(0, 6.28)))
    # câmera
    cs = P.get("cam", {"mode": "orbit", "target": [0, 0, 0.8], "dist": 9, "el": 0.3})
    co = make_camera(cs)
    if P.get("fill"):
        area((0, -6, 5), (0, 0, 1), P["fill"], 8, (0.6, 0.8, 1.0))
    named = {}

    def resolve(name):
        for q in acts:
            if q["name"] == name:
                return q["a"].center.copy() if hasattr(q["a"], "center") else V((0, 0, 0))
        return V((0, 0, 0.8))

    sync = P.get("sync", 0.0)

    def update(t, k):
        act_update(acts, t, hf)
        for (o, base, h, ph) in weed:
            weed_pose(o, base, h, t, ph)
        for (o, x, y, z, v) in flakes:
            o.location = (x + math.sin(t + z) * 0.5, y, hf(x, y) + 12 - ((z + t * v) % 12))
        for (o, x, y, z, ph) in flies:
            o.location = (x + math.sin(t * 0.7 + ph) * 1.5, y + math.cos(t * 0.5 + ph * 2) * 1.2, hf(x, y) + z + math.sin(t + ph) * 0.4)
        if glow_mats:
            s = iv(sync, k)
            for i, gm in enumerate(glow_mats):
                ph = (1 - s) * i * 1.7
                v = 0.15 + 0.85 * (0.5 + 0.5 * math.sin(t * 2.2 + ph)) ** 2
                gm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14.0 * v * iv(P.get("glow_level", 1.0), k)
        cam_update(co, cs, k, resolve)
        tr = {}
        for q in acts:
            if q["name"] and hasattr(q["a"], "center"):
                tr[q["name"]] = project(co, q["a"].center + V((0, 0, 0.3)))
        return tr
    return update, co


def scene_micro():
    mode = P.get("mode", "shallow")
    bgs = {"vent": ((0.004, 0.012, 0.025), (0.02, 0.1, 0.14)), "shallow": ((0.02, 0.2, 0.22), (0.1, 0.5, 0.5)),
           "purple": ((0.08, 0.02, 0.2), (0.3, 0.1, 0.5)), "green": ((0.02, 0.15, 0.1), (0.1, 0.5, 0.25)),
           "rust": ((0.2, 0.05, 0.03), (0.5, 0.2, 0.1))}[mode]
    world(bgs[0], 1.0, fog=0.035, fogcol=bgs[1])
    cs = {"mode": "fixed", "pos": [[0, -14, 0], [0.8, -13, 0.3]], "look": [[0, 0, 0], [0, 0, 0]], "lens": 50, "dof": P.get("dof", 1.6)}
    co = make_camera(cs)
    sun((0.3, 0.6, -0.4), 2.0, tuple(min(1, c * 2.2) for c in bgs[1]), 0.3)
    area((0, 9, 1), (0, 0, 0), 8000, 10, tuple(min(1, c * 2.0 + 0.2) for c in bgs[1]))
    sets = {"yellow": [(0.95, 0.8, 0.25), (0.98, 0.65, 0.3), (0.95, 0.45, 0.4)],
            "mix": [(0.95, 0.8, 0.25), (0.95, 0.45, 0.4), (0.6, 0.35, 0.85), (0.95, 0.6, 0.25), (0.35, 0.8, 0.4)],
            "green": [(0.35, 0.85, 0.3), (0.25, 0.7, 0.35), (0.5, 0.9, 0.35)],
            "purple": [(0.65, 0.35, 0.85), (0.55, 0.3, 0.75), (0.8, 0.45, 0.85)]}[P.get("colset", "yellow")]
    cap = int(P.get("cap", 40))
    pool = []
    for i in range(cap):
        c = RNG.choice(sets)
        m = mat(f"cell{i}", c, 0.25, emit=c, es=0.9, alpha=0.5, cache=False)
        nuc = mat(f"nuc{i}", tuple(x * 0.35 for x in c), 0.4, cache=False)
        a, n = ob("sph", m), ob("sph", nuc)
        a.hide_render = n.hide_render = True
        pool.append([a, n, None])
    cells = []

    def spawn(x, y, z, r, col=None):
        for pl in pool:
            if pl[2] is None:
                c = dict(x=x, y=y, z=z, r=r, rmax=r * 1.55, v=RNG.uniform(0.2, 0.5), a=RNG.uniform(0, 6.28), b=RNG.uniform(-1, 1), g=RNG.uniform(0.04, 0.09), ph=RNG.uniform(0, 6.28), pl=pl)
                pl[2] = c
                pl[0].hide_render = pl[1].hide_render = False
                cells.append(c)
                return c

    for i in range(P.get("n0", 5)):
        spawn(RNG.uniform(-7, 7), RNG.uniform(-3, 6), RNG.uniform(-3.5, 3.5), RNG.uniform(0.55, 0.9))
    parts = []
    mp = mat("mote", (1, 1, 1), 0.3, emit=tuple(min(1, c * 2 + 0.3) for c in bgs[1]), es=6.0)
    for i in range(P.get("particles", 140)):
        parts.append((ob("sph", mp, sc=(1, 1, 1)), RNG.uniform(-12, 12), RNG.uniform(-6, 10), RNG.uniform(-6, 6), RNG.uniform(0.02, 0.09), RNG.uniform(0.05, 0.25)))
    state = {"last": 0.0}

    def step(dt, k):
        grow, mut, die = P.get("grow", 1.0), P.get("mut", 0.25), iv(P.get("die", 0.0), k)
        for c in cells:
            c["a"] += RNG.uniform(-0.3, 0.3) * dt * 4
            c["x"] += math.cos(c["a"]) * c["v"] * dt
            c["z"] += math.sin(c["a"]) * c["v"] * dt
            c["y"] += c["b"] * 0.05 * dt
            c["r"] += c["g"] * grow * dt * 0.8
            c["x"] = clamp(c["x"], -9, 9)
            c["z"] = clamp(c["z"], -5, 5)
        for c in list(cells):
            if c["r"] >= c["rmax"] and len(cells) < cap:
                c["r"] *= 0.72
                spawn(c["x"] + 0.5, c["y"] + RNG.uniform(-0.5, 0.5), c["z"] + 0.3, c["r"])
            if die > 0 and len(cells) > 3 and RNG.random() < die * dt:
                cells.remove(c)
                c["pl"][2] = None
                c["pl"][0].hide_render = c["pl"][1].hide_render = True

    def update(t, k):
        while state["last"] < t:
            step(1.0 / FPSR, k)
            state["last"] += 1.0 / FPSR
        for c in cells:
            r = c["r"] * (1 + 0.05 * math.sin(t * 2.5 + c["ph"]))
            a, n, _ = c["pl"]
            a.location = n.location = (c["x"], c["y"], c["z"])
            a.scale = (r, r, r)
            n.scale = (r * 0.36,) * 3
        for (o, x, y, z, s, v) in parts:
            o.location = (x + math.sin(t * 0.3 + z) * 0.4, y, ((z + t * v + 6) % 12) - 6)
            o.scale = (s, s, s)
        cam_update(co, cs, k, lambda n: V((0, 0, 0)))
        return {}
    return update, co


def scene_vent():
    world((0.002, 0.006, 0.014), 1.0, fog=0.045, fogcol=(0.03, 0.14, 0.2))
    hf, cf = make_terrain("rock", 90, 110, 5)
    cs = P.get("cam", {"mode": "fixed", "pos": [[-9, -16, 3], [4, -14, 4]], "look": [[0, 0, 5], [0, 0, 6]], "lens": 30})
    co = make_camera(cs)
    mr = rock_mat("chim", (0.02, 0.015, 0.015), (0.16, 0.09, 0.06), 3.0, 1.0)
    mg = mat("crater", (1, 0.5, 0.1), 0.3, emit=(1.0, 0.45, 0.08), es=30.0)
    ms = mat("smoke", (0.25, 0.22, 0.22), 0.9, alpha=0.18)
    chim = [(-6, 2, 9, 1.9), (0, 4, 12, 2.4), (6.5, 1, 7, 1.6)]
    smoke = []
    for (x, y, h, r) in chim:
        z0 = hf(x, y)
        ob("cone", mr, (x, y, z0 + h / 2), (r, r, h))
        ob("cyl", mg, (x, y, z0 + h - 0.1), (r * 0.28, r * 0.28, 0.15))
        point((x, y, z0 + h + 0.6), 3500, (1.0, 0.45, 0.12), 0.5)
        for i in range(34):
            smoke.append((ob("sph", ms), x, y, z0 + h, i))
    mote = mat("mote2", (1, 1, 1), 0.3, emit=(0.6, 0.8, 1), es=4.0)
    motes = [(ob("sph", mote), RNG.uniform(-25, 25), RNG.uniform(-10, 25), RNG.uniform(0, 14), RNG.uniform(0.01, 0.04)) for _ in range(160)]
    sun((0.2, 0.3, -1), 0.5, (0.4, 0.6, 1.0), 0.1)

    def update(t, k):
        for (o, x, y, z, i) in smoke:
            ph = ((t * 0.9 + i * 0.37) % 12.0) / 12.0
            o.location = (x + math.sin(ph * 9 + i) * 0.9 * ph * 3, y, z + ph * 13)
            s = 0.5 + ph * 2.8
            o.scale = (s, s, s)
        for (o, x, y, z, r) in motes:
            o.location = (x + math.sin(t * 0.2 + z), y, z + (t * 0.4) % 6)
            o.scale = (r, r, r)
        cam_update(co, cs, k, lambda n: V((0, 0, 5)))
        return {}
    return update, co


# ------------------------------------------------------------------ planeta
def make_ring(r0=1.55, r1=2.25, seg=160):
    bm = bmesh.new()
    a0, a1 = [], []
    for i in range(seg):
        a = i / seg * 6.2832
        a0.append(bm.verts.new((r0 * math.cos(a), r0 * math.sin(a), 0)))
        a1.append(bm.verts.new((r1 * math.cos(a), r1 * math.sin(a), 0)))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
    me = bpy.data.meshes.new("ring")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("ringm")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = 40.0
    cx = nt.nodes.new("ShaderNodeCombineXYZ")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 1.0
    no.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.35, (0, 0, 0, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.62, (1, 1, 1, 1)
    ra = nt.nodes.new("ShaderNodeValue")
    ra.outputs[0].default_value = 0.0
    am = nt.nodes.new("ShaderNodeMath")
    am.operation = "MULTIPLY"
    am.inputs[1].default_value = 0.9
    am2 = nt.nodes.new("ShaderNodeMath")
    am2.operation = "MULTIPLY"
    L(tc.outputs["Object"], ln.inputs[0])
    L(ln.outputs["Value"], mu.inputs[0])
    L(mu.outputs[0], cx.inputs["X"])
    L(cx.outputs[0], no.inputs["Vector"])
    L(no.outputs["Fac"], cr.inputs["Fac"])
    L(cr.outputs["Color"], am.inputs[0])
    L(am.outputs[0], am2.inputs[0])
    L(ra.outputs[0], am2.inputs[1])
    L(am2.outputs[0], b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = (0.55, 0.45, 0.35, 1)
    b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    o = bpy.data.objects.new("ring", me)
    SC.collection.objects.link(o)
    return o, ra


def scene_planet():
    world((0.001, 0.002, 0.006), 1.0, stars=True)
    td = SPEC.get("tex_dir")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.0)
    pl = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("planet")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def timg(path, nc=False):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(path)
        n.interpolation = "Linear"
        if nc:
            n.image.colorspace_settings.name = "Non-Color"
        L(tc.outputs["UV"], n.inputs["Vector"])
        return n
    ncol = timg(f"{td}/c_0000.png")
    nem = timg(f"{td}/e_0000.png")
    nro = timg(f"{td}/r_0000.png", True)
    nhe = timg(f"{td}/h.png", True)
    L(ncol.outputs["Color"], b.inputs["Base Color"])
    L(nem.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 3.0
    L(nro.outputs["Color"], b.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.03
    L(nhe.outputs["Color"], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    pl.data.materials.append(m)
    # nuvens
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.013)
    cl = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    cm = bpy.data.materials.new("clouds")
    cm.use_nodes = True
    cn = cm.node_tree
    cb = cn.nodes["Principled BSDF"]
    ctc = cn.nodes.new("ShaderNodeTexCoord")
    cim = cn.nodes.new("ShaderNodeTexImage")
    cim.image = bpy.data.images.load(f"{td}/cl_0000.png")
    cim.image.colorspace_settings.name = "Non-Color"
    cn.links.new(ctc.outputs["UV"], cim.inputs["Vector"])
    cn.links.new(cim.outputs["Color"], cb.inputs["Alpha"])
    cb.inputs["Roughness"].default_value = 1.0
    cl.data.materials.append(cm)
    # atmosfera
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.05)
    at = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    am = bpy.data.materials.new("atm")
    am.use_nodes = True
    an = am.node_tree
    for n_ in list(an.nodes):
        an.nodes.remove(n_)
    lw = an.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.2
    em = an.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.5, 1.0, 1)
    em.inputs["Strength"].default_value = 2.2
    tr = an.nodes.new("ShaderNodeBsdfTransparent")
    mx = an.nodes.new("ShaderNodeMixShader")
    ou = an.nodes.new("ShaderNodeOutputMaterial")
    an.links.new(lw.outputs["Facing"], mx.inputs[0])
    an.links.new(em.outputs[0], mx.inputs[1])
    an.links.new(tr.outputs[0], mx.inputs[2])
    an.links.new(mx.outputs[0], ou.inputs[0])
    at.data.materials.append(am)
    at.visible_shadow = False
    sun((0.75, 0.6, -0.35), 5.5, (1.0, 0.86, 0.7), 0.01)
    # luas
    mm = rock_mat("moon", (0.3, 0.29, 0.28), (0.7, 0.66, 0.62), 6.0, 1.4)
    ruma = ob("sph", mm, sc=(0.17,) * 3)
    tavi = ob("sph", rock_mat("moon2", (0.4, 0.33, 0.28), (0.78, 0.68, 0.58), 8.0, 1.2), sc=(0.1,) * 3)
    ring, ringa = make_ring()
    ring.rotation_euler = (0.38, 0.0, 0.2)
    frags = []
    if P.get("shatter"):
        mf = rock_mat("frag", (0.3, 0.28, 0.26), (0.65, 0.6, 0.55), 5.0, 1.0)
        for i in range(80):
            frags.append((ob("sph", mf), RNG.uniform(1.6, 2.35), RNG.uniform(0, 6.28), RNG.uniform(0.012, 0.045)))
    mets = []
    if P.get("rain"):
        mmet = mat("met", (1, 0.6, 0.2), 0.3, emit=(1, 0.5, 0.12), es=25.0)
        for i in range(60):
            mets.append((ob("sph", mmet), RNG.uniform(0, 6.28), RNG.uniform(-1.2, 1.2), i / 60.0))
    cs = P.get("cam", {"mode": "orbit", "dist": 6.6, "el": 0.14, "az": [0, 0.2], "lens": 50})
    co = make_camera(cs)
    imgs = {k: n.image for k, n in ("c", ncol), ("e", nem), ("r", nro)} if False else {"c": ncol.image, "e": nem.image, "r": nro.image, "cl": cim.image}
    st = {"i": -1}

    def update(t, k):
        f = min(int(round(k * (NF - 1))), SPEC.get("tex_n", 1) - 1)
        if f != st["i"]:
            st["i"] = f
            for key, im in imgs.items():
                im.filepath = f"{td}/{key}_{f:04d}.png"
                im.reload()
        spin = P.get("spin", 0.25)
        rz = P.get("rot0", 0.8) + t * spin
        pl.rotation_euler = (0.0, 0.0, rz)
        cl.rotation_euler = (0.0, 0.0, rz * 1.07)
        ash = iv(P.get("ash", 0.0), k)
        cb.inputs["Base Color"].default_value = (lerp(0.95, 0.2, ash), lerp(0.95, 0.17, ash), lerp(1.0, 0.15, ash), 1)
        a = t * 0.33 + 0.5
        mp = (2.1 * math.cos(a), 2.1 * math.sin(a) * 0.95, 2.1 * math.sin(a) * 0.3)
        ra = iv(P.get("ring", 0.0), k)
        sh = P.get("shatter")
        ks = clamp((k - sh[0]) / max(1e-6, sh[1] - sh[0])) if sh else 0.0
        ruma.location = mp
        ruma.hide_render = bool(sh) and ks > 0.12
        if sh and 0 < ks < 0.12:
            s = 0.17 * (1 + 3 * (ks / 0.12))
            ruma.scale = (s, s, s)
        ta = t * 0.2 + 2.2
        tavi.location = (3.0 * math.cos(ta), 3.0 * math.sin(ta) * 0.95, 3.0 * math.sin(ta) * 0.3)
        if sh:
            f_ = ease(clamp((ks - 0.1) / 0.9))
            for i, (o, rr, a0, s) in enumerate(frags):
                orb = a0 + t * (0.5 / rr ** 1.5)
                target = V((rr * math.cos(orb), rr * math.sin(orb), 0))
                target = Matrix.Rotation(0.2, 3, "Z") @ Matrix.Rotation(0.38, 3, "X") @ target
                o.location = V(mp).lerp(target, f_) + V((math.sin(i), math.cos(i), 0)) * 0.04 * (1 - f_)
                o.scale = (s * (0.6 + f_), s, s)
                o.hide_render = ks <= 0.1
            ra = max(ra, f_)
        ringa.outputs[0].default_value = ra
        ring.hide_render = ra < 0.01
        if mets:
            rr = P["rain"]
            kr = clamp((k - rr[0]) / max(1e-6, rr[1] - rr[0]))
            for (o, lon, lat, off) in mets:
                u = (kr - off * 0.85) / 0.15
                tgt = V((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) * 1.0
                src = tgt * 3.2 + V((0, 0, 0.8))
                if 0 <= u <= 1:
                    o.hide_render = False
                    o.location = src.lerp(tgt, u)
                    s = 0.035
                    o.scale = (s * 2.2, s, s)
                elif 1 < u < 1.5:
                    o.hide_render = False
                    o.location = tgt
                    s = 0.03 + 0.15 * (u - 1)
                    o.scale = (s, s, s)
                else:
                    o.hide_render = True
        cam_update(co, cs, k, lambda n: V((0, 0, 0)))
        return {}
    return update, co


SCENES = {
    "planet": scene_planet,
    "micro": scene_micro,
    "vent": scene_vent,
    "seabed": lambda: scene_terrain("sea"),
    "land": lambda: scene_terrain(P.get("terrain", "grass")),
    "night": lambda: scene_terrain("night"),
}


def main():
    setup()
    update, co = SCENES[SPEC["scene"]]()
    frames = list(range(NF))
    only = SPEC.get("only_k")
    if only:
        frames = [min(NF - 1, int(k * (NF - 1))) for k in only]
    t0 = time.time()
    for n_, f in enumerate(frames):
        t = f / FPSR
        k = f / max(1, NF - 1)
        tr = update(t, k)
        TRACK[f] = tr
        SC.render.filepath = f"{OUT}/f_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        if n_ % 10 == 0:
            print(f"FRAME {n_}/{len(frames)} {time.time() - t0:.0f}s", flush=True)
    json.dump(TRACK, open(f"{OUT}/track.json", "w"))
    print(f"DONE {len(frames)} frames in {time.time() - t0:.0f}s", flush=True)


try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(3)
