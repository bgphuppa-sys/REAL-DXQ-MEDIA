# Builds the 3D tension pneumothorax scene in Blender from BodyParts3D meshes (CC BY-SA 2.1 JP)
import bpy, bmesh, math, json, os, sys
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/s/393412763646/scratchpad/ptx/src")
import tl
STL = "/tmp/claude-0/s/393412763646/scratchpad/models/bp3d/assets/BodyParts3D_data/stl"
OUTB = "/tmp/claude-0/s/393412763646/scratchpad/ptx/blend/scene.blend"
PROJ = "/tmp/claude-0/s/393412763646/scratchpad/ptx/blend/proj.json"
FPS = 24
def F(t): return int(round(t * FPS)) + 1

sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.fps = FPS
sc.frame_start = 1; sc.frame_end = F(tl.END) - 1
prefs = bpy.context.preferences.edit

def imp(fid, dec=None, name=None):
    bpy.ops.wm.stl_import(filepath=f"{STL}/{fid}.stl")
    o = bpy.context.selected_objects[0]
    o.data.transform(Matrix.Scale(0.1, 4))  # mm -> cm units (1 BU = 1 cm)
    o.name = name or fid
    if dec:
        m = o.modifiers.new("dec", "DECIMATE"); m.ratio = dec
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.modifier_apply(modifier="dec")
    for p in o.data.polygons: p.use_smooth = True
    return o

def join(objs, name):
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name; return objs[0]

def center_origin(o):
    bb = [Vector(c) for c in o.bound_box]; c = sum(bb, Vector()) / 8
    o.data.transform(Matrix.Translation(-c)); o.location = c; return c

# ---------------- materials ----------------
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); return m, nt
def out(nt): return nt.nodes.new("ShaderNodeOutputMaterial")

def holo(name, col, strength=2.0, edge_pow=1.0, base_alpha=0.04):
    m, nt = mat(name); o = out(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = edge_pow
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True; ad.inputs[1].default_value = base_alpha
    nt.links.new(pw.outputs[0], ad.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    em.name = "EM"
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m

def heart_mat():
    m, nt = mat("Heart"); o = out(nt)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.42, 0.025, 0.04, 1)
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Coat Weight"].default_value = 0.5
    p.inputs["Coat Roughness"].default_value = 0.15
    p.inputs["Emission Color"].default_value = (1.0, 0.12, 0.3, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], mul.inputs[0]); nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.18
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(p.outputs[0], o.inputs["Surface"]); return m

def solid(name, col, rough=0.4, em=None, ems=0.0, alpha=1.0, metal=0.0, trans=0.0):
    m, nt = mat(name); o = out(nt)
    p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.name = "P"
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Alpha"].default_value = alpha
    p.inputs["Transmission Weight"].default_value = trans
    if em: p.inputs["Emission Color"].default_value = (*em, 1); p.inputs["Emission Strength"].default_value = ems
    nt.links.new(p.outputs[0], o.inputs["Surface"]); return m

def fluid_mat():
    m, nt = mat("Fluid"); o = out(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.2; nz.name = "NZ"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = 0.25; mr.inputs["To Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.use_clamp = True
    nt.links.new(lw.outputs["Facing"], ad.inputs[0]); nt.links.new(mr.outputs[0], ad.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.55, 0.02, 0.09, 1); em.inputs["Strength"].default_value = 1.4; em.name = "EM"
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (1, 0.6, 0.7, 1); gl.inputs["Roughness"].default_value = 0.08
    a2 = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], a2.inputs[0]); nt.links.new(gl.outputs[0], a2.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"]); return m

