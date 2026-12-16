# DrXQuest night-duty skit #02 "CODE STROKE": original voxel characters + set, built from primitives in Blender
import bpy, math, json, os, sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
W = os.environ.get("SKIT_WORK", "work/stroke")
sys.path.insert(0, W + "/src"); import tl; T = tl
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
DOORS = {"MEDICINE": (-5, srgb("#ff3d8b")), "NEURO": (0, srgb("#a874ff")), "ICU": (5, srgb("#50e678"))}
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
# CT room (off to the right)
M_CT = mat("CT", (0.92, 0.93, 0.96), 0.3); M_CTL = mat("CTRing", srgb("#4fd8eb"), 0.3, em=srgb("#4fd8eb"), ems=4.0)
bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.38, major_segments=48, minor_segments=16, location=(20, 0.3, 1.15), rotation=(0, math.radians(90), 0))
gantry = bpy.context.active_object; gantry.name = "Gantry"; gantry.data.materials.append(M_CT)
bpy.ops.mesh.primitive_torus_add(major_radius=0.72, minor_radius=0.04, major_segments=48, minor_segments=8, location=(19.6, 0.3, 1.15), rotation=(0, math.radians(90), 0))
ctring = bpy.context.active_object; ctring.name = "CTRingL"; ctring.data.materials.append(M_CTL)
box("CTBase", (0.9, 1.0, 0.5), (20, 0.3, 0.25), M_CT)
text("Sign_CT", "CT", (20, 2.9, 3.0), 0.4, mat("Neon_CT", srgb("#ffd84d"), 0.3, em=srgb("#ffd84d"), ems=7.0))

# ---------- bed + uncle ----------
bed = empty("BedRig", (-5, 0.3, 0))
M_BED = mat("BedFrame", srgb("#8aa0b8"), 0.4); M_MAT = mat("Mattress", (0.96, 0.96, 0.98), 0.8); M_BLK = mat("Blanket", srgb("#5aa7c7"), 0.85)
box("Frame", (1.0, 2.1, 0.14), (0, 0, 0.55), M_BED, bed)
box("Mat", (0.95, 2.0, 0.18), (0, 0, 0.7), M_MAT, bed)
box("Headboard", (1.0, 0.1, 0.8), (0, 1.05, 0.9), M_BED, bed)
for sx in (-0.42, 0.42):
    for sy in (-0.95, 0.95):
        box("Leg", (0.06, 0.06, 0.48), (sx, sy, 0.27), M_BED, bed, 0.005)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.05, location=(sx, sy, 0.07), rotation=(0, math.radians(90), 0))
        w_ = bpy.context.active_object; w_.data.materials.append(M_K); w_.parent = bed
box("Blanket", (0.97, 1.3, 0.2), (0, -0.33, 0.86), M_BLK, bed)
box("Pillow", (0.7, 0.25, 0.4), (0, 0.85, 1.0), M_MAT, bed)
pile = box("FileStack", (0.4, 0.3, 0.06), (0.15, -0.75, 1.0), M_PAPER, bed, 0.005)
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


# ---------- code-stroke alarm strip ----------
M_ALARM = mat("Alarm", srgb("#ff2a3a"), 0.3, em=srgb("#ff2a3a"), ems=0.0)
box("AlarmStrip", (30, 0.12, 0.08), (7, 2.6, 4.45), M_ALARM, bevel=0)
ld_ = bpy.data.lights.new("AlarmLight", "AREA"); ld_.energy = 0; ld_.color = (1, 0.15, 0.2); ld_.size = 20
alarm_l = bpy.data.objects.new("AlarmLight", ld_); sc.collection.objects.link(alarm_l); alarm_l.location = (7, 1.5, 4.2)

character("MED", "#c48c64", "#6ea8ff", "#3a4f7a", "#2a1c14", coat="#f4f6f8")
character("NEURO", "#c89670", "#7d55d6", "#7d55d6", "#1a1210", hscale=1.02, cap="#7d55d6")
character("INTERN", "#cd966e", "#2a9fa8", "#2a9fa8", "#1e1410", hscale=0.93, cap="#2a9fa8")
character("UNCLE", "#aa7350", "#f2f2ea", "#f2f2ea", "#d8d8dc", parent=bed, loc=(0, 0.55, 0.78), seated=True)
M_PAPER = bpy.data.materials["Paper"]
# props: med consent papers, neuro reflex hammer + giant thrombolysis syringe, intern glucometer, med dextrose syringe
for i in range(3): box(f"MEDpaper{i}", (0.28, 0.02, 0.36), (0.02 * i, -0.12, -0.75), M_PAPER, CH["MED"]["arms"]["L"], 0.003)
M_RUB = mat("Rubber", srgb("#e0303c"), 0.5)
box("Reflex_handle", (0.04, 0.04, 0.38), (0, -0.05, -0.8), mat("SteelR", (0.75, 0.77, 0.8), 0.25), CH["NEURO"]["arms"]["R"], 0.005)
box("Reflex_head", (0.2, 0.09, 0.09), (0, -0.05, -1.0), M_RUB, CH["NEURO"]["arms"]["R"], 0.03)
M_GLASS = mat("SyrGlass", (0.85, 0.92, 1.0), 0.05, alpha=0.45); M_DRUG = mat("Drug", srgb("#ff5a8a"), 0.2, em=srgb("#ff3d8b"), ems=2.5)
M_STEEL = mat("Steel", (0.8, 0.82, 0.86), 0.2)
syr = empty("Syringe", (0, -0.08, -0.62), CH["NEURO"]["arms"]["L"])
def cyl(name, r, d, loc, m, parent):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=24, location=loc); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); o.parent = parent; return o
cyl("SyrBarrel", 0.085, 0.7, (0, 0, -0.35), M_GLASS, syr); cyl("SyrDrug", 0.07, 0.55, (0, 0, -0.38), M_DRUG, syr)
cyl("SyrPlunger", 0.11, 0.04, (0, 0, 0.05), M_STEEL, syr); cyl("SyrNeedle", 0.012, 0.35, (0, 0, -0.88), M_STEEL, syr)
syr_tip = empty("SyrTip", (0, 0, -1.05), syr)
M_DEX = mat("Dex", srgb("#ffe066"), 0.2, em=srgb("#ffd23d"), ems=1.5)
dex = empty("DexSyringe", (0, -0.08, -0.62), CH["MED"]["arms"]["R"])
cyl("DexBarrel", 0.05, 0.38, (0, 0, -0.19), M_GLASS, dex); cyl("DexDrug", 0.04, 0.3, (0, 0, -0.21), M_DEX, dex); cyl("DexNeedle", 0.008, 0.2, (0, 0, -0.48), M_STEEL, dex)
gl_ = empty("Gluco", (0, -0.12, -0.66), CH["INTERN"]["arms"]["R"])
box("GlucoBody", (0.14, 0.05, 0.22), (0, 0, 0), mat("GlucoB", srgb("#1d2233"), 0.4), gl_, 0.02)
box("GlucoScreen", (0.1, 0.01, 0.08), (0, -0.03, 0.04), mat("GlucoS", srgb("#6effc8"), 0.2, em=srgb("#6effc8"), ems=4.0), gl_, 0)
gluco = gl_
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


# ---------- blocking ----------
for nm in ("MED", "NEURO", "INTERN", "UNCLE"):
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
place("MED", 0, (-6.4, -0.3, 0), 30); place("NEURO", 0, (40, 0, 0), 0); place("INTERN", 0, (-8.5, -0.3, 0), 25)
arm("INTERN", "R", 0.0, -35, 0, 0, "CONSTANT")   # the glucometer is in the intern's hand the whole time
def bedat(t, x, y=0.3, interp="BEZIER", rz=0):
    kc(bed, "location", t, Vector((x, y, 0)), interp); kc(bed, "rotation_euler", t, Euler((0, 0, math.radians(rz))), interp)
bedat(0, -5, interp="CONSTANT"); bedat(T.KICK, -5); bedat(T.KICK + 0.7, 0)
bedat(T.RACE0, 0); bedat(T.RACE1, 18.0, rz=8); bedat(8.05, 18.0, interp="CONSTANT"); bedat(9.15, 20.6, interp="LINEAR")
bedat(9.2, 18.6, interp="CONSTANT"); bedat(26.0, 18.6, 0.6, interp="CONSTANT"); bedat(30.1, 18.6, 1.0, interp="CONSTANT")
pile.scale = (1, 1, 0.001); key(pile, "scale", F(0), "CONSTANT")
# alarm strip pulses red through the code, dies on the record scratch
na = M_ALARM.node_tree.nodes["P"].inputs["Emission Strength"]
t = 0.0; on = True
while t < T.SCRATCH:
    na.default_value = 9.0 if on else 0.5; key(na, "default_value", F(t), "CONSTANT")
    ld_.energy = 900 if on else 0; key(ld_, "energy", F(t), "CONSTANT")
    t += 0.35; on = not on
na.default_value = 0.0; key(na, "default_value", F(T.SCRATCH), "CONSTANT"); ld_.energy = 0; key(ld_, "energy", F(T.SCRATCH), "CONSTANT")
# UNCLE: droopy face + limp right arm until the dextrose works
expr("UNCLE", 0.0, T.PUSH + 0.7)
arm("UNCLE", "R", 0.0, 8, 0, -12, "CONSTANT"); arm("UNCLE", "L", 0.0, -25, 0, 0, "CONSTANT")
arm("UNCLE", "L", 1.7, -60, 0, 10); arm("UNCLE", "L", 2.4, -25, 0, 0)
headrot("UNCLE", 0.0, 8, -10, "CONSTANT")
headrot("UNCLE", T.PUSH + 0.6, 8, -10); headrot("UNCLE", T.PUSH + 1.0, -10, 0)
arm("UNCLE", "R", T.PUSH + 0.7, 8, 0, -12); arm("UNCLE", "R", T.PUSH + 1.1, -150, 0, -20); arm("UNCLE", "L", T.PUSH + 1.1, -150, 0, 20)
arm("UNCLE", "R", 26.6, -70, 0, -40); arm("UNCLE", "L", 26.6, -70, 0, 40)   # "arre beta" palms out
arm("UNCLE", "R", 28.0, -95, 0, -50); arm("UNCLE", "L", 28.0, -95, 0, 50); arm("UNCLE", "R", 29.6, -60, 0, -30); arm("UNCLE", "L", 29.6, -60, 0, 30)
# MED (m1): papers up, frantic, shoves the bed
arm("MED", "L", 0.1, -70, 0, 0); arm("MED", "L", 0.6, -120, 0, 20); arm("MED", "R", 0.6, -60, 0, -10)
arm("MED", "L", 1.1, -70, 0, 0); arm("MED", "R", 1.1, -110, 0, -20)
arm("MED", "R", 3.0, -40, 0, 20); arm("MED", "R", T.KICK, -100, 0, 20); arm("MED", "L", T.KICK, -100, 0, -20)
arm("MED", "R", 4.2, 0); arm("MED", "L", 4.2, -40)
expr("MED", 0.0, 0.6)
# NEURO (n1): slides in, reflex-hammer taps, points to CT
place("NEURO", 3.6, (4.2, -0.6, 0), -50); place("NEURO", 3.95, (1.35, -0.55, 0), -50)
for k_ in ("root",): pass
kc(CH["NEURO"]["root"], "location", 3.6, Vector((4.2, -0.6, 0)), "BEZIER"); kc(CH["NEURO"]["root"], "location", 3.95, Vector((1.35, -0.55, 0)), "BEZIER")
arm("NEURO", "R", 3.6, -40, 0, 0); arm("NEURO", "R", 5.3, -70, 0, -30)
for tt in (5.55, 5.9): arm("NEURO", "R", tt - 0.12, -105, 0, -30); arm("NEURO", "R", tt, -60, 0, -30)
arm("NEURO", "R", 6.3, -60, 0, -30); arm("NEURO", "L", 6.4, 0); arm("NEURO", "L", 6.7, -90, 0, 80); arm("NEURO", "L", 7.0, -40, 0, 20)
# race to CT: everyone sprints along with the bed
place("MED", T.RACE0, (-1.3, -0.8, 0), -90); place("NEURO", T.RACE0, (1.4, -0.8, 0), -90)
kc(CH["MED"]["root"], "location", T.RACE0, Vector((-1.3, -0.8, 0)), "BEZIER"); kc(CH["MED"]["root"], "location", T.RACE1, Vector((16.2, -0.8, 0)), "BEZIER")
kc(CH["NEURO"]["root"], "location", T.RACE0, Vector((1.4, -0.8, 0)), "BEZIER"); kc(CH["NEURO"]["root"], "location", T.RACE1, Vector((17.0, -0.9, 0)), "BEZIER")
for nm in ("MED", "NEURO"):
    for i in range(6):
        tt = T.RACE0 + i * 0.17; s_ = 1 if i % 2 == 0 else -1
        arm(nm, "L", tt, -60 * s_, 0, 0); arm(nm, "R", tt, 60 * s_, 0, 0)
# n2 at the CT: syringe up, med with consent
for c_ in syr.children: kc(c_, "hide_render", 0, True); kc(c_, "hide_render", 9.2, False); kc(c_, "hide_render", T.HIDE + 0.25, True)
place("NEURO", 9.2, (17.3, -0.6, 0), 20); place("MED", 9.2, (16.0, -0.5, 0), 30); place("INTERN", 9.2, (14.6, -0.9, 0), 25)
arm("NEURO", "L", 9.2, -150, 0, 10, "CONSTANT"); arm("NEURO", "R", 9.2, 0, 0, 0, "CONSTANT")
arm("NEURO", "L", 10.2, -165, 0, 5); arm("NEURO", "L", 10.9, -150, 0, 10)
arm("MED", "L", 9.2, -80, 0, 0, "CONSTANT"); arm("MED", "R", 9.2, 0, 0, 0, "CONSTANT")
expr("NEURO", 11.0, 12.9)
arm("NEURO", "L", 11.0, -110, 0, 25); arm("NEURO", "L", 12.85, -100, 0, 30)    # lining up the push
# quiz freeze: everyone holds (comp holds the plate)
# i1: intern steps in with the glucometer
place("INTERN", T.Q1, (15.6, -1.1, 0), 20); arm("INTERN", "R", T.Q1, -35, 0, 0, "CONSTANT"); arm("INTERN", "R", 19.4, -125, 0, -10); arm("INTERN", "R", 21.2, -125, 0, -10)
arm("NEURO", "L", T.Q1, -100, 0, 30, "CONSTANT")
for nm in ("MED", "NEURO"):
    headrot(nm, T.SCRATCH, 0, 0, "CONSTANT"); headrot(nm, T.SCRATCH + 0.5, 0, -50); headrot(nm, 23.0, 0, -50); headrot(nm, 23.05, 0, 0, "CONSTANT")
    expr(nm, T.SCRATCH + 0.3, 23.0)
expr("INTERN", 21.6, 23.0)
# m2: dextrose syringe
for c_ in dex.children: kc(c_, "hide_render", 0, True); kc(c_, "hide_render", 23.0, False); kc(c_, "hide_render", 26.0, True)
place("MED", 23.0, (16.9, -0.7, 0), 0); place("NEURO", 23.0, (19.9, -0.6, 0), -20); place("INTERN", 23.0, (15.2, -1.1, 0), 20); arm("MED", "R", 23.0, -150, 0, -10, "CONSTANT"); arm("MED", "L", 23.0, 0, 0, 0, "CONSTANT")
place("MED", 24.4, (17.65, 0.55, 0), 90); arm("MED", "R", 24.4, -75, 0, 0, "CONSTANT"); arm("MED", "R", T.PUSH + 0.4, -88, 0, 0)
place("MED", 26.0, (16.6, -0.8, 0), 20)
# n3: three in a row, neuro hides the syringe
place("MED", 30.1, (17.35, -0.9, 0), 20); place("NEURO", 30.1, (18.6, -0.25, 0), 0); place("INTERN", 30.1, (19.85, -0.9, 0), -20)
arm("MED", "L", 30.1, 0, 0, 0, "CONSTANT"); arm("MED", "R", 30.1, 0, 0, 0, "CONSTANT"); arm("INTERN", "R", 30.1, -35, 0, 0, "CONSTANT")
arm("NEURO", "L", 30.1, -95, 0, 30, "CONSTANT"); arm("NEURO", "L", T.HIDE, 40, 0, 10); arm("NEURO", "R", 30.1, 0, 0, 0, "CONSTANT")
headrot("MED", 31.0, 0, 35); headrot("INTERN", 31.0, 0, -35)
expr("NEURO", 31.6, 33.4)
# end: line-up, intern centre with the glucometer up
place("MED", 33.4, (17.4, -0.9, 0), 15); place("NEURO", 33.4, (19.8, -0.9, 0), -15); place("INTERN", 33.4, (18.6, -1.3, 0), 0)
headrot("MED", 33.4, 0, 0, "CONSTANT"); headrot("INTERN", 33.4, 0, 0, "CONSTANT")
arm("INTERN", "R", 33.4, -165, 0, -10, "CONSTANT"); expr("INTERN", 33.4, T.END); arm("NEURO", "L", 33.4, 0, 0, 0, "CONSTANT")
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
for x in (-6, 0, 6, 14, 20):
    area(f"Ceil{x}", (x, 0, 4.3), 420, (1.0, 0.95, 0.88), 3, (0, 0, 0))
area("Fill", (0, -9, 3.5), 650, (0.7, 0.82, 1.0), 10, (math.radians(70), 0, 0))
area("Rim", (0, 2.5, 3.8), 450, (1.0, 0.45, 0.75), 8, (math.radians(-60), 0, 0))

area("Fill2", (17, -9, 3.5), 650, (0.7, 0.82, 1.0), 10, (math.radians(70), 0, 0))
# ---------- cameras ----------
CAMS = {}
def cam(name, lens, keys):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.05
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    aim = empty(name + "_aim"); c = co.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for t, p, a in keys:
        kc(co, "location", t, Vector(p), "BEZIER"); kc(aim, "location", t, Vector(a), "BEZIER")
    CAMS[name] = co
S = dict(tl.SHOTS); nxt = {s: (tl.SHOTS[i + 1][0] if i + 1 < len(tl.SHOTS) else tl.END) for i, (s, _) in enumerate(tl.SHOTS)}
def shot(t0, name, lens, p0, a0, p1, a1):
    cam(name, lens, [(t0, p0, a0), (nxt[t0], p1, a1)])

S = dict(T.SHOTS); nxt = {s: (T.SHOTS[i + 1][0] if i + 1 < len(T.SHOTS) else T.END) for i, (s, _) in enumerate(T.SHOTS)}
def shot(t0, name, lens, p0, a0, p1, a1):
    cam(name, lens, [(t0, p0, a0), (nxt[t0], p1, a1)])
MH = (-6.4, -0.3, 1.95)
shot(0.0, "c_med1", 40, (-5.6, -3.0, 1.9), MH, (-5.9, -2.3, 1.95), MH)
shot(1.5, "c_uncle1", 45, (-4.6, -2.0, 1.75), (-5, 0.85, 1.5), (-4.75, -1.6, 1.7), (-5, 0.85, 1.5))
shot(2.7, "c_med2", 30, (-8.2, -3.6, 1.8), (-6.0, 0.0, 1.2), (-8.0, -3.3, 1.8), (-5.8, 0.0, 1.2))
shot(3.6, "c_neuro1", 34, (-0.6, -3.6, 1.8), (0.6, 0.0, 1.3), (-0.4, -3.2, 1.8), (0.6, 0.0, 1.3))
shot(5.3, "c_reflex", 34, (0.2, -3.1, 1.7), (0.6, 0.1, 1.45), (0.3, -2.8, 1.7), (0.6, 0.1, 1.45))
cam("c_wide1", 28, [(6.4, (-1.0, -5.5, 2.0), (0.0, 1, 1.2)), (7.0, (-0.6, -5.5, 2.0), (0.6, 1, 1.2)), (8.0, (15.0, -5.5, 2.0), (17.0, 1, 1.2))])
shot(8.0, "c_ct", 30, (17.0, -3.4, 1.7), (19.0, 0.3, 1.1), (17.8, -3.2, 1.7), (19.8, 0.3, 1.1))
shot(9.2, "c_neuro2", 32, (16.4, -3.4, 1.9), (17.2, -0.4, 2.0), (16.6, -3.0, 1.95), (17.2, -0.4, 2.0))
shot(11.0, "c_syringe", 36, (17.9, -2.4, 1.9), (17.85, -0.55, 2.0), (17.85, -2.15, 1.9), (17.85, -0.55, 2.0))
shot(18.9, "c_intern", 42, (16.3, -3.3, 1.8), (15.6, -1.1, 1.8), (16.2, -2.9, 1.8), (15.6, -1.1, 1.8))
shot(21.4, "c_freeze", 30, (16.6, -4.8, 1.9), (16.5, -0.6, 1.7), (16.5, -4.1, 1.9), (16.5, -0.6, 1.7))
shot(23.0, "c_med3", 40, (17.7, -2.8, 2.0), (16.9, -0.5, 1.95), (17.6, -2.5, 2.0), (16.9, -0.5, 1.95))
shot(24.4, "c_push", 36, (17.0, -1.8, 1.7), (18.2, 0.75, 1.35), (17.1, -1.5, 1.65), (18.2, 0.75, 1.35))
shot(26.0, "c_uncle2", 45, (19.1, -1.4, 1.75), (18.6, 1.15, 1.45), (19.0, -1.1, 1.72), (18.6, 1.15, 1.45))
shot(30.1, "c_three", 30, (18.9, -4.6, 2.2), (18.6, 0, 1.4), (18.7, -4.2, 2.2), (18.6, 0, 1.4))
shot(31.6, "c_neuro3", 45, (18.85, -2.0, 1.95), (18.6, -0.25, 1.95), (18.75, -1.7, 1.95), (18.6, -0.25, 1.95))
shot(33.4, "c_end", 30, (18.6, -5.4, 1.8), (18.6, -0.5, 1.4), (18.6, -4.6, 1.9), (18.6, -0.5, 1.4))
for t0, nm in T.SHOTS:
    mk = sc.timeline_markers.new(nm, frame=F(t0)); mk.camera = CAMS[nm]
sc.camera = CAMS["c_med1"]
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
    d["bed"] = P(bed.matrix_world @ Vector((0, 0, 1.2))); d["gluco"] = P(gluco.matrix_world @ Vector((0, 0, 0))); d["syr"] = P(syr_tip.matrix_world @ Vector((0, 0, 0)))
    proj[f] = d
json.dump({"fps": FPS, "frames": proj}, open(W + "/blend/proj.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=W + "/blend/scene.blend")
print("BUILD_OK", sc.frame_start, sc.frame_end)
