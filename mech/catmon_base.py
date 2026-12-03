"""CatMon base: the black plinth that lies on the cat.  Flat resting face, raised sensor island with
three light-pipe apertures, light-tight pockets for the bottom optics, gasket seat, USB-C opening,
switch slot and the bayonet channels for the lid.

Run:  QT_QPA_PLATFORM=offscreen freecad mech/catmon_base.py
Writes catmon_base, catmon_windows (clear epoxy cast into the base) and catmon_gasket (foam, cut by hand).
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
from catmon_lib import (Log, arc_c, box2, cyl, export, line, loft, prism, revolve, rrect_wire,  # noqa: E402
                        sector, tight_bb, try_fillet, write_fab)

WIN_COLOR = (0.80, 0.92, 1.00)
GASKET_COLOR = (0.25, 0.25, 0.27)
log = Log("catmon_base").guard()

# ---- outer plinth
rb = P.R_BASE - P.R_BOT
base = revolve([line((0, P.ZB), (rb, P.ZB)), arc_c((rb, P.ZB + P.R_BOT), P.R_BOT, -90, 0),
                line((P.R_BASE, P.ZB + P.R_BOT), (P.R_BASE, P.Z_SEAM)), line((P.R_BASE, P.Z_SEAM), (0, P.Z_SEAM)),
                line((0, P.Z_SEAM), (0, P.ZB))])

# ---- sensor island: soft rounded pad, proud of the resting face
icx, icy, iw, ih = P.ISL
base = base.fuse(prism(icx, icy, iw, ih, P.ZI, P.ZB + 0.5, 0, P.ISL_R)).removeSplitter()
base = try_fillet(base, P.ISL_EDGE_R, lambda e: abs(e.BoundBox.ZMin - P.ZI) < 1e-6 and abs(e.BoundBox.ZMax - P.ZI) < 1e-6,
                  log, "island edge")
base = try_fillet(base, 1.2, lambda e: abs(e.BoundBox.ZMin - P.ZB) < 1e-6 and abs(e.BoundBox.ZMax - P.ZB) < 1e-6
                  and e.BoundBox.XLength < iw + 1, log, "island foot")

# ---- raised rims around the three windows
lwx, lwy, lww, lwh, lwr = P.LED_WIN
pw, ph_, pr = P.PD_WIN
wins_def = [(lwx, lwy, lww, lwh, lwr, -P.LED_BAY_D)] + [(x, y, pw, ph_, pr, -P.PD_BAY_D) for x, y in P.PD_POS]
zr = P.ZI - P.RIM_H
for (x, y, w, h, r, _) in wins_def:
    base = base.fuse(prism(x, y, w + 2 * P.RIM_W, h + 2 * P.RIM_W, zr, P.ZI + 0.3, 0, r + P.RIM_W))
base = base.removeSplitter()
base = try_fillet(base, 0.25, lambda e: abs(e.BoundBox.ZMin - zr) < 1e-6 and abs(e.BoundBox.ZMax - zr) < 1e-6,
                  log, "rim edges")
# ---- grooves between the LED window and each photodiode window
for sx in (-1, 1):
    base = base.cut(prism(sx * P.GROOVE_X, icy, P.GROOVE_W, ih + 4, P.ZI - 1, P.ZI + P.GROOVE_D, 0, 0))
envelope = base.copy()

# ---- inside: cavity, gasket seat, pockets
base = base.cut(cyl(0, 0, 2 * P.R_CAV, 0, P.Z_SEAM + 1))
gx, gy, gw, gh, gd = P.GASKET_SEAT
seat = prism(gx, gy, gw, gh, -gd, 1, 0, 2.0)
base = base.cut(seat)
bays = [box2(*P.LED_BAY[:2], *P.LED_BAY[2:], -P.LED_BAY_D, 1, 0.4)]
for (x, y) in P.PD_POS:
    bays.append(prism(x, y, P.PD_BAY[0], P.PD_BAY[1], -P.PD_BAY_D, 1, 0, 0.4))
for b in bays:
    base = base.cut(b)
gasket = prism(gx, gy, gw - 0.4, gh - 0.4, -gd, -gd + P.GASKET_T, 0, 1.8)
for b in bays:
    gasket = gasket.cut(b)

# ---- light-pipe apertures with a key ledge; the same volumes are the cast windows
windows = []
for (x, y, w, h, r, zf) in wins_def:
    c = prism(x, y, w, h, P.ZI - 5, zf + 0.01, 0, r).fuse(
        prism(x, y, w + 2 * P.WIN_LEDGE, h + 2 * P.WIN_LEDGE, zf - P.WIN_LEDGE, zf, 0, r + P.WIN_LEDGE))
    windows.append(c.common(envelope).common(Part.makeBox(100, 100, 50, V(-50, -50, zf - 50))).removeSplitter())
    base = base.cut(c)

# ---- board screws (countersunk from below, M2 nut on the board), USB peg notch, SW1 boss reliefs
for (x, y) in P.MOUNT_HOLES:
    base = base.cut(cyl(x, y, P.SCREW_CLEAR_D, P.ZB - 1, 1))
    r1, r2 = P.SCREW_CSK_D / 2 + 0.3, P.SCREW_CLEAR_D / 2
    base = base.cut(Part.makeCone(r1, r2, r1 - r2, V(x, y, P.ZB - 0.3)))
xs = [p[0] for p in P.USB_PEGS]
ys = [p[1] for p in P.USB_PEGS]
base = base.cut(box2(max(min(xs) - 1.6, -P.R_CAV + 1.0), min(ys) - 1.1, max(xs) + 1.4, max(ys) + 1.1, -1.0, 1, 0.5))
for (x, y) in P.SW_LOC:
    base = base.cut(cyl(x, y, 1.5, -0.6, 1))


def along_x(sy, sz, r, x0, x1, zc, yc=0.0):
    """Rounded-rectangle bar (sy by sz) running from x0 to x1."""
    b = prism(0, 0, sz, sy, 0, abs(x1 - x0), 0, r)
    b.rotate(V(0, 0, 0), V(0, 1, 0), -90)          # extrusion -> -X, x size -> z
    b.translate(V(max(x0, x1), yc, zc))
    return b


# ---- USB-C: soft flared recess for the plug overmold, receptacle opening in its floor
ry, rz, rr = P.USB_RECESS
fl = P.USB_FLARE
depth = P.R_BASE + 0.6 - P.USB_RECESS_R
rec = loft([rrect_wire(0, 0, rz, ry, rr, 0), rrect_wire(0, 0, rz + 2 * fl, ry + 2 * fl, rr + fl, depth)])
rec.rotate(V(0, 0, 0), V(0, 1, 0), -90)
rec.translate(V(-P.USB_RECESS_R, 0, P.USB_AXIS_Z))
base = base.cut(rec)
hy, hz, hr = P.USB_HOLE
base = base.cut(along_x(hy, hz, hr, -P.USB_RECESS_R - 0.1, -P.R_CAV + 1.5, P.USB_AXIS_Z))
base = base.cut(box2(P.USB_FRONT_X - 0.2, -hy / 2, -P.R_CAV + 1.5, hy / 2, P.PCB_TOP_Z, P.Z_SEAM + 1))   # receptacle nose drops in

# ---- power switch: thumb scoop and a slot for the knob
sr, sd = P.SW_SCOOP
zk = sum(P.SW_KNOB_Z) / 2
m = App.Matrix()
m.scale(1.0, 1.2, 1.0)
scoop = Part.makeSphere(sr).transformGeometry(m)
xw = math.sqrt(P.R_BASE ** 2 - P.SW_Y ** 2)
scoop.translate(V(xw + sr - sd, P.SW_Y, zk))
base = base.cut(scoop)
sy, sz = P.SW_SLOT
base = base.cut(box2(P.SW_BODY_X[0], P.SW_Y - P.SW_BODY[1] / 2 - P.SW_RELIEF[1], P.SW_RELIEF[0],
                     P.SW_Y + P.SW_BODY[1] / 2 + P.SW_RELIEF[1], P.PCB_TOP_Z, P.PCB_TOP_Z + P.SW_BODY[2] + 0.4))
base = base.cut(along_x(sy, sz, 0.5, P.R_BASE + 2, P.R_CAV - 1.5, zk, P.SW_Y))

# ---- bayonet channels in the rim (lid lugs drop in at +TWIST, turn clockwise to lock)
for a in P.LUG_A:
    r0, r1 = P.R_CAV - 0.1, P.LUG_R + 0.15
    base = base.cut(sector(r0, r1, P.LUG_Z[0] - 0.15, P.Z_SEAM + 1, a + P.TWIST - 1, a + P.TWIST + P.LUG_W + 1))
    base = base.cut(sector(r0, r1, P.LUG_Z[0] - 0.15, P.LUG_Z[1] + 0.15, a - 1, a + P.TWIST + P.LUG_W + 1))

base = base.removeSplitter()
win = Part.makeCompound(windows)
log("base valid", base.isValid(), "solids", len(base.Solids), "volume", round(base.Volume, 1), "bbox", tight_bb(base))
log("island face z", P.ZI, "resting face z", P.ZB, "proud", P.ISL_H, "; rims +", P.RIM_H)
for i, w in enumerate(windows):
    bb = w.BoundBox
    log(f" window {i}: x {bb.XMin:.2f}..{bb.XMax:.2f} y {bb.YMin:.2f}..{bb.YMax:.2f} z {bb.ZMin:.2f}..{bb.ZMax:.2f} "
        f"(pipe length {bb.ZLength:.2f}) vol {w.Volume:.1f} mm3 valid {w.isValid()}")
log("barrier between LED bay and PD bays: |x|", P.LED_BAY[2], "..", P.PD_POS[1][0] - P.PD_BAY[0] / 2,
    "on the part-free strip", P.BARRIER_STRIP)
assert base.isValid() and len(base.Solids) == 1 and all(w.isValid() for w in windows) and gasket.isValid()

export(App.newDocument("catmon_base"), [("Base", base, P.POD_COLOR_BASE, 0)], "catmon_base")
export(App.newDocument("catmon_windows"), [("Windows", win, WIN_COLOR, 60)], "catmon_windows")
export(App.newDocument("catmon_gasket"), [("Gasket", gasket, GASKET_COLOR, 0)], "catmon_gasket")
write_fab("catmon_base", "CatMon base (black, skin side)", {"process": "mjf", "material": "pa12", "color": "black"}, base)
write_fab("catmon_windows", "CatMon optical windows (clear epoxy, cast in place)",
          {"process": "sla", "material": "clear_resin", "color": "transparent"}, win, order=False,
          note="Not ordered: cast clear epoxy into the base apertures (see README). This solid is the cast volume.")
write_fab("catmon_gasket", "CatMon light-seal gasket (black foam, hand cut)",
          {"process": "fdm", "material": "tpu", "color": "black"}, gasket, order=False,
          note="Not ordered: cut from 0.5 mm black closed-cell foam tape, or replace by a bead of black silicone.")
log("done")
if App.GuiUp:
    os._exit(0)
