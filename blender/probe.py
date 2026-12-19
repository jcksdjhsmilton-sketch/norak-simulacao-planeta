"""Teste 3D no Blender: planeta + criatura de 6 patas. Uso: blender -b -P probe.py -- cycles|eevee SAIDA.png"""
import bpy, math, sys, time, random
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
engine, out, which = args[0], args[1], args[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.filepath = out
if engine == "cycles":
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
else:
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = name
            break
        except TypeError:
            continue


def mat(name, color=(0.5, 0.5, 0.5, 1), rough=0.6, emit=None, strength=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = emit
        b.inputs["Emission Strength"].default_value = strength
    return m


def world(color=(0.002, 0.003, 0.01, 1), stars=True):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    bg.inputs[0].default_value = color
    if stars:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        no = nt.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = 900
        no.inputs["Detail"].default_value = 0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.74
        cr.color_ramp.elements[1].position = 0.745
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 6
        mix = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(tc.outputs["Generated"], no.inputs["Vector"])
        nt.links.new(no.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], em.inputs["Color"])
        bgs = nt.nodes.new("ShaderNodeBackground")
        bgs.inputs[0].default_value = color
        nt.links.new(bgs.outputs[0], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])


def planet():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=128, ring_count=64, location=(0, 0, 0))
    p = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("planet")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.2
    no.inputs["Detail"].default_value = 10
    no.inputs["Roughness"].default_value = 0.55
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.01, 0.06, 0.35, 1)
    els[1].position, els[1].color = 1.0, (0.85, 0.85, 0.9, 1)
    for pos, col in ((0.43, (0.03, 0.2, 0.6, 1)), (0.46, (0.55, 0.5, 0.3, 1)), (0.5, (0.08, 0.35, 0.08, 1)), (0.66, (0.25, 0.2, 0.12, 1)), (0.8, (0.9, 0.9, 0.95, 1))):
        e = els.new(pos)
        e.color = col
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    nt.links.new(no.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(no.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.55
    p.data.materials.append(m)
    # atmosfera (casca com brilho de borda)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.045, segments=96, ring_count=48)
    a = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    am = bpy.data.materials.new("atm")
    am.use_nodes = True
    at = am.node_tree
    for n in list(at.nodes):
        at.nodes.remove(n)
    lw = at.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = at.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.5, 1.0, 1)
    em.inputs["Strength"].default_value = 3.0
    tr = at.nodes.new("ShaderNodeBsdfTransparent")
    mx = at.nodes.new("ShaderNodeMixShader")
    out_ = at.nodes.new("ShaderNodeOutputMaterial")
    at.links.new(lw.outputs["Fresnel"], mx.inputs[0])
    at.links.new(tr.outputs[0], mx.inputs[1])
    at.links.new(em.outputs[0], mx.inputs[2])
    at.links.new(mx.outputs[0], out_.inputs[0])
    a.data.materials.append(am)
    a.visible_shadow = False
    bpy.ops.object.light_add(type="SUN", location=(5, -4, 3))
    s = bpy.context.active_object
    s.data.energy = 5
    s.rotation_euler = (math.radians(55), 0, math.radians(35))
    bpy.ops.object.camera_add(location=(0, -4.6, 0.7))
    c = bpy.context.active_object
    c.rotation_euler = (math.radians(86), 0, 0)
    sc.camera = c


def creature():
    random.seed(4)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    g = bpy.context.active_object
    g.data.materials.append(mat("ground", (0.04, 0.07, 0.07, 1), 0.9))
    body_m = mat("body", (0.55, 0.2, 0.35, 1), 0.35, (0.2, 0.7, 1.0, 1), 0.0)
    glow_m = mat("glow", (0.2, 0.6, 1, 1), 0.2, (0.2, 0.7, 1.0, 1), 14)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=48, ring_count=24, location=(0, 0, 0.62))
    b = bpy.context.active_object
    b.scale = (1.0, 1.25, 0.7)
    bpy.ops.object.shade_smooth()
    b.data.materials.append(body_m)
    for i in range(6):
        ang = i * math.pi / 3 + math.pi / 6
        dx, dy = math.cos(ang), math.sin(ang)
        for seg, (r0, z0, zl) in enumerate(((0.62, 0.55, 0.0), (0.95, 0.3, 0.0))):
            pass
        # coxa + tíbia
        for (x0, z0, x1, z1) in ((0.45, 0.6, 0.95, 0.75), (0.95, 0.75, 1.25, 0.0)):
            p0 = Vector((dx * x0, dy * x0, z0))
            p1 = Vector((dx * x1, dy * x1, z1))
            v = p1 - p0
            bpy.ops.mesh.primitive_cylinder_add(radius=0.055, depth=v.length, location=(p0 + p1) / 2)
            cyl = bpy.context.active_object
            cyl.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
            bpy.ops.object.shade_smooth()
            cyl.data.materials.append(body_m)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=p1)
            bpy.ops.object.shade_smooth()
            bpy.context.active_object.data.materials.append(body_m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(dx * 1.25, dy * 1.25, 0.04))
        bpy.context.active_object.data.materials.append(glow_m)
    for i in range(14):
        a = random.random() * math.tau
        r = random.random() * 0.45
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(math.cos(a) * r, math.sin(a) * r * 1.2, 0.62 + 0.36 * (1 - r)))
        bpy.context.active_object.data.materials.append(glow_m)
    for i in range(40):
        a = random.random() * math.tau
        r = 1.5 + random.random() * 6
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03 + random.random() * 0.05, location=(math.cos(a) * r, math.sin(a) * r, 0.1 + random.random() * 1.5))
        bpy.context.active_object.data.materials.append(glow_m)
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 1.4))
    l = bpy.context.active_object
    l.data.energy = 140
    l.data.color = (0.3, 0.6, 1)
    bpy.ops.object.camera_add(location=(3.2, -3.6, 1.5))
    c = bpy.context.active_object
    d = Vector((0, 0, 0.5)) - c.location
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.lens = 40
    sc.camera = c


world(stars=(which == "planet"), color=(0.002, 0.003, 0.01, 1) if which == "planet" else (0.003, 0.01, 0.02, 1))
(planet if which == "planet" else creature)()
t = time.time()
bpy.ops.render.render(write_still=True)
print(f"RENDER {engine} {which}: {time.time() - t:.1f}s -> {out}")
