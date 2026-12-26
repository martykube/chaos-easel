"""The Chaos Rack (concept): 8-slot card cages for the 100 x 70 mm chaos boards, plus a head unit with
the Raspberry Pi 5, a 5 V supply and two powered USB hubs. Cages bolt side by side: three make 24 slots.

Boards stand on their long edge in front/back guide slots, Pico end up, so each Pico's USB socket sits
at the top, where a short cable runs to the hub rail on the cage's top bar. Every board makes its own
analog rails from USB 5 V, so the rack distributes only 5 V and USB.

Run: ../.venv/bin/python rack.py  ->  out/*.stl
"""
import os
import cadquery as cq

BW, BH, BT = 100.0, 70.0, 1.6        # board
PICO_UP = 20.0                        # the Pico overhangs the board's top edge by about 20 mm
PITCH = 20.0                          # slot pitch: Pico on sockets is about 13 mm tall, plus air
N = 8                                 # slots per cage: 8 x 20 mm fits a 220 mm print bed
WALL = 4.0
SLOT_W, SLOT_D = 2.2, 3.0             # guide slot: 1.6 mm board + clearance, 3 mm deep
FLOOR = 5.0
LIFT = 6.0                            # board bottom edge above the floor: room for J1 and air

CAGE_W = N * PITCH + 2 * WALL         # x: across the slots
CAGE_D = BW + 2 * (WALL + SLOT_D) - 2 * SLOT_D + 2 * WALL   # y: board length plus the guide rails
CAGE_D = BW + 2 * WALL + 2.0
CAGE_H = FLOOR + LIFT + BH + PICO_UP + 12  # z: to just above the Pico's USB socket


def slot_x(i):
    return -CAGE_W / 2 + WALL + PITCH * (i + 0.5)


def cage():
    floor = cq.Workplane("XY").box(CAGE_W, CAGE_D, FLOOR, centered=(True, True, False))
    # ventilation: a slot under every board
    for i in range(N):
        floor = floor.cut(cq.Workplane("XY").box(6, CAGE_D - 30, FLOOR).translate((slot_x(i) + PITCH / 2 - 2, 0, FLOOR / 2)))
    # end walls (x), with bolt holes to join cages side by side
    end = cq.Workplane("XY").box(WALL, CAGE_D, CAGE_H, centered=(True, True, False))
    for y in (-CAGE_D / 2 + 15, CAGE_D / 2 - 15):
        for z in (15, CAGE_H - 15):
            end = end.cut(cq.Workplane("YZ").center(y, z).circle(1.7).extrude(WALL, both=True))
    end_l = end.translate((-CAGE_W / 2 + WALL / 2, 0, 0))
    end_r = end.translate((CAGE_W / 2 - WALL / 2, 0, 0))
    # front and back guide rails: walls with a vertical slot per board, open at the top so boards drop in
    rail_h = FLOOR + LIFT + BH * 0.75
    rails = []
    for sgn in (-1, 1):
        y = sgn * (CAGE_D / 2 - WALL / 2 - 1.0)
        r = cq.Workplane("XY").box(CAGE_W, WALL + 2.0, rail_h, centered=(True, True, False)).translate((0, y, 0))
        for i in range(N):
            r = r.cut(cq.Workplane("XY").box(SLOT_W, SLOT_D * 2, rail_h - FLOOR - LIFT + 1,
                                           centered=(True, True, False))
                      .translate((slot_x(i), y - sgn * (WALL / 2 + 1.0), FLOOR + LIFT)))
        # a stop under each slot so the board rests LIFT above the floor
        rails.append(r)
    # top bar at the back: carries a 7-port USB hub strip and the cable comb
    bar = cq.Workplane("XY").box(CAGE_W, 22, 4, centered=(True, True, False)).translate((0, CAGE_D / 2 - 11, CAGE_H - 4))
    comb = None
    for i in range(N):
        t = (cq.Workplane("XY").box(3, 6, 8, centered=(True, True, False))
                          .translate((slot_x(i) + PITCH / 2, CAGE_D / 2 - 25, CAGE_H - 4)))
        comb = t if comb is None else comb.union(t)
    c = floor.union(end_l).union(end_r).union(rails[0]).union(rails[1]).union(bar).union(comb)
    # label plate on the front
    label = (cq.Workplane("XZ").workplane(offset=CAGE_D / 2 + 0.01)
             .center(0, rail_h - 8).text("CHAOS RACK", 8, -0.8, kind="bold"))
    return c.cut(label)


def boards():
    """Stand-in boards: green slab, the Pico overhanging the top edge, a silver USB socket on top."""
    z0 = FLOOR + LIFT
    def join(shapes):
        out = shapes[0]
        for t in shapes[1:]:
            out = out.union(t)
        return out
    xs = [slot_x(i) for i in range(N)]
    out = join([cq.Workplane("XY").box(BT, BW, BH, centered=(True, True, False)).translate((x, 0, z0)) for x in xs])
    # Pico: 21 x 51 mm, long axis vertical, at the board's left end, standing 9 mm off the board
    pico = join([cq.Workplane("XY").box(1.0, 21, 51, centered=(True, True, False))
                 .translate((x + 9, -BW / 2 + 14, z0 + BH + PICO_UP - 51)) for x in xs])
    usb = join([cq.Workplane("XY").box(3, 8, 3, centered=(True, True, False))
                .translate((x + 9, -BW / 2 + 14, z0 + BH + PICO_UP)) for x in xs])
    return out, pico, usb


def hub():
    """A 7-port USB hub strip on the top bar."""
    return cq.Workplane("XY").box(N * PITCH - 10, 18, 12, centered=(True, True, False)).translate((0, CAGE_D / 2 - 11, CAGE_H))


HEAD_W = 150.0


def head():
    """Head unit: Pi 5 (85 x 56 mm) in a vented bay up front, the 5 V 15 A supply (LRS-75-5, 99 x 82 x 30 mm)
    behind it, an IEC inlet and a switch at the back, a front panel with a power LED and the Pi's ports exposed."""
    h = CAGE_H * 0.55
    shell = cq.Workplane("XY").box(HEAD_W, CAGE_D, h, centered=(True, True, False))
    shell = shell.cut(cq.Workplane("XY").box(HEAD_W - 2 * WALL, CAGE_D - 2 * WALL, h - FLOOR, centered=(True, True, False))
                      .translate((0, 0, FLOOR)))
    # vents in the sides
    for k in range(6):
        z = 15 + k * 8
        shell = shell.cut(cq.Workplane("XY").box(HEAD_W + 2, 50, 3.5).translate((0, -10, z)))
    # front window for the Pi's ports, and a round power-LED hole
    shell = shell.cut(cq.Workplane("XY").box(60, 10, 22).translate((-25, -CAGE_D / 2, FLOOR + 28)))
    shell = shell.cut(cq.Workplane("XZ").workplane(offset=CAGE_D / 2).center(45, h - 14).circle(3).extrude(10))
    # back: IEC inlet and switch
    shell = shell.cut(cq.Workplane("XY").box(28, 10, 20).translate((-35, CAGE_D / 2, FLOOR + 16)))
    shell = shell.cut(cq.Workplane("XY").box(13, 10, 19).translate((5, CAGE_D / 2, FLOOR + 16)))
    lid = (cq.Workplane("XY").box(HEAD_W, CAGE_D, 3, centered=(True, True, False)).translate((0, 0, h))
           .cut(cq.Workplane("XY").workplane(offset=h + 3).text("CHAOS HEAD", 10, -0.8, kind="bold")))
    label = (cq.Workplane("XZ").workplane(offset=CAGE_D / 2 + 0.01).center(-10, h - 14)
             .text("NOT TO BE USED FOR NAVIGATION", 4.5, -0.8, kind="bold"))
    shell = shell.cut(label)
    # Pi 5 on an M.2 NVMe base board (2280 SSD): the stack is about 30 mm tall
    pi = (cq.Workplane("XY").box(85, 56, 18, centered=(True, True, False)).translate((-25, -CAGE_D / 2 + 34, FLOOR + 16))
          .union(cq.Workplane("XY").box(85, 56, 8, centered=(True, True, False)).translate((-25, -CAGE_D / 2 + 34, FLOOR + 6))))
    psu = cq.Workplane("XY").box(99, 30, 82 * 0 + 30, centered=(True, True, False)).translate((0, CAGE_D / 2 - 25, FLOOR))
    return shell.union(lid), pi, psu


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    c = cage()
    cq.exporters.export(c, "out/cage.stl", tolerance=0.1, angularTolerance=0.2)
    b, p, u = boards()
    sh, pi, psu = head()
    hb = hub()
    # assembly: head unit on the left, then three cages
    hx = -(HEAD_W / 2 + 1.5 * CAGE_W)
    parts = {"head": sh.translate((hx, 0, 0)), "pi": pi.translate((hx, 0, 0)), "psu": psu.translate((hx, 0, 0))}
    for k in range(3):
        dx = (k - 1) * CAGE_W
        for name, s in (("cage", c), ("board", b), ("pico", p), ("usb", u), ("hub", hb)):
            parts[f"{name}{k}"] = s.translate((dx, 0, 0))
    for name, s in parts.items():
        cq.exporters.export(s, f"out/asm_{name}.stl", tolerance=0.1, angularTolerance=0.2)
    cq.exporters.export(sh, "out/head.stl", tolerance=0.1, angularTolerance=0.2)
    bb = c.val().BoundingBox()
    print(f"cage {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, {c.val().Volume() / 1000:.0f} cm^3; "
          f"rack of 3 + head: {3 * CAGE_W + HEAD_W:.0f} mm wide")
