# ---------- apply interpolation (Blender 5 ignores the user pref for python-inserted keys) ----------
from bpy_extras import anim_utils
_fc = {}
for idb, path, frame, interp in REC:
    k = (idb.name, type(idb).__name__)
    if k not in _fc:
        ad = idb.animation_data; cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot); _fc[k] = cb.fcurves
    for fc in _fc[k]:
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 0.01: kp.interpolation = interp
print("interp fixed", len(REC))
# ---------- lights / world ----------
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#1b2440"), 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
def area(name, loc, energy, col, size, rot):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = col; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot
for x in (-6, 0, 6, 20):
    area(f"Ceil{x}", (x, 0, 4.3), 420, (1.0, 0.95, 0.88), 3, (0, 0, 0))
area("Fill", (0, -9, 3.5), 650, (0.7, 0.82, 1.0), 10, (math.radians(70), 0, 0))
area("Rim", (0, 2.5, 3.8), 450, (1.0, 0.45, 0.75), 8, (math.radians(-60), 0, 0))

