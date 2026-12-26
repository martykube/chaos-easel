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


HEAD_W = 190.0
HEAD_H = CAGE_H * 0.55
LID_T, LIP = 3.0, 5.0
PI_X, PSU_X = -48.0, 45.0            # Pi 5 on the left, the supply on the right
FAN = 40.0                           # 40 x 40 x 10 mm 5 V fans (Noctua NF-A4x10 5V class)
BOSS = [(sx * (HEAD_W / 2 - WALL - 4), sy * (CAGE_D / 2 - WALL - 4)) for sx in (-1, 1) for sy in (-1, 1)]


def grille(wp_z, cx, cy, d=FAN - 2):
    """A round fan grille: three rings cut out, four spokes left, the fan's four M3 holes (32 mm square)."""
    g = None
    for r in (5.0, 10.0, 15.0):
        ring = (cq.Workplane("XY").workplane(offset=wp_z).center(cx, cy).circle(min(r + 3.5, d / 2)).circle(r)
                .extrude(LID_T + 2))
        g = ring if g is None else g.union(ring)
    spokes = (cq.Workplane("XY").workplane(offset=wp_z).center(cx, cy).rect(d, 2.4).extrude(LID_T + 2)
              .union(cq.Workplane("XY").workplane(offset=wp_z).center(cx, cy).rect(2.4, d).extrude(LID_T + 2)))
    g = g.cut(spokes)
    for dx in (-16, 16):
        for dy in (-16, 16):
            g = g.union(cq.Workplane("XY").workplane(offset=wp_z).center(cx + dx, cy + dy).circle(1.7).extrude(LID_T + 2))
    return g


def head():
    """Head unit: Pi 5 on an NVMe base on the left, a 12 V -> 5 V 15 A step-down converter on the right. No mains
    inside: power comes from a listed external 12 V brick into a 4-pin DIN jack at the back, through a blade
    fuse and a DC switch. Air comes in through the side vents and leaves through
    two 40 mm fans: one in the lid over the Pi, one in the back wall behind it."""
    h = HEAD_H
    shell = cq.Workplane("XY").box(HEAD_W, CAGE_D, h, centered=(True, True, False))
    shell = shell.cut(cq.Workplane("XY").box(HEAD_W - 2 * WALL, CAGE_D - 2 * WALL, h - FLOOR, centered=(True, True, False))
                      .translate((0, 0, FLOOR)))
    # corner bosses for the lid screws (M3 self-tapping, 2.6 mm holes)
    for bx, by in BOSS:
        shell = shell.union(cq.Workplane("XY").center(bx, by).circle(4.5).extrude(h - LIP - 0.5)
                            .cut(cq.Workplane("XY").center(bx, by).circle(1.3).extrude(h)))
    # intake vents in the left side (by the Pi) and the right side (by the supply)
    for k in range(5):
        z = 14 + k * 8
        shell = shell.cut(cq.Workplane("XY").box(HEAD_W + 2, 60, 3.5).translate((0, -5, z)))
    # front: the Pi's USB/Ethernet window and a power LED
    shell = shell.cut(cq.Workplane("XY").box(60, 10, 22).translate((PI_X, -CAGE_D / 2, FLOOR + 28)))
    shell = shell.cut(cq.Workplane("XZ").workplane(offset=CAGE_D / 2 + 1).center(PSU_X + 25, h - 14).circle(3).extrude(-(WALL + 2)))
    # back: the exhaust fan behind the Pi; the 12 V DIN jack (16 mm hole) and the DC switch by the converter
    back = cq.Workplane("XZ").workplane(offset=-CAGE_D / 2 - 1)
    shell = shell.cut(grille(0, 0, 0).rotate((0, 0, 0), (1, 0, 0), 90)
                      .translate((PI_X, CAGE_D / 2 + 1, FLOOR + 6 + FAN / 2)))
    shell = shell.cut(cq.Workplane("XZ").workplane(offset=-CAGE_D / 2 - 1).center(PSU_X + 15, FLOOR + 40).circle(8).extrude(WALL + 2))
    shell = shell.cut(cq.Workplane("XY").box(13, 10, 19).translate((PSU_X - 18, CAGE_D / 2, FLOOR + 40)))
    label = (cq.Workplane("XZ").workplane(offset=CAGE_D / 2 + 0.01).center(-15, h - 14)
             .text("NOT TO BE USED FOR NAVIGATION", 4.5, -0.8, kind="bold"))
    shell = shell.cut(label)
    # Pi 5 on an M.2 NVMe base board (2280 SSD): the stack is about 30 mm tall
    pi = (cq.Workplane("XY").box(85, 56, 18, centered=(True, True, False)).translate((PI_X, -CAGE_D / 2 + 34, FLOOR + 16))
          .union(cq.Workplane("XY").box(85, 56, 8, centered=(True, True, False)).translate((PI_X, -CAGE_D / 2 + 34, FLOOR + 6))))
    # 12 V -> 5 V 15 A step-down module (about 75 x 50 x 25 mm) and an inline ATO fuse holder
    psu = (cq.Workplane("XY").box(75, 50, 25, centered=(True, True, False)).translate((PSU_X, -10, FLOOR))
           .union(cq.Workplane("XY").box(12, 30, 10, centered=(True, True, False)).translate((PSU_X + 15, CAGE_D / 2 - 30, FLOOR))))
    fan_top = cq.Workplane("XY").box(FAN, FAN, 10, centered=(True, True, False)).translate((PI_X, -CAGE_D / 2 + 34, h - LIP - 10.5))
    fan_back = cq.Workplane("XY").box(FAN, 10, FAN, centered=(True, True, False)).translate((PI_X, CAGE_D / 2 - WALL - 5.5, FLOOR + 6))
    return shell, lid(), pi, psu, fan_top.union(fan_back)


def lid():
    """A separate lid: a 3 mm plate with a lip that drops inside the walls, four M3 screws into the corner
    bosses, and a fan grille over the Pi. Prints upside down, no supports."""
    h = HEAD_H
    plate = cq.Workplane("XY").box(HEAD_W, CAGE_D, LID_T, centered=(True, True, False)).translate((0, 0, h))
    plate = plate.edges("|Z").fillet(3)
    gap = 0.3
    lip = (cq.Workplane("XY").box(HEAD_W - 2 * WALL - 2 * gap, CAGE_D - 2 * WALL - 2 * gap, LIP, centered=(True, True, False))
           .cut(cq.Workplane("XY").box(HEAD_W - 2 * WALL - 2 * gap - 3, CAGE_D - 2 * WALL - 2 * gap - 3, LIP, centered=(True, True, False)))
           .translate((0, 0, h - LIP)))
    lid = plate.union(lip)
    for bx, by in BOSS:
        lid = lid.cut(cq.Workplane("XY").center(bx, by).circle(4.8).extrude(h)
                      .translate((0, 0, 0)).intersect(cq.Workplane("XY").box(HEAD_W, CAGE_D, LIP, centered=(True, True, False)).translate((0, 0, h - LIP))))
        lid = lid.cut(cq.Workplane("XY").center(bx, by).circle(1.7).extrude(h + LID_T + 1))
    lid = lid.cut(grille(h - 1, PI_X, -CAGE_D / 2 + 34))
    lid = lid.cut(cq.Workplane("XY").workplane(offset=h + LID_T).center(PSU_X, 0).text("CHAOS HEAD", 10, -0.8, kind="bold"))
    return lid


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    c = cage()
    cq.exporters.export(c, "out/cage.stl", tolerance=0.1, angularTolerance=0.2)
    b, p, u = boards()
    sh, ld, pi, psu, fans = head()
    hb = hub()
    # assembly: head unit on the left, then three cages
    hx = -(HEAD_W / 2 + 1.5 * CAGE_W)
    parts = {"head": sh.translate((hx, 0, 0)), "lid": ld.translate((hx, 0, 0)), "pi": pi.translate((hx, 0, 0)),
             "psu": psu.translate((hx, 0, 0)), "fan": fans.translate((hx, 0, 0))}
    for k in range(3):
        dx = (k - 1) * CAGE_W
        for name, s in (("cage", c), ("board", b), ("pico", p), ("usb", u), ("hub", hb)):
            parts[f"{name}{k}"] = s.translate((dx, 0, 0))
    for name, s in parts.items():
        cq.exporters.export(s, f"out/asm_{name}.stl", tolerance=0.1, angularTolerance=0.2)
    cq.exporters.export(sh, "out/head.stl", tolerance=0.1, angularTolerance=0.2)
    cq.exporters.export(ld, "out/lid.stl", tolerance=0.1, angularTolerance=0.2)
    # the head unit alone, lid lifted, for an exploded render
    for name, s_ in (("head", sh), ("lid", ld.translate((0, 0, 45))), ("pi", pi), ("psu", psu), ("fan", fans)):
        cq.exporters.export(s_, f"out/exp_{name}.stl", tolerance=0.1, angularTolerance=0.2)
    bb = c.val().BoundingBox()
    print(f"cage {bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.0f} mm, {c.val().Volume() / 1000:.0f} cm^3; "
          f"rack of 3 + head: {3 * CAGE_W + HEAD_W:.0f} mm wide")
