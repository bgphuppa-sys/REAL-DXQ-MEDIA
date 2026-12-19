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
