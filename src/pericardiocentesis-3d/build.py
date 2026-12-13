# Builds the 3D pericardiocentesis scene in Blender from BodyParts3D meshes (CC BY-SA 2.1 JP)
import bpy, bmesh, math, json, os, sys
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/s/393412763646/scratchpad/peri/src")
import tl
STL = "/tmp/claude-0/s/393412763646/scratchpad/models/bp3d/assets/BodyParts3D_data/stl"
OUTB = "/tmp/claude-0/s/393412763646/scratchpad/blender/scene.blend"
PROJ = "/tmp/claude-0/s/393412763646/scratchpad/blender/proj.json"
FPS = 24
def F(t): return int(round(t * FPS)) + 1

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps = FPS
sc.frame_start = 1; sc.frame_end = F(tl.END) - 1
prefs = bpy.context.preferences.edit

def imp(fid, dec=None, name=None):
    bpy.ops.wm.stl_import(filepath=f"{STL}/{fid}.stl")
    o = bpy.context.selected_objects[0]
    o.data.transform(Matrix.Scale(0.1, 4))  # mm -> cm units (1 BU = 1 cm)
    o.name = name or fid
    if dec:
        m = o.modifiers.new("dec", "DECIMATE"); m.ratio = dec
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.modifier_apply(modifier="dec")
    for p in o.data.polygons: p.use_smooth = True
    return o

def join(objs, name):
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name; return objs[0]

def center_origin(o):
    bb = [Vector(c) for c in o.bound_box]; c = sum(bb, Vector()) / 8
    o.data.transform(Matrix.Translation(-c)); o.location = c; return c

# ---------------- materials ----------------
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); return m, nt
def out(nt): return nt.nodes.new("ShaderNodeOutputMaterial")

def holo(name, col, strength=2.0, edge_pow=1.0, base_alpha=0.04):
    m, nt = mat(name); o = out(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = edge_pow
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True; ad.inputs[1].default_value = base_alpha
    nt.links.new(pw.outputs[0], ad.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    em.name = "EM"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m

def heart_mat():
    m, nt = mat("Heart"); o = out(nt)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.42, 0.025, 0.04, 1)
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Coat Weight"].default_value = 0.5
    p.inputs["Coat Roughness"].default_value = 0.15
    p.inputs["Emission Color"].default_value = (1.0, 0.12, 0.3, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], mul.inputs[0]); nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs[0], o.inputs["Surface"]); return m

def solid(name, col, rough=0.4, em=None, ems=0.0, alpha=1.0, metal=0.0, trans=0.0):
    m, nt = mat(name); o = out(nt)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.name = "P"
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Alpha"].default_value = alpha
    p.inputs["Transmission Weight"].default_value = trans
    if em: p.inputs["Emission Color"].default_value = (*em, 1); p.inputs["Emission Strength"].default_value = ems
    nt.links.new(p.outputs[0], o.inputs["Surface"]); return m

def fluid_mat():
    m, nt = mat("Fluid"); o = out(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.2; nz.name = "NZ"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = 0.25; mr.inputs["To Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True
    nt.links.new(lw.outputs["Facing"], ad.inputs[0]); nt.links.new(mr.outputs[0], ad.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.02, 0.09, 1); em.inputs["Strength"].default_value = 1.4; em.name = "EM"
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (1, 0.6, 0.7, 1); gl.inputs["Roughness"].default_value = 0.08
    a2 = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], a2.inputs[0]); nt.links.new(gl.outputs[0], a2.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"]); return m

CY = (0.25, 0.85, 1.0); YEL = (1.0, 0.8, 0.15); GRN = (0.2, 1.0, 0.45); PNK = (1.0, 0.15, 0.45)
M_BONE = holo("Bone", CY, 2.2, 1.2, 0.03)
M_XI = holo("Xiphoid", YEL, 6.0, 0.6, 0.35)
M_SKIN = holo("Skin", (0.25, 0.45, 1.0), 0.9, 3.0, 0.0)
M_LUNG = holo("Lung", (0.2, 0.7, 0.8), 0.5, 2.5, 0.0)
M_LIVER = holo("Liver", (1.0, 0.45, 0.15), 0.7, 2.0, 0.01)
M_DIA = holo("Diaphragm", (0.9, 0.5, 0.6), 0.5, 2.0, 0.0)
M_HEART = heart_mat(); M_FLUID = fluid_mat()
M_AORTA = solid("Aorta", (0.5, 0.03, 0.04), 0.3, em=(1, 0.01, 0.015), ems=0.0)
M_VEIN = solid("Vein", (0.05, 0.1, 0.45), 0.35)
M_STEEL = solid("Steel", (0.85, 0.87, 0.9), 0.15, metal=1.0)
M_PLAST = holo("Plastic", (0.85, 0.95, 1.0), 1.2, 1.5, 0.06)
M_BLOOD = solid("Blood", (0.45, 0.02, 0.05), 0.2, em=(0.8, 0.03, 0.1), ems=1.5)
M_ARROW = {k: solid("Arrow" + k, (1, 0.8, 0.1), 0.5, em=YEL, ems=8.0) for k in "ABC"}
M_GREEN = solid("Green", (0.1, 1, 0.4), 0.5, em=GRN, ems=10.0)
M_FLASH = solid("Flash", (1, 1, 1), 0.5, em=(1, 0.9, 0.95), ems=0.0)

# ---------------- import anatomy ----------------
heart = imp("FMA7274", 0.25, "Heart"); heart.data.materials.append(M_HEART)
hc = center_origin(heart)
ves = []
for fid, m in (("FMA3736", M_AORTA), ("FMA3768", M_AORTA), ("FMA4720", M_VEIN), ("FMA10951", M_VEIN)):
    o = imp(fid); o.data.materials.append(m); ves.append(o)
aorta = join([ves[0], ves[1]], "Aorta")
import bmesh
_bm = bmesh.new(); _bm.from_mesh(ves[3].data)
bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if (ves[3].matrix_world @ v.co).z < 117.2], context="VERTS")
_bm.to_mesh(ves[3].data); _bm.free()
bpy.data.objects.remove(ves[3])
ribs_ids = ["FMA7857", "FMA7882", "FMA7909", "FMA7957", "FMA8066", "FMA8175", "FMA8229", "FMA8283", "FMA8364", "FMA8445",
            "FMA7987", "FMA8012", "FMA8039", "FMA8148", "FMA8093", "FMA8202", "FMA8256", "FMA8310", "FMA8391", "FMA8472", "BP24", "BP28", "FMA7486", "FMA7487"]
bones = [imp(f, 0.35) for f in ribs_ids]
skel = join(bones, "Skeleton"); skel.data.materials.append(M_BONE)
xi = imp("FMA7488", None, "Xiphoid"); xi.data.materials.append(M_XI)
skin = imp("FMA7163", 0.06, "Skin"); skin.data.materials.append(M_SKIN)
lungs = join([imp(f, 0.3) for f in ("FMA7333", "FMA7337", "FMA7383", "FMA7370", "FMA7371")], "Lungs"); lungs.data.materials.append(M_LUNG)
liver = imp("FMA7197", 0.5, "Liver"); liver.data.materials.append(M_LIVER)
dia = imp("FMA13295", 0.12, "Diaphragm"); dia.data.materials.append(M_DIA)

# ---------------- pericardial sac (fluid) ----------------
sac = heart.copy(); sac.data = heart.data.copy(); sac.name = "Sac"; sc.collection.objects.link(sac)
sac.data.materials.clear(); sac.data.materials.append(M_FLUID)
rm = sac.modifiers.new("rm", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.12
with bpy.context.temp_override(object=sac, active_object=sac, selected_objects=[sac], selected_editable_objects=[sac]):
    bpy.ops.object.modifier_apply(modifier="rm")
sm = sac.modifiers.new("sm", "SMOOTH"); sm.iterations = 12; sm.factor = 0.8
with bpy.context.temp_override(object=sac, active_object=sac, selected_objects=[sac], selected_editable_objects=[sac]):
    bpy.ops.object.modifier_apply(modifier="sm")
for p in sac.data.polygons: p.use_smooth = True
disp = sac.modifiers.new("Displace", "DISPLACE"); disp.mid_level = 0.0; disp.strength = 1.2

# ---------------- needle rig ----------------
dg = bpy.context.evaluated_depsgraph_get()
def ray(obj, o_, d_):
    ev = obj.evaluated_get(dg); mi = ev.matrix_world.inverted()
    ok, loc, n, i = ev.ray_cast(mi @ o_, (mi.to_3x3() @ d_).normalized())
    return (ev.matrix_world @ loc) if ok else None
# entry: on skin just below xiphoid, slightly to patient's left
xtip_z = min((xi.matrix_world @ v.co).z for v in xi.data.vertices)
ent = ray(skin, Vector((1.0, -40, xtip_z - 0.6)), Vector((0, 1, 0)))
print("ENTRY", ent, "xiphoid tip z", xtip_z)
D = Vector((1.65, 2.18, 2.65)).normalized()  # toward left shoulder, ~35 deg to the skin
hit = ray(sac, ent, D)
print("SAC HIT", hit, (hit - ent).length if hit else None)
d_sac = (hit - ent).length if hit else 6.0
DEPTH = d_sac + 0.45
rig = bpy.data.objects.new("NeedleRig", None); sc.collection.objects.link(rig)
rig.rotation_mode = "QUATERNION"; rig.rotation_quaternion = D.to_track_quat("Z", "Y")
def cyl(name, r, z0, z1, m, verts=24, parent=rig):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=verts, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; return o
NL = 9.0
cyl("Needle", 0.07, -NL, 0, M_STEEL)
cyl("Hub", 0.28, -NL - 0.9, -NL, M_PLAST)
barrel = cyl("Barrel", 0.75, -NL - 7.5, -NL - 0.9, M_PLAST, 32)
fillo = cyl("Fill", 0.66, -NL - 7.4, -NL - 0.95, M_BLOOD, 32)
# fill grows from hub end: origin at hub end
fillo.data.transform(Matrix.Translation(Vector((0, 0, -(-NL - 0.95) + (-NL - 7.4 + -NL - 0.95) / 2 * 0))))
bpy.context.view_layer.update()
# rebuild fill so origin is at hub end and it extends along -Z
bpy.data.objects.remove(fillo)
bpy.ops.mesh.primitive_cylinder_add(radius=0.66, depth=1.0, vertices=32, location=(0, 0, -0.5))
fillo = bpy.context.active_object; fillo.name = "Fill"; fillo.data.materials.append(M_BLOOD)
fillo.data.transform(Matrix.Translation(Vector((0, 0, 0))))
fillo.parent = rig; fillo.location = (0, 0, -NL - 0.95); fillo.scale = (1, 1, 0.001)
plunger = cyl("Plunger", 0.7, -NL - 1.6, -NL - 1.2, solid("Rubber", (0.1, 0.1, 0.12), 0.6))
rod = cyl("Rod", 0.15, -NL - 11.5, -NL - 1.6, M_PLAST, 12, parent=plunger)
thumb = cyl("Thumb", 0.9, -NL - 11.8, -NL - 11.5, M_PLAST, 32, parent=plunger)
PZ0 = -NL - 1.4
for ch in (rod, thumb): ch.location = (0, 0, ch.location.z - PZ0)
plunger.parent = rig
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 0)); flash = bpy.context.active_object
flash.name = "Flash"; flash.data.materials.append(M_FLASH); flash.parent = rig; flash.scale = (0.001,) * 3

# ---------------- arrows (A/B/C) ----------------
TG = {"A": Vector((-17.0, -9.0, 143.0)), "B": Vector((17.0, -9.0, 143.0)), "C": Vector((0.5, -18.5, 146.0))}
arrows = {}
for k, tgt in TG.items():
    cu = bpy.data.curves.new("ArrowCurve" + k, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.22; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(1)
    a0 = ent + Vector((0, -0.8, 0)); a1 = a0 + (tgt - a0) * 0.72
    sp.points[0].co = (*a0, 1); sp.points[1].co = (*a1, 1)
    ob = bpy.data.objects.new("Arrow" + k, cu); sc.collection.objects.link(ob); ob.data.materials.append(M_ARROW[k])
    bpy.ops.mesh.primitive_cone_add(radius1=0.9, radius2=0, depth=2.0, location=a1)
    cone = bpy.context.active_object; cone.name = "Head" + k; cone.data.materials.append(M_ARROW[k])
    cone.rotation_mode = "QUATERNION"; cone.rotation_quaternion = (a1 - a0).normalized().to_track_quat("Z", "Y")
    arrows[k] = (ob, cone, a0, a1)
bpy.ops.mesh.primitive_torus_add(major_radius=2.2, minor_radius=0.25, location=TG["B"]); ret = bpy.context.active_object
ret.name = "Reticle"; ret.data.materials.append(M_GREEN); ret.rotation_euler = (math.radians(90), 0, 0)

# ---------------- world + lights ----------------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]; bgn.inputs["Color"].default_value = (0.004, 0.006, 0.018, 1); bgn.inputs["Strength"].default_value = 1.0
def light(name, typ, loc, energy, col, size=10, target=None):
    ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = col
    if typ == "AREA": ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    tc = lo.constraints.new("TRACK_TO"); tgt = bpy.data.objects.new(name + "_t", None); sc.collection.objects.link(tgt)
    tgt.location = target or hc; tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    return lo
light("Key", "AREA", hc + Vector((-30, -45, 35)), 90000, (1.0, 0.93, 0.88), 30)
light("RimC", "AREA", hc + Vector((40, 30, 20)), 60000, (0.3, 0.8, 1.0), 25)
light("RimP", "AREA", hc + Vector((-40, 35, -10)), 50000, (1.0, 0.25, 0.55), 25)

# ---------------- cameras ----------------
def cam(name, lens=50):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    cd.clip_start = 0.5; cd.clip_end = 1000
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    t = bpy.data.objects.new(name + "_aim", None); sc.collection.objects.link(t)
    c = co.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return co, t
def keyloc(o, f, v, interp="BEZIER"):
    prefs.keyframe_new_interpolation_type = interp
    o.location = v; o.keyframe_insert("location", frame=f)

S1, S2, S3, S4, S5, S6, END = 0, tl.S2, tl.S3, tl.S4, tl.S5, tl.S6, tl.END
heartC = hc.copy()
cams = {}
# shot 1: hook close-up, slow push-in with slight orbit
c1, a1 = cam("Cam1", 50)
keyloc(c1, F(S1), heartC + Vector((-9, -30, 4)))
keyloc(c1, F(S2), heartC + Vector((-4, -23, 2.5)))
keyloc(a1, F(S1), heartC + Vector((0, 0, 0.5))); keyloc(a1, F(S2), heartC + Vector((0.5, 0, 0.5)))
# shot 2: wide thorax front (question)
c2, a2 = cam("Cam2", 35)
thor = Vector((0, -10, 128))
keyloc(c2, F(S2), thor + Vector((0, -60, 6))); keyloc(c2, F(S3), thor + Vector((0, -53, 5)))
keyloc(a2, F(S2), thor + Vector((0, 0, 3))); keyloc(a2, F(S3), thor + Vector((0, 0, 3)))
# shot 3: oblique (patient's right, slightly below) to show the 35 deg angle; slow-mo push
c3, a3 = cam("Cam3", 40)
mid = ent + D * 3.0
keyloc(c3, F(S3), mid + Vector((-27, -16, 13))); keyloc(c3, F(S4), mid + Vector((-21, -12, 10)))
keyloc(a3, F(S3), mid + Vector((0, 0, 1))); keyloc(a3, F(S4), mid + Vector((0, 0, 2)))
# shot 4: close on the drain from front-left-below
c4, a4 = cam("Cam4", 50)
keyloc(c4, F(S4), heartC + Vector((-6, -30, -8))); keyloc(c4, F(S5), heartC + Vector((-3, -26, -5)))
keyloc(a4, F(S4), heartC + Vector((1, 0, -1.5))); keyloc(a4, F(S5), heartC + Vector((1, 0, -1)))
# shot 5: aorta (dissection twist)
ac = sum((aorta.matrix_world @ Vector(c) for c in aorta.bound_box), Vector()) / 8
c5, a5 = cam("Cam5", 50)
keyloc(c5, F(S5), ac + Vector((-12, -26, 0))); keyloc(c5, F(S6), ac + Vector((-6, -20, 1)))
keyloc(a5, F(S5), ac + Vector((0, 0, -2))); keyloc(a5, F(S6), ac + Vector((0, 0, -2)))
# shot 6: hero orbit
c6, a6 = cam("Cam6", 50)
for i in range(7):
    t = S6 + (END - S6) * i / 6; ang = math.radians(-35 + 50 * i / 6)
    keyloc(c6, F(t), heartC + Vector((math.sin(ang) * 27, -math.cos(ang) * 27, 3 - i * 0.3)), "LINEAR")
keyloc(a6, F(S6), heartC + Vector((0, 0, 1.5)))
for name, c, t0 in (("s1", c1, S1), ("s2", c2, S2), ("s3", c3, S3), ("s4", c4, S4), ("s5", c5, S5), ("s6", c6, S6)):
    mk = sc.timeline_markers.new(name, frame=F(t0)); mk.camera = c
sc.camera = c1

# ---------------- visibility per shot ----------------
def vis(o, spans):
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    for f in range(1, F(END) + 2, 1):
        pass
    shots = [(S1, S2), (S2, S3), (S3, S4), (S4, S5), (S5, S6), (S6, END)]
    for i, (a, b) in enumerate(shots):
        o.hide_render = not (i in spans); o.keyframe_insert("hide_render", frame=F(a))
for o in (skel, skin, lungs, liver, dia): vis(o, {1, 2})
vis(xi, {1, 2})
vis(rig, {1, 2, 3}); [vis(c, {1, 2, 3}) for c in rig.children]; [vis(c, {1, 2, 3}) for c in plunger.children]
for k, (ob, cone, _, _) in arrows.items():
    vis(ob, {1}); vis(cone, {1})
vis(ret, {2})
vis(heart, {0, 1, 2, 3, 4, 5}); vis(sac, {0, 1, 2, 3, 5}); vis(aorta, {0, 1, 2, 3, 4, 5})

# ---------------- animation ----------------
def base_scale(t):
    if t < 3.0: return 0.93 - 0.07 * (t / 3.0)
    if t < S4 + 0.2: return 0.86
    if t < S4 + 1.6: return 0.86 + 0.14 * ((t - S4 - 0.2) / 1.4)
    return 1.0
prefs.keyframe_new_interpolation_type = "BEZIER"
for b in tl.BEATS:
    for dt, k in ((0.0, 1.0), (0.08, 0.93), (0.17, 1.0), (0.23, 0.965), (0.34, 1.0)):
        t = b + dt
        if t > END: continue
        s = base_scale(t) * k; heart.scale = (s, s, s); heart.keyframe_insert("scale", frame=t * FPS + 1)
def fluid(t):
    if t < 3.0: return 0.9 + 0.5 * (t / 3.0)
    if t < S4 + 0.15: return 1.4
    if t < tl.BOOM: return 1.4 - 1.28 * ((t - S4 - 0.15) / (tl.BOOM - S4 - 0.15))
    return 0.12
for i in range(0, int(END * 4) + 1):
    t = i / 4; disp.strength = fluid(t); sac.keyframe_insert('modifiers["Displace"].strength', frame=t * FPS + 1)
nz = M_FLUID.node_tree.nodes["NZ"]
prefs.keyframe_new_interpolation_type = "LINEAR"
nz.inputs["W"].default_value = 0; nz.inputs["W"].keyframe_insert("default_value", frame=1)
nz.inputs["W"].default_value = 6; nz.inputs["W"].keyframe_insert("default_value", frame=F(END))
# fluid glows angrier in the hook, calms after drain
fe = M_FLUID.node_tree.nodes["EM"].inputs["Strength"]
for t, v in ((0, 2.4), (S2, 1.6), (S4, 1.6), (tl.BOOM, 0.6), (END, 0.6)):
    fe.default_value = v; fe.keyframe_insert("default_value", frame=F(t))
# needle: outside skin -> slow-mo insertion -> drain
prefs.keyframe_new_interpolation_type = "BEZIER"
def rigat(t, depth):
    rig.location = ent + D * depth; rig.keyframe_insert("location", frame=F(t))
rigat(S3, -1.0); rigat(tl.NEEDLE0, -0.4); rigat(tl.NEEDLE1, DEPTH); rigat(END, DEPTH)
def fill_at(t, v):
    fillo.scale = (1, 1, max(0.001, v)); fillo.keyframe_insert("scale", frame=F(t))
    plunger.location = (0, 0, PZ0 - max(0.0, v) * 1.0); plunger.keyframe_insert("location", frame=F(t))
fill_at(S3, 0.0); fill_at(tl.POP - 0.01, 0.0); fill_at(tl.POP + 0.25, 0.6); fill_at(S4, 0.9); fill_at(tl.BOOM, 4.8); fill_at(END, 4.8)
fs = M_FLASH.node_tree.nodes["P"].inputs["Emission Strength"]
for t, v, s in ((tl.POP - 0.02, 0, 0.001), (tl.POP + 0.03, 60, 1.2), (tl.POP + 0.35, 0, 0.001)):
    fs.default_value = v; fs.keyframe_insert("default_value", frame=F(t))
    flash.scale = (s, s, s); flash.keyframe_insert("scale", frame=F(t))
# arrows grow, B turns green at reveal; others fade
for i, (k, (ob, cone, a0, a1)) in enumerate(arrows.items()):
    t0 = S2 + 0.3 + i * 0.15
    ob.data.bevel_factor_end = 0.0; ob.data.keyframe_insert("bevel_factor_end", frame=F(t0))
    ob.data.bevel_factor_end = 1.0; ob.data.keyframe_insert("bevel_factor_end", frame=F(t0 + 0.6))
    cone.scale = (0.001,) * 3; cone.keyframe_insert("scale", frame=F(t0 + 0.5))
    cone.scale = (1, 1, 1); cone.keyframe_insert("scale", frame=F(t0 + 0.7))
    em = M_ARROW[k].node_tree.nodes["P"]
    if k == "B":
        em.inputs["Emission Color"].keyframe_insert("default_value", frame=F(tl.REVEAL))
        em.inputs["Emission Color"].default_value = (*GRN, 1); em.inputs["Emission Color"].keyframe_insert("default_value", frame=F(tl.REVEAL + 0.15))
xe = M_XI.node_tree.nodes["EM"].inputs["Strength"]
for i in range(16):
    t = S2 + i * 0.25; xe.default_value = 9.0 if i % 2 == 0 else 3.0; xe.keyframe_insert("default_value", frame=F(t))
# aorta glows red in the twist shot
ae = M_AORTA.node_tree.nodes["P"].inputs["Emission Strength"]
for i, t in enumerate([S5 - 0.01, S5 + 0.2] + [S5 + 0.5 + j * 0.3 for j in range(10)]):
    ae.default_value = 0 if i == 0 else (1.0 if i % 2 else 0.25); ae.keyframe_insert("default_value", frame=F(t))
ae.default_value = 0; ae.keyframe_insert("default_value", frame=F(S6))

# ---------------- render settings ----------------
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 16; sc.cycles.use_adaptive_sampling = True
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = 100
r.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("look", e)
r.image_settings.file_format = "PNG"

# ---------------- 2D projections for overlays ----------------
proj = {}
sac_ul = None
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    camo = sc.camera
    def P(v):
        c = world_to_camera_view(sc, camo, v); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
    sac_pt = heart.matrix_world.translation + Vector((3.8, -4.0, 4.0)) * (0.8 + 0.25 * disp.strength)
    proj[f] = {"cam": camo.name, "boss": P(sac_pt), "A": P(arrows["A"][3]), "B": P(arrows["B"][3]), "C": P(arrows["C"][3]),
               "Rsh": P(TG["A"]), "Lsh": P(TG["B"]), "entry": P(ent), "heart": P(heart.matrix_world.translation), "aorta": P(ac), "tip": P(rig.matrix_world.translation.copy()), "xi": P(Vector((0.0, -19.9, xtip_z + 0.6)))}
json.dump({"fps": FPS, "ent": list(ent), "depth": DEPTH, "frames": proj}, open(PROJ, "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print("BUILD_OK", sc.frame_start, sc.frame_end, "depth", DEPTH)
