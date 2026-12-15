# DrXQuest night-duty skit "The patient nobody wants": original voxel characters + set, built from primitives in Blender
import bpy, math, json, os, sys
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
W = os.environ.get("SKIT_WORK", "work/skit")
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
DOORS = {"MEDICINE": (-5, srgb("#ff3d8b")), "SURGERY": (0, srgb("#4fd8eb")), "ORTHO": (5, srgb("#50e678"))}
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
# urine bag on the bed side (screen-facing side)
M_BAGC = mat("BagClear", (0.9, 0.95, 1.0), 0.1, alpha=0.5); M_URINE = mat("Urine", srgb("#ffd23d"), 0.2, em=srgb("#ffc400"), ems=0.6)
box("Bag", (0.32, 0.06, 0.42), (-0.62, -0.3, 0.42), M_BAGC, bed, 0.02)
urine = box("UrineFill", (0.28, 0.05, 0.38), (-0.62, -0.3, 0.23), M_URINE, bed, 0.01)
from mathutils import Matrix as _Mx; urine.data.transform(_Mx.Translation((0, 0, 0.19)))
M_TUBE = mat("Tube", (0.9, 0.95, 1.0), 0.2, alpha=0.6)
box("BagTube", (0.03, 0.03, 0.4), (-0.55, -0.3, 0.75), M_TUBE, bed, 0)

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
character("ORTHO", "#966446", "#3fa86a", "#3fa86a", "#151010", hscale=1.06, wscale=1.22, cap="#3fa86a")
character("INTERN", "#cd966e", "#2a9fa8", "#2a9fa8", "#1e1410", hscale=0.93, cap="#2a9fa8")
character("UNCLE", "#aa7350", "#f2f2ea", "#f2f2ea", "#d8d8dc", parent=bed, loc=(0, 0.55, 0.78), seated=True)
# props: surgeon's mask under chin + headlight, ortho hammer, med papers, intern stethoscope, CT film
box("SURG_mask", (0.4, 0.06, 0.14), (0, -0.25, 0.04), mat("Mask", srgb("#9fd3f0"), 0.9), CH["SURG"]["head"], 0.02)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.08, location=(0, -0.26, 0.62), rotation=(math.radians(90), 0, 0))
hl = bpy.context.active_object; hl.data.materials.append(mat("Headlight", (1, 1, 1), 0.2, em=(1, 1, 0.9), ems=3)); hl.parent = CH["SURG"]["head"]
hammer_h = box("Hammer_handle", (0.06, 0.06, 0.5), (0, -0.05, -0.85), mat("Wood", srgb("#a8743c"), 0.7), CH["ORTHO"]["arms"]["R"])
hammer = box("Hammer_head", (0.32, 0.14, 0.14), (0, -0.05, -1.1), mat("SteelH", (0.7, 0.72, 0.76), 0.25), CH["ORTHO"]["arms"]["R"])
hammer.data.materials[0].node_tree.nodes["P"].inputs["Metallic"].default_value = 1.0
for i in range(3): box(f"MEDpaper{i}", (0.28, 0.02, 0.36), (0.02 * i, -0.12, -0.75), M_PAPER, CH["MED"]["arms"]["L"], 0.003)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.025, location=(0, -0.17, 1.7 * 0.93 * 0 + CH["INTERN"]["neck"] - 0.12))
st = bpy.context.active_object; st.data.materials.append(M_K); st.parent = CH["INTERN"]["root"]; st.rotation_euler = (math.radians(70), 0, 0)
M_FILM = bpy.data.materials.new("Film"); M_FILM.use_nodes = True; ntf = M_FILM.node_tree
ti = ntf.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(W + "/tex/film.png"); ti.interpolation = "Closest"
em_ = ntf.nodes.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = 2.5
ntf.links.new(ti.outputs["Color"], em_.inputs["Color"]); ntf.links.new(em_.outputs[0], ntf.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.2, -0.95), rotation=(math.radians(90), 0, 0))
film = bpy.context.active_object; film.name = "Film"; film.scale = (0.45, 0.6, 1); film.data.materials.append(M_FILM); film.parent = CH["SURG"]["arms"]["R"]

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

# ---------- blocking (who stands where, per beat) ----------
for nm in ("MED", "SURG", "ORTHO", "INTERN"):
    for sd in ("L", "R"): arm(nm, sd, 0.0, 0, 0, 0, "CONSTANT")
place("MED", 0, (-6.4, -0.3, 0), 30); place("SURG", 0, (1.3, -0.4, 0), -30); place("ORTHO", 0, (6.4, -0.3, 0), -35); place("INTERN", 0, (40, 0, 0), 0)
# bed path
def bedat(t, x, y=0.3, interp="BEZIER", rz=0):
    kc(bed, "location", t, Vector((x, y, 0)), interp); kc(bed, "rotation_euler", t, Euler((0, 0, math.radians(rz))), interp)
bedat(0, -5, interp="CONSTANT"); bedat(tl.KICK, -5); bedat(tl.KICK + 0.75, 0)
bedat(8.4, 18.0, interp="CONSTANT"); bedat(9.35, 20.6, interp="LINEAR")
bedat(9.4, 0, interp="CONSTANT"); bedat(12.62, 0); bedat(13.05, 5)
bedat(tl.SWING, 5); bedat(tl.SWING + 0.5, -5, rz=360)
bedat(17.5, -5, interp="CONSTANT", rz=0)
seq = [-5, 5, 0, -5, 5, -5, 0, 5, -5, 0]
for i, x in enumerate(seq):
    bedat(tl.MONT0 + i * 0.26, x, rz=(i % 2) * 20 - 10)
bedat(22.0, 0, 0.6, interp="CONSTANT"); bedat(30.15, 0, 1.0, interp="CONSTANT")
# file stack grows with every referral
prefs.keyframe_new_interpolation_type = "CONSTANT"
for t, h in ((0, 1), (tl.KICK, 2), (8.4, 4), (12.62, 6), (tl.SWING, 9), (tl.MONT0 + 0.8, 14), (tl.MONT0 + 1.6, 22), (tl.MONT0 + 2.3, 30)):
    pile.scale = (1, 1, h); pile.location.z = 0.97 + 0.03 * h; key(pile, "scale", F(t), "CONSTANT"); key(pile, "location", F(t), "CONSTANT")
# clock spins in the montage
for i, pv in enumerate(hands):
    kc(pv, "rotation_euler", 0, Euler((0, math.radians(-40 * (i + 1)), 0)), "CONSTANT")
    kc(pv, "rotation_euler", tl.MONT0, Euler((0, math.radians(-40 * (i + 1)), 0)), "LINEAR")
    kc(pv, "rotation_euler", tl.MONT1, Euler((0, math.radians(-40 * (i + 1) - (2160 if i == 0 else 180)), 0)), "LINEAR")

# MED (m1): papers up, frantic, points right ("surgical"), shoves the bed
arm("MED", "L", 0.1, -70, 0, 0); arm("MED", "R", 0.1, 0, 0, 0)
arm("MED", "L", 0.6, -120, 0, 20); arm("MED", "R", 0.6, -60, 0, -10)
arm("MED", "L", 1.1, -70, 0, 0); arm("MED", "R", 1.1, -110, 0, -20)
arm("MED", "R", 3.2, -95, 0, 70); arm("MED", "L", 3.2, -40, 0, 0)
arm("MED", "R", 4.05, -40, 0, 20); arm("MED", "L", 4.05, -40, 0, 0)
arm("MED", "R", tl.KICK, -100, 0, 20); arm("MED", "L", tl.KICK, -100, 0, -20)
arm("MED", "R", 5.0, 0); arm("MED", "L", 5.0, -40)
expr("MED", 0.0, 0.55)
# SURG (s1/s2): presses belly, shrug, raises film, thumb to ortho
arm("SURG", "R", 5.3, 0); arm("SURG", "R", 5.6, -75, 0, -30); arm("SURG", "R", 6.6, -75, 0, -30); arm("SURG", "R", 6.9, 0)
arm("SURG", "L", 7.4, 0); arm("SURG", "L", 7.6, -40, 0, 70); arm("SURG", "R", 7.6, -40, 0, -70); arm("SURG", "L", 8.3, 0); arm("SURG", "R", 8.3, 0)
arm("SURG", "R", 9.4, -150, 0, -15, "CONSTANT"); arm("SURG", "R", 12.0, -150, 0, -15); arm("SURG", "R", 12.3, -90, 0, -80); arm("SURG", "R", 12.62, -90, 0, -80)
kc(film, "hide_render", 0, True); kc(film, "hide_render", 9.4, False); kc(film, "hide_render", 12.1, True)
# ORTHO (o1): hammer taps, then bats the bed away
place("ORTHO", 13.1, (6.2, -0.4, 0), -45)
arm("ORTHO", "R", 13.1, -60, 0, -10)
for tt in tl.TAPS: arm("ORTHO", "R", tt - 0.12, -110, 0, -10); arm("ORTHO", "R", tt, -55, 0, -10)
arm("ORTHO", "R", 14.2, -60, 0, -10); arm("ORTHO", "L", 15.4, 0); arm("ORTHO", "L", 15.7, -70, 0, 40); arm("ORTHO", "L", 16.3, 0)
arm("ORTHO", "R", tl.SWING - 0.35, -90, 0, -110); arm("ORTHO", "R", tl.SWING, -90, 0, 40); arm("ORTHO", "R", tl.SWING + 0.4, -60, 0, 20)
# MED (m2): hands on head, panic
arm("MED", "L", 17.5, -160, 0, 30, "CONSTANT"); arm("MED", "R", 17.5, -160, 0, -30, "CONSTANT")
arm("MED", "L", 18.2, -175, 0, 20); arm("MED", "R", 18.2, -175, 0, -20); arm("MED", "L", 18.8, -160, 0, 30); arm("MED", "R", 18.8, -160, 0, -30)
expr("MED", 17.5, 19.45)
# intern + group around the bed for the reveal
place("INTERN", 22.0, (-2.7, -0.7, 0), 20); place("MED", 22.0, (-1.4, -0.5, 0), 0); place("SURG", 22.0, (1.35, -0.5, 0), 0); place("ORTHO", 22.0, (2.75, -0.2, 0), 10)
for nm in ("MED", "SURG", "ORTHO"):
    for sd in ("L", "R"): arm(nm, sd, 22.0, 0, 0, 0, "CONSTANT")
arm("INTERN", "R", 22.0, 0, 0, 0, "CONSTANT"); arm("INTERN", "R", 22.5, -165, 0, -10); arm("INTERN", "R", 24.3, -165, 0, -10); arm("INTERN", "R", 24.6, 0)
# freeze: three heads swivel to the intern
for nm in ("MED", "SURG", "ORTHO"):
    headrot(nm, tl.SCRATCH, 0, 0, "CONSTANT"); headrot(nm, tl.SCRATCH + 0.6, 0, -55); headrot(nm, 26.0, 0, -55); headrot(nm, 26.05, 0, 0, "CONSTANT")
    expr(nm, tl.SCRATCH + 0.3, 26.0)
expr("INTERN", 26.0, 27.6)
# urine bag fills
prefs.keyframe_new_interpolation_type = "BEZIER"
for t, v in ((0, 0.04), (tl.BAG0, 0.04), (tl.BAG1, 1.0), (tl.END, 1.0)):
    urine.scale = (1, 1, v); key(urine, "scale", F(t), "BEZIER")
expr("UNCLE", 27.5, tl.END)
headrot("UNCLE", 27.6, -18, 0); headrot("UNCLE", 28.4, -22, 0); headrot("UNCLE", 30.1, 0, 0)
# m3 + pointing triangle
place("MED", 30.15, (-1.25, -0.9, 0), 20); place("SURG", 30.15, (0, -0.2, 0), 0); place("ORTHO", 30.15, (1.3, -0.9, 0), -20); place("INTERN", 30.15, (40, 0, 0), 0)
arm("MED", "L", 30.15, -20, 0, 0, "CONSTANT"); arm("MED", "R", 30.15, -20, 0, 0, "CONSTANT")
arm("MED", "L", 31.0, -45, 0, 45); arm("MED", "R", 31.0, -45, 0, -45); arm("MED", "L", 32.4, -20); arm("MED", "R", 32.4, -20)
place("MED", 32.75, (-1.25, -0.9, 0), 25); place("SURG", 32.75, (0, -0.2, 0), 25); place("ORTHO", 32.75, (1.3, -0.9, 0), -25)
for nm in ("MED", "SURG", "ORTHO"):
    sd, od, rz_ = (("R", "L", -65) if nm == "ORTHO" else ("L", "R", 65))
    arm(nm, sd, 32.75, -20, 0, 0, "CONSTANT"); arm(nm, sd, 33.0, -92, 0, rz_); arm(nm, od, 32.75, 0, 0, 0, "CONSTANT")
    expr(nm, 32.75, tl.END)
# end: everyone poses, intern centre
place("INTERN", 34.1, (0, -1.3, 0), 0); arm("INTERN", "R", 34.1, -170, 0, -15, "CONSTANT"); expr("INTERN", 34.1, tl.END)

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
for x in (-6, 0, 6, 20):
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
S = dict(tl.SHOTS); nxt = {s: (tl.SHOTS[i + 1][0] if i + 1 < len(tl.SHOTS) else tl.END) for i, (s, _) in enumerate(tl.SHOTS)}
def shot(t0, name, lens, p0, a0, p1, a1):
    cam(name, lens, [(t0, p0, a0), (nxt[t0], p1, a1)])
MH = (-6.4, -0.3, 1.95)
shot(0.0, "c_med1", 40, (-5.6, -3.0, 1.9), MH, (-5.9, -2.3, 1.95), MH)
shot(1.55, "c_uncle1", 45, (-4.6, -2.0, 1.75), (-5, 0.85, 1.45), (-4.75, -1.6, 1.7), (-5, 0.85, 1.45))
shot(3.0, "c_med2", 32, (-7.6, -3.4, 1.8), (-5.6, 0.2, 1.1), (-7.4, -3.1, 1.8), (-5.4, 0.2, 1.1))
shot(4.64, "c_wide1", 26, (-2.5, -8.0, 2.4), (-2.5, 1, 1.5), (-1.5, -8.0, 2.4), (-1.0, 1, 1.5))
shot(5.2, "c_surg1", 34, (-0.6, -3.6, 1.8), (0.6, 0.3, 1.25), (-0.4, -3.2, 1.8), (0.6, 0.3, 1.25))
shot(6.85, "c_surg2", 45, (0.9, -2.2, 1.95), (1.3, -0.4, 1.95), (0.95, -1.9, 1.95), (1.3, -0.4, 1.95))
shot(8.4, "c_ct", 30, (18.0, -3.2, 1.6), (19.8, 0.3, 1.1), (19.0, -3.0, 1.6), (20.3, 0.3, 1.1))
shot(9.4, "c_film", 45, (1.0, -2.0, 2.0), (1.3, -0.5, 2.0), (1.05, -1.75, 2.05), (1.3, -0.5, 2.05))
shot(11.0, "c_surg3", 36, (0.2, -3.0, 1.9), (1.3, -0.4, 1.8), (0.3, -2.7, 1.9), (1.3, -0.4, 1.8))
shot(12.62, "c_wide2", 26, (3.0, -8.0, 2.4), (3.0, 1, 1.5), (3.6, -8.0, 2.4), (3.6, 1, 1.5))
shot(13.1, "c_ortho1", 34, (4.6, -3.4, 1.6), (5.6, 0.2, 1.3), (4.8, -3.1, 1.6), (5.6, 0.2, 1.3))
shot(15.0, "c_ortho2", 40, (5.4, -2.4, 2.1), (6.2, -0.4, 2.05), (5.5, -2.1, 2.1), (6.2, -0.4, 2.05))
shot(17.5, "c_med3", 40, (-5.7, -2.6, 2.0), (-6.4, -0.3, 1.9), (-5.8, -2.3, 2.0), (-6.4, -0.3, 1.9))
shot(19.4, "c_wide3", 30, (0, -7.6, 2.5), (0, 1, 1.4), (0, -7.0, 2.4), (0, 1, 1.4))
shot(22.0, "c_intern", 42, (-2.1, -3.0, 1.8), (-2.7, -0.7, 1.8), (-2.2, -2.6, 1.8), (-2.7, -0.7, 1.8))
shot(24.45, "c_freeze", 32, (1.7, -4.2, 1.9), (0.7, -0.4, 1.8), (1.4, -3.5, 1.9), (0.7, -0.4, 1.8))
shot(26.0, "c_bag", 40, (-1.55, 0.05, 0.62), (-0.62, 0.3, 0.45), (-1.4, 0.1, 0.6), (-0.62, 0.3, 0.45))
shot(27.6, "c_uncle2", 45, (0.5, -1.4, 1.75), (0, 1.15, 1.45), (0.4, -1.1, 1.72), (0, 1.15, 1.45))
shot(30.15, "c_three", 30, (0.3, -4.6, 2.2), (0, 0, 1.4), (0.1, -4.2, 2.2), (0, 0, 1.4))
cam("c_point", 28, [(32.75, (-2.2, -4.4, 2.6), (0, -0.4, 1.35)), (34.1, (1.8, -4.4, 2.6), (0, -0.4, 1.35))])
cam("c_end", 30, [(34.1, (0, -5.4, 1.8), (0, -0.5, 1.4)), (tl.END, (0, -4.6, 1.9), (0, -0.5, 1.4))])
for t0, nm in tl.SHOTS:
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
    d["bag"] = P(urine.matrix_world @ Vector((0, 0, 0.2))); d["bed"] = P(bed.matrix_world @ Vector((0, 0, 1.2))); d["stack"] = P(pile.matrix_world @ Vector((0, 0, 1.0)))
    proj[f] = d
json.dump({"fps": FPS, "frames": proj}, open(W + "/blend/proj.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=W + "/blend/scene.blend")
print("BUILD_OK", sc.frame_start, sc.frame_end)
