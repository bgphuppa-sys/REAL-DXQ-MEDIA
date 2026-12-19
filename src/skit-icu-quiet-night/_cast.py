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
