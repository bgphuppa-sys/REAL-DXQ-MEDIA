# DrXQuest night-duty skit "The intern said quiet night": original voxel characters + set, built from primitives in Blender
import bpy, math, json, os, sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
W = "/tmp/claude-0/s/393412763646/scratchpad/icu"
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

# ---------- set: ICU at night ----------
M_FLOOR = bpy.data.materials.new("Floor"); M_FLOOR.use_nodes = True
nt = M_FLOOR.node_tree; ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 36
ck.inputs["Color1"].default_value = (*srgb("#a9b8b6"), 1); ck.inputs["Color2"].default_value = (*srgb("#97a8a6"), 1)
nt.links.new(ck.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -3, 0)); fl = bpy.context.active_object; fl.scale = (26, 16, 1); fl.data.materials.append(M_FLOOR)
M_WALL = mat("Wall", srgb("#c4dcd8"), 0.9); M_TRIM = mat("Trim", srgb("#2f8f86"), 0.6)
box("Ceiling", (26, 16, 0.2), (0, -3, 4.6), mat("Ceil", srgb("#8fa3a8"), 0.9), bevel=0)
box("Wall", (26, 0.3, 5), (0, 3.45, 2.5), M_WALL, bevel=0); box("Trim", (26, 0.32, 0.3), (0, 3.4, 1.0), M_TRIM, bevel=0)
for x in (-12.5, 12.5): box("WallS", (0.3, 16, 5), (x, -3, 2.5), M_WALL, bevel=0)
for x in (-6, -2.1, 2.1, 6):
    box("Panel", (1.6, 0.6, 0.05), (x, 0.8, 4.48), mat("PanelM" + str(x), (1, 1, 1), 0.5, em=srgb("#fff1d6"), ems=1.1), bevel=0)
# doors: lift (left) and ICU entrance (right), with red alarm beacons
M_DOOR = mat("Door", srgb("#5d7a8c"), 0.5); M_WIN = mat("DoorWin", srgb("#9fd8ff"), 0.1, em=srgb("#9fd8ff"), ems=0.5)
BEACON = mat("Beacon", srgb("#ff2020"), 0.3, em=srgb("#ff2020"), ems=0.3)
for x, lab in ((-10.6, "LIFT"), (10.6, "ICU")):
    for dx in (-0.62, 0.62): box("Door", (1.2, 0.12, 2.6), (x + dx, 3.28, 1.3), M_DOOR); box("DWin", (0.4, 0.14, 0.6), (x + dx, 3.26, 1.9), M_WIN, bevel=0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.2, location=(x, 3.25, 3.0)); b_ = bpy.context.active_object; b_.data.materials.append(BEACON)
text("Sign_ICU", "ICU", (10.6, 3.25, 3.55), 0.45, mat("NeonICU", srgb("#4fd8eb"), 0.3, em=srgb("#4fd8eb"), ems=7))
text("Sign_LIFT", "LIFT", (-10.6, 3.25, 3.55), 0.3, mat("NeonLift", srgb("#ffd24a"), 0.3, em=srgb("#ffd24a"), ems=5))
# station monitor states / bedside monitors
def mon_mat(name, texs, ems=2.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Emission Strength"].default_value = ems; p.inputs["Roughness"].default_value = 0.2
    prev = None; mixes = []
    for i, tn in enumerate(texs):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{W}/tex/{tn}.png"); n.interpolation = "Linear"
        if prev is None: prev = n.outputs["Color"]; continue
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[0].default_value = 0; mixes.append(mx)
        nt.links.new(prev, mx.inputs[6]); nt.links.new(n.outputs["Color"], mx.inputs[7]); prev = mx.outputs[2]
    nt.links.new(prev, p.inputs["Emission Color"]); m["mixes"] = len(mixes); MON[name] = mixes
    return m
MON = {}
def monstate(name, t, idx):
    for j, mx in enumerate(MON[name]):
        mx.inputs[0].default_value = 1.0 if j + 1 <= idx else 0.0; key(mx.inputs[0], "default_value", F(t), "CONSTANT")
M_PL = mat("Plastic", srgb("#dfe6ea"), 0.4); M_DK = mat("Dark", srgb("#1c2228"), 0.4); M_BLUE = mat("CurtainM", srgb("#8fc1e3"), 0.9)
BAYX = [-4.2, 0.0, 4.2]
MONS = {1: ["m_standby", "m1_alarm", "m1_ok", "m_all_alarm"], 2: ["m2_ok", "m2_alarm", "m_all_alarm"], 3: ["m_standby", "m3_alarm", "m3_ok", "m_all_alarm"]}
MONOBJ = {}
for i, x in enumerate(BAYX, 1):
    box(f"MonArm{i}", (0.08, 0.25, 0.08), (x + 0.75, 3.22, 2.05), M_DK, bevel=0)
    box(f"MonBody{i}", (0.92, 0.12, 0.66), (x + 0.75, 3.08, 2.05), M_DK)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x + 0.75, 3.015, 2.05), rotation=(math.radians(90), 0, 0))
    s_ = bpy.context.active_object; s_.scale = (0.82, 0.56, 1); s_.data.materials.append(mon_mat(f"Mon{i}", MONS[i])); MONOBJ[i] = s_
    text(f"Bay{i}", f"BAY {i}", (x, 3.28, 3.2), 0.26, mat(f"BayL{i}", srgb("#e8f4f6"), 0.4, em=srgb("#e8f4f6"), ems=1.2))
    box(f"Gas{i}", (1.6, 0.1, 0.22), (x, 3.26, 1.45), M_PL)                     # gas/power rail
    for k_, c_ in enumerate(("#3b7bd6", "#e8e8e8", "#f0c000")): box(f"Port{i}{k_}", (0.09, 0.06, 0.09), (x - 0.5 + k_ * 0.25, 3.18, 1.45), mat(f"Port{i}{k_}", srgb(c_), 0.4), bevel=0)
    box(f"IVP{i}", (0.04, 0.04, 2.0), (x - 0.85, 2.6, 1.0), M_PL, bevel=0)
    box(f"Pump{i}", (0.22, 0.16, 0.3), (x - 0.85, 2.52, 1.25), M_PL); box(f"PumpS{i}", (0.14, 0.02, 0.08), (x - 0.85, 2.43, 1.32), mat(f"PumpScr{i}", srgb("#7fffb0"), 0.2, em=srgb("#7fffb0"), ems=3), bevel=0)
    box(f"IVBag{i}", (0.18, 0.05, 0.26), (x - 0.85, 2.58, 1.9), mat(f"IVB{i}", (0.85, 0.95, 1.0), 0.1, alpha=0.6), bevel=0.02)
for x in (-2.1, 2.1):
    box("Rail", (0.05, 3.0, 0.05), (x, 1.75, 2.62), M_PL, bevel=0)
    for k_ in range(6): box("Curtain", (0.06, 0.48, 2.2), (x + (0.05 if k_ % 2 else -0.05), 0.55 + k_ * 0.46, 1.5), M_BLUE, bevel=0.02)
# ventilator parked in bay 3, crash cart near the station
box("VentBase", (0.5, 0.5, 0.9), (5.4, 2.6, 0.45), M_PL); box("VentScr", (0.42, 0.05, 0.32), (5.4, 2.33, 1.15), mat("VentS", srgb("#6ad0ff"), 0.2, em=srgb("#6ad0ff"), ems=2.5))
box("CrashCart", (0.7, 0.5, 1.0), (-9.6, 2.3, 0.5), mat("Crash", srgb("#d63a3a"), 0.5)); box("Defib", (0.5, 0.35, 0.25), (-9.6, 2.3, 1.13), M_DK)
# nurses' station
M_DESK = mat("Desk", srgb("#d9d2c6"), 0.5); M_PAPER = mat("Paper", (0.95, 0.95, 0.92), 0.8)
box("Desk", (3.0, 0.8, 1.05), (-7.4, -0.6, 0.525), M_DESK); box("DeskTop", (3.1, 0.9, 0.06), (-7.4, -0.6, 1.08), mat("DeskTop", srgb("#2f8f86"), 0.4))
for k_, x in enumerate((-8.75, -7.75)):
    box(f"StMon{k_}", (0.7, 0.08, 0.48), (x, -0.35, 1.45), M_DK)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, -0.40, 1.45), rotation=(math.radians(90), 0, math.radians(180)))
    s_ = bpy.context.active_object; s_.scale = (0.62, 0.4, 1); s_.data.materials.append(mon_mat(f"StMon{k_}", ["m2_ok", "m_all_alarm"], 2.0))
for k_ in range(4): box(f"Pile{k_}", (0.36, 0.28, 0.06 + 0.05 * k_), (-6.0 + k_ * 0.05, -0.75, 1.13 + 0.03 * k_), M_PAPER, bevel=0.005)
text("Sign_NS", "NURSES' STATION", (-7.4, 3.25, 3.25), 0.18, mat("NeonNS", srgb("#ff8fb8"), 0.3, em=srgb("#ff8fb8"), ems=4))
M_CLK = mat("Clock", (0.95, 0.95, 0.95), 0.4); M_K = mat("Black", (0.02, 0.02, 0.03), 0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.08, vertices=32, location=(-5.0, 3.28, 3.25), rotation=(math.radians(90), 0, 0))
clk = bpy.context.active_object; clk.data.materials.append(M_CLK)
hands = []
for i, (L_, w) in enumerate(((0.3, 0.04), (0.2, 0.06))):
    pv = empty(f"ClockPivot{i}", (-5.0, 3.22, 3.25)); box(f"Hand{i}", (w, 0.02, L_), (-5.0, 3.22, 3.25 + L_ / 2), M_K, pv, bevel=0); hands.append(pv)
for i, pv in enumerate(hands): pv.rotation_euler = Euler((0, math.radians(0 if i == 0 else -90), 0))   # 3:00
# beds
M_BED = mat("BedFrame", srgb("#8aa0b8"), 0.4); M_MAT = mat("Mattress", (0.96, 0.96, 0.98), 0.8)
def mkbed(name, loc, blanket):
    b = empty(name, loc); b.rotation_mode = "XYZ"
    box(name + "Frame", (1.0, 2.1, 0.14), (0, 0, 0.55), M_BED, b); box(name + "Mat", (0.95, 2.0, 0.18), (0, 0, 0.7), M_MAT, b)
    box(name + "Head", (1.0, 0.1, 0.8), (0, 1.05, 0.9), M_BED, b); box(name + "Foot", (1.0, 0.08, 0.5), (0, -1.05, 0.8), M_BED, b)
    for sx in (-0.42, 0.42):
        box(name + "Rail", (0.04, 0.9, 0.2), (sx * 1.18, 0.35, 0.95), M_PL, b, 0.01)
        for sy in (-0.95, 0.95):
            box(name + "Leg", (0.06, 0.06, 0.48), (sx, sy, 0.27), M_BED, b, 0.005)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.05, location=(sx, sy, 0.07), rotation=(0, math.radians(90), 0))
            w_ = bpy.context.active_object; w_.data.materials.append(M_K); w_.parent = b
    box(name + "Pillow", (0.7, 0.3, 0.3), (0, 0.8, 0.98), M_MAT, b, 0.08)
    box(name + "Blanket", (0.97, 1.15, 0.18), (0, -0.4, 0.88), mat(name + "Blk", srgb(blanket), 0.85), b, 0.05)
    return b
BED = {1: mkbed("Bed1", (-11.5, 0.6, 0), "#7fb8e0"), 2: mkbed("Bed2", (0, 1.55, 0), "#e7a3b8"), 3: mkbed("Bed3", (11.5, 0.6, 0), "#9fd6c0")}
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

# ---------- cast ----------
character("INTERN", "#cd966e", "#2a9fa8", "#2a9fa8", "#1e1410", hscale=0.93, cap="#2a9fa8")
character("NURSE", "#a8714f", "#22407a", "#22407a", "#1a120c", hscale=0.97, cap="#f4f6f8")
character("NURSE2", "#c99470", "#8a6fd6", "#8a6fd6", "#3a2416", hscale=0.95)
character("RES", "#c48c64", "#6ea8ff", "#3a4f7a", "#2a1c14", coat="#f4f6f8", seated=True, loc=(-7.9, 0.15, 0.55))
GOWN = "#a9cbe8"
character("P1", "#a0684a", GOWN, GOWN, "#2a2420", parent=BED[1], loc=(0, 0.45, 0.76), seated=True)
character("P2", "#d6a07c", "#f3c4d2", "#f3c4d2", "#4a2a18", parent=BED[2], loc=(0, 0.45, 0.76), seated=True)
character("P3", "#aa7350", "#f2f2ea", "#f2f2ea", "#d8d8dc", parent=BED[3], loc=(0, 0.45, 0.76), seated=True)
for nm, a in (("P1", -48), ("P2", -22), ("P3", -42)): CH[nm]["root"].rotation_euler = Euler((math.radians(a), 0, 0))
H = lambda n: bpy.data.materials[n + "_hair"]
box("NURSE_bun", (0.24, 0.2, 0.22), (0, 0.3, 0.45), H("NURSE"), CH["NURSE"]["head"], 0.06)
box("NURSE2_tail", (0.16, 0.16, 0.42), (0, 0.32, 0.25), H("NURSE2"), CH["NURSE2"]["head"], 0.05)
box("NURSE2_clip", (0.2, 0.06, 0.06), (0, 0.27, 0.47), mat("Clip", srgb("#ffd24a"), 0.4), CH["NURSE2"]["head"], 0.01)
for nm in ("P2",):
    for sx in (-0.28, 0.28): box(nm + "_side", (0.08, 0.36, 0.42), (sx, 0.04, 0.3), H(nm), CH[nm]["head"], 0.03)
M_K2 = bpy.data.materials["Black"]
for nm in ("INTERN", "NURSE"):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.025, location=(0, -0.17, CH[nm]["neck"] - 0.12))
    st = bpy.context.active_object; st.data.materials.append(M_K2); st.parent = CH[nm]["root"]; st.rotation_euler = (math.radians(70), 0, 0)
box("NURSE_badge", (0.12, 0.02, 0.08), (0.14, -0.17, CH["NURSE"]["neck"] - 0.2), mat("Badge", srgb("#ffd24a"), 0.4, em=srgb("#ffd24a"), ems=0.5), CH["NURSE"]["root"], 0.005)
# props
mugA = box("MugA", (0.1, 0.1, 0.12), (0, -0.1, -0.68), mat("Mug", srgb("#e85a5a"), 0.4), CH["NURSE"]["arms"]["R"], 0.02)
mugB = box("MugB", (0.1, 0.1, 0.12), (-7.15, -1.15, 1.12), bpy.data.materials["Mug"], None, 0.02)
glu = box("Gluco", (0.12, 0.05, 0.18), (0, -0.12, -0.72), M_DK, CH["NURSE"]["arms"]["R"], 0.02)
box("GlucoS", (0.08, 0.01, 0.06), (0, -0.03, 0.03), mat("GluS", srgb("#7fffb0"), 0.2, em=srgb("#7fffb0"), ems=3), glu, 0)
syr = box("Syringe", (0.05, 0.05, 0.3), (0, -0.1, -0.75), M_PL, CH["NURSE"]["arms"]["L"], 0.01)
phone = box("Phone", (0.08, 0.03, 0.17), (0, -0.09, -0.62), mat("Phone", (0.03, 0.03, 0.04), 0.3), CH["P2"]["arms"]["R"], 0.01)
probe = box("Probe", (0.1, 0.1, 0.08), (0, 0, -0.7), mat("ProbeM", srgb("#ff3b3b"), 0.3, em=srgb("#ff3b3b"), ems=4), CH["P2"]["arms"]["L"], 0.02)
scanp = box("ScanProbe", (0.09, 0.09, 0.2), (0, -0.1, -0.72), M_PL, CH["INTERN"]["arms"]["R"], 0.02)
scart = empty("ScanCart", (3.35, 2.15, 0))
box("ScanBase", (0.45, 0.4, 1.0), (0, 0, 0.5), M_PL, scart); box("ScanScr", (0.36, 0.05, 0.28), (0, -0.21, 1.2), mat("ScanS", srgb("#9fe8ff"), 0.2, em=srgb("#9fe8ff"), ems=3), scart, 0.01)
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
# ---------- blocking ----------
for k, who in tl.SPK.items():
    if who: talk(who, k)
for nm in CH:
    n = CH[nm]["face"].node_tree.nodes["EXPR"].inputs[0]; n.default_value = 0.0; key(n, "default_value", 1, "CONSTANT")
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
    headrot(nm, 0.0, 0, 0, "CONSTANT")
def hide(o, t, h): kc(o, "hide_render", t, h, "CONSTANT")
def bedkey(i, t, x, y, yaw, interp="BEZIER"):
    kc(BED[i], "location", t, Vector((x, y, 0)), interp); kc(BED[i], "rotation_euler", t, Euler((0, 0, math.radians(yaw))), interp)
def walk(nm, t0, t1, p0, p1, yaw0, yaw1):
    place(nm, t0, p0, yaw0); r = CH[nm]["root"]
    kc(r, "location", t1, Vector(p1), "BEZIER"); kc(r, "rotation_euler", t1, Euler((0, 0, math.radians(yaw1))), "BEZIER")
for o in (glu, syr, scanp, mugB): hide(o, 0, True)
hide(glu, 11.25, False); hide(glu, 14.6, True); hide(syr, 12.85, False); hide(syr, 14.6, True)
hide(scanp, 37.95, False); hide(scanp, 40.6, True); hide(mugA, tl.MUGDROP, True); hide(mugB, tl.MUGDROP, False)
kc(scart, "location", 0, Vector((40, 0, 0))); kc(scart, "location", 37.95, Vector((3.35, 2.15, 0))); kc(scart, "location", 40.7, Vector((40, 0, 0)))
hide(probe, 0, False)
# monitors
for i in (1, 3): monstate(f"Mon{i}", 0, 0)
monstate("Mon2", 0, 0)
for k_ in (0, 1): monstate(f"StMon{k_}", 0, 0)
monstate("Mon1", tl.BED1[1], 1); monstate("Mon1", 14.6, 2)
monstate("Mon2", 16.5, 1); monstate("Mon2", 29.0, 0)
monstate("Mon3", tl.BED3[1], 1); monstate("Mon3", 39.3, 2)
for nm in ("Mon1", "Mon2", "Mon3"): monstate(nm, tl.LOOP, len(MON[nm]))
for a0, a1, _ in tl.ALARM:
    for k_ in (0, 1): monstate(f"StMon{k_}", a0, 1); monstate(f"StMon{k_}", a1, 0)
# --- hook: 03:00, the intern stretches by the station ---
place("INTERN", 0, (-6.2, -1.75, 0), 0); place("NURSE", 0, (-6.8, 0.2, 0), 0); place("NURSE2", 0, (-0.95, 0.55, 0), 150)
arm("NURSE", "R", 0.0, -75, 0, 10, "CONSTANT"); arm("NURSE2", "L", 0.0, -140, 0, 10, "CONSTANT")
for t_ in (0.6, 1.4): arm("NURSE2", "L", t_, -120, 0, 10); arm("NURSE2", "L", t_ + 0.4, -140, 0, 10)
kc(CH["RES"]["root"], "rotation_euler", 0, Euler((math.radians(28), 0, 0))); headrot("RES", 0.0, 42, 0, "CONSTANT")
for sd, rz in (("L", 18), ("R", -18)): arm("RES", sd, 0.0, -70, 0, rz, "CONSTANT")
for sd, rz in (("L", 20), ("R", -20)): arm("INTERN", sd, 0.3, -20, 0, rz); arm("INTERN", sd, 0.9, -172, 0, rz); arm("INTERN", sd, 1.9, -168, 0, rz)
headrot("INTERN", 0.9, -14, 0); headrot("INTERN", 1.9, -10, 0)
arm("P2", "R", 0.0, -150, 0, -20, "CONSTANT"); arm("P2", "L", 0.0, -25, 0, 30, "CONSTANT")
# --- the Q-word: freeze ---
for sd in ("L", "R"): arm("INTERN", sd, tl.SCRATCH, -168, 0, 20 if sd == "L" else -20, "CONSTANT"); arm("INTERN", sd, tl.SCRATCH + 0.9, -40, 0, 0)
expr("INTERN", tl.SCRATCH + 0.3, 4.35)
headrot("NURSE", tl.SCRATCH, 0, 0, "CONSTANT"); headrot("NURSE", tl.SCRATCH + 0.35, 0, 22)
arm("NURSE", "R", tl.SCRATCH, -75, 0, 10, "CONSTANT"); arm("NURSE", "R", tl.MUGDROP + 0.1, -30, 0, 10)
kc(mugB, "location", tl.MUGDROP, Vector((-7.15, -1.15, 1.12)), "LINEAR"); kc(mugB, "rotation_euler", tl.MUGDROP, Euler((0, 0, 0)), "LINEAR")
kc(mugB, "location", tl.MUGDROP + 0.4, Vector((-7.0, -1.45, 0.06)), "CONSTANT"); kc(mugB, "rotation_euler", tl.MUGDROP + 0.4, Euler((math.radians(90), 0, math.radians(40))), "CONSTANT")
place("NURSE2", tl.SCRATCH, (-0.95, 0.55, 0), 150); kc(CH["NURSE2"]["root"], "rotation_euler", tl.SCRATCH + 0.4, Euler((0, 0, math.radians(-66))), "BEZIER")
arm("NURSE2", "L", tl.SCRATCH, -140, 0, 10, "CONSTANT"); arm("NURSE2", "L", tl.SCRATCH + 0.5, -10, 0, 0)
headrot("P2", tl.SCRATCH, 0, 0, "CONSTANT"); headrot("P2", tl.SCRATCH + 0.4, 0, 35)
expr("NURSE", tl.SCRATCH + 0.3, 4.35); expr("NURSE2", tl.SCRATCH + 0.3, 4.35)
arm("NURSE", "R", 2.8, -92, 0, 25); arm("NURSE", "R", 4.1, -92, 0, 25); arm("NURSE", "R", 4.3, 0)
# --- arrival 1: bed rolls in from the lift ---
b0, b1 = tl.BED1
bedkey(1, 0, -11.5, 0.6, 90, "CONSTANT"); bedkey(1, b0, -11.5, 0.6, 90, "LINEAR"); bedkey(1, b1 - 0.3, -5.6, 0.9, 60); bedkey(1, b1, -4.2, 1.55, 0)
bedkey(1, b1 + 0.15, -4.2, 1.55, -4); bedkey(1, b1 + 0.3, -4.2, 1.55, 0)
place("NURSE2", b0, (-12.9, 0.6, 0), 90); kc(CH["NURSE2"]["root"], "location", b1 - 0.1, Vector((-5.7, 0.7, 0)), "LINEAR")
kc(CH["NURSE2"]["root"], "location", b1 + 0.5, Vector((-3.15, 0.3, 0)), "BEZIER"); kc(CH["NURSE2"]["root"], "rotation_euler", b1 + 0.5, Euler((0, 0, math.radians(25))), "BEZIER")
arm("NURSE2", "L", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "R", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "L", b1 + 0.4, -20); arm("NURSE2", "R", b1 + 0.4, -20)
arm("NURSE2", "R", 5.6, -150, 0, -20); arm("NURSE2", "R", 6.6, -150, 0, -20); arm("NURSE2", "R", 6.9, -10)
expr("P1", b0, 14.6); arm("P1", "L", b0, -15, 0, 20, "CONSTANT"); arm("P1", "R", b0, -5, 0, -5, "CONSTANT")
place("NURSE", 4.35, (-5.6, 0.1, 0), 40)
# --- intern panics (i2) ---
place("INTERN", 6.95, (-2.9, -0.5, 0), -25)
for i_, t_ in enumerate((6.95, 7.35, 7.75, 8.15, 8.55)):
    up = -165 if i_ % 2 == 0 else -120
    arm("INTERN", "L", t_, up, 0, 25, "BEZIER" if i_ else "CONSTANT"); arm("INTERN", "R", t_, -120 if i_ % 2 == 0 else -165, 0, -25, "BEZIER" if i_ else "CONSTANT")
arm("INTERN", "L", 9.0, -150, 0, 25); arm("INTERN", "R", 9.0, -150, 0, -25)
expr("INTERN", 6.95, 9.1)
# --- sugar first (n3, n4): glucometer, then dextrose ---
place("NURSE", 11.25, (-5.05, 1.05, 0), 70); place("NURSE2", 11.25, (-3.15, 0.3, 0), 50); place("INTERN", 11.25, (-2.6, -0.4, 0), -30)
for sd in ("L", "R"): arm("INTERN", sd, 11.25, 0, 0, 0, "CONSTANT")
arm("NURSE", "R", 11.25, -70, 0, 0, "CONSTANT"); arm("NURSE", "R", tl.GLU - 0.15, -70, 0, 0); arm("NURSE", "R", tl.GLU, -125, 0, -25)
arm("NURSE", "R", 12.85, -125, 0, -25); arm("NURSE", "R", 13.2, -20)
arm("NURSE", "L", 12.85, -30); arm("NURSE", "L", tl.D50, -75, 0, 0)
for t_ in (13.7, 14.0): arm("NURSE", "L", t_, -82, 0, 0); arm("NURSE", "L", t_ + 0.15, -72, 0, 0)
# --- P1 wakes up (p1) ---
kc(CH["P1"]["root"], "rotation_euler", 14.6, Euler((math.radians(-48), 0, 0)), "BEZIER"); kc(CH["P1"]["root"], "rotation_euler", 14.95, Euler((math.radians(-8), 0, 0)), "BEZIER")
headrot("P1", 15.0, 0, 0); headrot("P1", 15.4, 0, 30); headrot("P1", 15.9, 0, -30); headrot("P1", 16.4, 0, 0)
arm("P1", "L", 14.9, -40, 0, 30); arm("P1", "R", 14.9, -40, 0, -30)
place("INTERN", 14.7, (-3.3, -0.2, 0), 20); place("NURSE", 14.7, (-5.05, 1.05, 0), 70)
# --- arrival 2: bay 2, SpO2 84 while she chats on the phone ---
place("NURSE2", 16.5, (-1.15, 0.1, 0), 20); place("INTERN", 16.5, (1.25, -0.35, 0), -20); place("NURSE", 16.5, (-1.8, 1.0, 0), 60)
arm("NURSE2", "R", 16.6, -150, 0, -10); arm("NURSE2", "R", 18.0, -150, 0, -10); arm("NURSE2", "R", 18.3, 0)
for t_ in (18.3, 18.8, 19.3, 19.8): headrot("P2", t_, 6, 10); headrot("P2", t_ + 0.25, -4, -8)
arm("P2", "L", 18.3, -50, 0, 40); arm("P2", "L", 18.8, -20, 0, 30); arm("P2", "L", 19.3, -55, 0, 40); arm("P2", "L", 19.9, -25, 0, 30)
for i_, t_ in enumerate((20.35, 20.75, 21.15, 21.55, 21.95)):
    arm("INTERN", "L", t_, -165 if i_ % 2 == 0 else -120, 0, 25, "BEZIER" if i_ else "CONSTANT"); arm("INTERN", "R", t_, -120 if i_ % 2 == 0 else -165, 0, -25, "BEZIER" if i_ else "CONSTANT")
arm("INTERN", "L", 22.5, -20); arm("INTERN", "R", 22.5, -20); expr("INTERN", 20.35, 22.5)
# n6 "We are the ICU." deadpan
place("NURSE2", 22.55, (-1.2, -0.3, 0), 45); arm("NURSE2", "L", 22.55, -20, 0, 0, "CONSTANT"); arm("NURSE2", "R", 22.55, -20, 0, 0, "CONSTANT")
arm("NURSE2", "L", 22.9, -85, 0, -60); arm("NURSE2", "R", 22.9, -80, 0, 60)   # arms folded
expr("INTERN", 22.6, 24.2)
# --- look at the wave (n7) ---
place("NURSE", 26.4, (0.95, 1.05, 0), -90); place("NURSE2", 26.4, (-1.3, 0.2, 0), 30); place("INTERN", 26.4, (1.7, -0.5, 0), -35)
arm("P2", "L", 26.4, -40, 0, 85, "CONSTANT"); expr("P2", 26.4, 28.2)
for sd in ("L", "R"): arm("NURSE", sd, 26.4, -70, 0, 0, "CONSTANT")
for t_ in (26.8, 27.3, 27.8): arm("NURSE", "L", t_, -60, 0, 10); arm("NURSE", "R", t_, -60, 0, -10); arm("NURSE", "L", t_ + 0.25, -78, 0, -5); arm("NURSE", "R", t_ + 0.25, -78, 0, 5)
arm("NURSE", "R", tl.FIX2, -95, 0, -10); arm("NURSE", "R", 29.0, -60, 0, 0)
arm("P2", "L", 29.4, -25, 0, 30)
# --- arrival 3: he's back ---
b0, b1 = tl.BED3
bedkey(3, 0, 11.5, 0.6, -90, "CONSTANT"); bedkey(3, b0, 11.5, 0.6, -90, "LINEAR"); bedkey(3, b1 - 0.3, 5.6, 0.9, -60); bedkey(3, b1, 4.2, 1.55, 0)
bedkey(3, b1 + 0.15, 4.2, 1.55, 4); bedkey(3, b1 + 0.3, 4.2, 1.55, 0)
place("NURSE2", b0, (12.9, 0.6, 0), -90); kc(CH["NURSE2"]["root"], "location", b1 - 0.1, Vector((5.7, 0.7, 0)), "LINEAR")
kc(CH["NURSE2"]["root"], "location", b1 + 0.5, Vector((3.1, 0.3, 0)), "BEZIER"); kc(CH["NURSE2"]["root"], "rotation_euler", b1 + 0.5, Euler((0, 0, math.radians(-20))), "BEZIER")
arm("NURSE2", "L", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "R", b0, -85, 0, 0, "CONSTANT"); arm("NURSE2", "L", b1 + 0.4, -20); arm("NURSE2", "R", b1 + 0.4, -20)
expr("NURSE2", 31.3, 32.4); arm("NURSE2", "L", 31.3, -160, 0, 20); arm("NURSE2", "R", 31.3, -160, 0, -20); arm("NURSE2", "L", 32.3, -20); arm("NURSE2", "R", 32.3, -20)
arm("P3", "L", b0, -45, 0, 15, "CONSTANT"); arm("P3", "R", b0, -45, 0, -15, "CONSTANT")
for t_ in (32.4, 32.9, 33.4): headrot("P3", t_, 0, 12); headrot("P3", t_ + 0.25, 0, -12)
place("NURSE", b0, (1.5, 0.2, 0), 0)
# --- i4 "CT brai-", then the glare ---
place("INTERN", 33.7, (3.0, -0.6, 0), 0); place("NURSE", 33.7, (5.25, 0.55, 0), -25); place("NURSE2", 33.7, (2.25, 0.7, 0), 25)
arm("INTERN", "R", 33.7, -20, 0, 0, "CONSTANT"); arm("INTERN", "R", 34.3, -90, 0, 30); arm("INTERN", "R", 35.3, -90, 0, 30); arm("INTERN", "R", tl.GLARE, -20)
expr("NURSE", tl.GLARE, 37.95); expr("NURSE2", tl.GLARE, 37.95); expr("INTERN", tl.GLARE + 0.1, 37.95)
for nm in ("NURSE", "NURSE2"):
    arm(nm, "L", tl.GLARE, -85, 0, -60, "CONSTANT"); arm(nm, "R", tl.GLARE, -80, 0, 60, "CONSTANT")
headrot("INTERN", tl.GLARE + 0.2, 0, 0); headrot("INTERN", tl.GLARE + 0.8, 0, 35)
# --- bladder scan (i5), relief (p4) ---
place("INTERN", 37.95, (3.4, 0.85, 0), 90); headrot("INTERN", 37.95, 18, 0, "CONSTANT")
arm("INTERN", "R", 37.95, -75, 0, 0, "CONSTANT"); arm("INTERN", "L", 37.95, -20, 0, 0, "CONSTANT")
for t_ in (38.2, 38.6, 39.0): arm("INTERN", "R", t_, -70, 0, 8); arm("INTERN", "R", t_ + 0.2, -78, 0, -8)
place("NURSE", 37.95, (5.25, 0.55, 0), -25); place("NURSE2", 37.95, (2.25, 0.4, 0), 25)
for nm in ("NURSE", "NURSE2"):
    for sd in ("L", "R"): arm(nm, sd, 37.95, -20, 0, 0, "CONSTANT")
expr("P3", 39.4, tl.LOOP); arm("P3", "L", 39.4, -20, 0, 10); arm("P3", "R", 39.4, -20, 0, -10); headrot("P3", 39.4, -10, 0)
# --- 04:00 calm, the intern stretches again (i6) ---
for i, pv in enumerate(hands): kc(pv, "rotation_euler", 40.7, Euler((0, math.radians(0 if i == 0 else -120), 0)), "CONSTANT")
place("INTERN", 40.7, (0, -1.35, 0), 0); headrot("INTERN", 40.7, 0, 0, "CONSTANT")
place("NURSE", 40.7, (-1.45, -0.15, 0), 0); place("NURSE2", 40.7, (1.5, -0.1, 0), 0)
arm("NURSE", "L", 40.7, -75, 0, 10, "CONSTANT"); arm("NURSE", "R", 40.7, -60, 0, -10, "CONSTANT")
arm("NURSE2", "L", 40.7, -20, 0, 0, "CONSTANT"); arm("NURSE2", "R", 40.7, -20, 0, 0, "CONSTANT")
for sd, rz in (("L", 20), ("R", -20)):
    arm("INTERN", sd, 40.7, -20, 0, 0, "CONSTANT"); arm("INTERN", sd, 41.2, -172, 0, rz); arm("INTERN", sd, 42.6, -168, 0, rz); arm("INTERN", sd, 43.0, -60, 0, rz)
headrot("INTERN", 41.2, -14, 0); headrot("INTERN", 42.6, -10, 0); headrot("INTERN", 42.9, 0, 0)
# n9: both nurses whip round
for nm, yaw in (("NURSE", 52), ("NURSE2", -51)):
    kc(CH[nm]["root"], "rotation_euler", 42.62, Euler((0, 0, 0)), "CONSTANT"); kc(CH[nm]["root"], "rotation_euler", 42.82, Euler((0, 0, math.radians(yaw))), "BEZIER")
    expr(nm, 42.7, tl.END)
arm("NURSE", "R", 42.62, -60, 0, -10, "CONSTANT"); arm("NURSE", "R", 42.85, -92, 0, 0)
arm("NURSE2", "L", 42.62, -20, 0, 0, "CONSTANT"); arm("NURSE2", "L", 42.85, -92, 0, 0)
expr("INTERN", 42.8, tl.END)
# the loop: every alarm again; the resident jolts awake
kc(CH["RES"]["root"], "rotation_euler", tl.LOOP, Euler((math.radians(28), 0, 0)), "CONSTANT"); kc(CH["RES"]["root"], "rotation_euler", tl.LOOP + 0.2, Euler((math.radians(-5), 0, 0)), "BEZIER")
headrot("RES", tl.LOOP, 42, 0, "CONSTANT"); headrot("RES", tl.LOOP + 0.2, -10, 0); expr("RES", tl.LOOP + 0.1, tl.END)
for sd, rz in (("L", 30), ("R", -30)): arm("RES", sd, tl.LOOP + 0.2, -160, 0, rz)
expr("P2", tl.LOOP, tl.END)
# alarm light
AL = bpy.data.lights.new("AlarmL", "AREA"); AL.color = (1, 0.08, 0.06); AL.size = 14; AL.energy = 0
alo = bpy.data.objects.new("AlarmL", AL); sc.collection.objects.link(alo); alo.location = (0, -1.5, 4.3)
bem = BEACON.node_tree.nodes["P"].inputs["Emission Strength"]
def alarmkey(t, on):
    AL.energy = 2200 if on else 0; key(AL, "energy", F(t), "CONSTANT"); bem.default_value = 14 if on else 0.3; key(bem, "default_value", F(t), "CONSTANT")
alarmkey(0, False)
for a0, a1, _ in tl.ALARM:
    t_ = a0; on = True
    while t_ < a1:
        if not any(d0 <= t_ < d1 for d0, d1, _ in tl.D): alarmkey(t_, on)
        t_ += 0.2; on = not on
    alarmkey(a1, False)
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
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#142036"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.28
def area(name, loc, energy, col, size, rot):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot
for x in BAYX: area(f"Bay{x}", (x, 1.2, 4.3), 240, (1.0, 0.93, 0.84), 2.2, (0, 0, 0))
area("Station", (-7.2, -0.8, 4.3), 380, (1.0, 0.86, 0.7), 2.5, (0, 0, 0))
area("Fill", (0, -10, 3.5), 380, (0.62, 0.78, 1.0), 14, (math.radians(72), 0, 0))
area("Rim", (0, 3.0, 3.9), 300, (0.45, 0.95, 1.0), 12, (math.radians(-60), 0, 0))
for x in (-10.6, 10.6): area(f"Door{x}", (x, 1.5, 4.0), 160, (0.6, 0.85, 1.0), 2.0, (0, 0, 0))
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
def shot(t0, name, lens, p0, a0, p1, a1): cam(name, lens, [(t0, p0, a0), (nxt[t0], p1, a1)])
shot(0.0, "c_hook", 32, (-5.85, -4.6, 1.9), (-6.4, -1.0, 1.6), (-5.95, -4.1, 1.9), (-6.4, -1.0, 1.6))
shot(2.2, "c_freeze", 24, (-3.3, -7.8, 2.7), (-4.0, 0.6, 1.3), (-3.4, -7.6, 2.7), (-4.0, 0.6, 1.3))
shot(2.55, "c_nurse", 42, (-7.45, -2.55, 2.0), (-6.8, 0.2, 1.9), (-7.4, -2.3, 2.0), (-6.8, 0.2, 1.9))
shot(4.35, "c_alarm", 24, (-5.4, -6.6, 2.6), (-6.0, 0.8, 1.2), (-4.6, -6.4, 2.6), (-4.2, 1.0, 1.2))
shot(6.95, "c_i2", 38, (-2.35, -3.1, 1.9), (-2.9, -0.5, 1.7), (-2.4, -2.8, 1.9), (-2.9, -0.5, 1.7))
shot(11.25, "c_glu", 30, (-3.9, -1.9, 2.1), (-4.5, 1.2, 1.25), (-3.95, -1.7, 2.1), (-4.5, 1.2, 1.25))
shot(14.7, "c_p1", 38, (-4.05, -0.65, 1.85), (-4.2, 1.3, 1.45), (-4.05, -0.5, 1.85), (-4.2, 1.3, 1.45))
shot(16.5, "c_alarm2", 30, (0.8, -3.1, 2.2), (0.0, 1.4, 1.4), (0.6, -2.8, 2.2), (0.0, 1.4, 1.4))
shot(18.3, "c_p2", 38, (0.3, -0.5, 1.7), (0.0, 1.35, 1.45), (0.3, -0.35, 1.7), (0.0, 1.35, 1.45))
shot(20.35, "c_i3", 38, (1.75, -2.95, 1.9), (1.25, -0.35, 1.7), (1.7, -2.7, 1.9), (1.25, -0.35, 1.7))
shot(22.55, "c_n6", 42, (-0.75, -2.65, 1.95), (-1.2, -0.3, 1.85), (-0.8, -2.4, 1.95), (-1.2, -0.3, 1.85))
shot(26.4, "c_probe", 30, (-0.65, -1.45, 2.2), (0.35, 1.2, 1.2), (-0.6, -1.25, 2.2), (0.35, 1.2, 1.2))
shot(29.9, "c_alarm3", 24, (5.4, -6.6, 2.6), (6.0, 0.8, 1.2), (4.6, -6.4, 2.6), (4.2, 1.0, 1.2))
shot(32.35, "c_p3", 38, (4.35, -0.55, 1.8), (4.2, 1.3, 1.45), (4.35, -0.4, 1.8), (4.2, 1.3, 1.45))
shot(33.7, "c_i4", 38, (2.5, -3.05, 1.9), (3.0, -0.6, 1.7), (2.55, -2.8, 1.9), (3.0, -0.6, 1.7))
shot(35.35, "c_glare", 28, (3.5, -4.3, 2.3), (3.7, 0.3, 1.55), (3.55, -4.0, 2.3), (3.7, 0.3, 1.55))
shot(37.95, "c_scan", 30, (3.0, -1.65, 2.1), (4.0, 1.05, 1.15), (3.05, -1.5, 2.1), (4.0, 1.05, 1.15))
shot(39.4, "c_relief", 38, (4.75, -0.5, 1.8), (4.25, 1.3, 1.45), (4.75, -0.35, 1.8), (4.25, 1.3, 1.45))
shot(40.7, "c_calm", 26, (0.0, -6.7, 2.2), (0.0, 0.6, 1.5), (0.0, -6.1, 2.15), (0.0, 0.6, 1.5))
shot(42.6, "c_dare", 30, (0.0, -4.1, 1.9), (0.0, -0.5, 1.7), (0.0, -3.9, 1.9), (0.0, -0.5, 1.7))
shot(44.3, "c_end", 22, (0.0, -7.6, 2.8), (0.0, 0.8, 1.3), (0.0, -7.0, 2.8), (0.0, 0.8, 1.3))
for t0, nm in tl.SHOTS:
    mk = sc.timeline_markers.new(nm, frame=F(t0)); mk.camera = CAMS[nm]
sc.camera = CAMS["c_hook"]
# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SKIT_SPP", "8")); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 1; sc.cycles.transparent_max_bounces = 4
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = 75; r.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print(e)
r.image_settings.file_format = "PNG"
proj = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); co = sc.camera
    def P(v): c = world_to_camera_view(sc, co, v); return [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
    d = {"cam": co.name}
    for nm, c in CH.items(): d[nm] = P(c["head"].matrix_world @ Vector((0, 0, 0.75)))
    for i, o in MONOBJ.items(): d[f"mon{i}"] = P(o.matrix_world @ Vector((0, 0, 0)))
    d["glu"] = P(glu.matrix_world @ Vector((0, 0, 0)))
    proj[f] = d
json.dump({"fps": FPS, "frames": proj}, open(W + "/blend/proj.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=W + "/blend/scene.blend")
print("BUILD_OK", sc.frame_start, sc.frame_end)
