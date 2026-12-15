import bpy, sys, os, time
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); out=sys.argv[2]; budget=float(sys.argv[3])
sc=bpy.context.scene; T0=time.time(); n=0
for f in range(sc.frame_start, sc.frame_end+1):
    fp=f"{out}/{f:04d}.png"
    if os.path.exists(fp): continue
    if time.time()-T0 > budget: break
    sc.frame_set(f); sc.render.filepath=fp; bpy.ops.render.render(write_still=True); n+=1
left=sum(1 for f in range(sc.frame_start, sc.frame_end+1) if not os.path.exists(f"{out}/{f:04d}.png"))
print("CHUNK", n, "LEFT", left, flush=True)
