import bpy, sys, time
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sc=bpy.context.scene
out=sys.argv[2]
for t in [float(x) for x in sys.argv[3].split(',')]:
    f=int(round(t*24))+1
    sc.frame_set(f)
    sc.render.filepath=f"{out}/s_{t:05.2f}.png"
    t0=time.time(); bpy.ops.render.render(write_still=True)
    print("FRAME",f,"cam",sc.camera.name,"%.1fs"%(time.time()-t0),flush=True)
