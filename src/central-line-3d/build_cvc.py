exec(open("/tmp/claude-0/s/393412763646/scratchpad/cvc/src/build_head.py").read())
# ---------------- central line (right IJ, Seldinger) scene ----------------
CY = (0.25, 0.85, 1.0); YEL = (1.0, 0.8, 0.15); GRN = (0.2, 1.0, 0.45); PNK = (1.0, 0.15, 0.45)
M_BONE = holo("Bone", CY, 1.1, 1.4, 0.012)
M_SKIN = holo("Skin", (0.25, 0.45, 1.0), 0.9, 3.0, 0.0)
M_MUSC = holo("Muscle", (1.0, 0.45, 0.35), 0.8, 2.0, 0.01)
M_AIR = holo("Airway", (0.6, 0.9, 1.0), 0.9, 1.6, 0.02)
M_HEARTH = holo("HeartHolo", (1.0, 0.25, 0.4), 1.3, 1.6, 0.02)
M_ART = solid("Artery", (0.55, 0.02, 0.03), 0.3, em=(1, 0.03, 0.05), ems=0.6)
M_VEIN = solid("Vein", (0.04, 0.12, 0.55), 0.2, em=(0.1, 0.3, 1.0), ems=0.7, alpha=0.42)
M_STEEL = solid("Steel", (0.85, 0.87, 0.9), 0.15, metal=1.0)
M_PLAST = holo("Plastic", (0.85, 0.95, 1.0), 1.2, 1.5, 0.06)
M_DARK = solid("Blood", (0.25, 0.01, 0.03), 0.2, em=(0.5, 0.02, 0.06), ems=1.0)
M_WIRE = solid("Wire", (0.9, 0.95, 1.0), 0.2, em=(0.6, 0.95, 1.0), ems=4.0, metal=0.6)
M_LOST = solid("LostWire", (1.0, 0.1, 0.1), 0.2, em=(1.0, 0.04, 0.03), ems=16.0)
M_DIL = solid("Dilator", (0.95, 0.95, 0.98), 0.3, em=(0.7, 0.85, 1.0), ems=0.6)
M_CATH = solid("Catheter", (1.0, 0.85, 0.3), 0.3, em=(1.0, 0.75, 0.2), ems=1.5)
M_PRESS = solid("Pressor", (0.1, 1, 0.4), 0.4, em=GRN, ems=0.0)
M_PROBE = solid("Probe", (0.03, 0.035, 0.045), 0.25, em=(0.2, 0.7, 1.0), ems=0.0)
M_GREEN = solid("Green", (0.1, 1, 0.4), 0.5, em=GRN, ems=10.0)
M_FLASH = solid("Flash", (1, 1, 1), 0.5, em=(1, 0.3, 0.4), ems=0.0)

def lin(name, mat_, ids, dec=None):
    objs = [imp(f, dec) for f in ids]
    o = join(objs, name) if len(objs) > 1 else objs[0]
    o.name = name; o.data.materials.clear(); o.data.materials.append(mat_); return o

# anatomy (BodyParts3D, CC BY-SA 2.1 JP)
ij = imp("FMA4754", None, "IJ_R"); bcv = imp("FMA4751", None, "BCV_R"); svc = imp("FMA4720", None, "SVC")
veins = lin("Veins", M_VEIN, ["FMA4762", "FMA4761", "FMA4755", "FMA4763"])
for o in (ij, bcv, svc): o.data.materials.append(M_VEIN)
def widen(o, k):
    vs = o.data.vertices; c = sum((v.co for v in vs), Vector()) / len(vs)
    o.data.transform(Matrix.Translation(Vector((c.x, c.y, 0))) @ Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation(Vector((-c.x, -c.y, 0))))
widen(ij, 1.8); widen(bcv, 1.25)
car = imp("FMA3941", None, "Carotid_R"); car.data.materials.append(M_ART)
M_ART2 = solid("Artery2", (0.55, 0.03, 0.04), 0.3, em=(1, 0.05, 0.07), ems=0.4, alpha=0.38)
arts = lin("Arteries", M_ART2, ["FMA4058", "FMA3953", "FMA4694", "FMA3768", "FMA3736"])
bones = lin("Bones", M_BONE, ["FMA13322", "FMA13323", "FMA52748", "FMA52749", "FMA12519", "FMA12520", "FMA12521", "FMA12522",
                              "FMA12523", "FMA12524", "FMA12525", "FMA7857", "FMA7987", "FMA7882", "FMA8012"], 0.35)
scm = lin("SCM", M_MUSC, ["FMA13408", "FMA13409"], 0.35)
air = lin("Airway", M_AIR, ["FMA7394", "FMA55099"], 0.5)
heart = imp("FMA7274", 0.2, "Heart"); heart.data.materials.append(M_HEARTH)
skin = imp("FMA7163", 0.06, "Skin"); skin.data.materials.append(M_SKIN)

def W(o): return [o.matrix_world @ v.co for v in o.data.vertices]
def slice_c(pts, z, h=0.18):
    s = [p for p in pts if abs(p.z - z) < h]
    if len(s) < 3: return None
    c = sum(s, Vector()) / len(s); r = sum(math.hypot(p.x - c.x, p.y - c.y) for p in s) / len(s)
    return c, r
P_ij, P_bcv, P_svc, P_car = W(ij), W(bcv), W(svc), W(car)
zt_ij = max(p.z for p in P_ij); zt_car = max(p.z for p in P_car)
# venous centreline: IJ -> right brachiocephalic -> SVC (top to bottom)
cl = []
z = zt_ij - 0.25
while z > min(p.z for p in P_svc) + 0.2:
    src = P_ij if z > 136.0 else (P_bcv if z > 132.0 else P_svc)
    r = slice_c(src, z)
    if r: cl.append(r[0])
    z -= 0.35
# smooth
for _ in range(3):
    cl = [cl[0]] + [(cl[i - 1] + cl[i] * 2 + cl[i + 1]) / 4 for i in range(1, len(cl) - 1)] + [cl[-1]]
CAJ = cl[-1]  # cavo-atrial junction (bottom of SVC)
ijtop, ijr = slice_c(P_ij, zt_ij - 0.25); cartop, carr = slice_c(P_car, zt_car - 0.25)
print("IJ top", ijtop, ijr, "CAR top", cartop, carr, "CAJ", CAJ, "n", len(cl))

def tube(name, pts, r, m, res=6):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS" if len(pts) > 2 else "POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    if len(pts) > 2: sp.use_endpoint_u = True; sp.order_u = 3
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob); ob.data.materials.append(m); return ob
# neck extensions up toward the jaw (vessel segments in the atlas end low in the neck)
ijx = tube("IJ_ext", [ijtop - Vector((0, 0, 0.6)), ijtop + Vector((-0.2, 0.15, 2.5)), Vector((ijtop.x - 0.7, ijtop.y + 1.4, 146.5))], ijr * 1.05, M_VEIN)
carx = tube("Car_ext", [cartop - Vector((0, 0, 0.6)), cartop + Vector((0.0, 0.2, 2.6)), Vector((cartop.x - 0.2, cartop.y + 1.2, 146.0))], carr * 1.0, M_ART)

# puncture target + skin entry
T = None
for p in cl:
    if abs(p.z - 138.4) < 0.2: T = p; break
T = T or cl[2]
dg = bpy.context.evaluated_depsgraph_get()
def ray(obj, o_, d_):
    ev = obj.evaluated_get(dg); mi = ev.matrix_world.inverted()
    ok, loc, n, i = ev.ray_cast(mi @ o_, (mi.to_3x3() @ d_).normalized())
    return (ev.matrix_world @ loc) if ok else None
E = ray(skin, Vector((T.x, -40, T.z + 1.9)), Vector((0, 1, 0)))
D = (T - E).normalized(); DEPTH = (T - E).length + 0.15
SK = ray(skin, Vector((T.x - 0.2, -40, T.z - 0.35)), Vector((0, 1, 0)))
print("T", T, "E", E, "angle to skin deg", math.degrees(math.asin(max(-1, min(1, -D.y)))) if E else None, "depth", DEPTH)

# probe (linear, transverse) on the skin over the IJ
bpy.ops.mesh.primitive_cube_add(size=1, location=SK + Vector((0, -0.55, 0)))
probe = bpy.context.active_object; probe.name = "Probe"; probe.scale = (3.2, 1.1, 0.7)
bv = probe.modifiers.new("bv", "BEVEL"); bv.width = 0.2; bv.segments = 4
probe.data.materials.append(M_PROBE)
bpy.ops.mesh.primitive_cube_add(size=1, location=SK + Vector((0, -2.6, -0.05)))
cord = bpy.context.active_object; cord.name = "ProbeHandle"; cord.scale = (1.9, 3.2, 0.5)
bv = cord.modifiers.new("bv", "BEVEL"); bv.width = 0.22; bv.segments = 4
cord.data.materials.append(M_PROBE)
bpy.ops.mesh.primitive_cube_add(size=1, location=SK + Vector((0, -0.02, 0)))
lens_ = bpy.context.active_object; lens_.name = "ProbeLens"; lens_.scale = (3.0, 0.08, 0.5); lens_.data.materials.append(M_GREEN)

# needle rig (tip at rig origin, pointing along +Z local == D)
rig = bpy.data.objects.new("NeedleRig", None); sc.collection.objects.link(rig)
rig.rotation_mode = "QUATERNION"; rig.rotation_quaternion = D.to_track_quat("Z", "Y")
def cyl(name, r, z0, z1, m, verts=24, parent=rig):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=verts, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; return o
NL = 5.0
needle = cyl("Needle", 0.045, -NL, 0, M_STEEL)
hub = cyl("Hub", 0.2, -NL - 0.6, -NL, M_PLAST)
barrel = cyl("Barrel", 0.55, -NL - 5.0, -NL - 0.6, M_PLAST, 32)
bpy.ops.mesh.primitive_cylinder_add(radius=0.48, depth=1.0, vertices=32, location=(0, 0, -0.5))
fillo = bpy.context.active_object; fillo.name = "Fill"; fillo.data.materials.append(M_DARK)
fillo.parent = rig; fillo.location = (0, 0, -NL - 0.65); fillo.scale = (1, 1, 0.001)
PZ0 = -NL - 1.1
plunger = cyl("Plunger", 0.5, PZ0 - 0.2, PZ0 + 0.2, solid("Rubber", (0.1, 0.1, 0.12), 0.6))
rod = cyl("Rod", 0.1, -6.8, -0.2, M_PLAST, 12, parent=plunger)
thumb = cyl("Thumb", 0.65, -7.0, -6.8, M_PLAST, 32, parent=plunger)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, location=(0, 0, 0)); flash = bpy.context.active_object
flash.name = "Flash"; flash.data.materials.append(M_FLASH); flash.parent = rig; flash.scale = (0.001,) * 3

# guidewire / catheter paths: outside skin -> E -> T -> down the vein to the CAJ
ip = min(range(len(cl)), key=lambda i: (cl[i] - T).length)
path_in = [E - D * 6.0, E - D * 2.0, E, T] + cl[ip + 1:]
wire = tube("Wire", path_in, 0.035, M_WIRE, 3)
cath_pts = [E - D * 2.5, E] + [T] + cl[ip + 1:]
cath = tube("Catheter", cath_pts, 0.14, M_CATH, 4)
press = tube("PressorFlow", cath_pts, 0.155, M_PRESS, 4)
# dilator rides the wire through the skin
dil = cyl("Dilator", 0.16, -4.0, 0.0, M_DIL, 24, parent=None)
dil.rotation_mode = "QUATERNION"; dil.rotation_quaternion = D.to_track_quat("Z", "Y")
# lost wire for the twist: slides from the SVC into the heart
hcen = sum((heart.matrix_world @ Vector(c) for c in heart.bound_box), Vector()) / 8
lost_pts = [ijtop + Vector((0, 0, 2.0)), ijtop] + cl[2:] + [CAJ + Vector((0.6, -0.4, -2.0)), CAJ + Vector((1.6, -1.0, -4.0)), CAJ + Vector((2.2, -1.6, -6.5))]
lost = tube("LostWire", lost_pts, 0.09, M_LOST, 3)
# tip target ring at the cavo-atrial junction
bpy.ops.mesh.primitive_torus_add(major_radius=0.9, minor_radius=0.08, location=CAJ); ring = bpy.context.active_object
ring.name = "TipRing"; ring.data.materials.append(M_GREEN)

# ---------------- world + lights ----------------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]; bgn.inputs["Color"].default_value = (0.004, 0.006, 0.018, 1)
NECK = Vector((-1.0, -11.0, 137.0))
def light(name, loc, energy, col, size=20):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    tc = lo.constraints.new("TRACK_TO"); tg = bpy.data.objects.new(name + "_t", None); sc.collection.objects.link(tg)
    tg.location = NECK; tc.target = tg; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
light("Key", NECK + Vector((-30, -40, 30)), 60000, (1.0, 0.93, 0.88), 30)
light("RimC", NECK + Vector((35, 25, 15)), 40000, (0.3, 0.8, 1.0), 25)
light("RimP", NECK + Vector((-25, 30, -10)), 30000, (1.0, 0.3, 0.6), 25)

# ---------------- cameras ----------------
def cam(name, lens=50):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    cd.clip_start = 0.3; cd.clip_end = 1000
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    t = bpy.data.objects.new(name + "_aim", None); sc.collection.objects.link(t)
    c = co.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return co, t
def keyloc(o, f, v, interp="BEZIER"):
    prefs.keyframe_new_interpolation_type = interp
    o.location = v; o.keyframe_insert("location", frame=f)
S1, S2, S3, S4, S5, S6, END = 0, tl.S2, tl.S3, tl.S4, tl.S5, tl.S6, tl.END
# 1: hook - hologram head/neck/chest, push in on the right neck
c1, a1 = cam("Cam1", 40)
keyloc(c1, F(S1), NECK + Vector((-14, -32, 2.5))); keyloc(c1, F(S2), NECK + Vector((-9, -22, 1.5)))
keyloc(a1, F(S1), NECK + Vector((0, 0, -3.0))); keyloc(a1, F(S2), NECK + Vector((-1.2, 0, -0.5)))
# 2: probe on the neck (ultrasound inset in post)
c2, a2 = cam("Cam2", 45)
keyloc(c2, F(S2), SK + Vector((-6, -13, 5))); keyloc(c2, F(S3), SK + Vector((-5, -11, 4)))
keyloc(a2, F(S2), SK + Vector((0.5, 0.5, -0.8))); keyloc(a2, F(S3), SK + Vector((0.5, 0.5, -0.8)))
# 3: slow-mo needle + wire, lateral oblique, then tilt down with the wire
c3, a3 = cam("Cam3", 45)
mid = (E + T) / 2
keyloc(c3, F(S3), mid + Vector((-13, -9, 3))); keyloc(c3, F(tl.WIRE0), mid + Vector((-11, -8, 2)))
keyloc(c3, F(S4), mid + Vector((-15, -13, -3)))
keyloc(a3, F(S3), mid + Vector((0, 0.5, 0))); keyloc(a3, F(tl.WIRE0), mid + Vector((0, 0.8, -0.5)))
keyloc(a3, F(S4), (T + CAJ) / 2 + Vector((0, 0, 1.5)))
# 4: catheter in, front-right wide of neck + upper chest
c4, a4 = cam("Cam4", 40)
cc = (T + CAJ) / 2
keyloc(c4, F(S4), cc + Vector((-9, -20, 3))); keyloc(c4, F(S5), cc + Vector((-7, -17, 2)))
keyloc(a4, F(S4), cc + Vector((0, 0, 0.5))); keyloc(a4, F(S5), cc + Vector((0, 0, -0.5)))
# 5: twist - lost wire into the heart
c5, a5 = cam("Cam5", 45)
lc = CAJ + Vector((0.3, 0, 2.5))
keyloc(c5, F(S5), lc + Vector((-7, -25, 2))); keyloc(c5, F(S6), lc + Vector((-5, -21, 0)))
keyloc(a5, F(S5), lc); keyloc(a5, F(S6), lc + Vector((0, 0, -0.8)))
# 6: hero orbit with line in place
c6, a6 = cam("Cam6", 40)
oc = cc + Vector((0, 0, 1.0))
for i in range(7):
    t = S6 + (END - S6) * i / 6; ang = math.radians(-40 + 55 * i / 6)
    keyloc(c6, F(t), oc + Vector((math.sin(ang) * 21, -math.cos(ang) * 21, 3 - i * 0.3)), "LINEAR")
keyloc(a6, F(S6), oc)
for name, c, t0 in (("s1", c1, S1), ("s2", c2, S2), ("s3", c3, S3), ("s4", c4, S4), ("s5", c5, S5), ("s6", c6, S6)):
    mk = sc.timeline_markers.new(name, frame=F(t0)); mk.camera = c
sc.camera = c1

# ---------------- visibility per shot ----------------
def vis(o, spans):
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    shots = [(S1, S2), (S2, S3), (S3, S4), (S4, S5), (S5, S6), (S6, END)]
    for i, (a, b) in enumerate(shots):
        o.hide_render = not (i in spans); o.keyframe_insert("hide_render", frame=F(a))
vis(probe, {1}); vis(cord, {1}); vis(lens_, {1})
for o in [rig, needle, hub, barrel, fillo, plunger, rod, thumb, flash]: vis(o, {2})
vis(wire, {2, 3}); vis(dil, {3}); vis(cath, {3, 5}); vis(press, {3, 5}); vis(ring, {3})
vis(lost, {4})

# ---------------- animation ----------------
prefs.keyframe_new_interpolation_type = "BEZIER"
def rigat(t, depth):
    rig.location = E + D * depth; rig.keyframe_insert("location", frame=F(t))
rigat(S3, -0.8); rigat(tl.NEEDLE0, -0.3); rigat(tl.NEEDLE1, DEPTH); rigat(END, DEPTH)
def fill_at(t, v):
    fillo.scale = (1, 1, max(0.001, v)); fillo.keyframe_insert("scale", frame=F(t))
    plunger.location = (0, 0, PZ0 - max(0.0, v)); plunger.keyframe_insert("location", frame=F(t))
fill_at(S3, 0.0); fill_at(tl.NEEDLE0 + 0.4, 0.15); fill_at(tl.POP - 0.01, 0.2); fill_at(tl.POP + 0.3, 1.6); fill_at(END, 1.6)
fs = M_FLASH.node_tree.nodes["P"].inputs["Emission Strength"]
for t, v, s in ((tl.POP - 0.02, 0, 0.001), (tl.POP + 0.03, 40, 1.0), (tl.POP + 0.35, 0, 0.001)):
    fs.default_value = v; fs.keyframe_insert("default_value", frame=F(t))
    flash.scale = (s, s, s); flash.keyframe_insert("scale", frame=F(t))
# syringe parts vanish when the wire goes in (needle stays)
for o in (barrel, fillo, plunger, rod, thumb):
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    o.hide_render = True; o.keyframe_insert("hide_render", frame=F(tl.WIRE0 - 0.1))
# wire grows along the path
prefs.keyframe_new_interpolation_type = "BEZIER"
L_in = sum((path_in[i + 1] - path_in[i]).length for i in range(len(path_in) - 1))
f0 = 4.0 / L_in  # first 4 cm sits outside the skin (held)
for t, v in ((S3, f0 * 0.6), (tl.WIRE0, f0 * 0.6), (tl.WIRE1, 0.97), (END, 0.97)):
    wire.data.bevel_factor_end = v; wire.data.keyframe_insert("bevel_factor_end", frame=F(t))
# needle comes out before dilation (hidden in shot 4 anyway)
# dilator: in and out over the wire
def dil_at(t, depth):
    dil.location = E + D * depth; dil.keyframe_insert("location", frame=F(t))
dil_at(S4, -3.0); dil_at(tl.DIL0, -2.6); dil_at((tl.DIL0 + tl.DIL1) / 2, -0.6); dil_at(tl.DIL1, -3.5); dil_at(END, -3.5)
prefs.keyframe_new_interpolation_type = "CONSTANT"
dil.hide_render = True; dil.keyframe_insert("hide_render", frame=F(tl.DIL1 + 0.05))
prefs.keyframe_new_interpolation_type = "BEZIER"
# catheter slides over the wire to the CAJ; pressor glow after
for ob in (cath, press):
    for t, v in ((S4, 0.0), (tl.CATH0, 0.0), (tl.CATH1, 1.0), (END, 1.0)):
        ob.data.bevel_factor_end = v; ob.data.keyframe_insert("bevel_factor_end", frame=F(t))
pe = M_PRESS.node_tree.nodes["P"].inputs["Emission Strength"]
for t, v in ((S4, 0), (tl.CATH1, 0), (tl.BOOM, 12), (tl.BOOM + 0.4, 4), (END, 4)):
    pe.default_value = v; pe.keyframe_insert("default_value", frame=F(t))
pa = M_PRESS.node_tree.nodes["P"].inputs["Alpha"]
for t, v in ((S4, 0.0), (tl.CATH1, 0.0), (tl.BOOM, 0.85), (END, 0.85)):
    pa.default_value = v; pa.keyframe_insert("default_value", frame=F(t))
# wire withdrawn once the catheter is in: shrink from the tip
for t, v in ((tl.CATH1, 0.97), (tl.CATH1 + 0.6, 0.0)):
    wire.data.bevel_factor_end = v; wire.data.keyframe_insert("bevel_factor_end", frame=F(t))
# lost wire: a segment slides from SVC into the heart (twist)
for t, a_, b_ in ((S5, 0.0, 0.45), (S5 + 0.5, 0.0, 0.45), (S6 - 0.2, 0.55, 1.0), (END, 0.55, 1.0)):
    lost.data.bevel_factor_start = a_; lost.data.bevel_factor_end = b_
    lost.data.keyframe_insert("bevel_factor_start", frame=F(t)); lost.data.keyframe_insert("bevel_factor_end", frame=F(t))
# carotid pulses (the boss) on every beat; flashes hot in the hook
ae = M_ART.node_tree.nodes["P"].inputs["Emission Strength"]
for b in tl.BEATS:
    for dt, v in ((0.0, 0.6), (0.06, 3.0 if b < S3 else 1.6), (0.2, 0.6)):
        ae.default_value = v; ae.keyframe_insert("default_value", frame=b * FPS + 1 + dt * FPS)
# probe screen glow in shots 2-3
pre = M_PROBE.node_tree.nodes["P"].inputs["Emission Strength"]
for t, v in ((S2 - 0.01, 0), (S2 + 0.2, 0.15), (S4, 0.15)):
    pre.default_value = v; pre.keyframe_insert("default_value", frame=F(t))
# tip ring pulse
for i in range(12):
    t = S4 + i * 0.25; s = 1.0 if i % 2 == 0 else 1.25
    ring.scale = (s, s, s); ring.keyframe_insert("scale", frame=F(t))

# ---------------- render settings ----------------
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 10; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 10; sc.cycles.use_adaptive_sampling = True
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = 100
r.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("look", e)
r.image_settings.file_format = "PNG"

# ---------------- projections for overlays ----------------
proj = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); camo = sc.camera
    def P(v):
        c = world_to_camera_view(sc, camo, v); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
    proj[f] = {"cam": camo.name, "car": P(cartop + Vector((0, 0, 1.2))), "ij": P(ijtop + Vector((0, 0, 1.2))), "T": P(T), "E": P(E),
               "tip": P(rig.matrix_world.translation.copy()), "caj": P(CAJ), "probe": P(SK + Vector((0, -1.4, 0))),
               "heart": P(hcen), "lost": P(lost_pts[-3])}
json.dump({"fps": FPS, "frames": proj}, open(PROJ, "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print("BUILD_OK", sc.frame_start, sc.frame_end)
