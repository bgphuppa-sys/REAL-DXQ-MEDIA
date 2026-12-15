exec(open("/tmp/claude-0/s/393412763646/scratchpad/ptx/src/build_head.py").read())
# ---------------- tension pneumothorax -> needle decompression scene (BodyParts3D, CC BY-SA 2.1 JP) ----------------
import numpy as np
CY = (0.25, 0.85, 1.0); GRN = (0.2, 1.0, 0.45); YEL = (1.0, 0.8, 0.15)
M_BONE = holo("Bone", CY, 1.1, 1.4, 0.012)
M_SKIN = holo("Skin", (0.25, 0.45, 1.0), 0.55, 3.0, 0.0)
M_LUNG = holo("Lung", (1.0, 0.42, 0.62), 1.3, 1.3, 0.035)
M_LUNGR = holo("LungR", (1.0, 0.35, 0.55), 1.6, 1.2, 0.05)
M_AIRW = holo("Airway", (0.6, 0.9, 1.0), 1.6, 1.2, 0.05)
M_HEARTH = holo("HeartHolo", (1.0, 0.22, 0.35), 1.6, 1.4, 0.03)
M_VEIN = solid("Vein", (0.04, 0.12, 0.55), 0.2, em=(0.1, 0.3, 1.0), ems=1.2, alpha=0.6)
M_ART = solid("Artery", (0.55, 0.02, 0.03), 0.3, em=(1, 0.05, 0.07), ems=0.6, alpha=0.6)
M_STEEL = solid("Steel", (0.85, 0.87, 0.9), 0.15, metal=1.0)
M_CANN = solid("Cannula", (1.0, 0.45, 0.05), 0.35, em=(1.0, 0.4, 0.05), ems=1.2)
M_PLAST = holo("Plastic", (0.85, 0.95, 1.0), 1.2, 1.5, 0.06)
M_DRAIN = solid("Drain", (0.9, 0.95, 1.0), 0.3, em=(0.6, 1.0, 0.7), ems=2.5, alpha=0.9)
M_TRI = solid("Tri", (0.1, 1, 0.4), 0.5, em=GRN, ems=8.0)

def air_mat():
    m, nt = mat("Air"); o = out(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 0.6; nz.name = "NZ"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.45; mr.inputs["From Max"].default_value = 0.8
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 0.4
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(pw.outputs[0], ad.inputs[0]); nt.links.new(mr.outputs[0], ad.inputs[1])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.use_clamp = True; mu.name = "AMUL"
    nt.links.new(ad.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 1.0
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.9, 1.0, 1); em.inputs["Strength"].default_value = 1.5; em.name = "EM"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"]); return m
M_AIR = air_mat()

def lin(name, mat_, ids, dec=None):
    objs = [imp(f, dec) for f in ids]
    o = join(objs, name) if len(objs) > 1 else objs[0]
    o.name = name; o.data.materials.clear(); o.data.materials.append(mat_); return o

# ---------- anatomy ----------
ribs_ids = ["FMA7857", "FMA7882", "FMA7909", "FMA7957", "FMA8066", "FMA8175", "FMA8229", "FMA8283", "FMA8364", "FMA8445",
            "FMA7987", "FMA8012", "FMA8039", "FMA8148", "FMA8093", "FMA8202", "FMA8256", "FMA8310", "FMA8391", "FMA8472",
            "BP24", "BP28", "FMA7486", "FMA7487", "FMA7488", "FMA13322", "FMA13323",
            "FMA9165", "FMA9187", "FMA9209", "FMA9248", "FMA9922", "FMA9945", "FMA9968", "FMA9991", "FMA10014", "FMA10037"]
# keep raw copies of right ribs 2,3,5,6 + clavicle for landmarking
def verts_of(fid):
    o = imp(fid); co = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co)
    bpy.data.objects.remove(o); return co.reshape(-1, 3)
R2, R3, R5, R6, CLR = (verts_of(f) for f in ("FMA7882", "FMA7909", "FMA8066", "FMA8175", "FMA13322"))
bones = lin("Bones", M_BONE, ribs_ids, 0.35)
lungR = lin("LungR", M_LUNGR, ["FMA7333", "FMA7337", "FMA7383"], 0.3)
lungL = lin("LungL", M_LUNG, ["FMA7370", "FMA7371"], 0.3)
airp = lungR.copy(); airp.data = lungR.data.copy(); airp.name = "AirPocket"; sc.collection.objects.link(airp)
airp.data.materials.clear(); airp.data.materials.append(M_AIR)
sm = airp.modifiers.new("sm", "SMOOTH"); sm.iterations = 8; sm.factor = 0.8
heart = imp("FMA7274", 0.2, "Heart"); heart.data.materials.append(M_HEARTH); center_origin(heart)
trach = lin("Trachea", M_AIRW, ["FMA7394", "FMA55099"], 0.5)
svc = imp("FMA4720", None, "SVC"); svc.data.materials.append(M_VEIN)
aorta = lin("Aorta", M_ART, ["FMA3736", "FMA3768"])
ijr = imp("FMA4754", None, "IJ_R"); ijr.data.materials.append(M_VEIN); center_origin(ijr)
ijl = imp("FMA4762", None, "IJ_L"); ijl.data.materials.append(M_VEIN); center_origin(ijl)
skin = imp("FMA7163", 0.06, "Skin"); skin.data.materials.append(M_SKIN)
# trim arms / legs / head from the skin so lateral shots see the chest wall
bm = bmesh.new(); bm.from_mesh(skin.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > 15.6 or v.co.z < 106 or v.co.z > 147], context="VERTS")
bm.to_mesh(skin.data); bm.free()

# mediastinum rig (shifts to the left = +X under tension)
med = bpy.data.objects.new("Med", None); sc.collection.objects.link(med)
for o in (heart, trach, svc, aorta): o.parent = med
HIL_R = Vector((-4.6, -10.2, 124.8))
for o in (lungR, airp):
    o.data.transform(Matrix.Translation(-HIL_R)); o.location = HIL_R
HIL_L = Vector((6.5, -10.5, 124.0))
lungL.data.transform(Matrix.Translation(-HIL_L)); lungL.location = HIL_L

# ---------- landmarks ----------
def W(o): return [o.matrix_world @ v.co for v in o.data.vertices]
dg = bpy.context.evaluated_depsgraph_get()
def ray(obj, o_, d_):
    ev = obj.evaluated_get(dg); mi = ev.matrix_world.inverted()
    ok, loc, n, i = ev.ray_cast(mi @ o_, (mi.to_3x3() @ d_).normalized())
    return (ev.matrix_world @ loc) if ok else None
YB = -11.6  # just anterior to the mid-axillary line (cm)
def lat_band(V, y0, h=1.0):
    s = V[(np.abs(V[:, 1] - y0) < h) & (V[:, 0] < V[:, 0].min() + 2.5)]
    return s
r5 = lat_band(R5, YB); r6 = lat_band(R6, YB)
z5lo, z6hi = r5[:, 2].min(), r6[:, 2].max()
ZB = z6hi + 0.4 * (z5lo - z6hi)
print("rib5 low", z5lo, "rib6 high", z6hi, "site z", ZB)
E = ray(skin, Vector((-40, YB, ZB)), Vector((1, 0, 0)))
if E is None or E.x < -16: E = Vector((min(r5[:, 0].min(), r6[:, 0].min()) - 1.2, YB, ZB))
D = Vector((1, 0.12, 0)).normalized()
pl = ray(lungR, E + D * 0.2, D)
DEPTH = ((pl - E).length if pl else 2.8) + 1.3
print("E", E, "pleura", pl, "DEPTH", DEPTH)
# 2nd ICS mid-clavicular line
xm = (CLR[:, 0].min() + CLR[:, 0].max()) / 2
def ant_z(V):
    s = V[np.abs(V[:, 0] - xm) < 0.8]; s = s[s[:, 1] < s[:, 1].min() + 1.2]; return s[:, 2].mean(), s[:, 1].min()
z2, y2 = ant_z(R2); z3, y3 = ant_z(R3)
A = ray(skin, Vector((xm, -40, (z2 + z3) / 2)), Vector((0, 1, 0))) or Vector((xm, min(y2, y3) - 1.0, (z2 + z3) / 2))
print("MCL x", xm, "A", A)
R5L = Vector(r5.mean(0)); R6L = Vector(r6.mean(0))

# ---------- needle (14G cannula over needle, 8 cm) ----------
rig = bpy.data.objects.new("NeedleRig", None); sc.collection.objects.link(rig)
rig.rotation_mode = "QUATERNION"; rig.rotation_quaternion = D.to_track_quat("Z", "Y")
def cyl(name, r, z0, z1, m, verts=24, parent=rig):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=verts, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; return o
NL = 8.0
needle = cyl("Needle", 0.05, -NL, 0, M_STEEL)
bpy.ops.mesh.primitive_cone_add(radius1=0.05, radius2=0.0, depth=0.25, vertices=16, location=(0, 0, 0.12))
tipc = bpy.context.active_object; tipc.name = "Tip"; tipc.data.materials.append(M_STEEL); tipc.parent = rig
cann = cyl("Cannula", 0.085, -NL + 0.2, -0.35, M_CANN)
hub = cyl("Hub", 0.32, -NL - 0.9, -NL + 0.2, M_CANN, 24)
barrel = cyl("Barrel", 0.42, -NL - 4.2, -NL - 0.9, M_PLAST, 24)
NPARTS = [rig, needle, tipc, cann, hub, barrel]

# ---------- chest drain path (through the triangle of safety, up toward the apex) ----------
Vl = np.array([tuple(v) for v in W(lungR)])
path = [E - D * 6.0, E - D * 2.0, E, E + D * (DEPTH - 0.6)]
for dz in (2.5, 5.5, 8.5, 11.0):
    z = ZB + dz; s = Vl[(np.abs(Vl[:, 2] - z) < 0.5) & (np.abs(Vl[:, 1] - (YB + 0.5)) < 2.5)]
    if len(s): p = s[s[:, 0].argmin()]; path.append(Vector((p[0] + 1.0, p[1], z)))
top = Vl[Vl[:, 2].argmax()]; path.append(Vector((top[0] + 0.4, top[1] - 0.3, top[2] - 1.6)))
def tube(name, pts, r, m, res=6, nurbs=True):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS" if nurbs else "POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    if nurbs: sp.use_endpoint_u = True; sp.order_u = 3
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob); ob.data.materials.append(m); return ob
drain = tube("Drain", path, 0.25, M_DRAIN, 4)
APEX = path[-1]
# triangle of safety on the skin (base = 5th ICS level, apex toward the axilla)
def onskin(y, z):
    return ray(skin, Vector((-40, y, z)), Vector((1, 0, 0))) or Vector((E.x, y, z))
tri_pts = [onskin(YB - 3.8, ZB - 0.8), onskin(YB + 3.0, ZB - 0.8), onskin(YB - 0.4, ZB + 7.6)]
tri_pts = [p - Vector((0.25, 0, 0)) for p in tri_pts]
tri = tube("Triangle", tri_pts + [tri_pts[0]], 0.09, M_TRI, 2, nurbs=False)
trc = sum(tri_pts, Vector()) / 3
hcen = heart.matrix_world.translation.copy()

# ---------- world + lights ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.006, 0.018, 1)
CH = Vector((-1.0, -11.0, 124.5))
def light(name, loc, energy, col, size=20):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    tc = lo.constraints.new("TRACK_TO"); tg = bpy.data.objects.new(name + "_t", None); sc.collection.objects.link(tg)
    tg.location = CH; tc.target = tg; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
light("Key", CH + Vector((-35, -40, 30)), 60000, (1.0, 0.93, 0.88), 30)
light("RimC", CH + Vector((35, 25, 15)), 40000, (0.3, 0.8, 1.0), 25)
light("RimP", CH + Vector((-40, 20, -10)), 30000, (1.0, 0.3, 0.6), 25)

# ---------- cameras (fast cutting) ----------
def cam(name, lens=40):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
    cd.clip_start = 0.3; cd.clip_end = 1000
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    t = bpy.data.objects.new(name + "_aim", None); sc.collection.objects.link(t)
    c = co.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return co, t
def keyloc(o, f, v, interp="BEZIER"):
    prefs.keyframe_new_interpolation_type = interp
    o.location = v; o.keyframe_insert("location", frame=f)
C = tl.CUTS + [tl.END]
def orbit(r, ang, dz): return Vector((math.sin(math.radians(ang)) * r, -math.cos(math.radians(ang)) * r, dz))
RL = Vector((-6.5, -10.5, 124.5)); TR = Vector((0, -9.8, 133.5))
shots = []
def shot(i, lens, pos0, pos1, aim0, aim1, interp="BEZIER"):
    c, a = cam(f"Cam{i+1}", lens)
    keyloc(c, F(C[i]), pos0, interp); keyloc(c, F(C[i + 1]), pos1, interp)
    keyloc(a, F(C[i]), aim0, interp); keyloc(a, F(C[i + 1]), aim1, interp)
    shots.append(c); return c
shot(0, 38, CH + orbit(40, -20, 5), CH + orbit(29, -12, 2.5), CH + Vector((0, 0, 2)), CH + Vector((-1.5, 0, 1)))         # hook push-in
shot(1, 45, RL + orbit(26, -48, 6), RL + orbit(21, -38, 4), RL, RL + Vector((0.5, 0, 0)))                              # right lung collapsing
shot(2, 45, TR + orbit(22, 8, 3), TR + orbit(18, -4, 1), TR + Vector((0, 0, -1)), TR + Vector((0.6, 0, -1.5)))         # trachea shoved
shot(3, 36, CH + orbit(35, 25, 7), CH + orbit(35, -15, 5), CH + Vector((0, 0, 3)), CH + Vector((0, 0, 3)))            # wide: veins + shift
shot(4, 38, CH + orbit(36, -58, 4), CH + orbit(32, -52, 3), CH + Vector((-4, 0, 0)), CH + Vector((-4, 0, 0.5)))         # quiz wide oblique
shot(5, 42, CH + orbit(27, -62, 3), CH + orbit(24, -58, 2), (A + E) / 2, (A + E) / 2 + Vector((0, 0, -0.5)))         # quiz push
shot(6, 45, E + Vector((-17, -9, 5)), E + Vector((-12, -7, 3)), E + Vector((1, 0, 0)), E + Vector((1.5, 0, 0)))         # needle approach
shot(7, 50, E + Vector((-8.5, -9.5, 3.2)), E + Vector((-7.5, -8.5, 2.6)), E + D * 2.2, E + D * 2.6)                     # slow-mo pop
shot(8, 36, CH + orbit(34, -10, 3), CH + orbit(31, -4, 2), CH, CH)                                                     # re-expansion wide
shot(9, 38, CH + orbit(33, 30, 4), CH + orbit(33, -20, 2), CH, CH, "LINEAR")                                          # victory whip-orbit
shot(10, 42, E + Vector((-20, -12, 7)), E + Vector((-17, -10, 6)), trc + Vector((1, 0, 0)), trc + Vector((1, 0, 0)))    # twist: triangle
mp = (E + APEX) / 2
shot(11, 38, mp + Vector((-26, -20, 6)), mp + Vector((-22, -18, 4)), mp + Vector((2, 0, 0)), mp + Vector((2, 0, 1)))   # drain to apex
c13, a13 = cam("Cam13", 36)
for i in range(7):
    t = tl.S_CTA + (tl.END - tl.S_CTA) * i / 6
    keyloc(c13, F(t), CH + orbit(36, -40 + 60 * i / 6, 5 - i * 0.4), "LINEAR")
keyloc(a13, F(tl.S_CTA), CH + Vector((-1, 0, 1)))
shots.append(c13)
for i, c in enumerate(shots):
    mk = sc.timeline_markers.new(f"s{i+1}", frame=F(C[i])); mk.camera = c
sc.camera = shots[0]

# ---------- visibility ----------
def vis_from(o, t_on=None, t_off=None):
    prefs.keyframe_new_interpolation_type = "CONSTANT"
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
    if t_on is not None: o.hide_render = False; o.keyframe_insert("hide_render", frame=F(t_on))
    if t_off is not None: o.hide_render = True; o.keyframe_insert("hide_render", frame=F(t_off))
for o in NPARTS: vis_from(o, tl.S_ANS, tl.CUTS[11])
vis_from(tri, tl.S_TW + 0.3)
vis_from(drain, tl.CUTS[11])

# ---------- physiology animation ----------
prefs.keyframe_new_interpolation_type = "LINEAR"
am = M_AIR.node_tree.nodes["AMUL"].inputs[1]; ae = M_AIR.node_tree.nodes["EM"].inputs["Strength"]
nzw = M_AIR.node_tree.nodes["NZ"].inputs["W"]
for f in range(1, F(tl.END) + 1, 2):
    t = (f - 1) / FPS; k = tl.collapse(t); s = tl.shift(t)
    sR = 1 - 0.5 * k
    lungR.scale = (sR, sR * 0.92 + 0.08, sR); lungR.keyframe_insert("scale", frame=f)
    med.location = (2.2 * s, 0, 0); med.keyframe_insert("location", frame=f)
    lungL.scale = (1 - 0.12 * s, 1, 1 - 0.03 * s); lungL.keyframe_insert("scale", frame=f)
    for ij in (ijr, ijl):
        b = 1 + 0.9 * s; ij.scale = (b, b, 1); ij.keyframe_insert("scale", frame=f)
    am.default_value = 0.03 + 0.5 * k; am.keyframe_insert("default_value", frame=f)
    ae.default_value = 0.5 + 2.2 * k; ae.keyframe_insert("default_value", frame=f)
    nzw.default_value = t * 0.9; nzw.keyframe_insert("default_value", frame=f)
    # racing heart while tension builds; calmer after decompression
    hb = 1.0
    for b in tl.BEATS:
        if b <= t < b + 0.25: hb = 1 + (0.05 if t < tl.S_FIX else 0.03) * math.sin(math.pi * (t - b) / 0.25)
    heart.scale = (hb, hb, hb); heart.keyframe_insert("scale", frame=f)
# needle: fast approach (speed ramp), slow-mo creep, pop, hold
prefs.keyframe_new_interpolation_type = "BEZIER"
def rigat(t, depth):
    rig.location = E + D * depth; rig.keyframe_insert("location", frame=F(t))
rigat(tl.S_ANS, -14.0); rigat(tl.NEEDLE0, -0.6); rigat(tl.POP - 0.05, DEPTH - 0.9); rigat(tl.POP + 0.12, DEPTH); rigat(tl.END, DEPTH)
# needle is withdrawn (cannula stays) as the twist begins
prefs.keyframe_new_interpolation_type = "CONSTANT"
for o in (needle, tipc, barrel):
    o.hide_render = True; o.keyframe_insert("hide_render", frame=F(tl.S_TW + 0.9))
# drain slides in along its path
prefs.keyframe_new_interpolation_type = "BEZIER"
for t, v in ((tl.CUTS[11], 0.12), (tl.DRAIN0, 0.12), (tl.DRAIN1, 1.0), (tl.END, 1.0)):
    drain.data.bevel_factor_end = v; drain.data.keyframe_insert("bevel_factor_end", frame=F(t))
tre = M_TRI.node_tree.nodes["P"].inputs["Emission Strength"]
for i in range(int((tl.END - tl.S_TW) / 0.3)):
    tre.default_value = 10 if i % 2 == 0 else 3; tre.keyframe_insert("default_value", frame=F(tl.S_TW + i * 0.3))

# ---------- render settings ----------
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8; sc.cycles.adaptive_threshold = 0.05; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 12; sc.cycles.use_adaptive_sampling = True
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = 100
r.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("look", e)
r.image_settings.file_format = "PNG"

# ---------- projections for overlays ----------
proj = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); camo = sc.camera
    def P(v):
        c = world_to_camera_view(sc, camo, v); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
    mo = med.matrix_world.translation
    proj[f] = {"cam": camo.name, "A": P(A), "E": P(E), "tip": P(rig.matrix_world.translation.copy()),
               "hub": P(rig.matrix_world @ Vector((0, 0, -NL - 0.9))), "trach": P(TR + mo), "mid": P(TR + Vector((0, 0, 4))),
               "midlo": P(TR + Vector((0, 0, -4))), "rl": P(lungR.matrix_world.translation + Vector((-2.5, -3, 1))), "air": P(Vector((-11.8, -12, 126.5))),
               "heart": P(hcen + mo), "r5": P(R5L), "r6": P(R6L), "apex": P(APEX), "tri": P(trc), "ijr": P(ijr.matrix_world.translation),
               "ch": P(CH), "pl": P(E + D * (DEPTH - 1.0))}
json.dump({"fps": FPS, "frames": proj}, open(PROJ, "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB)
print("BUILD_OK", sc.frame_start, sc.frame_end)
