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
