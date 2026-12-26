"""The Chaos Easel: a 3D-printable desk stand for the chaotic jerk and Lorenz boards (100 x 70 mm, 1.6 mm).

The board leans back on three posts at the M3 holes both boards share. The top edge stays open for the
Pico's USB cable, the bottom edge stays clear for the J1 header, and a window in the back panel shows the
badge artwork from behind. Run: .venv/bin/python easel.py  ->  out/easel.stl, out/easel.step
"""
import math, os
import cadquery as cq

# Board (from the KiCad files): 100 x 70 mm, holes shared by jerk and Lorenz, in board coordinates
# (x right, y down from the top-left corner).
BW, BH, BT = 100.0, 70.0, 1.6
HOLES = [(96.55, 3.55), (96.55, 66.55), (3.55, 66.55)]

TILT = 68.0          # board angle from horizontal, degrees
MARGIN = 6.0         # panel margin around the board
PANEL_T = 4.0
FRAME = 14.0         # frame width around the window
POST_D, POST_H, POST_HOLE = 7.0, 10.0, 2.6   # 2.6 mm: M3 screw self-taps into PLA
BASE_W, BASE_D, BASE_T = BW + 2 * MARGIN + 16, 78.0, 5.0
LIP_TEXT = "NOT TO BE USED FOR NAVIGATION"

PW, PH = BW + 2 * MARGIN, BH + 2 * MARGIN    # panel size


def panel():
    """Back panel in its own frame: x across, y up the panel, z out of the front face (toward the board)."""
    p = cq.Workplane("XY").rect(PW, PH).extrude(-PANEL_T).edges("|Z").fillet(4)
    win = cq.Workplane("XY").rect(PW - 2 * FRAME, PH - 2 * FRAME).extrude(-PANEL_T).edges("|Z").fillet(3)
    p = p.cut(win)
    for hx, hy in HOLES:
        # board coords -> panel coords (panel centre at origin, y up)
        x, y = hx - BW / 2, BH / 2 - hy
        post = cq.Workplane("XY").center(x, y).circle(POST_D / 2).extrude(POST_H)
        hole = cq.Workplane("XY").workplane(offset=-PANEL_T).center(x, y).circle(POST_HOLE / 2).extrude(POST_H + PANEL_T)
        p = p.union(post).cut(hole)
    return p


def place(shape, lift):
    """Tilt a panel-frame shape back by TILT and stand its bottom edge on the base, lift mm up."""
    return (shape.translate((0, PH / 2, 0))
                 .rotate((0, 0, 0), (1, 0, 0), TILT)
                 .translate((0, 0, lift)))


def easel():
    base = (cq.Workplane("XY").box(BASE_W, BASE_D, BASE_T, centered=(True, True, False))
              .edges("|Z").fillet(8).edges(">Z").fillet(1.5))
    # front lip with the warning, engraved
    lip = cq.Workplane("XY").box(BASE_W, 8, 9, centered=(True, True, False)).translate((0, -BASE_D / 2 + 4, 0))
    lip = lip.edges(">Z").fillet(2)
    text = (cq.Workplane("XZ").workplane(offset=BASE_D / 2 + 0.01)
              .center(0, 4.5).text(LIP_TEXT, 4.2, -0.8, kind="bold"))
    lip = lip.cut(text)
    # the panel stands near the front; its foot is buried in the base for a solid joint
    y_foot = -BASE_D / 2 + 18
    pan = place(panel(), BASE_T - 1.0).translate((0, y_foot, 0))
    # side gussets: triangles from the base to the back of the panel
    rise = PH * 0.62
    run = rise / math.tan(math.radians(TILT))
    g = (cq.Workplane("YZ").polyline([(0, 0), (run + 22, 0), (run, rise)]).close().extrude(5))
    g_l = g.translate((-PW / 2 + 1, y_foot + 2, BASE_T - 0.5))
    g_r = g.translate((PW / 2 - 6, y_foot + 2, BASE_T - 0.5))
    return base.union(lip).union(pan).union(g_l).union(g_r)


def dummy_board():
    """A stand-in board for renders: green slab, the Pico on the left, overhanging the top edge."""
    b = cq.Workplane("XY").box(BW, BH, BT).translate((0, 0, POST_H + BT / 2))
    pico = cq.Workplane("XY").box(21, 51, 3).translate((3.5 + 10.5 - BW / 2 + 0.5, BH / 2 + 20 - 25.5, POST_H + BT + 9))
    usb = cq.Workplane("XY").box(8, 6, 3).translate((3.5 + 10.5 - BW / 2 + 0.5, BH / 2 + 20 - 2, POST_H + BT + 12))
    return b, pico, usb


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    e = easel()
    cq.exporters.export(e, "out/easel.stl", tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(e, "out/easel.step")
    y_foot = -BASE_D / 2 + 18
    for name, s in zip(("board", "pico", "usb"), dummy_board()):
        cq.exporters.export(place(s, BASE_T - 1.0).translate((0, y_foot, 0)), f"out/{name}.stl", tolerance=0.05)
    bb = e.val().BoundingBox()
    print(f"easel {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, volume {e.val().Volume() / 1000:.0f} cm^3")
