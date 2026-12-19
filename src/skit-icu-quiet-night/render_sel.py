import bpy, sys, os, time
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); out = sys.argv[2]; sc = bpy.context.scene
import json; T = json.load(open(os.path.dirname(os.path.abspath(sys.argv[1])) + "/../src/holds.json")); skip = set(T)
for f in range(sc.frame_start, sc.frame_end + 1):
    fp = f"{out}/{f:04d}.png"
    if f in skip or os.path.exists(fp): continue
    sc.frame_set(f); sc.render.filepath = fp; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("DONE", f, "%.1f" % (time.time() - t0), flush=True)
print("ALL_DONE", flush=True)
