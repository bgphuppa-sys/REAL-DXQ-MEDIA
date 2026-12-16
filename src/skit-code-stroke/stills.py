import bpy, sys, time
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene; out = sys.argv[2]
for t in [float(x) for x in sys.argv[3].split(",")]:
    sc.frame_set(int(round(t * sc.render.fps)) + 1); sc.render.filepath = f"{out}/s_{t:05.2f}.png"
    t0 = time.time(); bpy.ops.render.render(write_still=True); print("STILL", t, sc.camera.name, "%.1fs" % (time.time() - t0), flush=True)
