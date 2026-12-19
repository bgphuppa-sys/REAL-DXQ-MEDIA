import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene; sc.cycles.samples = 4; sc.render.resolution_percentage = 40
for t in [float(x) for x in sys.argv[3].split(",")]:
    f = int(round(t * 15)) + 1; sc.frame_set(f); sc.render.filepath = f"{sys.argv[2]}/s_{t:05.2f}.png"; bpy.ops.render.render(write_still=True)
