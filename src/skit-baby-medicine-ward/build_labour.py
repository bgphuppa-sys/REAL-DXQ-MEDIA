# DrXQuest night-duty skit "The patient nobody wants": original voxel characters + set, built from primitives in Blender
import bpy, math, json, os, sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
W = "/tmp/claude-0/s/393412763646/scratchpad/labour"
sys.path.insert(0, W + "/src"); import tl
FPS = int(os.environ.get("SKIT_FPS", "15"))
def F(t): return int(round(t * FPS)) + 1
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(tl.END) - 1
prefs = bpy.context.preferences.edit
ENV = json.load(open(W + "/vo/env15.json"))
FONT = bpy.data.fonts.load(W + "/assets/PressStart2P.ttf")

# ---------- materials ----------
def mat(name, col, rough=0.75, em=None, ems=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.name = "P"
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Alpha"].default_value = alpha
    if em: p.inputs["Emission Color"].default_value = (*em, 1); p.inputs["Emission Strength"].default_value = ems
    return m
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def face_mat(name):
    m = bpy.data.materials.new("Face_" + name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.8
    tex = []
    for s in "cox":
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{W}/tex/{name}_{s}.png"); n.interpolation = "Closest"; tex.append(n)
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.name = "TALK"
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.name = "EXPR"
    nt.links.new(tex[0].outputs["Color"], m1.inputs[6]); nt.links.new(tex[1].outputs["Color"], m1.inputs[7])
    nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(tex[2].outputs["Color"], m2.inputs[7])
    nt.links.new(m2.outputs[2], p.inputs["Base Color"]); nt.links.new(m2.outputs[2], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.25
    m1.inputs[0].default_value = 0; m2.inputs[0].default_value = 0
    return m

def box(name, size, loc, m, parent=None, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def text(name, s, loc, size, m, rot=(math.radians(90), 0, 0), parent=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.01
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

# ---------- set: night-duty corridor ----------
M_FLOOR = bpy.data.materials.new("Floor"); M_FLOOR.use_nodes = True
nt = M_FLOOR.node_tree; ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 40
ck.inputs["Color1"].default_value = (*srgb("#aebccc"), 1); ck.inputs["Color2"].default_value = (*srgb("#8e9db0"), 1)
nt.links.new(ck.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=1, location=(7, 0, 0)); fl = bpy.context.active_object; fl.scale = (44, 24, 1); fl.data.materials.append(M_FLOOR)
M_WALL = mat("Wall", srgb("#b9d3dc"), 0.9)
box("Ceiling", (44, 24, 0.2), (7, 0, 4.6), mat("Ceil", srgb("#8fa3b3"), 0.9), bevel=0); M_TRIM = mat("Trim", srgb("#2a8f9a"), 0.6)
box("Wall", (44, 0.3, 5), (7, 3.15, 2.5), M_WALL, bevel=0)
box("Trim", (44, 0.32, 0.35), (7, 3.1, 1.0), M_TRIM, bevel=0)
box("WallL", (0.3, 10, 5), (-10.5, 0, 2.5), M_WALL, bevel=0)
M_DOOR = mat("Door", srgb("#3b4a63"), 0.5); M_WIN = mat("DoorWin", srgb("#9fd8ff"), 0.1, em=srgb("#9fd8ff"), ems=0.6)
DOORS = {"MEDICINE": (-5, srgb("#ff3d8b")), "SURGERY": (0, srgb("#4fd8eb")), "LABOUR": (6, srgb("#c88cff"))}
for nm, (x, col) in DOORS.items():
    box("Door_" + nm, (1.6, 0.12, 2.5), (x, 2.98, 1.25), M_DOOR)
    box("Win_" + nm, (0.5, 0.14, 0.5), (x, 2.96, 1.8), M_WIN, bevel=0)
    text("Sign_" + nm, nm, (x, 2.9, 3.0), 0.32, mat("Neon_" + nm, col, 0.3, em=col, ems=7.0))
# wall clock
M_CLK = mat("Clock", (0.95, 0.95, 0.95), 0.4); M_K = mat("Black", (0.02, 0.02, 0.03), 0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.08, vertices=32, location=(2.5, 2.98, 3.05), rotation=(math.radians(90), 0, 0))
clk = bpy.context.active_object; clk.data.materials.append(M_CLK)
hands = []
for i, (L_, w) in enumerate(((0.3, 0.04), (0.2, 0.06))):
    pv = empty(f"ClockPivot{i}", (2.5, 2.92, 3.05))
    h = box(f"Hand{i}", (w, 0.02, L_), (2.5, 2.92, 3.05 + L_ / 2), M_K, pv, bevel=0); hands.append(pv)
# nursing desk with paper piles
M_DESK = mat("Desk", srgb("#7a5a44"), 0.6); M_PAPER = mat("Paper", (0.95, 0.95, 0.92), 0.8)
box("Desk", (2.0, 0.9, 1.05), (-8.2, 1.2, 0.525), M_DESK)
for i in range(5): box(f"Pile{i}", (0.42, 0.32, 0.12 + 0.08 * i), (-8.9 + i * 0.35, 1.1, 1.1 + 0.04 * i), M_PAPER, bevel=0.005)
text("Sign_OT", "OT IN USE", (11.5, 2.9, 3.0), 0.26, mat("Neon_OT", srgb("#ff3030"), 0.3, em=srgb("#ff3030"), ems=9.0))
box("OTDoor", (1.6, 0.12, 2.5), (11.5, 2.98, 1.25), M_DOOR); box("OTWin", (0.5, 0.14, 0.5), (11.5, 2.96, 1.8), mat("OTWinM", srgb("#ff6060"), 0.1, em=srgb("#ff4040"), ems=1.5), bevel=0)
# ---------- bed + mum ----------
for i, pv in enumerate(hands):  # 3:00 am
    pv.rotation_euler = Euler((0, math.radians(0 if i == 0 else -90), 0))
bed = empty("BedRig", (-5, 0.3, 0))
M_BED = mat("BedFrame", srgb("#8aa0b8"), 0.4); M_MAT = mat("Mattress", (0.96, 0.96, 0.98), 0.8); M_BLK = mat("Blanket", srgb("#7fc6e0"), 0.85)
box("Frame", (1.0, 2.1, 0.14), (0, 0, 0.55), M_BED, bed)
box("Mat", (0.95, 2.0, 0.18), (0, 0, 0.7), M_MAT, bed)
box("Headboard", (1.0, 0.1, 0.8), (0, 1.05, 0.9), M_BED, bed)
for sx in (-0.42, 0.42):
    for sy in (-0.95, 0.95):
        box("Leg", (0.06, 0.06, 0.48), (sx, sy, 0.27), M_BED, bed, 0.005)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.05, location=(sx, sy, 0.07), rotation=(0, math.radians(90), 0))
        w_ = bpy.context.active_object; w_.data.materials.append(M_K); w_.parent = bed
box("Pillow", (0.7, 0.25, 0.4), (0, 0.85, 1.0), M_MAT, bed)
box("Drape", (0.97, 0.85, 0.46), (0, -0.55, 1.02), M_BLK, bed, 0.06)       # sheet tented over raised knees
box("Bump", (0.5, 0.42, 0.3), (0, 0.02, 0.98), M_BLK, bed, 0.12)           # term pregnancy under the sheet
box("IVPole", (0.04, 0.04, 1.9), (0.55, 0.95, 1.0), M_BED, bed, 0)
box("IVBag", (0.18, 0.05, 0.26), (0.55, 0.92, 1.85), mat("IVB", (0.85, 0.95, 1.0), 0.1, alpha=0.6), bed, 0.02)
CH = {}
CH = {}
def character(name, skin, top, pants, hair, hscale=1.0, wscale=1.0, coat=None, cap=None, parent=None, loc=(0, 0, 0), seated=False):
    root = empty(name, loc, parent); root.rotation_mode = "XYZ"
    ms = mat(name + "_skin", srgb(skin), 0.7); mt = mat(name + "_top", srgb(top), 0.8); mp = mat(name + "_pants", srgb(pants), 0.8)
    mh = mat(name + "_hair", srgb(hair), 0.9)
    s = hscale; w = wscale
    hip = 0.0 if seated else 0.92 * s
    body = box(name + "_body", (0.56 * w, 0.32 * w, 0.66 * s), (0, 0, hip + 0.33 * s), mt, root)
    if coat: box(name + "_coat", (0.6 * w, 0.36 * w, 0.72 * s), (0, 0.005, hip + 0.3 * s), mat(name + "_coat", srgb(coat), 0.8), root)
    if not seated:
        for sx in (-0.14, 0.14): box(name + "_leg", (0.22 * w, 0.26 * w, 0.92 * s), (sx * w, 0, 0.46 * s), mp, root)
    neck = hip + 0.66 * s
    hpiv = empty(name + "_headpiv", (0, 0, neck), root); hpiv.rotation_mode = "XYZ"
    head = box(name + "_head", (0.5, 0.46, 0.5), (0, 0, 0.27), ms, hpiv, 0.03)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.232, 0.27), rotation=(math.radians(90), 0, 0))
    fc = bpy.context.active_object; fc.name = name + "_face"; fc.scale = (0.46, 0.46, 1); fc.parent = hpiv
    fm = face_mat(name); fc.data.materials.append(fm)
    box(name + "_hair", (0.53, 0.49, 0.14), (0, 0.01, 0.55), mh, hpiv, 0.02)
    box(name + "_hairb", (0.53, 0.12, 0.35), (0, 0.2, 0.4), mh, hpiv, 0.02)
    if cap: box(name + "_cap", (0.55, 0.51, 0.13), (0, 0.0, 0.58), mat(name + "_capm", srgb(cap), 0.8), hpiv, 0.03)
    arms = {}
    for side, sx in (("L", 0.36), ("R", -0.36)):
        ap = empty(f"{name}_arm{side}", (sx * w, 0, neck - 0.05), root); ap.rotation_mode = "XYZ"
        box(f"{name}_armm{side}", (0.17, 0.2, 0.6 * s), (0, 0, -0.3 * s), mt if not coat else bpy.data.materials[name + "_coat"], ap)
        hand = box(f"{name}_hand{side}", (0.15, 0.17, 0.14), (0, 0, -0.62 * s), ms, ap)
        arms[side] = ap
    CH[name] = dict(root=root, head=hpiv, arms=arms, face=fm, neck=neck)
    return CH[name]

character("MED", "#c48c64", "#6ea8ff", "#3a4f7a", "#2a1c14", coat="#f4f6f8")
character("SURG", "#d6a478", "#3f8fd0", "#3f8fd0", "#3a2616", cap="#3f8fd0")
character("INTERN", "#cd966e", "#2a9fa8", "#2a9fa8", "#1e1410", hscale=0.93, cap="#2a9fa8")
character("MUM", "#b07a5a", "#f4a8c0", "#f4a8c0", "#2a1810", parent=bed, loc=(0, 0.5, 0.74), seated=True)
CH["MUM"]["root"].rotation_euler = Euler((math.radians(-22), 0, 0))
box("MUM_bun", (0.26, 0.22, 0.24), (0, 0.3, 0.42), bpy.data.materials["MUM_hair"], CH["MUM"]["head"], 0.06)
for sx in (-0.29, 0.29): box("MUM_side", (0.1, 0.42, 0.62), (sx, 0.04, 0.12), bpy.data.materials["MUM_hair"], CH["MUM"]["head"], 0.03)
box("MUM_back", (0.56, 0.12, 0.7), (0, 0.24, 0.1), bpy.data.materials["MUM_hair"], CH["MUM"]["head"], 0.03)
box("MUM_clip", (0.3, 0.06, 0.08), (0, 0.42, 0.5), mat("Clip", srgb("#ff5fa2"), 0.5), CH["MUM"]["head"], 0.02)
# props
M_PAPER = mat("Paper", (0.95, 0.95, 0.92), 0.8)
for i in range(3): box(f"MEDpaper{i}", (0.28, 0.02, 0.36), (0.02 * i, -0.12, -0.75), M_PAPER, CH["MED"]["arms"]["L"], 0.003)
box("SURG_mask", (0.4, 0.06, 0.14), (0, -0.25, 0.04), mat("Mask", srgb("#9fd3f0"), 0.9), CH["SURG"]["head"], 0.02)
M_PH = mat("Phone", (0.03, 0.03, 0.04), 0.3); M_SCR = mat("PhScr", srgb("#7fe0ff"), 0.2, em=srgb("#7fe0ff"), ems=3)
ph1 = box("Phone1", (0.08, 0.16, 0.03), (0, -0.1, -0.7), M_PH, CH["SURG"]["arms"]["R"], 0.01)
ph2 = box("Phone2", (0.08, 0.16, 0.03), (0, -0.1, -0.7), M_PH, CH["MED"]["arms"]["L"], 0.01)
towel = box("Towel", (0.42, 0.05, 0.36), (0, -0.12, -0.78), mat("Towel", (0.97, 0.97, 0.97), 0.95), CH["SURG"]["arms"]["R"], 0.03)
M_GLOVE = mat("Glove", srgb("#5b8cff"), 0.4)
gloves = [box(f"Glove{s}", (0.18, 0.2, 0.17), (0, 0, -0.62 * 0.93), M_GLOVE, CH["INTERN"]["arms"][s], 0.02) for s in "LR"]
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.025, location=(0, -0.17, CH["INTERN"]["neck"] - 0.12))
st = bpy.context.active_object; st.data.materials.append(M_K); st.parent = CH["INTERN"]["root"]; st.rotation_euler = (math.radians(70), 0, 0)
# baby (hidden until delivery)
babyroot = empty("BabyRoot", (0, -0.32, 0.42), CH["MUM"]["root"])
M_SW = mat("Swaddle", srgb("#ffe08a"), 0.9)
bparts = [box("BabyBody", (0.36, 0.24, 0.22), (0, 0, 0), M_SW, babyroot, 0.08)]
bh = empty("BabyHeadPiv", (0.2, 0, 0.02), babyroot)
bparts.append(box("BabyHead", (0.2, 0.19, 0.2), (0, 0, 0), mat("BabySkin", srgb("#dea88c"), 0.7), bh, 0.04))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.097, 0), rotation=(math.radians(90), 0, 0))
bf = bpy.context.active_object; bf.scale = (0.18, 0.18, 1); bf.parent = bh; bfm = face_mat("BABY"); bf.data.materials.append(bfm); bparts.append(bf)
bparts.append(box("BabyCap", (0.21, 0.2, 0.07), (0, 0.005, 0.1), mat("BabyCap", srgb("#ff9ec4"), 0.9), bh, 0.03))
# ---------- keyframe helpers ----------
REC = []
def key(o, path, frame, interp):
    o.keyframe_insert(path, frame=frame)
    idb = o.id_data; full = path if o == idb else o.path_from_id(path)
    REC.append((idb, full, frame, interp))
def kc(o, path, t, v, interp="CONSTANT", idx=-1):
    setattr(o, path, v); key(o, path, F(t), interp)
def place(name, t, loc, yaw_deg):
    r = CH[name]["root"]; kc(r, "location", t, Vector(loc)); kc(r, "rotation_euler", t, Euler((0, 0, math.radians(yaw_deg))))
def arm(name, side, t, rx=0, ry=0, rz=0, interp="BEZIER"):
    kc(CH[name]["arms"][side], "rotation_euler", t, Euler((math.radians(rx), math.radians(ry), math.radians(rz))), interp)
def headrot(name, t, rx=0, rz=0, interp="BEZIER"):
    kc(CH[name]["head"], "rotation_euler", t, Euler((math.radians(rx), 0, math.radians(rz))), interp)
def expr(name, t0, t1):
    n = CH[name]["face"].node_tree.nodes["EXPR"].inputs[0]
    for t, v in ((t0, 1.0), (t1, 0.0)):
        n.default_value = v; key(n, "default_value", F(t), "CONSTANT")
def talk(name, k_):
    n = CH[name]["face"].node_tree.nodes["TALK"].inputs[0]; t0 = tl.L[k_]; prefs.keyframe_new_interpolation_type = "CONSTANT"
    for i, v in enumerate(ENV[k_]):
        t = t0 + i / 15.0; o = 1.0 if v > 0.22 else 0.0
        n.default_value = o; key(n, "default_value", F(t), "CONSTANT")
    n.default_value = 0.0; key(n, "default_value", F(t0 + len(ENV[k_]) / 15.0 + 0.05), "CONSTANT")
    hp = CH[name]["head"]
    for i in range(0, len(ENV[k_]), 3):  # head bob while speaking
        t = t0 + i / 15.0; kc(hp, "rotation_euler", t, Euler((math.radians(4 * ((i // 3) % 2) - 2), 0, math.radians(3 * (((i // 3) % 3) - 1)))), "BEZIER")
    kc(hp, "rotation_euler", t0 + len(ENV[k_]) / 15.0 + 0.1, Euler((0, 0, 0)), "BEZIER")
for k, who in tl.SPK.items():
    if who: talk(who, k)

for k, who in tl.SPK.items():
    if who: talk(who, k)
def hide(o, t, h): kc(o, "hide_render", t, h, "CONSTANT")
for o in [ph1, ph2, towel] + gloves + bparts: hide(o, 0, True)
hide(ph1, 9.5, False); hide(ph1, 13.5, True); hide(ph2, 30.5, False); hide(ph2, 33.0, True)
hide(towel, 27.8, False); hide(towel, 33.0, True)
for g in gloves: hide(g, 27.8, False)
for o in bparts: hide(o, tl.BABY, False)

# ---------- blocking ----------
for nm in CH:
    n_ = CH[nm]["face"].node_tree.nodes["EXPR"].inputs[0]; n_.default_value = 0.0; key(n_, "default_value", 1, "CONSTANT")
for nm in ("MED", "SURG", "INTERN", "MUM"):
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
place("MED", 0, (-6.4, -0.3, 0), 30); place("SURG", 0, (1.3, -0.4, 0), -30); place("INTERN", 0, (40, 0, 0), 0)
def bedat(t, x, y=0.3, interp="BEZIER", rz=0):
    kc(bed, "location", t, Vector((x, y, 0)), interp); kc(bed, "rotation_euler", t, Euler((0, 0, math.radians(rz))), interp)
bedat(0, -5, interp="CONSTANT"); bedat(tl.KICK, -5); bedat(tl.KICK + 0.75, 0)
# MUM: gripping the rails, screaming
arm("MUM", "L", 0.0, -30, 0, 25, "CONSTANT"); arm("MUM", "R", 0.0, -30, 0, -25, "CONSTANT")
for t_, a_ in ((0.4, -55), (0.9, -30), (1.4, -60), (1.9, -30)):
    arm("MUM", "L", t_, a_, 0, 25); arm("MUM", "R", t_, a_, 0, -25)
# MED (m1): frantic papers, points to surgery, shoves the bed
o = 1.95
arm("MED", "L", 0.1, -70, 0, 0); arm("MED", "L", 0.6 + o, -120, 0, 20); arm("MED", "R", 0.6 + o, -60, 0, -10)
arm("MED", "L", 1.1 + o, -70, 0, 0); arm("MED", "R", 1.1 + o, -110, 0, -20)
arm("MED", "R", 3.0 + o, -95, 0, 70); arm("MED", "L", 3.0 + o, -40, 0, 0)
arm("MED", "R", tl.KICK - 0.2, -40, 0, 20); arm("MED", "R", tl.KICK, -100, 0, 20); arm("MED", "L", tl.KICK, -100, 0, -20)
arm("MED", "R", 6.3, 0); arm("MED", "L", 6.3, -40)
expr("MED", 0.0, 2.0)
# SURG (s1): looks at the bump, shrugs, phone up
arm("SURG", "R", 6.6, 0); arm("SURG", "R", 6.9, -75, 0, -30); arm("SURG", "R", 7.7, -75, 0, -30); arm("SURG", "R", 8.0, 0)
expr("SURG", 7.0, 8.2)
arm("SURG", "L", 8.4, 0); arm("SURG", "L", 8.6, -40, 0, 70); arm("SURG", "R", 8.6, -40, 0, -70); arm("SURG", "L", 9.2, 0); arm("SURG", "R", 9.2, 0)
arm("SURG", "R", 9.5, -120, 0, -10)
arm("SURG", "R", 10.45, -165, 0, -40, "CONSTANT"); arm("SURG", "R", 13.4, -165, 0, -40); arm("SURG", "R", 13.6, 0, 0, 0, "CONSTANT")
headrot("SURG", 10.45, 0, 20, "CONSTANT"); headrot("SURG", 13.4, 0, 20); headrot("SURG", 13.5, 0, 0, "CONSTANT")
# MED (m2): beside the bed, hands on head
place("MED", 13.6, (-1.2, -0.45, 0), 15)
arm("MED", "L", 13.6, -160, 0, 30, "CONSTANT"); arm("MED", "R", 13.6, -160, 0, -30, "CONSTANT")
arm("MED", "L", 14.2, -175, 0, 20); arm("MED", "R", 14.2, -175, 0, -20); arm("MED", "L", 14.8, -160, 0, 30); arm("MED", "R", 14.8, -160, 0, -30)
expr("MED", 13.6, 15.3)
# race to the labour room: both push the bed
bedat(tl.RACE0, 0, interp="CONSTANT"); bedat(tl.RACE1 - 0.15, 3.25, interp="LINEAR"); bedat(tl.RACE1, 3.4, rz=-6); bedat(tl.RACE1 + 0.25, 3.4, rz=3); bedat(tl.RACE1 + 0.5, 3.4, rz=0)
for nm, yy, dx in (("MED", -0.2, -1.05), ("SURG", 0.7, -1.05)):
    place(nm, tl.RACE0, (0 + dx, yy, 0), 90); kc(CH[nm]["root"], "location", tl.RACE1 - 0.15, Vector((3.25 + dx, yy, 0)), "LINEAR")
    arm(nm, "L", tl.RACE0, -80, 0, 0, "CONSTANT"); arm(nm, "R", tl.RACE0, -80, 0, 0, "CONSTANT")
    kc(CH[nm]["root"], "location", tl.RACE1, Vector((3.4 + dx, yy, 0)), "BEZIER")
# intern arrives (i1): raises a hand
place("INTERN", 18.6, (2.0, -1.0, 0), 20)
place("MED", 18.6, (1.7, 0.5, 0), -20); place("SURG", 18.6, (2.15, 1.2, 0), -45)
for nm in ("MED", "SURG"):
    for sd in ("L", "R"): arm(nm, sd, 18.6, 0, 0, 0, "CONSTANT")
arm("INTERN", "R", 18.6, 0, 0, 0, "CONSTANT"); arm("INTERN", "R", 18.9, -165, 0, -10); arm("INTERN", "R", 20.4, -165, 0, -10); arm("INTERN", "R", 20.6, 0)
# freeze: heads swivel; intern walks to the foot of the bed and looks
for nm in ("MED", "SURG"):
    headrot(nm, tl.SCRATCH, 0, 0, "CONSTANT"); headrot(nm, tl.SCRATCH + 0.5, 0, -45); expr(nm, tl.SCRATCH + 0.3, 27.8)
kc(CH["INTERN"]["root"], "location", 20.7, Vector((2.0, -1.0, 0)), "LINEAR"); kc(CH["INTERN"]["root"], "location", 21.3, Vector((3.4, -1.45, 0)), "BEZIER")
kc(CH["INTERN"]["root"], "rotation_euler", 20.7, Euler((0, 0, math.radians(20))), "LINEAR"); kc(CH["INTERN"]["root"], "rotation_euler", 21.3, Euler((0, 0, math.radians(180))), "BEZIER")
arm("INTERN", "R", 21.3, 0); arm("INTERN", "R", 21.55, -95, 0, 0); headrot("INTERN", 21.3, 0, 0); headrot("INTERN", 21.55, 12, 0)
expr("INTERN", 21.5, 27.8)
# answer (a1): intern kneels at the foot with gloves, supporting; MED calls; SURG brings a towel
place("INTERN", 27.8, (3.4, -1.35, -0.32), 180); headrot("INTERN", 27.8, 8, 0, "CONSTANT")
arm("INTERN", "L", 27.8, -78, 0, 0, "CONSTANT"); arm("INTERN", "R", 27.8, -78, 0, 0, "CONSTANT")
for t_ in (28.6, 29.8, 31.0, 32.2): arm("INTERN", "L", t_, -70, 0, 0); arm("INTERN", "R", t_, -70, 0, 0); arm("INTERN", "L", t_ + 0.6, -82, 0, 0); arm("INTERN", "R", t_ + 0.6, -82, 0, 0)
place("MED", 27.8, (2.1, -0.7, 0), 35); arm("MED", "L", 27.8, -165, 0, 40, "CONSTANT"); arm("MED", "R", 27.8, 0, 0, 0, "CONSTANT"); headrot("MED", 27.8, 0, 0, "CONSTANT")
place("SURG", 27.8, (4.7, -0.6, 0), -40); arm("SURG", "R", 27.8, -70, 0, 0, "CONSTANT"); arm("SURG", "L", 27.8, -70, 0, 0, "CONSTANT"); headrot("SURG", 27.8, 0, 0, "CONSTANT")
arm("MUM", "L", 27.8, -40, 0, 25, "CONSTANT"); arm("MUM", "R", 27.8, -40, 0, -25, "CONSTANT")
# baby: mum holds her, relieved
arm("MUM", "L", tl.BABY, -55, 0, 30, "CONSTANT"); arm("MUM", "R", tl.BABY, -55, 0, -30, "CONSTANT")
expr("MUM", tl.BABY, tl.END); headrot("MUM", tl.BABY, 15, 0, "CONSTANT")
kc(bh, "rotation_euler", tl.BABY, Euler((0, 0, 0)), "CONSTANT")
for i in range(6): kc(bh, "rotation_euler", tl.BABY + 0.4 + i * 0.35, Euler((0, math.radians(8 if i % 2 else -8), 0)), "BEZIER")
# m3: lined up in front of the bed, then the pointing triangle
place("MED", 35.2, (2.2, -1.15, 0), 0); place("INTERN", 35.2, (3.4, -1.55, 0), 0); place("SURG", 35.2, (4.6, -1.15, 0), 0)
for nm in ("MED", "SURG", "INTERN"):
    for sd in ("L", "R"): arm(nm, sd, 35.2, 0, 0, 0, "CONSTANT")
    headrot(nm, 35.2, 0, 0, "CONSTANT")
arm("MED", "L", 35.6, -45, 0, 45); arm("MED", "R", 35.6, -45, 0, -45); arm("MED", "L", 36.9, -20); arm("MED", "R", 36.9, -20)
place("MED", tl.POINT, (2.2, -1.15, 0), 25); place("SURG", tl.POINT, (4.6, -1.15, 0), -25); place("INTERN", tl.POINT, (3.4, -1.55, 0), 20)
for nm, sd, od, rz_ in (("MED", "L", "R", 65), ("SURG", "R", "L", -65), ("INTERN", "L", "R", 65)):
    arm(nm, sd, tl.POINT, -20, 0, 0, "CONSTANT"); arm(nm, sd, tl.POINT + 0.25, -92, 0, rz_); arm(nm, od, tl.POINT, 0, 0, 0, "CONSTANT")
    expr(nm, tl.POINT, tl.END)

# ---------- apply interpolation (Blender 5 ignores the user pref for python-inserted keys) ----------
from bpy_extras import anim_utils
_fc = {}
for idb, path, frame, interp in REC:
    k = (idb.name, type(idb).__name__)
    if k not in _fc:
        ad = idb.animation_data; cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot); _fc[k] = cb.fcurves
    for fc in _fc[k]:
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 0.01: kp.interpolation = interp
print("interp fixed", len(REC))
# ---------- lights / world ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#1b2440"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
def area(name, loc, energy, col, size, rot):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot
for x in (-6, -1, 4, 9):
    area(f"Ceil{x}", (x, 0, 4.3), 420, (1.0, 0.95, 0.88), 3, (0, 0, 0))
area("Fill", (0, -9, 3.5), 650, (0.7, 0.82, 1.0), 10, (math.radians(70), 0, 0))
area("Rim", (0, 2.5, 3.8), 450, (1.0, 0.45, 0.75), 8, (math.radians(-60), 0, 0))

# ---------- cameras ----------
CAMS = {}
def cam(name, lens, keys):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.05
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    aim = empty(name + "_aim"); c = co.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for t, p, a in keys:
        kc(co, "location", t, Vector(p), "BEZIER"); kc(aim, "location", t, Vector(a), "BEZIER")
    CAMS[name] = co
nxt = {s: (tl.SHOTS[i + 1][0] if i + 1 < len(tl.SHOTS) else tl.END) for i, (s, _) in enumerate(tl.SHOTS)}
def shot(t0, name, lens, p0, a0, p1, a1):
    cam(name, lens, [(t0, p0, a0), (nxt[t0], p1, a1)])
shot(0.0, "c_mum1", 40, (-4.55, -1.35, 1.8), (-5, 0.75, 1.55), (-4.7, -1.1, 1.75), (-5, 0.75, 1.55))
shot(1.0, "c_med1", 40, (-5.6, -3.0, 1.9), (-6.4, -0.3, 1.95), (-5.9, -2.3, 1.95), (-6.4, -0.3, 1.95))
shot(3.4, "c_wide1", 26, (-3.0, -8.0, 2.4), (-3.0, 1, 1.5), (-1.5, -8.0, 2.4), (-1.0, 1, 1.5))
shot(6.35, "c_surg1", 34, (-0.6, -3.6, 1.8), (0.6, 0.3, 1.25), (-0.4, -3.2, 1.8), (0.6, 0.3, 1.25))
shot(8.3, "c_surg2", 45, (0.9, -2.2, 1.95), (1.3, -0.4, 1.95), (0.95, -1.9, 1.95), (1.3, -0.4, 1.95))
shot(10.45, "c_phone", 40, (0.5, -2.6, 2.0), (1.3, -0.4, 1.9), (0.6, -2.3, 2.0), (1.3, -0.4, 1.9))
shot(12.4, "c_mum2", 42, (0.45, -1.3, 1.8), (0, 0.75, 1.55), (0.3, -1.1, 1.75), (0, 0.75, 1.55))
shot(13.6, "c_med2", 40, (-0.5, -2.6, 2.0), (-1.2, -0.45, 1.9), (-0.6, -2.3, 2.0), (-1.2, -0.45, 1.9))
shot(15.3, "c_race", 26, (0.0, -6.8, 2.2), (0.8, 0.5, 1.2), (3.2, -6.4, 2.2), (4.0, 0.5, 1.2))
shot(16.6, "c_brake", 42, (3.85, -1.3, 1.8), (3.4, 0.75, 1.55), (3.7, -1.1, 1.75), (3.4, 0.75, 1.55))
shot(18.6, "c_intern", 42, (2.6, -3.2, 1.75), (2.0, -1.0, 1.7), (2.5, -2.8, 1.75), (2.0, -1.0, 1.7))
shot(20.6, "c_freeze", 30, (0.6, -4.8, 2.0), (2.9, -0.6, 1.4), (0.9, -4.3, 2.0), (2.9, -0.6, 1.4))
shot(21.4, "c_peek", 34, (3.62, -0.35, 1.42), (3.4, -1.45, 1.6), (3.58, -0.5, 1.45), (3.4, -1.45, 1.6))
shot(27.8, "c_deliver", 30, (0.4, -3.9, 1.9), (3.3, -0.6, 1.1), (0.7, -3.6, 1.9), (3.3, -0.6, 1.1))
shot(30.5, "c_med3", 40, (2.8, -2.7, 2.0), (2.1, -0.7, 1.9), (2.7, -2.4, 2.0), (2.1, -0.7, 1.9))
shot(33.0, "c_baby", 42, (3.75, -1.05, 1.75), (3.4, 0.5, 1.4), (3.65, -0.85, 1.72), (3.4, 0.5, 1.4))
shot(35.2, "c_three", 30, (3.4, -5.4, 2.1), (3.4, -0.6, 1.45), (3.4, -5.0, 2.1), (3.4, -0.6, 1.45))
cam("c_point", 28, [(37.2, (1.4, -4.8, 2.5), (3.4, -0.9, 1.35)), (38.6, (5.4, -4.8, 2.5), (3.4, -0.9, 1.35))])
cam("c_end", 30, [(38.6, (3.4, -5.8, 1.9), (3.4, -0.6, 1.4)), (tl.END, (3.4, -5.2, 2.0), (3.4, -0.6, 1.4))])
for t0, nm in tl.SHOTS:
    mk = sc.timeline_markers.new(nm, frame=F(t0)); mk.camera = CAMS[nm]
sc.camera = CAMS["c_mum1"]

# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SKIT_SPP", "12")); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = 75; r.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print(e)
r.image_settings.file_format = "PNG"
# projections (for speech tags / overlays)
proj = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); co = sc.camera
    def P(v): c = world_to_camera_view(sc, co, v); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
    d = {"cam": co.name}
    for nm, c in CH.items(): d[nm] = P(c["head"].matrix_world @ Vector((0, 0, 0.75)))
    d["bed"] = P(bed.matrix_world @ Vector((0, 0, 1.2))); d["baby"] = P(babyroot.matrix_world @ Vector((0, 0, 0.2)))
    proj[f] = d
json.dump({"fps": FPS, "frames": proj}, open(W + "/blend/proj.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=W + "/blend/scene.blend")
print("BUILD_OK", sc.frame_start, sc.frame_end)
