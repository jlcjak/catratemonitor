"""Geometry and export helpers shared by the CatMon pod scripts (FreeCAD 1.x)."""
import json
import math
import os

import FreeCAD as App
import Part
from FreeCAD import Vector as V

MECH = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(MECH, "build")
os.makedirs(BUILD, exist_ok=True)


class Log:
    def __init__(self, name):
        self.f = open(os.path.join(BUILD, name + ".log"), "w")

    def __call__(self, *a):
        self.f.write(" ".join(str(x) for x in a) + "\n")
        self.f.flush()

    def guard(self):
        """Log an uncaught error and leave, so an offscreen GUI run never hangs."""
        import sys
        import traceback

        def hook(tp, val, tb):
            self("ERROR", "".join(traceback.format_exception(tp, val, tb)))
            os._exit(1)
        sys.excepthook = hook
        return self

    def stage(self, name, shape):
        self(" stage", name, "valid", shape.isValid(), "solids", len(shape.Solids), "vol", round(shape.Volume, 1))
        return shape


def prism(cx, cy, w, h, z0, z1, rot=0.0, r=0.0):
    """Box w (x) by h (y) from z0 to z1 centred on (cx, cy), vertical edges rounded with r."""
    b = Part.makeBox(w, h, z1 - z0, V(-w / 2, -h / 2, z0))
    if r > 0:
        r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
        b = b.makeFillet(r, [e for e in b.Edges if abs(e.tangentAt(e.FirstParameter).z) > 0.99])
    if rot:
        b.rotate(V(0, 0, 0), V(0, 0, 1), rot)
    b.translate(V(cx, cy, 0))
    return b


def box2(x0, y0, x1, y1, z0, z1, r=0.0):
    return prism((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z0, z1, 0, r)


def cyl(cx, cy, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(cx, cy, z0))


def rod(p0, p1, d):
    v = p1 - p0
    return Part.makeCylinder(d / 2, v.Length, p0, v)


def rrect_wire(cx, cy, w, h, r, z):
    """Closed rounded-rectangle wire (8 edges) at height z."""
    f = prism(cx, cy, w, h, z, z + 1, 0, r)
    face = [f_ for f_ in f.Faces if abs(f_.BoundBox.ZMax - z) < 1e-6 and abs(f_.BoundBox.ZMin - z) < 1e-6][0]
    return face.OuterWire


def loft(wires):
    return Part.makeLoft(wires, True, False)


def sector(r0, r1, z0, z1, a0, a1):
    """Ring sector between radii r0..r1 and angles a0..a1 (deg from +X)."""
    s = Part.makeCylinder(r1, z1 - z0, V(0, 0, z0), V(0, 0, 1), a1 - a0)
    s = s.cut(Part.makeCylinder(r0, z1 - z0 + 2, V(0, 0, z0 - 1)))
    s.rotate(V(0, 0, 0), V(0, 0, 1), a0)
    return s


def arc_c(c, r, a0, a1):
    """Arc in the XZ plane around c = (r, z), from angle a0 to a1 (deg, 0 = +r, 90 = +z)."""
    def p(a):
        return V(c[0] + r * math.cos(math.radians(a)), 0, c[1] + r * math.sin(math.radians(a)))
    return Part.Arc(p(a0), p((a0 + a1) / 2), p(a1)).toShape()


def line(p0, p1):
    return Part.LineSegment(V(p0[0], 0, p0[1]), V(p1[0], 0, p1[1])).toShape()


def end(edge, last=True):
    v = edge.Vertexes[-1 if last else 0].Point
    return (v.x, v.z)


def revolve(edges):
    f = Part.Face(Part.Wire(Part.__sortEdges__(edges)))
    s = f.revolve(V(0, 0, 0), V(0, 0, 1), 360)
    return Part.Solid(s) if s.ShapeType != "Solid" else s


def try_fillet(shape, r, pick, log=None, what=""):
    """Fillet the edges chosen by pick(edge); keep the shape unchanged if OCC refuses."""
    edges = [e for e in shape.Edges if pick(e)]
    if not edges:
        if log:
            log("fillet", what, ": no edges")
        return shape
    try:
        out = shape.makeFillet(r, edges)
        if out.isValid() and out.Volume > 0:
            if log:
                log("fillet", what, "r", r, "ok,", len(edges), "edges")
            return out
    except Exception as ex:  # noqa: BLE001
        if log:
            log("fillet", what, "failed:", ex)
        return shape
    if log:
        log("fillet", what, "gave an invalid shape, skipped")
    return shape


def tight_bb(shape):
    return shape.optimalBoundingBox(False, False)


def measure(shape):
    bb = tight_bb(shape)
    dims = sorted([bb.XLength, bb.YLength, bb.ZLength], reverse=True)
    return {"volume_cm3": round(shape.Volume / 1000.0, 3), "area_cm2": round(shape.Area / 100.0, 2),
            "size_x_mm": round(dims[0], 2), "size_y_mm": round(dims[1], 2), "size_z_mm": round(dims[2], 2)}


def write_fab(stem, name, options, shape, qty=1, order=True, note=None):
    d = {"kind": "3dp", "name": name, "source": stem + ".step", "qty": qty,
         "options": options, "features": measure(shape)}
    if not order:
        d["order"] = False
    if note:
        d["note"] = note
    with open(os.path.join(MECH, stem + ".fab.json"), "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")


def export(doc, items, stem):
    """items: [(name, shape, (r, g, b), transparency)].  Saves FCStd and a coloured STEP."""
    import ImportGui
    objs = []
    for name, shape, color, transp in items:
        if not shape.Placement.isIdentity():      # bake a pending move into the geometry
            m = shape.Placement.toMatrix()
            shape = shape.copy()
            shape.Placement = App.Placement()
            shape = shape.transformGeometry(m)
        o = doc.addObject("Part::Feature", name)
        o.Shape = shape
        objs.append((o, color, transp))
    doc.recompute()
    for o, color, transp in objs:
        if App.GuiUp:
            o.ViewObject.ShapeColor = color
            o.ViewObject.Transparency = transp
    doc.saveAs(os.path.join(MECH, stem + ".FCStd"))
    ImportGui.export([o for o, _, _ in objs], os.path.join(MECH, stem + ".step"))
    return [o for o, _, _ in objs]

