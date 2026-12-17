# DrXQuest short-format skits (NBM samosa / rakhi BP cuff): original voxel characters + ward set built from primitives in Blender
import bpy, math, json, os, sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
W = os.environ.get("SKIT_WORK", os.path.abspath("work/spo2"))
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

# ---------- set: ward (nbm = pre-op ward at 7 AM, cuff = medicine ward at 3 AM) ----------
T = tl; SKIT = T.SKIT; NBM = SKIT == "nbm"
M_FLOOR = bpy.data.materials.new("Floor"); M_FLOOR.use_nodes = True
nt = M_FLOOR.node_tree; ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 30
ck.inputs["Color1"].default_value = (*srgb("#b7c4cf"), 1); ck.inputs["Color2"].default_value = (*srgb("#97a6b6"), 1)
nt.links.new(ck.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); fl = bpy.context.active_object; fl.scale = (30, 20, 1); fl.data.materials.append(M_FLOOR)
M_WALL = mat("Wall", srgb("#e6d8c0" if NBM else "#c4dccf"), 0.9); M_TRIM = mat("Trim", srgb("#3a7fb8" if NBM else "#2a8f7a"), 0.6)
box("Ceiling", (30, 20, 0.2), (0, 0, 4.6), mat("Ceil", srgb("#8fa3b3"), 0.9), bevel=0)
box("Wall", (30, 0.3, 5), (0, 3.15, 2.5), M_WALL, bevel=0)
box("Trim", (30, 0.32, 0.35), (0, 3.1, 1.0), M_TRIM, bevel=0)
M_DOOR = mat("Door", srgb("#3b4a63"), 0.5); M_WIN = mat("DoorWin", srgb("#9fd8ff"), 0.1, em=srgb("#9fd8ff"), ems=0.6)
if NBM: DOORS = {"PRE-OP": (-4.6, srgb("#3de0ff"), 0.3), "OT": (4.4, srgb("#50e6a0"), 0.42)}
else: DOORS = {"MEDICINE": (-4.6, srgb("#ff3d8b"), 0.3), "PAEDIATRICS": (4.4, srgb("#ffb3e0"), 0.2)}
for nm, (x, col, sz) in DOORS.items():
    box("Door_" + nm, (1.6, 0.12, 2.5), (x, 2.98, 1.25), M_DOOR)
    box("Win_" + nm, (0.5, 0.14, 0.5), (x, 2.96, 1.8), M_WIN, bevel=0)
    text("Sign_" + nm, nm, (x, 2.9, 3.0), sz, mat("Neon_" + nm, col, 0.3, em=col, ems=7.0))
if NBM:  # sunrise window
    box("Window", (1.5, 0.1, 1.1), (-1.3, 2.99, 2.35), mat("Sky", srgb("#ffb070"), 0.2, em=srgb("#ffa860"), ems=2.2), bevel=0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(-0.85, 2.92, 2.05)); sun = bpy.context.active_object
    sun.data.materials.append(mat("Sun", (1, 0.9, 0.5), 0.5, em=(1, 0.85, 0.45), ems=6.0))
else:
    box("Window", (1.5, 0.1, 1.1), (-1.3, 2.99, 2.35), mat("Night", srgb("#1a2f66"), 0.2, em=srgb("#20357a"), ems=1.2), bevel=0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(-0.85, 2.92, 2.65)); moon = bpy.context.active_object
    moon.data.materials.append(mat("Moon", (1, 0.97, 0.85), 0.5, em=(1, 0.95, 0.8), ems=5.0))
box("WinFrame", (1.62, 0.08, 0.08), (-1.3, 2.93, 2.35), mat("WF", (0.9, 0.9, 0.92), 0.5), bevel=0)
box("WinFrameV", (0.08, 0.08, 1.2), (-1.3, 2.93, 2.35), bpy.data.materials["WF"], bevel=0)
M_CLK = mat("Clock", (0.95, 0.95, 0.95), 0.4); M_K = mat("Black", (0.02, 0.02, 0.03), 0.5)
bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.08, vertices=32, location=(1.6, 2.98, 3.15), rotation=(math.radians(90), 0, 0))
bpy.context.active_object.data.materials.append(M_CLK)
for i, (L_, w, ang) in enumerate(((0.27, 0.04, 0), (0.18, 0.06, 210 if NBM else 90))):
    pv = empty(f"ClockPivot{i}", (1.6, 2.92, 3.15)); pv.rotation_euler = (0, math.radians(ang), 0)
    box(f"Hand{i}", (w, 0.02, L_), (0, 0, L_ / 2), M_K, pv, bevel=0)
M_DESK = mat("Desk", srgb("#7a5a44"), 0.6); M_PAPER = mat("Paper", (0.95, 0.95, 0.92), 0.8)
box("Desk", (2.0, 0.9, 1.05), (-5.2, 1.6, 0.525), M_DESK)
for i in range(5): box(f"Pile{i}", (0.42, 0.32, 0.12 + 0.08 * i), (-5.9 + i * 0.35, 1.5, 1.1 + 0.04 * i), M_PAPER, bevel=0.005)
M_STEEL = mat("Steel", (0.8, 0.82, 0.86), 0.2)
M_BED = mat("BedFrame", srgb("#8aa0b8"), 0.4); M_MAT = mat("Mattress", (0.96, 0.96, 0.98), 0.8); M_BLK = mat("Blanket", srgb("#7ac0a0") if NBM else srgb("#5aa7c7"), 0.85)
def mkbed(name, loc, blanket=True):
    b = empty(name, loc)
    box("Frame", (1.0, 2.1, 0.14), (0, 0, 0.55), M_BED, b); box("Mat", (0.95, 2.0, 0.18), (0, 0, 0.7), M_MAT, b)
    box("Headboard", (1.0, 0.1, 0.8), (0, 1.05, 0.9), M_BED, b)
    for sx in (-0.42, 0.42):
        for sy in (-0.95, 0.95):
            box("Leg", (0.06, 0.06, 0.48), (sx, sy, 0.27), M_BED, b, 0.005)
    if blanket: box("Blanket", (0.97, 1.3, 0.2), (0, -0.33, 0.86), M_BLK, b)
    box("Pillow", (0.7, 0.25, 0.4), (0, 0.85, 1.0), M_MAT, b)
    return b
bed = mkbed("BedRig", (0, 0.8, 0)); mkbed("Bed2", (-3.2, 1.4, 0), False)
if NBM:  # NBM board over the bed, the one rule everyone ignores
    box("NBMboard", (0.9, 0.04, 0.32), (0.0, 3.0, 2.0), mat("BoardW", (0.97, 0.97, 0.95), 0.6), bevel=0.01)
    text("NBMtxt", "NIL BY MOUTH", (0.0, 2.96, 2.0), 0.075, mat("BoardInk", srgb("#d02030"), 0.5))
# ---------- bedside monitor ----------
mon = empty("Monitor", (1.45, 1.6, 0)); mon.rotation_euler = (0, 0, math.radians(16))
box("MonPole", (0.05, 0.05, 1.5), (0, 0, 0.75), M_STEEL, mon, 0.005); box("MonBase", (0.5, 0.5, 0.05), (0, 0, 0.03), M_K, mon)
box("MonBody", (0.76, 0.12, 0.56), (0, 0, 1.72), mat("MonB", srgb("#2a3040"), 0.4), mon)
box("MonScreen", (0.68, 0.01, 0.46), (0, -0.062, 1.73), mat("MonS", srgb("#05080c"), 0.3, em=srgb("#06101a"), ems=1.0), mon, 0)
mon_c = empty("MonC", (0, -0.07, 1.73), mon)
def wave(name, pts, col, ems=6.0):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0055
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): sp.points[i].co = (x, -0.072, z, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = mon
    o.data.materials.append(mat(name + "_m", col, 0.3, em=col, ems=ems)); return o
def ecg_pts(z0, amp=0.075):
    p = []
    for b in range(3):
        x0 = -0.31 + b * 0.13
        for dx, dz in ((0, 0), (0.025, 0), (0.032, 0.012), (0.04, 0), (0.05, 0), (0.055, -0.012), (0.06, amp), (0.066, -0.025), (0.072, 0), (0.09, 0), (0.1, 0.02), (0.112, 0), (0.13, 0)):
            p.append((x0 + dx, z0 + dz))
    return p
def pleth_pts(z0, amp=0.07):
    p = []
    for i in range(80):
        x = -0.31 + i * 0.39 / 79; ph = (i / 79 * 3) % 1
        v = (ph / 0.18) if ph < 0.18 else (math.exp(-(ph - 0.18) * 3.2) + 0.12 * math.exp(-((ph - 0.5) / 0.06) ** 2))
        p.append((x, z0 + amp * min(v, 1.0)))
    return p
GRN = srgb("#3dff7a"); CYN = srgb("#3de0ff"); RD = srgb("#ff3040")
wave("ECGw", ecg_pts(1.83), GRN)
text("HRlab", "HR", (0.2, -0.072, 1.9), 0.035, mat("monlab", GRN, 0.3, em=GRN, ems=5), parent=mon)
text("HRval", "88" if NBM else "96", (0.2, -0.072, 1.83), 0.08, bpy.data.materials["monlab"], parent=mon)
bad, good = [], []
if NBM:
    text("SPlab", "SpO2", (0.2, -0.072, 1.69), 0.035, mat("monlab2", CYN, 0.3, em=CYN, ems=5), parent=mon)
    wave("PlethGood", pleth_pts(1.6), CYN); text("SP98", "98", (0.2, -0.072, 1.6), 0.1, bpy.data.materials["monlab2"], parent=mon)
else:
    text("BPlab", "NIBP", (-0.24, -0.072, 1.69), 0.035, mat("monlab2", CYN, 0.3, em=CYN, ems=5), parent=mon)
    bad = [text("BPbad", "186/108", (0.0, -0.072, 1.59), 0.075, mat("monRed", RD, 0.3, em=RD, ems=7), parent=mon)]
    good = [text("BPgood", "138/86", (0.0, -0.072, 1.59), 0.075, mat("monGrn", GRN, 0.3, em=GRN, ems=6), parent=mon)]

CH = {}
def character(name, skin, top, pants, hair, hscale=1.0, wscale=1.0, coat=None, cap=None, parent=None, loc=(0, 0, 0), seated=False, bun=False):
    root = empty(name, loc, parent); root.rotation_mode = "XYZ"
    ms = mat(name + "_skin", srgb(skin), 0.7); mt = mat(name + "_top", srgb(top), 0.8); mp = mat(name + "_pants", srgb(pants), 0.8)
    mh = mat(name + "_hair", srgb(hair), 0.9)
    s = hscale; w = wscale
    hip = 0.0 if seated else 0.92 * s
    body = box(name + "_body", (0.56 * w, 0.32 * w, 0.66 * s), (0, 0, hip + 0.33 * s), mt, root)
    if coat: box(name + "_coat", (0.6 * w, 0.36 * w, 0.72 * s), (0, 0.005, hip + 0.3 * s), mat(name + "_coat", srgb(coat), 0.8), root)
    if not seated:
        if bun:  # saree: one long skirt block + a pallu sash
            box(name + "_skirt", (0.6 * w, 0.4 * w, 0.92 * s), (0, 0, 0.46 * s), mp, root)
            box(name + "_pallu", (0.14, 0.34 * w, 0.75 * s), (0.2 * w, -0.01, hip + 0.3 * s), mp, root, 0.01)
        else:
            for sx in (-0.14, 0.14): box(name + "_leg", (0.22 * w, 0.26 * w, 0.92 * s), (sx * w, 0, 0.46 * s), mp, root)
    neck = hip + 0.66 * s
    hpiv = empty(name + "_headpiv", (0, 0, neck), root); hpiv.rotation_mode = "XYZ"
    head = box(name + "_head", (0.5, 0.46, 0.5), (0, 0, 0.27), ms, hpiv, 0.03)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.232, 0.27), rotation=(math.radians(90), 0, 0))
    fc = bpy.context.active_object; fc.name = name + "_face"; fc.scale = (0.46, 0.46, 1); fc.parent = hpiv
    fm = face_mat(name); fc.data.materials.append(fm)
    box(name + "_hair", (0.53, 0.49, 0.14), (0, 0.01, 0.55), mh, hpiv, 0.02)
    box(name + "_hairb", (0.53, 0.12, 0.35), (0, 0.2, 0.4), mh, hpiv, 0.02)
    if bun:
        box(name + "_bun", (0.24, 0.2, 0.22), (0, 0.31, 0.45), mh, hpiv, 0.04)
        box(name + "_flower", (0.08, 0.06, 0.08), (0.11, 0.34, 0.53), mat(name + "_fl", (1, 1, 1), 0.6), hpiv, 0.02)
    if cap: box(name + "_cap", (0.55, 0.51, 0.13), (0, 0.0, 0.58), mat(name + "_capm", srgb(cap), 0.8), hpiv, 0.03)
    arms = {}
    for side, sx in (("L", 0.36), ("R", -0.36)):
        ap = empty(f"{name}_arm{side}", (sx * w, 0, neck - 0.05), root); ap.rotation_mode = "XYZ"
        box(f"{name}_armm{side}", (0.17, 0.2, 0.6 * s), (0, 0, -0.3 * s), mt if not coat else bpy.data.materials[name + "_coat"], ap)
        hand = box(f"{name}_hand{side}", (0.15, 0.17, 0.14), (0, 0, -0.62 * s), ms, ap)
        arms[side] = ap
    CH[name] = dict(root=root, head=hpiv, arms=arms, face=fm, neck=neck)
    return CH[name]
def cyl(name, r, d, loc, m, parent, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=verts, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m); o.parent = parent; return o
M_WHITE = mat("WhiteP", (0.94, 0.95, 0.97), 0.4); M_RED = mat("RedP", srgb("#d8333f"), 0.5)
character("UNCLE", "#aa7350", "#f2f2ea", "#f2f2ea", "#d8d8dc", parent=bed, loc=(0, 0.55, 0.78), seated=True)
if NBM:
    character("ANAES", "#c08a62", "#3aa88a", "#3aa88a", "#151010", hscale=1.02, cap="#3aa88a")
    character("AUNTY", "#c08a62", "#c0307a", "#e0a030", "#141010", hscale=0.9, wscale=1.08, bun=True)
    M_SAM = mat("Samosa", srgb("#d89a3a"), 0.7)
    sam = empty("SamosaPiv", (0, -0.06, -0.72), CH["UNCLE"]["arms"]["R"])
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.16, radius2=0.0, depth=0.22, location=(0, 0, 0)); so = bpy.context.active_object; so.name = "Samosa"
    so.data.materials.append(M_SAM); so.parent = sam; so.rotation_euler = (math.radians(180), 0, 0)
    b_ = so.modifiers.new("b", "BEVEL"); b_.width = 0.02; b_.segments = 2
    plate = empty("Plate", (0.3, 0.42, 0.97), bed)   # half-hidden under the blanket edge, visible from frame 1
    cyl("PlateP", 0.17, 0.02, (0, 0, 0), M_STEEL, plate)
    for i, (px, py) in enumerate(((-0.05, 0.03), (0.07, -0.04))): cyl(f"PlSam{i}", 0.08, 0.05, (px, py, 0.04), M_SAM, plate, (0, 0, i * 0.7), 3)
    clip = empty("Clipboard", (0, -0.12, -0.7), CH["ANAES"]["arms"]["R"])
    box("ClipB", (0.26, 0.02, 0.34), (0, 0, 0), mat("ClipM", srgb("#8a5a34"), 0.6), clip, 0.004); box("ClipP", (0.22, 0.022, 0.26), (0, 0, -0.02), M_WHITE, clip, 0.002)
    box("ClipTop", (0.1, 0.03, 0.04), (0, 0, 0.16), M_STEEL, clip, 0.004)
    tif = empty("Tiffin", (0, -0.05, -0.78), CH["AUNTY"]["arms"]["L"])
    for i in range(3): cyl(f"Tif{i}", 0.11, 0.08, (0, 0, -0.05 - i * 0.09), M_STEEL, tif)
    box("TifHandle", (0.03, 0.03, 0.22), (0, 0, 0.06), M_STEEL, tif, 0.005)
    PROP = sam
else:
    character("MED", "#c48c64", "#6ea8ff", "#3a4f7a", "#2a1c14", coat="#f4f6f8")
    character("INTERN", "#cd966e", "#2a9fa8", "#2a9fa8", "#1e1410", hscale=0.93, cap="#2a9fa8")
    M_PINK = mat("PinkCuff", srgb("#ff7ab8"), 0.6); M_STAR = mat("Star", srgb("#ffe04d"), 0.5, em=srgb("#ffe04d"), ems=1.0)
    def pink_cuff(name, parent, loc, sc_=1.0):
        e = empty(name, loc, parent)
        box(name + "_b", (0.215 * sc_, 0.245 * sc_, 0.12 * sc_), (0, 0, 0), M_PINK, e, 0.01)
        for i, (sx, sz) in enumerate(((-0.05, 0.0), (0.05, 0.01))): box(name + f"_s{i}", (0.045, 0.02, 0.045), (sx * sc_, -0.125 * sc_, sz), M_STAR, e, 0)
        return e
    cuffU = pink_cuff("CuffUncle", CH["UNCLE"]["arms"]["L"], (0, 0, -0.17))
    cuffA = empty("CuffAdult", (0, 0, -0.2), CH["UNCLE"]["arms"]["L"])
    box("CuffA_b", (0.23, 0.26, 0.28), (0, 0, 0), mat("AdultCuff", srgb("#2f4f86"), 0.7), cuffA, 0.015)
    box("CuffA_v", (0.05, 0.02, 0.2), (0.0, -0.135, 0), mat("Velcro", srgb("#c8ccd4"), 0.8), cuffA, 0)
    cuffM = pink_cuff("CuffMed", CH["MED"]["arms"]["R"], (0, -0.08, -0.72), 1.1)
    cuffI = pink_cuff("CuffIntern", CH["INTERN"]["arms"]["R"], (0, -0.08, -0.72), 1.1)
    rakhi = pink_cuff("Rakhi", CH["UNCLE"]["arms"]["R"], (0, 0, -0.5), 0.92)
    PROP = cuffU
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
def chew(name, t0, t1, step=0.2):   # mouth open/close = munching
    n = CH[name]["face"].node_tree.nodes["TALK"].inputs[0]; t = t0; i = 0
    while t < t1:
        n.default_value = float(i % 2); key(n, "default_value", F(t), "CONSTANT"); t += step; i += 1
    n.default_value = 0.0; key(n, "default_value", F(t1), "CONSTANT")
def vis(objs, t, on):
    for o in objs:
        for c_ in [o] + list(o.children_recursive): kc(c_, "hide_render", t, not on)

# ---------- blocking ----------
D = T.DUR; Lk = T.L
for nm in CH:
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
    headrot(nm, 0.0, 0, 0, "CONSTANT")
if NBM:
    place("ANAES", 0, (-1.25, 0.05, 0), 45); place("AUNTY", 0, (4.6, -0.2, 0), -90)
    # UNCLE: samosa hand hidden behind his back, chewing, crumbs on the moustache
    arm("UNCLE", "R", 0.0, 38, 0, 0, "CONSTANT"); arm("UNCLE", "L", 0.0, -22, 0, -10, "CONSTANT")
    chew("UNCLE", 0.0, 3.0); expr("UNCLE", 3.0, Lk["u1"] - 0.05)
    headrot("UNCLE", 0.3, -4, 8); headrot("UNCLE", 1.2, 2, -6); headrot("UNCLE", 2.1, -4, 8); headrot("UNCLE", 3.0, 0, 18)   # side-eye
    # "Of course beta! Not even water!" both hands up: the samosa is RIGHT THERE
    arm("UNCLE", "R", Lk["u1"] - 0.05, 38, 0, 0); arm("UNCLE", "R", Lk["u1"] + 0.3, -160, 0, 18)
    arm("UNCLE", "L", Lk["u1"] - 0.05, -22, 0, -10); arm("UNCLE", "L", Lk["u1"] + 0.3, -160, 0, -18)
    arm("UNCLE", "R", Lk["u1"] + 2.0, -160, 0, 18); arm("UNCLE", "L", Lk["u1"] + 2.0, -160, 0, -18)
    arm("UNCLE", "R", Lk["u1"] + 2.4, 38, 0, 0); arm("UNCLE", "L", Lk["u1"] + 2.4, -22, 0, -10)        # quickly hidden again
    expr("UNCLE", Lk["u1"] + D["u1"] + 0.1, Lk["u2"] - 0.05)
    headrot("UNCLE", Lk["w1"] + 0.3, 0, -30); headrot("UNCLE", Lk["a2"], 0, -30, "CONSTANT"); headrot("UNCLE", Lk["a2"] + 0.2, 6, 0)
    # "they were small samosas": shows it, and it grows
    arm("UNCLE", "R", Lk["u2"], 38, 0, 0, "CONSTANT"); arm("UNCLE", "R", Lk["u2"] + 0.35, -58, 0, -28)
    kc(sam, "scale", 0.0, Vector((1, 1, 1))); kc(sam, "scale", Lk["u2"] + 0.4, Vector((1, 1, 1)), "BEZIER"); kc(sam, "scale", Lk["u2"] + 1.4, Vector((1.9, 1.9, 1.9)), "BEZIER")
    kc(sam, "scale", Lk["e1"], Vector((1.9, 1.9, 1.9)), "CONSTANT"); kc(sam, "scale", Lk["e1"] + 0.05, Vector((1, 1, 1)), "CONSTANT")
    # pearl over live action: he keeps eating (loops into frame 1)
    t = Lk["e1"]; i = 0
    while t < T.END:
        arm("UNCLE", "R", t, -132 if i % 2 == 0 else -62, 0, 38 if i % 2 == 0 else 12); t += 0.55; i += 1
    chew("UNCLE", Lk["e1"] + 0.3, T.END); expr("UNCLE", T.END - 1.6, T.END)
    # ANAES: consent clipboard, pointing, shock, slam, facepalm
    arm("ANAES", "R", 0.0, -62, 0, 0, "CONSTANT")
    arm("ANAES", "L", 0.9, -95, 0, -25); arm("ANAES", "L", 2.6, -95, 0, -25); arm("ANAES", "L", 3.0, -15, 0, 0)
    headrot("ANAES", Lk["w1"] + 0.2, 0, -45); expr("ANAES", Lk["w1"] + 1.0, Lk["a2"] - 0.05)
    headrot("ANAES", Lk["a2"] - 0.1, 0, -45); headrot("ANAES", Lk["a2"] + 0.15, 0, 0)
    arm("ANAES", "R", Lk["a2"] - 0.1, -62, 0, 0); arm("ANAES", "R", Lk["a2"] + 0.35, -165, 0, 10); arm("ANAES", "R", Lk["a2"] + 0.7, -165, 0, 10)
    arm("ANAES", "R", Lk["a2"] + 0.85, -20, 0, 0)     # slam
    expr("ANAES", Lk["u2"], Lk["e1"]); headrot("ANAES", Lk["u2"] + 0.5, 8, 0)
    arm("ANAES", "L", Lk["e1"], -15, 0, 0); arm("ANAES", "L", Lk["e1"] + 0.4, -150, 0, -45); headrot("ANAES", Lk["e1"] + 0.4, 20, 0)   # facepalm
    # AUNTY marches in with the tiffin
    A0 = T.AUNTYIN
    kc(CH["AUNTY"]["root"], "location", A0, Vector((4.6, -0.2, 0)), "BEZIER"); kc(CH["AUNTY"]["root"], "location", Lk["w1"] - 0.05, Vector((1.45, -0.25, 0)), "BEZIER")
    kc(CH["AUNTY"]["root"], "rotation_euler", A0, Euler((0, 0, math.radians(-90)))); kc(CH["AUNTY"]["root"], "rotation_euler", Lk["w1"] - 0.05, Euler((0, 0, math.radians(-38))))
    place("AUNTY", Lk["w1"] + 0.05, (1.45, -0.25, 0), -38)
    arm("AUNTY", "L", 0.0, -45, 0, 0, "CONSTANT")
    for i in range(4): arm("AUNTY", "R", A0 + i * 0.18, 25 if i % 2 else -25, 0, 0)
    arm("AUNTY", "R", Lk["w1"], -10, 0, 0)
    arm("AUNTY", "L", Lk["w1"] + 0.9, -120, 0, -10); arm("AUNTY", "L", Lk["w1"] + 1.8, -45, 0, 0)
    arm("AUNTY", "R", Lk["w1"] + 2.2, -160, 0, 10); arm("AUNTY", "R", Lk["w1"] + 3.4, -160, 0, 10); arm("AUNTY", "R", Lk["w1"] + 3.8, -10, 0, 0)   # "only two"
    expr("AUNTY", Lk["w1"] + D["w1"] + 0.1, Lk["a2"] + 0.2); expr("AUNTY", Lk["u2"] + 0.4, T.END)
    arm("AUNTY", "L", Lk["e1"] + 0.6, -45, 0, 0); arm("AUNTY", "L", Lk["e1"] + 1.0, -100, 0, -30)     # offers more
    headrot("AUNTY", Lk["a2"] + 0.8, 0, 25); headrot("AUNTY", Lk["u2"] + 0.4, 0, 0)
else:
    place("INTERN", 0, (-1.35, 0.15, 0), 40); place("MED", 0, (-9, -0.6, 0), 90)
    vis([cuffA, cuffM, cuffI, rakhi], 0, False); vis([cuffU], 0, True)
    for c_ in good: kc(c_, "hide_render", 0, True); kc(c_, "hide_render", T.FIXED, False)
    for c_ in bad: kc(c_, "hide_render", 0, False); kc(c_, "hide_render", T.FIX, True)
    # UNCLE: arm out with the tiny pink cuff, worried
    arm("UNCLE", "L", 0.0, -35, 0, 25, "CONSTANT"); arm("UNCLE", "R", 0.0, -20, 0, 0, "CONSTANT")
    for i in range(int(Lk["m2"] / 1.4)): headrot("UNCLE", 0.4 + i * 1.4, -4, 10 if i % 2 else -10)
    # INTERN: panic, then proud
    for i in range(int(D["i1"] / 0.3)):
        tt = Lk["i1"] + i * 0.3; up = i % 2 == 0
        arm("INTERN", "R", tt, -165 if up else -110, 0, -15); arm("INTERN", "L", tt, -110 if up else -165, 0, 15)
    arm("INTERN", "R", Lk["i1"] + D["i1"] + 0.1, -40, 0, 0); arm("INTERN", "L", Lk["i1"] + D["i1"] + 0.1, -20, 0, 0)
    headrot("INTERN", Lk["m1"] + 0.2, 0, -45); headrot("INTERN", Lk["i2"] - 0.2, 0, -30)
    arm("INTERN", "R", Lk["i2"] + 0.1, -40, 0, 0); arm("INTERN", "R", Lk["i2"] + 0.45, -165, 0, -5); arm("INTERN", "R", Lk["i2"] + 2.0, -165, 0, -5)   # proud thumbs up
    expr("INTERN", Lk["i2"] + 0.2, Lk["i2"] + 2.1)
    arm("INTERN", "R", Lk["m2"], -40, 0, 0); expr("INTERN", Lk["m2"] + 0.3, Lk["u1"])
    # MED: crash-slides in
    MEDIN = Lk["m1"] - 0.45
    kc(CH["MED"]["root"], "location", MEDIN, Vector((-9, -0.6, 0)), "BEZIER"); kc(CH["MED"]["root"], "location", Lk["m1"] + 0.05, Vector((-2.3, -0.55, 0)), "BEZIER")
    kc(CH["MED"]["root"], "rotation_euler", MEDIN, Euler((0, 0, math.radians(90)))); kc(CH["MED"]["root"], "rotation_euler", Lk["m1"] + 0.05, Euler((0, 0, math.radians(35))))
    place("MED", Lk["m1"] + 0.1, (-2.3, -0.55, 0), 35)
    arm("MED", "L", MEDIN, -60, 0, 0); arm("MED", "R", MEDIN, 60, 0, 0)
    arm("MED", "L", Lk["m1"] + 0.3, -150, 0, 20); arm("MED", "R", Lk["m1"] + 0.3, -150, 0, -20)      # "Labetalol!"
    arm("MED", "L", Lk["m1"] + 1.2, -20, 0, 0); arm("MED", "R", Lk["m1"] + 1.2, -20, 0, 0)
    expr("MED", Lk["m1"] + 1.3, Lk["m1"] + 2.6); headrot("MED", Lk["m1"] + 1.3, 10, 15)          # "wait..."
    expr("MED", Lk["i2"] + 0.8, Lk["m2"] + 1.2)
    arm("MED", "R", Lk["m2"], -20, 0, 0); arm("MED", "R", Lk["m2"] + 0.25, -100, 0, 20); arm("MED", "R", Lk["m2"] + 1.0, -100, 0, 20)   # points
    FX0 = [s for s, n in T.SHOTS if n == "c_fix"][0]
    place("MED", FX0, (0.95, 0.75, 0), -75); headrot("MED", FX0, 0, 0, "CONSTANT")
    arm("MED", "R", FX0, -70, 0, -15, "CONSTANT"); arm("MED", "L", FX0, -60, 0, 10, "CONSTANT")
    vis([cuffU], T.PULL, False); vis([cuffM], T.PULL, True)
    arm("MED", "R", T.PULL - 0.05, -70, 0, -15); arm("MED", "R", T.PULL + 0.35, -165, 0, -10)   # holds the tiny cuff up
    arm("MED", "R", T.FIX - 0.6, -165, 0, -10); arm("MED", "R", T.FIX - 0.2, -70, 0, -15)
    vis([cuffA], T.FIX, True); arm("UNCLE", "L", T.FIX, -35, 0, 25, "CONSTANT")
    expr("MED", T.FIXED, T.FIXED + 1.2)
    # UNCLE u1: "I thought it was a rakhi" (sad)
    headrot("UNCLE", Lk["u1"] - 0.2, 0, 0, "CONSTANT")
    # e1: intern ties the tiny cuff on his wrist as a rakhi, uncle delighted (loop-friendly ending)
    E0 = Lk["e1"]
    vis([cuffM], E0, False); vis([cuffI], E0, True)
    place("INTERN", E0, (-0.95, 0.7, 0), 68); headrot("INTERN", E0, 0, 0, "CONSTANT")
    arm("INTERN", "L", E0, -60, 0, -10, "CONSTANT"); arm("INTERN", "R", E0, -70, 0, 10, "CONSTANT")
    arm("UNCLE", "R", E0 + 0.3, -20, 0, 0); arm("UNCLE", "R", E0 + 0.9, -75, 0, 30)
    for i in range(4): arm("INTERN", "R", E0 + 1.0 + i * 0.25, -78 if i % 2 else -62, 0, 15); arm("INTERN", "L", E0 + 1.0 + i * 0.25, -62 if i % 2 else -78, 0, -15)
    vis([cuffI], T.TIE, False); vis([rakhi], T.TIE, True)
    arm("INTERN", "R", T.TIE + 0.1, -165, 0, -5); arm("INTERN", "L", T.TIE + 0.1, -20, 0, 0); expr("INTERN", T.TIE + 0.1, T.END)
    expr("UNCLE", T.TIE, T.END); arm("UNCLE", "R", T.TIE + 0.4, -150, 0, 20); arm("UNCLE", "R", T.TIE + 1.4, -110, 0, 20); arm("UNCLE", "R", T.TIE + 2.2, -150, 0, 20)
    headrot("UNCLE", T.TIE + 0.4, 8, -10); headrot("UNCLE", T.TIE + 1.4, 0, 10)
    arm("MED", "L", E0 + 0.8, -60, 0, 10); arm("MED", "L", E0 + 1.2, -150, 0, -45); headrot("MED", E0 + 1.2, 20, 0)   # facepalm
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
for x in (-4, 0, 4):
    area(f"Ceil{x}", (x, 0, 4.3), 420, (1.0, 0.95, 0.88), 3, (0, 0, 0))
area("Fill", (0, -9, 3.5), 650, (0.7, 0.82, 1.0), 10, (math.radians(70), 0, 0))
area("Rim", (0, 2.5, 3.8), 380, (1.0, 0.45, 0.75), 8, (math.radians(-60), 0, 0))

# ---------- cameras (aimed from the animated scene itself) ----------
CAMS = {}
def cam(name, lens, keys):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.05
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    aim = empty(name + "_aim"); c = co.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for t, p, a in keys:
        kc(co, "location", t, Vector(p), "BEZIER"); kc(aim, "location", t, Vector(a), "BEZIER")
    CAMS[name] = co
nxt = {s: (T.SHOTS[i + 1][0] if i + 1 < len(T.SHOTS) else T.END) for i, (s, _) in enumerate(T.SHOTS)}
ST = {n: s for s, n in T.SHOTS}
def wpos(o, t, off=(0, 0, 0)):
    sc.frame_set(F(t)); return (o.matrix_world @ Vector(off)).copy()
def headp(nm, t): return wpos(CH[nm]["head"], t, (0, 0, 0.27))
def shot(name, lens, aim, off0, off1, aim1=None):
    t0 = ST[name]; a0 = Vector(aim); a1 = Vector(aim1) if aim1 else a0
    cam(name, lens, [(t0, a0 + Vector(off0), a0), (nxt[t0], a1 + Vector(off1), a1)])
V = Vector
V = Vector
monp = wpos(mon_c, 1.0); MN = V((0.27, -0.96, 0))
if NBM:
    shot("c_open", 32, (-0.45, 0.65, 1.45), (0.25, -3.1, 0.3), (0.2, -2.7, 0.25))
    shot("c_uncle1", 40, headp("UNCLE", 2.0) + V((0.05, 0, -0.2)), (0.15, -2.0, 0.1), (0.12, -1.7, 0.1))
    shot("c_anaes1", 40, headp("ANAES", 3.4) + V((0, 0, -0.2)), (0.95, -1.9, 0.05), (0.85, -1.65, 0.05))
    shot("c_uncle2", 34, headp("UNCLE", 5.0) + V((0, 0, 0.15)), (0.05, -1.8, 0.3), (0.05, -1.55, 0.25))
    shot("c_samosa", 40, (wpos(sam, 6.0) + headp("UNCLE", 6.0)) / 2, (0.1, -1.75, 0.1), (0.08, -1.45, 0.1))
    shot("c_aunty1", 32, headp("AUNTY", 7.2) + V((-0.2, 0, -0.35)), (-0.5, -2.9, 0.15), (-0.45, -2.6, 0.15))
    shot("c_anaes2", 40, headp("ANAES", 9.0) + V((0, 0, -0.15)), (0.9, -1.6, 0.05), (0.8, -1.35, 0.05))
    shot("c_aunty2", 36, headp("AUNTY", 10.0) + V((0, 0, -0.2)), (-0.65, -2.0, 0.05), (-0.6, -1.75, 0.05))
    shot("c_anaes3", 38, headp("ANAES", 11.0) + V((0, 0, -0.15)), (1.0, -2.2, 0.05), (0.75, -1.45, 0.05))
    shot("c_uncle3", 36, headp("UNCLE", 13.5) + V((0, 0, -0.25)), (-0.15, -2.1, 0.05), (-0.1, -1.8, 0.05))
    shot("c_wide", 30, (0.05, 0.4, 1.45), (0.1, -4.0, 0.5), (0.1, -3.7, 0.5))
    shot("c_uncle4", 38, headp("UNCLE", 17.5) + V((0.05, 0, 0.2)), (0.15, -2.1, -0.05), (0.12, -1.9, -0.05))
else:
    shot("c_open", 32, (0.7, 1.25, 1.5), (-0.15, -2.3, 0.1), (-0.12, -2.0, 0.1))
    shot("c_intern1", 40, headp("INTERN", 1.8) + V((0, 0, -0.2)), (0.9, -1.9, 0.05), (0.8, -1.65, 0.05))
    shot("c_med1", 32, headp("MED", T.L["m1"] + 0.5) + V((0, 0, -0.35)), (0.9, -2.6, 0.0), (0.8, -2.3, 0.0))
    shot("c_cuff1", 38, wpos(cuffU, 4.5) * 0.6 + headp("UNCLE", 4.5) * 0.4, (0.4, -1.6, 0.08), (0.32, -1.3, 0.08))
    shot("c_intern2", 40, headp("INTERN", 6.2) + V((0, 0, -0.1)), (1.0, -1.9, 0.05), (0.9, -1.6, 0.05))
    shot("c_med2", 40, headp("MED", 8.2) + V((0, 0, -0.15)), (0.9, -1.7, 0.05), (0.8, -1.5, 0.05))
    shot("c_fix", 32, (0.55, 0.95, 1.75), (0.35, -2.7, 0.3), (0.3, -2.4, 0.25))
    shot("c_uncle1", 38, headp("UNCLE", 10.4) + V((0.05, 0, -0.22)), (-0.1, -2.0, 0.05), (-0.1, -1.65, 0.05))
    shot("c_monitor", 36, monp, MN * 1.05 + V((0, 0, 0.04)), MN * 0.85 + V((0, 0, 0.04)))
    shot("c_wide", 30, (0.0, 0.5, 1.45), (0.05, -4.0, 0.45), (0.05, -3.7, 0.45))
    shot("c_uncle2", 36, headp("UNCLE", 16.5) + V((-0.1, 0, 0.12)), (0.3, -2.1, -0.05), (0.25, -1.85, -0.05))
for t0, nm in T.SHOTS:
    mk = sc.timeline_markers.new(nm, frame=F(t0)); mk.camera = CAMS[nm]
sc.camera = CAMS["c_open"]
# ---------- render ----------
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SKIT_SPP", "12")); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05; sc.cycles.use_denoising = True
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
    d["mon"] = P(mon_c.matrix_world @ Vector((0, 0, 0))); d["prop"] = P(PROP.matrix_world @ Vector((0, 0, 0)))
    proj[f] = d
json.dump({"fps": FPS, "frames": proj}, open(W + "/blend/proj.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=W + "/blend/scene.blend")
print("BUILD_OK", sc.frame_start, sc.frame_end)
