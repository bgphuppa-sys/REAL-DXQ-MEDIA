import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene
sc.render.filepath = sys.argv[2] + "/"; sc.render.use_overwrite = False; sc.render.use_placeholder = True
bpy.ops.render.render(animation=True)
print("ANIM_DONE")
