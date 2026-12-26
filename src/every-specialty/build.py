# "Every specialty's first move": voxel ward + cast, renders the close-up stills each episode needs (original art)
import bpy, math, json, os, sys
from mathutils import Vector, Euler
W = "/tmp/claude-0/s/393412763646/scratchpad/spec"
EP = os.environ["EP"]; ED = f"{W}/ep/{EP}"; CFG = json.load(open(f"{ED}/ep.json"))
ONLY = os.environ.get("ONLY"); SPP = int(os.environ.get("SPP", "32")); PCT = int(os.environ.get("PCT", "100"))
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
FONT = bpy.data.fonts.load(W + "/assets/PressStart2P.ttf")
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def mat(name, col, rough=0.75, em=None, ems=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Alpha"].default_value = alpha
    if em: p.inputs["Emission Color"].default_value = (*em, 1); p.inputs["Emission Strength"].default_value = ems
    return m
def img_mat(name, path, ems=1.0, emissive=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path); n.interpolation = "Linear"
    nt.links.new(n.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.6
    if emissive: nt.links.new(n.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = ems
    return m
def box(name, size, loc, m, parent=None, bevel=0.02, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    o.data.materials.append(m)
    if parent: o.parent = parent
    if rot: o.rotation_euler = rot
    return o
def plane(name, size, loc, m, rot=(math.radians(90), 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1); o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def text(name, s, loc, size, m, rot=(math.radians(90), 0, 0), parent=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.006
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(name, r, d, loc, m, parent=None, rot=(0, 0, 0), v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

# ---------- set: bright day ward ----------
M_FLOOR = bpy.data.materials.new("Floor"); M_FLOOR.use_nodes = True; nt = M_FLOOR.node_tree
ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 40
ck.inputs["Color1"].default_value = (*srgb("#eef2f2"), 1); ck.inputs["Color2"].default_value = (*srgb("#2f7f86"), 1)
nt.links.new(ck.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
plane("Floor", (26, 26), (0, -6, 0), M_FLOOR, rot=(0, 0, 0))
M_WALL = mat("Wall", srgb("#bfd0bd"), 0.9); M_TRIM = mat("Trim", srgb("#2f8f86"), 0.6)
box("Wall", (26, 0.3, 5), (0, 3.45, 2.5), M_WALL, bevel=0); box("Trim", (26, 0.32, 0.25), (0, 3.4, 1.0), M_TRIM, bevel=0)
box("Base", (26, 0.32, 0.15), (0, 3.4, 0.075), mat("BaseM", srgb("#6d8a86"), 0.6), bevel=0)
box("Ceiling", (26, 16, 0.2), (0, -3, 4.6), mat("Ceil", srgb("#e6ebe8"), 0.9), bevel=0)
M_PL = mat("Plastic", srgb("#dfe6ea"), 0.4); M_DK = mat("Dark", srgb("#1c2228"), 0.4); M_K = mat("Black", (0.02, 0.02, 0.03), 0.5)
M_DOOR = mat("Door", srgb("#5d7a8c"), 0.5); M_WIN = mat("DoorWin", srgb("#bfe8ff"), 0.1, em=srgb("#bfe8ff"), ems=0.6)
def door(x, lab, col):
    for dx in (-0.62, 0.62): box("Door", (1.2, 0.12, 2.6), (x + dx, 3.28, 1.3), M_DOOR); box("DWin", (0.4, 0.14, 0.6), (x + dx, 3.26, 1.9), M_WIN, bevel=0)
    text("Sign" + lab, lab, (x, 3.25, 3.05), 0.34, mat("Neon" + lab, srgb(col), 0.3, em=srgb(col), ems=6))
door(-9.6, "OT", "#46e08a"); door(9.6, "WARD 7", "#4fd8eb")
# whiteboard, window, poster, crash cart, second bed + curtain, sink
box("BoardF", (1.75, 0.06, 1.15), (-6.2, 3.27, 2.15), M_PL); plane("Board", (1.62, 1.02), (-6.2, 3.235, 2.15), img_mat("BoardM", f"{W}/tex/board_{EP}.png", 0.35))
box("WinF", (1.9, 0.08, 1.5), (-3.8, 3.27, 2.25), mat("WinFr", srgb("#f0f2f2"), 0.5)); NIGHT = CFG.get("night")
plane("Win", (1.72, 1.32), (-3.8, 3.225, 2.25), img_mat("WinM", f"{W}/tex/window_ny.png" if NIGHT else f"{W}/tex/window.png", 1.2))
box("WinX", (0.06, 0.06, 1.32), (-3.8, 3.2, 2.25), mat("WinFr2", srgb("#f0f2f2"), 0.5), bevel=0)
plane("Poster", (0.62, 0.86), (3.4, 3.285, 2.25), img_mat("PosterM", f"{W}/tex/poster.png", 0.3))
box("CrashCart", (0.75, 0.5, 1.0), (4.9, 3.0, 0.5), mat("Crash", srgb("#d63a3a"), 0.5)); box("Defib", (0.5, 0.35, 0.25), (4.9, 3.0, 1.13), M_DK)
for k_ in range(3): box(f"Drawer{k_}", (0.66, 0.02, 0.05), (4.9, 2.74, 0.25 + k_ * 0.28), M_PL, bevel=0)
box("Sink", (0.7, 0.45, 0.2), (8.0, 3.05, 1.0), M_PL); box("Tap", (0.05, 0.2, 0.25), (8.0, 3.15, 1.2), mat("Chrome", (0.8, 0.82, 0.85), 0.15))
plane("Soap", (0.16, 0.3), (8.45, 3.28, 1.45), mat("SoapM", srgb("#7fd0ff"), 0.3), )
M_BED = mat("BedFrame", srgb("#8aa0b8"), 0.4); M_MAT = mat("Mattress", (0.96, 0.96, 0.98), 0.8)
def mkbed(name, loc, blanket, foot=True, blen=1.15):
    b = empty(name, loc); b.rotation_mode = "XYZ"
    box(name + "Frame", (1.0, 2.1, 0.14), (0, 0, 0.55), M_BED, b); box(name + "Mat", (0.95, 2.0, 0.18), (0, 0, 0.7), M_MAT, b)
    box(name + "Head", (1.0, 0.1, 0.8), (0, 1.05, 0.9), M_BED, b)
    if foot: box(name + "Foot", (1.0, 0.08, 0.5), (0, -1.05, 0.8), M_BED, b)
    for sx in (-0.42, 0.42):
        box(name + "Rail", (0.04, 0.9, 0.2), (sx * 1.18, 0.35, 0.95), M_PL, b, 0.01)
        for sy in (-0.95, 0.95):
            box(name + "Leg", (0.06, 0.06, 0.48), (sx, sy, 0.27), M_BED, b, 0.005)
            cyl(name + "Wheel", 0.07, 0.05, (sx, sy, 0.07), M_K, b, (0, math.radians(90), 0), 12)
    box(name + "Pillow", (0.7, 0.3, 0.3), (0, 0.8, 0.98), M_MAT, b, 0.08)
    box(name + "Blanket", (0.97, blen, 0.18), (0, 0.175 - blen / 2, 0.88), mat(name + "Blk", srgb(blanket), 0.85), b, 0.05)
    return b
ANK = "feet" in CFG["props"]
BED = mkbed("Bed", (0, 1.75, 0), "#e7a3b8", foot=not ANK, blen=0.75 if ANK else 1.15)
mkbed("Bed2", (6.6, 1.75, 0), "#9fd6c0")
box("Rail2", (0.05, 3.0, 0.05), (5.6, 1.75, 2.62), M_PL, bevel=0)
for k_ in range(6): box("Curtain", (0.06, 0.48, 2.2), (5.6 + (0.05 if k_ % 2 else -0.05), 0.55 + k_ * 0.46, 1.5), mat("CurtM", srgb("#8fc1e3"), 0.9), bevel=0.02)
# bedside monitor + IV pole + pump
box("MonArm", (0.08, 0.25, 0.08), (0.95, 3.22, 2.05), M_DK, bevel=0); box("MonBody", (0.92, 0.12, 0.66), (0.95, 3.08, 2.05), M_DK)
mon = plane("MonScr", (0.82, 0.56), (0.95, 3.015, 2.05), img_mat("MonM", f"{W}/tex/mon_{EP}.png", 2.4))
box("Gas", (1.6, 0.1, 0.22), (0, 3.26, 1.45), M_PL)
box("IVP", (0.04, 0.04, 2.0), (-0.85, 2.6, 1.0), M_PL, bevel=0); box("Pump", (0.22, 0.16, 0.3), (-0.85, 2.52, 1.25), M_PL)
box("PumpS", (0.14, 0.02, 0.08), (-0.85, 2.43, 1.32), mat("PumpScr", srgb("#7fffb0"), 0.2, em=srgb("#7fffb0"), ems=3), bevel=0)
box("IVBag", (0.18, 0.05, 0.26), (-0.85, 2.58, 1.9), mat("IVB", (0.85, 0.95, 1.0), 0.1, alpha=0.6), bevel=0.02)
box("Chair", (0.5, 0.5, 0.45), (-2.4, 2.6, 0.225), mat("ChairM", srgb("#3f6fb0"), 0.6)); box("ChairB", (0.5, 0.08, 0.5), (-2.4, 2.83, 0.7), bpy.data.materials["ChairM"])

# ---------- alternative set: family living room ----------
HOME = CFG.get("set") == "home"
if HOME:
    for o_ in list(sc.objects): bpy.data.objects.remove(o_)
    for i in range(34): box("Plank", (0.78, 22, 0.06), (-13.2 + i * 0.8, -6, -0.03), mat(f"Wood{i}", srgb(["#b9854f", "#a8743f", "#c49360"][i % 3]), 0.45), bevel=0.004)
    box("Wall", (28, 0.3, 5), (0, 3.45, 2.5), mat("HWall", srgb("#e8c79c"), 0.9), bevel=0)
    box("Dado", (28, 0.32, 0.9), (0, 3.42, 0.45), mat("HDado", srgb("#9a5a3c"), 0.7), bevel=0)
    box("Ceiling", (28, 16, 0.2), (0, -3, 4.6), mat("HCeil", srgb("#f1e6d4"), 0.9), bevel=0)
    sofa = mat("Sofa", srgb("#2f7a78"), 0.85); cush = [mat(f"Cush{i}", srgb(c_), 0.9) for i, c_ in enumerate(("#f2b53a", "#d8506a", "#f4efe2"))]
    for sx in (-6.0, 0.0, 6.0):
        box("SofaBase", (2.6, 0.8, 0.5), (sx, 2.75, 0.35), sofa, bevel=0.06); box("SofaBack", (2.6, 0.3, 0.8), (sx, 3.12, 0.95), sofa, bevel=0.1)
        for e_ in (-1.35, 1.35): box("SofaArm", (0.25, 0.85, 0.75), (sx + e_, 2.75, 0.55), sofa, bevel=0.08)
        for i, cx in enumerate((-0.7, 0.55)): box("Pillow", (0.55, 0.2, 0.45), (sx + cx, 2.92, 0.85), cush[(i + int(sx)) % 3], bevel=0.1)
    for i, px in enumerate((-8.4, -5.4, -1.4, 1.5, 5.0, 8.4)):
        plane("Photo", (0.62, 0.74), (px, 3.28, 2.2 + 0.18 * (i % 2)), img_mat(f"Ph{i}", f"{W}/tex/photo{i % 3}.png", 0.25))
    for wx in (-3.6, 3.6):
        plane("HWin", (1.5, 1.3), (wx, 3.27, 2.1), img_mat(f"HW{wx}", f"{W}/tex/window.png", 1.1))
        for e_ in (-0.92, 0.92): box("Curtain", (0.34, 0.1, 1.75), (wx + e_, 3.2, 2.0), mat("HCurt", srgb("#c8453c"), 0.9), bevel=0.05)
    for lx in (-2.6, 2.6, -7.6, 7.6):
        cyl("LampPole", 0.025, 1.5, (lx, 3.05, 0.75), mat("Brass", srgb("#c9a14a"), 0.3))
        cyl("Shade", 0.22, 0.3, (lx, 3.05, 1.62), mat("Shade", srgb("#ffe3a8"), 0.6, em=srgb("#ffd180"), ems=2.2))
    for px in (-4.6, 4.6):
        cyl("Pot", 0.2, 0.36, (px, 2.95, 0.18), mat("Pot", srgb("#b5603a"), 0.7))
        for k_ in range(9): box("Leaf", (0.22, 0.12, 0.34), (px + 0.16 * math.sin(k_ * 2.1), 2.95 + 0.1 * math.cos(k_ * 1.7), 0.55 + 0.07 * k_), mat("Leaf", srgb("#3f8f4a"), 0.8), bevel=0.05, rot=(0.3 * math.sin(k_), 0.4 * math.cos(k_), k_))
    gm = [mat(f"Gen{i}", srgb(c_), 0.6, em=srgb(c_), ems=0.6) for i, c_ in enumerate(("#ff9d1a", "#ffd21a", "#3f8f4a"))]
    x_ = -10.0; i = 0
    while x_ < 10.0:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(x_, 3.22, 3.05 - 0.22 * abs(math.sin(x_ * 1.3))), segments=10, ring_count=6)
        bpy.context.active_object.data.materials.append(gm[0 if i % 5 else 1]); x_ += 0.15; i += 1

# ---------- characters ----------
def face_mat(name):
    m = bpy.data.materials.new("Face_" + name); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.8
    tex = []
    for s in "coxs":
        n = nt.nodes.new("ShaderNodeTexImage"); fp = f"{W}/tex/{name}_{s}.png"
        if not os.path.exists(fp): fp = f"{W}/tex/{name}_x.png"
        n.image = bpy.data.images.load(fp); n.interpolation = "Closest"; tex.append(n)
    prev = tex[0].outputs["Color"]
    for i, nm in enumerate(("TALK", "EXPR", "SMUG")):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.name = nm; mx.inputs[0].default_value = 0
        nt.links.new(prev, mx.inputs[6]); nt.links.new(tex[i + 1].outputs["Color"], mx.inputs[7]); prev = mx.outputs[2]
    nt.links.new(prev, p.inputs["Base Color"]); nt.links.new(prev, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.22
    return m
CH = {}
def character(name, skin, top, pants, hair, hscale=1.0, wscale=1.0, coat=None, cap=None, parent=None, loc=(0, 0, 0), seated=False, label=None, lcol="#ffd24a", tie=None, glasses=False, face=None, pallu=None, bald=False):
    root = empty(name, loc, parent); root.rotation_mode = "XYZ"
    ms = mat(name + "_skin", srgb(skin), 0.7); mt = mat(name + "_top", srgb(top), 0.8); mp = mat(name + "_pants", srgb(pants), 0.8); mh = mat(name + "_hair", srgb(hair), 0.9)
    s = hscale; w = wscale; hip = 0.0 if seated else 0.92 * s
    box(name + "_body", (0.56 * w, 0.32 * w, 0.66 * s), (0, 0, hip + 0.33 * s), mt, root)
    if coat:
        mc = mat(name + "_coat", srgb(coat), 0.8)
        for sx in (-1, 1): box(name + "_coatP", (0.2 * w, 0.36 * w, 0.78 * s), (sx * 0.2 * w, 0.005, hip + 0.28 * s), mc, root)
        box(name + "_coatB", (0.6 * w, 0.3 * w, 0.78 * s), (0, 0.04, hip + 0.28 * s), mc, root)
        if tie: box(name + "_tie", (0.09, 0.02, 0.42 * s), (0, -0.17 * w, hip + 0.4 * s), mat(name + "_tiem", srgb(tie), 0.5), root, 0.005)
    if not seated:
        for sx in (-0.14, 0.14): box(name + "_leg", (0.22 * w, 0.26 * w, 0.92 * s), (sx * w, 0, 0.46 * s), mp, root)
    if label:
        text(name + "_lab", label, (0, -0.17 * w - (0.03 if coat else 0.012), hip + 0.32 * s), 0.115 if len(label) <= 4 else 0.092, mat(name + "_labm", srgb(lcol), 0.5, em=srgb(lcol), ems=0.4), parent=root)
    neck = hip + 0.66 * s
    hpiv = empty(name + "_headpiv", (0, 0, neck), root); hpiv.rotation_mode = "XYZ"
    box(name + "_head", (0.5, 0.46, 0.5), (0, 0, 0.27), ms, hpiv, 0.03)
    fc = plane(name + "_face", (0.46, 0.46), (0, -0.232, 0.27), face_mat(face or name), parent=hpiv)
    if bald:
        for sx in (-0.26, 0.26): box(name + "_side", (0.04, 0.4, 0.14), (sx, 0.04, 0.34), mh, hpiv, 0.01)
        box(name + "_hairb", (0.53, 0.08, 0.16), (0, 0.22, 0.32), mh, hpiv, 0.02)
    else:
        box(name + "_hair", (0.53, 0.49, 0.14), (0, 0.01, 0.55), mh, hpiv, 0.02); box(name + "_hairb", (0.53, 0.12, 0.35), (0, 0.2, 0.4), mh, hpiv, 0.02)
    if pallu:
        pm = mat(name + "_pallu", srgb(pallu), 0.8)
        box(name + "_pallu", (0.2, 0.03, 0.86 * s), (0.02, -0.175 * w, hip + 0.34 * s), pm, root, 0.01, rot=(0, math.radians(34), 0))
    if cap: box(name + "_cap", (0.55, 0.51, 0.13), (0, 0.0, 0.58), mat(name + "_capm", srgb(cap), 0.8), hpiv, 0.03)
    arms = {}
    for side, sx in (("L", 0.36), ("R", -0.36)):
        ap = empty(f"{name}_arm{side}", (sx * w, 0, neck - 0.05), root); ap.rotation_mode = "XYZ"
        box(f"{name}_armm{side}", (0.17, 0.2, 0.6 * s), (0, 0, -0.3 * s), bpy.data.materials[name + "_coat"] if coat else mt, ap)
        box(f"{name}_hand{side}", (0.15, 0.17, 0.14), (0, 0, -0.62 * s), ms, ap)
        arms[side] = ap
    CH[name] = dict(root=root, head=hpiv, arms=arms, face=fc.data.materials[0], neck=neck, s=s)
    return CH[name]
STETH = mat("Steth", (0.03, 0.03, 0.04), 0.4)
def steth(n):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.022, location=(0, -0.19, CH[n]["neck"] - 0.12))
    st = bpy.context.active_object; st.data.materials.append(STETH); st.parent = CH[n]["root"]; st.rotation_euler = (math.radians(70), 0, 0)
def specs(n, col="#1a1a1a"):
    m = mat(n + "_gl", srgb(col), 0.3)
    for sx in (-0.12, 0.12): box(n + "_lens", (0.17, 0.02, 0.12), (sx, -0.245, 0.33), m, CH[n]["head"], 0.004)
ROLES = {
 "NURSE": dict(skin="#a8714f", top="#22407a", pants="#22407a", hair="#1a120c", hscale=0.97, cap="#f4f6f8"),
 "MED": dict(skin="#c48c64", top="#6ea8ff", pants="#3a4f7a", hair="#2a1c14", coat="#f4f6f8", tie="#2a4a8a"),
 "CARD": dict(skin="#dea882", top="#f2f2f2", pants="#2c3440", hair="#5a3a22", coat="#f7f7f7", tie="#c8102e"),
 "NEPH": dict(skin="#b07856", top="#5b2f8f", pants="#5b2f8f", hair="#2a1a12", label="NEPH", lcol="#d9c8ff"),
 "PSY": dict(skin="#ac7a58", top="#c98a4e", pants="#6a4c34", hair="#1a120c"),
 "ORTHO": dict(skin="#966446", top="#1d2f6b", pants="#1d2f6b", hair="#1a120c", cap="#2d6be0", wscale=1.18, label="ORTHO"),
 "ER": dict(skin="#c68c62", top="#1f6b46", pants="#1f6b46", hair="#2a1c14", label="ER"),
 "ENDO": dict(skin="#e8ba96", top="#c2457a", pants="#c2457a", hair="#3a2416", hscale=0.95, label="ENDO", lcol="#ffe0ec"),
 "NEURO2": dict(skin="#e2b692", top="#7a2236", pants="#7a2236", hair="#b8b8c0", label="NEURO", lcol="#ffd9df"),
 "SURG": dict(skin="#d6a478", top="#3d8f8a", pants="#3d8f8a", hair="#2a1c14", cap="#8a2b3a", label="SURG", lcol="#e8fff8"),
 "ID": dict(skin="#a06a4c", top="#d9822b", pants="#d9822b", hair="#140e0a", hscale=0.95, label="ID", lcol="#fff2c8"),
 "INTERN": dict(skin="#cd966e", top="#7fc4ff", pants="#3a4f7a", hair="#1a120c", hscale=0.96, coat="#f4f6f8", label="INTERN", lcol="#ffd24a"),
 "DERM": dict(skin="#f0c8aa", top="#b58ad8", pants="#b58ad8", hair="#3a2416", hscale=0.97, label="DERM", lcol="#fff0ff"),
 "SIR": dict(skin="#bc8864", top="#dfe6f2", pants="#232a3a", hair="#b9bcc4", coat="#f7f7f7", tie="#7a1f2b", hscale=1.04),
 "NODDER": dict(skin="#ce9872", top="#e86f8a", pants="#4a3a5a", hair="#1a120c", coat="#f4f6f8", hscale=0.95),
 "CALLER": dict(skin="#aa7452", top="#2f9f8f", pants="#2c3440", hair="#2a1a12", coat="#f4f6f8", hscale=0.97),
 "WRONG": dict(skin="#d8a87e", top="#e8a23a", pants="#3a4f7a", hair="#4a2e1a", coat="#f4f6f8"),
 "TOPPER": dict(skin="#c28e68", top="#5a5ad8", pants="#3a3a5a", hair="#140e0a", coat="#f4f6f8", hscale=0.96),
 "STU": dict(skin="#cd966e", top="#e8683c", pants="#2c3440", hair="#1a120c", hscale=0.96, face="INTERN"),
 "MUM": dict(skin="#c08660", top="#b0285a", pants="#b0285a", hair="#1a120c", hscale=0.95, pallu="#f2b53a"),
 "DAD": dict(skin="#b07a56", top="#5a7a9a", pants="#3a3a44", hair="#3a3a3a", wscale=1.08),
 "AUNTY": dict(skin="#ce9a70", top="#1f8a70", pants="#1f8a70", hair="#1a120c", hscale=0.95, pallu="#ffd24a"),
 "UNCLE": dict(skin="#a87050", top="#e8e0c8", pants="#6a5a44", hair="#c8c8cc", bald=True, wscale=1.12),
 "GRAN": dict(skin="#b88464", top="#efe9dc", pants="#efe9dc", hair="#e6e6ea", hscale=0.9, pallu="#c9b6e4"),
 "COUSIN": dict(skin="#c89268", top="#20242c", pants="#3a4f7a", hair="#2a1c14", cap="#d63a3a"),
 "LOVE": dict(skin="#d6a47e", top="#e86f8a", pants="#4a3a5a", hair="#2a1a12", hscale=0.95),
 "OLD": dict(skin="#c48e68", top="#5a7a9a", pants="#2f3a50", hair="#1a120c", hscale=0.96, coat="#d6d2c4", label="INTERN", lcol="#c9a86a"),
 "RADIO": dict(skin="#c6926c", top="#303848", pants="#303848", hair="#140e0a", label="RADIO", lcol="#bfe4ff"),
 "COMMED": dict(skin="#bc825c", top="#2f8f5a", pants="#2f8f5a", hair="#2a1a12", hscale=0.96, label="PSM", lcol="#e8ffe0"),
 "ATTA": dict(skin="#aa724e", top="#d8842a", pants="#4a3a2a", hair="#1a120c"),
 "ATTB": dict(skin="#cc966e", top="#3a6ab0", pants="#3a6ab0", hair="#1a120c", hscale=0.95, pallu="#e86f8a"),
 "ATTC": dict(skin="#9c6646", top="#f0f0ee", pants="#f0f0ee", hair="#2a1c14", wscale=1.1),
 "ATTD": dict(skin="#ba805a", top="#6a8a3a", pants="#3a3a44", hair="#1a120c", cap="#2d5be0"),
 "ATTE": dict(skin="#c48c66", top="#8a4a9a", pants="#8a4a9a", hair="#5a5a60", hscale=0.92, pallu="#f0d090"),
 "ENT": dict(skin="#b67a54", top="#3f6f8f", pants="#2c3440", hair="#1a120c", coat="#f7f7f7", label="ENT", lcol="#2f5f9f"),
 "PAEDS": dict(skin="#d29e76", top="#ff8a3d", pants="#3a6ab0", hair="#3a2416", hscale=0.95, label="PAEDS", lcol="#fff6c8"),
 "EYE": dict(skin="#c08a64", top="#1f6f78", pants="#1f6f78", hair="#1a120c", hscale=0.97, label="EYE", lcol="#d8fbff"),
 "PULMO": dict(skin="#ae7450", top="#2a7fb8", pants="#2a7fb8", hair="#6a6a70", label="CHEST", lcol="#e0f2ff"),
 "GASTRO": dict(skin="#cc966c", top="#6b7a2a", pants="#6b7a2a", hair="#3a2a1a", label="GI", lcol="#f4ffc8"),
}
SPOT_Y = 0.25
for n, x in CFG["cast"].items():
    r = ROLES[n]
    if x == "N": character(n, **r, loc=(1.8, 2.7, 0))
    else: character(n, **r, loc=(x, SPOT_Y, 0))
if not HOME:
    character("PAT", "#aa7656", "#a9cbe8", "#a9cbe8", "#3a3a3a", parent=BED, loc=(0, 0.45, 0.76), seated=True)
    CH["PAT"]["root"].rotation_euler = Euler((math.radians(-34), 0, 0))
for n in CFG["cast"]:
    if n in ("MED", "CARD", "NEURO2", "ER") and not (NIGHT and n == "ER"): steth(n)
    if n in ("SIR", "NODDER", "WRONG"): steth(n)
    if n in ("NODDER", "TOPPER"): box(n + "_tail", (0.16, 0.16, 0.42), (0, 0.32, 0.25), bpy.data.materials[n + "_hair"], CH[n]["head"], 0.05)
    if n in ("MUM", "AUNTY", "GRAN", "ATTB", "ATTE"): box(n + "_bun", (0.26, 0.22, 0.24), (0, 0.3, 0.45), bpy.data.materials[n + "_hair"], CH[n]["head"], 0.07)
    if n in ("LOVE", "COMMED"): box(n + "_tail", (0.2, 0.18, 0.55), (0, 0.32, 0.18), bpy.data.materials[n + "_hair"], CH[n]["head"], 0.05)
    if n == "OLD":
        for k_, (hx, ry) in enumerate(((-0.16, -0.5), (0.02, 0.2), (0.18, 0.6))): box("OLD_tuft", (0.09, 0.09, 0.17), (hx, -0.02, 0.66), bpy.data.materials["OLD_hair"], CH[n]["head"], 0.02, rot=(0, ry, 0))
    if n == "ENT":
        box("ENT_band", (0.55, 0.03, 0.05), (0, -0.262, 0.47), mat("BandM", srgb("#222222"), 0.6), CH[n]["head"], 0.005)
        cyl("ENT_mirror", 0.085, 0.03, (0.1, -0.29, 0.48), mat("MirrorM", (0.85, 0.88, 0.9), 0.08, em=(0.6, 0.65, 0.7), ems=0.5), CH[n]["head"], rot=(math.radians(90), 0, 0))
    if n in ("PAEDS", "EYE"): box(n + "_tail", (0.2, 0.18, 0.5), (0, 0.32, 0.2), bpy.data.materials[n + "_hair"], CH[n]["head"], 0.05)
    if n == "CALLER": box("CALLER_bun", (0.24, 0.2, 0.22), (0, 0.3, 0.45), bpy.data.materials["CALLER_hair"], CH[n]["head"], 0.06)
    if n == "NURSE": box("NURSE_bun", (0.24, 0.2, 0.22), (0, 0.3, 0.45), bpy.data.materials["NURSE_hair"], CH["NURSE"]["head"], 0.06)
    if n in ("ENDO", "ID"): box(n + "_tail", (0.16, 0.16, 0.42), (0, 0.32, 0.25), bpy.data.materials[n + "_hair"], CH[n]["head"], 0.05)
    if n == "SURG": box("SURG_mask", (0.44, 0.04, 0.12), (0, -0.2, -0.02), mat("Mask", srgb("#9fd3e8"), 0.8), CH[n]["head"], 0.01)
    if False: box("PSY_book", (0.22, 0.06, 0.3), (0, -0.12, -0.7), mat("Book", srgb("#c0392b"), 0.6), CH[n]["arms"]["L"], 0.01)
# props
if "water" in CFG["props"]:
    wb = cyl("Water", 0.13, 0.55, (0.36, 0.1, 1.22), mat("WaterM", srgb("#6cc4ff"), 0.05, alpha=0.75, em=srgb("#6cc4ff"), ems=0.4), BED)
    cyl("WCap", 0.07, 0.08, (0.36, 0.1, 1.53), mat("WCapM", srgb("#2050c0"), 0.4), BED)
    text("WLab", "5 L", (0.36, -0.035, 1.22), 0.07, mat("WLabM", (0.95, 0.95, 0.95), 0.4), parent=BED)
    for i in range(3): cyl(f"Bot{i}", 0.08, 0.36, (-0.25 + i * 0.2, 2.75, 0.18), bpy.data.materials["WaterM"])
if "coffee" in CFG["props"]:
    box("Table", (0.9, 0.45, 0.05), (0.15, 1.95, 1.22), mat("TableM", srgb("#c9b08a"), 0.5)); box("TableLeg", (0.06, 0.06, 1.3), (0.62, 1.95, 0.61), M_PL, bevel=0)
    for i in range(4): cyl(f"Cup{i}", 0.065, 0.15, (-0.15 + i * 0.2, 1.9 + 0.06 * (i % 2), 1.32), mat(f"CupM{i}", srgb(["#ffffff", "#e85a5a", "#ffd24a", "#7fd0ff"][i]), 0.4))
if "cuff" in CFG["props"]:
    box("Cuff", (0.21, 0.24, 0.2), (0, 0, -0.18), mat("CuffM", srgb("#2b5fd9"), 0.6), CH["PAT"]["arms"]["L"], 0.02)
if "bag" in CFG["props"]:
    bag = box("UBag", (0.05, 0.36, 0.44), (0.57, 1.2, 0.62), mat("UBagM", srgb("#f2c21a"), 0.1, alpha=0.9, em=srgb("#f0b010"), ems=0.5), BED, 0.03)
    box("UTube", (0.025, 0.025, 0.4), (0.53, 1.25, 0.86), mat("TubeM", srgb("#f6f0c8"), 0.3), BED, 0.005)
    text("UBagL", "URINE", (0.6, 1.2, 0.76), 0.06, mat("UBagT", (0.1, 0.1, 0.1), 0.5), rot=(math.radians(90), 0, math.radians(90)), parent=BED)
if ANK:
    sk = bpy.data.materials["PAT_skin"]; sw = mat("Swell", srgb("#c88068"), 0.6)
    for sx in (-0.17, 0.17):
        box("Shin", (0.17, 0.55, 0.16), (sx, -0.5, 0.88), sk, BED, 0.03)
        box("Ankle", (0.28, 0.24, 0.24), (sx, -0.82, 0.9), sw, BED, 0.06)
        box("Foot", (0.26, 0.18, 0.3), (sx, -0.98, 0.96), sw, BED, 0.06)
if "chart" in CFG["props"]:
    clip = box("Clip", (0.46, 0.03, 0.6), (0, -0.48, 1.3 * 0.97), mat("ClipM", srgb("#8a5a2a"), 0.6), CH["NURSE"]["root"], 0.01)
    plane("ChartP", (0.42, 0.56), (0, -0.497, 1.3 * 0.97), img_mat("ChartM", f"{W}/tex/chart.png", 0.5), parent=CH["NURSE"]["root"])

# ---------- lights / world ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#cfdde6"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
def area(name, loc, energy, col, size, rot):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot
for x in (-8, -4, 0, 4, 8): area(f"Ceil{x}", (x, 0.8, 4.4), 380, (1.0, 0.96, 0.9), 2.6, (0, 0, 0))
area("Fill", (0, -9, 3.0), 900, (0.9, 0.95, 1.0), 16, (math.radians(75), 0, 0))
area("Rim", (0, 3.0, 3.9), 260, (0.75, 0.95, 1.0), 12, (math.radians(-60), 0, 0))

# ---------- New Year's Eve dressing ----------
if NIGHT:
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#5a6aa0"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.26
    for o_ in sc.collection.objects:
        if o_.type == "LIGHT":
            o_.data.energy *= 0.4
            if o_.name.startswith("Ceil"): o_.data.color = (1.0, 0.86, 0.68)
            if o_.name.startswith("Rim"): o_.data.color = (0.45, 0.55, 1.0); o_.data.energy *= 2.0
    cols = ["#ff5a8a", "#ffd24a", "#4fd8eb", "#7dff8a", "#b58aff"]
    bm = [mat(f"Fairy{i}", srgb(c_), 0.4, em=srgb(c_), ems=9) for i, c_ in enumerate(cols)]
    wire = mat("Wire", (0.02, 0.02, 0.02), 0.6); i = 0
    for zz, amp in ((2.78, 0.16), (3.55, 0.2)):
        x_ = -11.0
        while x_ < 11.0:
            z_ = zz - amp * abs(math.sin(x_ * 1.6))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(x_, 3.22, z_), segments=10, ring_count=6)
            bpy.context.active_object.data.materials.append(bm[i % 5]); x_ += 0.22; i += 1
    for bx in (-8.2, -1.8, 0.9, 5.6):
        plane("Banner", (1.5, 0.25), (bx, 3.2, 3.02), img_mat(f"Ban{bx}", f"{W}/tex/banner.png", 0.8))
for n in CFG.get("hats", []):
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, depth=0.34, vertices=20, location=(0.12, -0.02, 0.78))
    hat = bpy.context.active_object; hat.data.materials.append(mat(n + "_hat", srgb("#ff3d7f"), 0.4, em=srgb("#ff3d7f"), ems=0.3)); hat.parent = CH[n]["head"]; hat.rotation_euler = (0, math.radians(14), 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0.17, -0.02, 0.96))
    pom = bpy.context.active_object; pom.data.materials.append(mat(n + "_pom", srgb("#ffd24a"), 0.4, em=srgb("#ffd24a"), ems=1.0)); pom.parent = CH[n]["head"]
if "phone" in CFG["props"]:
    ir = CH["INTERN"]["root"]; pz = 0.92 * 0.96 + 0.3
    box("Phone", (0.24, 0.035, 0.42), (0, -0.5, pz), M_K, ir, 0.015)
    plane("PhoneScr", (0.215, 0.385), (0, -0.52, pz), img_mat("PhoneM", f"{W}/tex/phone.png", 1.1), parent=ir)
if "spf" in CFG["props"]:
    cyl("SPF", 0.07, 0.3, (0, -0.06, -0.72), mat("SpfM", srgb("#ffe27a"), 0.3), CH["DERM"]["arms"]["R"])
    text("SpfL", "SPF", (0, -0.133, -0.72), 0.05, mat("SpfT", (0.05, 0.05, 0.05), 0.5), parent=CH["DERM"]["arms"]["R"])

if "call" in CFG["props"]:
    cr = CH["CALLER"]["root"]; hz = CH["CALLER"]["neck"] + 0.2
    box("CPhone", (0.2, 0.035, 0.36), (-0.34, -0.27, hz), M_K, cr, 0.015)
    plane("CPhoneS", (0.175, 0.325), (-0.34, -0.291, hz), img_mat("CPhoneM", f"{W}/tex/phone_nocall.png", 1.1), parent=cr)
if "SIR" in CH: box("SIR_finger", (0.05, 0.05, 0.16), (0, 0, -0.75), bpy.data.materials["SIR_skin"], CH["SIR"]["arms"]["R"], 0.01)
BASEZ = {n: CH[n]["root"].location.z for n in CH}

if CFG.get("dim"):
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#4a5a90"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    for o_ in sc.collection.objects:
        if o_.type == "LIGHT":
            o_.data.energy *= 0.42
            if o_.name.startswith("Rim"): o_.data.color = (0.45, 0.55, 1.0); o_.data.energy *= 2.2
if HOME:
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#f0d8c0"), 1)
    for o_ in sc.collection.objects:
        if o_.type == "LIGHT" and o_.name.startswith("Ceil"): o_.data.color = (1.0, 0.88, 0.72); o_.data.energy *= 0.8

# ---------- poses ----------
POSE = {"idle": ((0, -6, 0), (0, 6, 0)), "point": ((0, -6, 0), (-72, -22, 0)), "raise": ((0, -6, 0), (-168, -8, 0)),
        "cross": ((-72, 0, -62), (-72, 0, 62)), "shrug": ((-40, -48, 0), (-40, 48, 0)), "flex": ((0, -150, 0), (0, 150, 0)),
        "chin": ((-72, 0, -62), (-147, 75, 0)), "hold": ((0, -6, 0), (-50, -35, 0)), "chart": ((-62, -10, 0), (-62, 10, 0)), "phone": ((-58, 0, -30), (-58, 0, 30)), "atyou": ((0, -6, 0), (-88, 0, 27)), "duck": ((-55, 0, -22), (-55, 0, 22)), "call": ((0, -6, 0), (-142, 0, 0))}
def pose(n, p):
    for side, rv in zip(("L", "R"), POSE[p]): CH[n]["arms"][side].rotation_euler = Euler(tuple(math.radians(v) for v in rv))
    if n != "PAT": CH[n]["root"].location.z = BASEZ[n] - (0.72 if p == "duck" else 0.0)
    CH[n]["arms"]["R"].scale.z = 0.52 if p == "call" else 1.0
def faceset(n, v):
    nd = CH[n]["face"].node_tree.nodes
    CH[n]["head"].rotation_euler.x = math.radians(17) if v == "n" else 0.0
    nd["TALK"].inputs[0].default_value = 1.0 if v == "o" else 0.0
    nd["EXPR"].inputs[0].default_value = 1.0 if v == "x" else 0.0
    nd["SMUG"].inputs[0].default_value = 1.0 if v == "s" else 0.0
NEUTRAL = {"NURSE": "idle", "PAT": "idle", "PSY": "idle"}
def reset():
    for n in CH: pose(n, "idle"); faceset(n, "c")
    if "chart" in CFG["props"]: pose("NURSE", "chart")
    if "phone" in CFG["props"]: pose("INTERN", "phone")
    elif "NURSE" in CH: pose("NURSE", "point")

# ---------- cameras ----------
cd = bpy.data.cameras.new("Cam"); cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36; cd.clip_start = 0.05
CAM = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(CAM); sc.camera = CAM
AIM = empty("Aim"); c = CAM.constraints.new("TRACK_TO"); c.target = AIM; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
def headpos(n):
    bpy.context.view_layer.update(); return CH[n]["head"].matrix_world @ Vector((0, 0, 0.27))
def setcam(loc, aim, lens):
    CAM.location = Vector(loc); AIM.location = Vector(aim); cd.lens = lens
def cam_for(shot):
    if shot == "mon": setcam((1.12, 2.1, 2.02), (1.02, 3.0, 2.02), 30); return
    if shot == "feet": setcam((0.5, 0.12, 1.42), (0.0, 0.98, 0.9), 30); return
    if shot == "chart":
        h = headpos("NURSE"); setcam((h.x + 0.02, h.y - 1.05, 1.32), (h.x, h.y, 1.27), 40); return
    if shot == "bag": setcam((1.25, 2.2, 0.88), (0.56, 2.95, 0.66), 34); return
    h = headpos(shot)
    if shot in BASEZ and CH[shot]["root"].location.z < BASEZ[shot] - 0.5: h.z += 0.5
    if shot == "PAT": setcam((h.x + 0.22, h.y - 1.25, h.z + 0.32), (h.x, h.y, h.z - 0.3), 34); return
    cd.shift_x = CFG.get("shiftx", 0.0)
    setcam((h.x + 0.16, h.y - 1.25, h.z + 0.04), (h.x, h.y, h.z - 0.26), CFG.get("lens", 38))

# ---------- which stills ----------
need = set()
for e in CFG["seq"]:
    if "k" in e:
        s = e["shot"]; p = e.get("pose", "idle"); v = e.get("v", "c")
        if s in CH: need |= {(s, p, v), (s, p, "o")}
        else: need.add((s, "-", "c"))
        if e.get("v2"): need.add((s, p, e["v2"]))
        if e.get("open"): need.add((s, p, e["open"]))
        if e.get("nod"): need.add((s, p, "n"))
        if e.get("insert"): need.add((e["insert"][0], "-", "c"))
    if "react" in e: need.add((e["react"], e.get("pose", "idle"), e["v"]))
    if "cta" in e: need.add((e["shot"], e.get("pose", "idle"), e["v"]))
    if "grid" in e:
        for n in e["grid"]: need.add((n, "idle", "x"))
need = sorted(need)
json.dump(need, open(f"{ED}/stills.json", "w"))
r = sc.render; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_denoising = True
r.resolution_x = 720; r.resolution_y = 1280; r.resolution_percentage = PCT; r.use_persistent_data = True
os.makedirs(f"{ED}/stills", exist_ok=True)
import time
for (s, p, v) in need:
    fn = f"{ED}/stills/{s}_{p}_{v}.png"
    if ONLY and s not in ONLY.split(","): continue
    if os.path.exists(fn) and not os.environ.get("FORCE"): continue
    reset()
    if s in CH: pose(s, p); faceset(s, v)
    if s in ("mon", "feet"): faceset("NURSE", "o") if s == "mon" else None
    cam_for(s); bpy.context.view_layer.update(); r.filepath = fn; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("STILL", s, p, v, "%.1f" % (time.time() - t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{ED}/scene.blend")
print("BUILD_DONE", len(need), flush=True)
