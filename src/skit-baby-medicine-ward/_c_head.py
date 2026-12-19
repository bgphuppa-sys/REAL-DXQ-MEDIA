# DrXQuest night-duty skit compositor: voxel Blender plates (540x960 @15) -> 1080x1920 @30 with speaker captions, stamps, HUD, comic FX
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PERI = "/tmp/claude-0/s/393412763646/scratchpad/peri"
SK = "/tmp/claude-0/s/393412763646/scratchpad/labour"
sys.path.insert(0, SK + "/src")
_src = open(PERI + "/src/render.py").read().split("# ---------- frame ----------")[0]
_argv = sys.argv; sys.argv = ["x", SK, "/dev/null"]
exec(compile(_src, "render_helpers", "exec"), globals())
sys.argv = _argv
import tl as T
OUT = sys.argv[1]
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 and sys.argv[2] else None
PROJ = json.load(open(SK + "/blend/proj.json"))["frames"]; NB = len(PROJ)
LINES = json.load(open(SK + "/src/lines.json")); ASR = json.load(open(SK + "/vo/words.json"))
def bframe(t):
    if T.Q0 <= t < T.Q1: t = T.HOLDQ
    if t >= T.HOLDE: t = T.HOLDE
    return min(NB, max(1, int(round(t * 15)) + 1))
ZOOM = [1.0]
def pj(t, k):
    p = PROJ[str(bframe(t))][k]; x, y = p[0] * FW, p[1] * FH; z = ZOOM[0]
    return (x - FW / 2) * z + FW / 2, (y - FH / 2) * z + FH / 2
TAGC = {"MED": (PINK, "MEDICINE"), "SURG": (CYAN, "SURGERY"), "OB": ((200, 140, 255), "OBSTETRICS (ON PHONE)"), "INTERN": ((80, 230, 220), "INTERN (DAY 3)"), "MUM": (GOLD, "PATIENT, 39 WEEKS"), "NARR": (GREEN, "DRXQUEST")}

