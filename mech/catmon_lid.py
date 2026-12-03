"""CatMon lid: the coloured pebble.  Display window with a soft bezel as the "face", two dots on the
chin (LED glow dot and BOOT pin hole), optional cat-ear bumps, display-module posts inside, spigot
with three bayonet lugs.

Run:  QT_QPA_PLATFORM=offscreen freecad mech/catmon_lid.py
"""
import math
import os
import sys

MECH = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.abspath("mech")
sys.path.insert(0, MECH)
for _m in ("catmon_params", "catmon_lib"):
    sys.modules.pop(_m, None)

import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

import catmon_params as P  # noqa: E402
from catmon_lib import (Log, arc_c, cyl, export, line, loft, prism, revolve, rod, rrect_wire,  # noqa: E402
                        sector, tight_bb, try_fillet, write_fab)

log = Log("catmon_lid").guard()

# ---- outer pebble: seam -> under-roll -> equator -> shoulder -> crowned top
er = P.R_BASE + P.REVEAL
c1 = (P.R_MAX - P.R_ROLL, P.Z_EQ)
c2 = (P.R_MAX - P.R_TOP, P.Z_EQ)
aE = math.degrees(math.atan2(P.Z_SEAM - P.Z_EQ, er - c1[0]))
if P.R_CROWN:
    zs = P.Z_APEX - P.R_CROWN
    aT = math.degrees(math.atan2(c2[1] - zs, c2[0]))
    top = [arc_c(c2, P.R_TOP, 0, aT), arc_c((0, zs), P.R_CROWN, aT, 90)]
else:                                         # flat top
    top = [arc_c(c2, P.R_TOP, 0, 90), line((c2[0], P.ZT), (0, P.ZT))]
outer = revolve([line((0, P.Z_SEAM), (er, P.Z_SEAM)), arc_c(c1, P.R_ROLL, aE, 0)] + top
                + [line((0, P.Z_APEX), (0, P.Z_SEAM))])
log("under-roll radius", round(P.R_ROLL, 2), "start angle", round(aE, 1), "crown radius", round(P.R_CROWN, 1),
    "top z", P.ZT, "apex", P.Z_APEX, "equator z", P.Z_EQ)


# ---- cat ears (switch: P.EARS): soft pointed wedges growing radially out of the rounded edge
if P.EARS:
    ln = P.EAR_LEN
    for sgn in (-1, 1):
        ear = loft([rrect_wire(0, 0, wd, th, r, f * ln) for f, wd, th, r in P.EAR_SECTIONS])
        ear = try_fillet(ear, 1.8, lambda e: e.BoundBox.ZMin > ln - 1e-3, log, "ear tip")
        ear.rotate(V(0, 0, 0), V(1, 0, 0), -90)            # loft axis -> +Y, thickness -> Z
        ear.rotate(V(0, 0, 0), V(0, 0, 1), -sgn * P.EAR_DIR)
        a = math.radians(90 - sgn * P.EAR_AZ)
        ear.translate(V(P.EAR_R0 * math.cos(a), P.EAR_R0 * math.sin(a), P.Z_EQ + 0.2))
        outer = outer.fuse(ear)
    outer = log.stage('outer+ears', outer)

# ---- hollow: constant wall, flat ceiling over the display
rs = P.SPIGOT_R[0]
w = P.WALL
e1 = (c1[0] + (P.R_ROLL - w) * math.cos(math.radians(aE)), c1[1] + (P.R_ROLL - w) * math.sin(math.radians(aE)))
inner = revolve([line((0, P.Z_SEAM), (rs, P.Z_SEAM)), line((rs, P.Z_SEAM), e1), arc_c(c1, P.R_ROLL - w, aE, 0),
                 arc_c(c2, P.R_TOP - w, 0, 90), line((c2[0], P.Z_CEIL), (0, P.Z_CEIL)), line((0, P.Z_CEIL), (0, P.Z_SEAM))])
lid = log.stage('shell', outer.cut(inner))

# ---- spigot and bayonet lugs
lid = lid.fuse(cyl(0, 0, 2 * P.SPIGOT_R[1], P.SPIGOT_Z0, P.Z_SEAM + 0.3).cut(cyl(0, 0, 2 * rs, 0, 20)))
for a in P.LUG_A:
    lid = lid.fuse(sector(P.SPIGOT_R[1] - 0.3, P.LUG_R, P.LUG_Z[0], P.LUG_Z[1], a, a + P.LUG_W))

log.stage('spigot', lid)
# ---- display module posts (M2.5 thread-forming from below, through the module's corner holes)
for su in (-1, 1):
    for sv in (-1, 1):
        x, y = P.EPD_CX + su * P.EPD_HOLES[0], P.EPD_CY + sv * P.EPD_HOLES[1]
        lid = lid.fuse(cyl(x, y, P.POST_D, P.EPD_Z1, P.Z_CEIL + 0.3).common(outer))
        lid = lid.cut(cyl(x, y, P.POST_PILOT_D, P.EPD_Z1 - 0.1, P.EPD_Z1 + P.POST_PILOT_DEPTH))

log.stage('posts', lid)
# ---- chin: light tubes from D3 / D1 to one glow dot, pin guide to BOOT
keep = Part.makeBox(200, 200, 100, V(-100, -100, 0))
trim = outer.fuse(cyl(0, 0, 2 * rs - 1.0, -5, P.Z_SEAM + 1))      # tubes: cut off only what would stick out of the top
gx, gy = P.GLOW_XY
gz = P.top_z(gx, gy)
z_led = P.PCB_TOP_Z + P.LED0603_H + 0.4
bores = []
for (x, y) in (P.STATUS_LED_XY, P.CHARGE_LED_XY):
    p0, p1 = V(x, y, z_led), V(gx, gy, gz)
    d = (p1 - p0).normalize()
    k = keep.copy()
    k.translate(V(0, 0, z_led + 0.5 * P.TUBE_OD * abs(d.y)))
    lid = lid.fuse(rod(p0 - d * 2, p1 + d * 3, P.TUBE_OD).common(trim).common(k))
    t_end = (gz - P.DOT_DEPTH - P.GLOW_SKIN - p0.z) / d.z
    bores.append(rod(p0 - d * 3, p0 + d * t_end, P.TUBE_BORE))
bx, by = P.BOOT_HOLE_XY
bz = P.top_z(bx, by)
p0, p1 = V(P.BOOT_XY[0], P.BOOT_XY[1], P.PCB_TOP_Z + P.BOOT_H + 0.3), V(bx, by, bz)
d = (p1 - p0).normalize()
k = keep.copy()
k.translate(V(0, 0, p0.z + 0.5 * 3.0 * abs(d.y)))
lid = lid.fuse(rod(p0 - d * 2, p1 + d * 3, 3.0).common(trim).common(k))
bores.append(rod(p0 - d * 3, p1 + d * 3, P.BOOT_BORE))
log.stage('tubes', lid)
for b in bores:
    lid = lid.cut(b)
log.stage('bores', lid)
for (x, y, z) in ((gx, gy, gz), (bx, by, bz)):
    lid = lid.cut(Part.makeSphere(P.DOT_R, V(x, y, z + P.DOT_R - P.DOT_DEPTH)))
log("BOOT pin guide tilt from vertical", round(math.degrees(math.acos(d.z)), 1), "deg")

log.stage('dimples', lid)
# ---- display window with a soft bezel
w0 = P.EPD_AA[0] + 2 * P.WIN_MARGIN
zb = P.ZT - P.BEZEL_Z
lid = lid.cut(prism(0, 0, w0, w0, P.Z_CEIL - 1, P.Z_APEX + 2, 0, P.WIN_R))
# soft dish: steep at the glass, flattening out into the top face
zt0 = P.top_z(w0 / 2 + P.BEZEL_W, 0)
secs = [(0.0, zb), (0.18 * P.BEZEL_W, zb + 0.45 * (zt0 - zb)), (0.5 * P.BEZEL_W, zb + 0.8 * (zt0 - zb)),
        (P.BEZEL_W, zt0), (1.7 * P.BEZEL_W, zt0 + 0.45)]
lid = lid.cut(loft([rrect_wire(0, 0, w0 + 2 * o, w0 + 2 * o, P.WIN_R + o, z) for o, z in secs]))
log.stage('window', lid)
lid = try_fillet(lid, 0.4, lambda e: abs(e.BoundBox.ZMin - zb) < 1e-4 and abs(e.BoundBox.ZMax - zb) < 1e-4, log, "bezel inner edge")

bb = tight_bb(lid)
log("lid valid", lid.isValid(), "solids", len(lid.Solids), "volume", round(lid.Volume, 1), "bbox", bb)
log("window opening", w0, "over the", P.EPD_AA, "active area; ceiling z", P.Z_CEIL, "glass top", P.EPD_GLASS_Z1)
assert lid.isValid() and len(lid.Solids) == 1
export(App.newDocument("catmon_lid"), [("Lid", lid, P.POD_COLOR_LID, 0)], "catmon_lid")
write_fab("catmon_lid", "CatMon lid (coloured pebble with display window)",
          {"process": "fdm", "material": "pla", "color": "white"}, lid)
log("done")
if App.GuiUp:
    os._exit(0)
